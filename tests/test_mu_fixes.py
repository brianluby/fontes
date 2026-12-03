"""Offline tests for Mauritius: repealed ranges and 4-digit articles in law text, `since` filter."""
import pytest

from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.jurisdictions import mu
from world_legal_mcp.models import DecisionHit

TEXT = """ARRANGEMENT OF SECTIONS
1. Short title
An Act
1. Short title
Text one.
2. Next
Text two.
3. – 36. —
37. Accomplices
Text 37.
38. Other
Text 38.
"""


def test_repealed_range_does_not_stop_numbering():
    labels = [b["label"] for b in mu._parse_law(TEXT) if b["kind"] == "section"]
    assert labels == ["1", "2", "3", "37", "38"]


def test_four_digit_articles():
    text = "ARRANGEMENT OF\nAn Act\n1. A\nx\n2. B\ny\n3. – 1381. —\n1382. Liability\nz\n"
    assert "1382" in [b["label"] for b in mu._parse_law(text) if b["kind"] == "section"]
    assert mu._norm_provision("s. 1382") == "1382"


async def test_provision_inside_range(monkeypatch):
    j = mu.Mauritius()

    async def law(_id):
        return {"id": "X", "title": "T", "url": "u", "blocks": mu._parse_law(TEXT)}
    monkeypatch.setattr(j, "_law", law)
    with pytest.raises(NotFound, match="falls inside 3-36"):
        await j.get_legislation_provision("X", "20")
    assert (await j.get_legislation_provision("X", "3")).provision == "3"


def test_despace_repairs_split_words_only():
    t = ("recognised the publi c interest. recognised public public. a ssembly assembly assembly. "
         "into into " + "in to " * 20 + "rec ognised. B\u2019s election selection selection. "
         "with-\nout without without. non-\ndiscrimination. member s members members")
    u = mu._despace(t)
    assert "rec ognised" not in u and "publi c" not in u and "a ssembly" not in u
    assert "without without" in u and "non-discrimination" in u and "in to" in u
    assert "B\u2019s election" in u and "member s" not in u


async def test_since_filter(monkeypatch):
    j = mu.Mauritius()
    hits = [DecisionHit(id=f"[{y}] UKPC 1", title="t", date=f"{y}-01-01") for y in (2021, 2022, 2025)]

    async def fake(*a):
        return list(hits)
    monkeypatch.setattr(mu, "jcpc_hits", fake)
    r = await j.search_caselaw("dismissal", filters={"court": "jcpc", "since": "2022"})
    assert [h.id for h in r.items] == ["[2022] UKPC 1", "[2025] UKPC 1"]
    with pytest.raises(BadRequest):
        await j.search_caselaw("x", filters={"court": "jcpc", "since": "2022", "year": "2023"})


async def test_provision_in_dash_entry_says_so(monkeypatch):
    text = "ARRANGEMENT OF\nAn Act\n1. A\nx\n2. B\ny\n3. – 36. —\n37. C\nz\n"
    j = mu.Mauritius()

    async def law(_id):
        return {"id": "X", "title": "T", "url": "u", "blocks": mu._parse_law(text)}
    monkeypatch.setattr(j, "_law", law)
    with pytest.raises(NotFound, match="one dash entry"):
        await j.get_legislation_provision("X", "20")


async def test_local_search_note_warns_no_status(monkeypatch):
    items = [{"id": "a", "title": "DATA PROTECTION ACT, No 13 of 2004", "type": "Revised law",
              "number": "", "year": "", "url": "u", "key": "dataprotectionact"}]

    async def idx():
        return items
    monkeypatch.setattr(mu, "_index", idx)
    r = await mu.Mauritius().search_legislation("data protection act", filters={"type": "revised"})
    assert "No in-force status" in r.note and "repealed" in r.note


# Both sentences copied character-for-character from https://supremecourt.govmu.org/basic-page/4527
# (Terms and Conditions, 1. Disclaimer and 3. Intellectual property and copyright), fetched 2026-12-03.
SC_TERMS_URL = "https://supremecourt.govmu.org/basic-page/4527"
SC_REPRODUCE = ("The copyright protected material may be reproduced free of charge in any format or "
                "medium provided it is reproduced accurately and not used in a misleading context; "
                "and the source of the material must be identified and the copyright status "
                "acknowledged.")
SC_PERSONAL = ("The Supreme Court of Mauritius website is maintained for your personal use and viewing "
               "and the decisions of the Supreme Court of Mauritius on this site have been prepared "
               "for convenience of reference only.")


def test_supreme_court_answers_quote_both_terms_sentences_verbatim():
    from world_legal_mcp import render
    from world_legal_mcp.models import Decision, LawHit, Results
    j = mu.Mauritius()
    outs = [
        render.caselaw_results(j, "q", Results(items=[DecisionHit(id="2026 INT 291", title="t")], total=None),
                               limit=10, page_no=1),
        render.decision(j, Decision(id="2026 INT 291", title="t", text="body", url="u"), max_chars=5000, offset=0),
        render.legislation_results(j, "q", Results(items=[LawHit(id="x", title="t")], total=None),
                                   limit=10, page_no=1),
    ]
    for out in outs:
        assert SC_REPRODUCE in out and SC_PERSONAL in out, out[:1500]
        assert SC_TERMS_URL in out, out[:1500]


def _sc_quotes_all(out):
    assert SC_REPRODUCE in out and SC_PERSONAL in out and SC_TERMS_URL in out, out[:1500]


def test_supreme_court_toc_provision_law_text_quote_both_terms_sentences():
    from world_legal_mcp import render
    from world_legal_mcp.models import LawText, Provision, Toc, TocEntry
    j = mu.Mauritius()
    _sc_quotes_all(render.toc(j, Toc(id="x", title="t", url="u", entries=[TocEntry(title="1. A", provision="1")]),
                              keyword=None))
    _sc_quotes_all(render.provision(j, Provision(law_id="x", law_title="t", provision="1", text="x", url="u")))
    _sc_quotes_all(render.law_text(j, LawText(id="x", title="t", text="x" * 3000, url="u"),
                                   max_chars=1000, offset=0))


def test_supreme_court_continuation_pages_repeat_both_quotes():
    from world_legal_mcp import render
    from world_legal_mcp.models import Decision, LawText
    j = mu.Mauritius()
    _sc_quotes_all(render.decision(j, Decision(id="d", title="t", text="x" * 5000, url="u"),
                                   max_chars=1000, offset=2000))
    _sc_quotes_all(render.law_text(j, LawText(id="x", title="t", text="x" * 5000, url="u"),
                                   max_chars=1000, offset=2000))


def test_other_source_continuation_page_is_unchanged():
    from world_legal_mcp import render
    from world_legal_mcp.base import Jurisdiction, Source
    from world_legal_mcp.models import Decision

    class Other(Jurisdiction):
        code = "zz"
        name = "Other"
        sources = (Source("S", "https://s.example", covers=("caselaw",), warning="SOMEWARNING"),)
    d = Decision(id="d", title="t", text="x" * 5000, url="u")
    first = render.decision(Other(), d, max_chars=1000, offset=0)
    assert "SOMEWARNING" in first
    cont = render.decision(Other(), d, max_chars=1000, offset=2000)
    assert cont.startswith("… [continuing from char 2000]") and "SOMEWARNING" not in cont
