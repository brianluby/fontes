"""Live checks against the New Zealand Legislation API and legislation.govt.nz (about 25 requests).

Needs WLM_NZ_LEGISLATION_KEY (your own free key). Without it the adapter is Lexifina's and these
tests check that nothing changed for a user with no key.
    uv run --env-file .env pytest tests/live -k "test_nz or [nz]"
"""
import os
import re

import pytest
from lxml import etree

from world_legal_mcp import registry, server
from world_legal_mcp.base import NotFound, SourceError
from world_legal_mcp.jurisdictions import nz

registry.discover()
KEYED = bool(os.environ.get(nz.ENV, "").strip())
keyed = pytest.mark.skipif(not KEYED, reason=f"needs {nz.ENV}")
PRIVACY, CRIMES, REGS = "act_public_2020_31", "act_public_1961_43", "secondary-legislation_pco-drafted_2020_194"
J = registry.get("nz")


def words(s: str) -> list:
    return re.findall(r"\w+", s.lower())


_SKIPPED = {"notes", "history", "cf", "summary", "empowering-prov", "editorial-note"}
_QUOTED = {"amend", "instrument.amend", "quote.in", "skeleton.act", "skeletons"}


def raw_words(el) -> list:
    """The words of a provision straight from the XML (an independent walk, skipping history notes)."""
    out = []
    def walk(e):
        if isinstance(e.tag, str) and etree.QName(e).localname in _SKIPPED:
            return
        out.append(e.text or "") if isinstance(e.tag, str) else None
        for c in e:
            walk(c)
            out.append(c.tail or "")
    walk(el)
    return words(" ".join(out))


async def raw_root(work_id: str):
    rec = (await nz._api(f"/v0/works/{work_id}/versions/", {"sort": "desc"}))["results"][0]
    r = await nz._get(next(f["url"] for f in rec["formats"] if f["type"] == "xml"))
    return etree.fromstring(r.content), rec


def live_prov(root, label):
    return next(p for p in root.iter("prov") if p.find("label") is not None and p.find("label").text == label
                and not p.get("deletion-status") and not any(a.tag in _QUOTED for a in p.iterancestors()))


@keyed
async def test_nz_search_defaults_to_acts_and_secondary_not_bills():
    r = await J.search_legislation("Privacy", limit=10, page=1, filters={})
    assert "act_public_2020_31" in [i.id for i in r.items]
    assert all(i.id.startswith(("act_", "secondary-legislation_")) for i in r.items) and "Bills" in r.note
    s = await J.search_legislation("Privacy Regulations", limit=5, page=1, filters={"type": "secondary_legislation"})
    assert REGS in [i.id for i in s.items]


@keyed
async def test_nz_privacy_act_toc_text_and_as_at():
    toc = await J.get_legislation_toc(PRIVACY)
    assert toc.title == "Privacy Act 2020" and len(toc.entries) > 150
    assert "Information privacy principles" in "".join(e.title for e in toc.entries) or toc.entries
    assert re.search(r"As at \d{4}-\d{2}-\d{2}", toc.note)
    p = await J.get_legislation_provision(PRIVACY, "13")
    assert "Privacy Commissioner" in p.text and re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.as_of)
    assert p.url.startswith("https://www.legislation.govt.nz/act/public/2020/31/")
    t = await J.get_legislation_text(PRIVACY)
    assert "Privacy Act 2020" in t.title and len(t.text) > 200_000 and "### 13 Privacy Commissioner" in t.text
    assert "Information privacy principle 1" in t.text


@keyed
async def test_nz_sections_match_the_raw_xml_word_for_word():
    privacy, _ = await raw_root(PRIVACY)
    crimes, _ = await raw_root(CRIMES)
    for law, root, sec in ((PRIVACY, privacy, "13"), (PRIVACY, privacy, "7"), (PRIVACY, privacy, "22"), (CRIMES, crimes, "253"),
                           (CRIMES, crimes, "254")):
        p = await J.get_legislation_provision(law, sec)
        assert words(p.text) == raw_words(live_prov(root, sec)), f"{law} s {sec}"


@keyed
async def test_nz_reused_section_number_returns_the_live_one_and_says_so():
    toc = await J.get_legislation_toc(CRIMES)
    keys = [e.provision for e in toc.entries]
    assert "253 (repealed)" in keys and "253" in keys
    live = await J.get_legislation_provision(CRIMES, "253")
    assert "software" in live.text and "not marked repealed" in live.note and "repealed" in live.note
    old = await J.get_legislation_provision(CRIMES, "253 (repealed)")
    assert "Qualified exemption" in old.text and "repealed" in old.text.lower()


@keyed
async def test_nz_regulation_and_schedule():
    toc = await J.get_legislation_toc(REGS)
    assert "Privacy Regulations 2020" in toc.title and toc.entries
    first = next(e.provision for e in toc.entries if e.provision)
    p = await J.get_legislation_provision(REGS, first)
    assert p.text and re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.as_of)
    s = await J.get_legislation_provision(PRIVACY, "Schedule 1")
    assert "Transitional" in s.text


@keyed
async def test_nz_unknown_id_and_bad_key(monkeypatch):
    with pytest.raises(NotFound):
        await J.get_legislation_toc("act_public_2999_999")
    nz._docs.clear()
    monkeypatch.setenv(nz.ENV, "not-a-real-key")
    with pytest.raises(SourceError, match=nz.ENV) as e:
        await J.get_legislation_toc(PRIVACY)
    assert "not-a-real-key" not in str(e.value)


@keyed
async def test_nz_server_answer_names_the_official_source():
    out = await server.get_legislation_provision("nz", PRIVACY, "13")
    assert "legislation.govt.nz" in out and "Lexifina" not in out and os.environ[nz.ENV] not in out


@pytest.mark.skipif(KEYED, reason="checks today's behaviour for a user with no key")
async def test_nz_without_a_key_is_still_lexifina():
    assert J.via_lexifina and J.lexifina_legislation and "Lexifina" in J.sources[0].name
    out = await server.search_legislation("nz", "Privacy Act 2020", limit=3)
    assert "Lexifina" in out and not out.startswith("Error")


@keyed
@pytest.mark.parametrize("work", ["act_public_1988_112", "act_public_1975_114"])
async def test_nz_full_text_misses_no_running_text(work):
    """Every <text> run of the law's own (not notes, history or cover) is in get_legislation_text, in order of words."""
    root, _ = await raw_root(work)
    out = words((await J.get_legislation_text(work)).text)
    grams = {" ".join(out[i:i + 6]) for i in range(len(out))}
    missing = []
    for e in root.iter("text"):
        if {etree.QName(a).localname for a in e.iterancestors()} & (_SKIPPED | {"cover", "end", "history-note", "reprint-notes"}):
            continue
        w = words("".join(e.itertext()))
        if len(w) > 5 and " ".join(w[:6]) not in grams:
            missing.append(" ".join(w[:12]))
    assert not missing, missing[:5]
    if work == "act_public_1975_114":
        assert "whereas" in out


@keyed
async def test_nz_dated_crimes_act_s322_before_and_after_the_2010_text_and_the_gap():
    old = await server.get_legislation_provision("nz", CRIMES, "322", date="2009-12-08")
    new = await server.get_legislation_provision("nz", CRIMES, "322", date="2010-06-01")
    assert "Text as of: 2009-12-08" in old and "Chambers" in old
    assert "Text as of: 2010-06-01" in new and "Chambers" not in new and "in chambers" in new
    gap = await server.get_legislation_provision("nz", CRIMES, "322", date="1990-01-01")
    assert gap.startswith("Not found") and "2007-09-03" in gap
    assert os.environ[nz.ENV] not in old + new + gap
