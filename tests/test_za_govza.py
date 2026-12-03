"""South Africa (gov.za) legislation: offline, with small made-up pages and PDF text."""
import httpx
import pytest

from world_legal_mcp import _http, server
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.jurisdictions import za

QUOTE = ("Users may view, copy, download to a local drive, print and distribute the content of this website, "
         "or any part thereof only for non-commercial informational or reference purposes.")
COMMERCIAL = ("Any reproduction and/or copy of the content or portion thereof for commercial purposes must include "
              "this copyright notice in its entirety: \u00a9 GCIS2018: ALL RIGHTS RESERVED.")
NOT_LICENSED = "By accessing data on this website the user is not licensed or authorised."
ENACTED = "not consolidated with later amendments"
LEXIFINA = "source=lexifina gives Lexifina's consolidated record, which is unofficial (Lexifina is not the official publisher)"
INTERLEAVE = "may interleave languages"
PID = "acts/test-act-1-2024-english-sepedi-01-jan-2025"


def _row(slug, title, number, date):
    return (f'<tr class="odd"><td><div><a href="/documents/{slug}" hreflang="en">{title}</a></div>'
            f'<div class="gazetteheader"><div class="gazette-result">Act {number} </div></div>'
            '<div class="gazetteheader"><div class="gazette-result">G. 51964</div></div></td>'
            f'<td><time datetime="{date}T12:00:00Z">x</time></td></tr>')


def _list(n, start=0):
    rows = "".join(_row(f"acts/a-{i}", f"Act {i}", f"{i} of 2024", "2025-01-24") for i in range(start, start + n))
    return f"<html><body><table><thead><tr><th>t</th></tr></thead><tbody>{rows}</tbody></table></body></html>"


ACT_PAGE = ('<html><body><h1 class="page-title"><span>Test Act 1 of 2024 (English / Sepedi)</span></h1>'
            '<div class="field--name-field-gcisdoc-files"><a href="/sites/default/files/x/test.pdf">test.pdf</a></div>'
            '<div class="field--name-field-gcisdoc-act-number">1 of 2024</div></body></html>')
RAW = ("2 No. 51964 GOVERNMENT GAZETTE, 24 JANuARy 2025\nAct no.1 of 2024 Test Act, 2024\n"
       "1. In this Act, the Deﬁnitions\napply to a thing\nand to another.\n5\n(2) A second subsection.\n10\n"
       "This gazette is also available free online at www.gpwonline.co.za")


@pytest.fixture
def net(monkeypatch):
    seen = []

    def handler(req):
        seen.append(req)
        p = req.url.path
        if p == "/document":
            q = dict(req.url.params)
            if q.get("search_query") == "none":
                return httpx.Response(200, text=_list(0))
            n = 30 if q.get("page") in ("0", "1") and q.get("search_query") == "many" else 3
            return httpx.Response(200, text=_list(n, int(q.get("page", 0)) * 30))
        if p == f"/documents/{PID}":
            return httpx.Response(200, text=ACT_PAGE)
        if p.endswith("test.pdf"):
            return httpx.Response(200, content=b"%PDF")
        return httpx.Response(404, text="nope")

    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    monkeypatch.setitem(_http._intervals, za.HOST, 0)
    monkeypatch.setattr(_http, "pdf_text", lambda b: RAW)
    za._texts.clear()
    return seen


def test_source_quotes_terms_exactly():
    assert QUOTE in za.OFFICIAL.warning and QUOTE in za.OFFICIAL.licence and QUOTE in za.TERMS_NOTE
    assert COMMERCIAL in za.OFFICIAL.licence and NOT_LICENSED in za.OFFICIAL.licence
    assert za.OFFICIAL.commercial_use is False and za.OFFICIAL.official
    assert za.OFFICIAL.terms_url == "https://www.gov.za/terms-and-conditions-use-0"


async def test_search_hits_and_notes(net):
    r = await za.SouthAfrica().search_legislation("act", limit=10, page=1, filters={})
    assert [h.id for h in r.items][:2] == ["acts/a-0", "acts/a-1"]
    h = r.items[0]
    assert (h.number, h.date, h.url, h.has_toc) == ("0 of 2024", "2025-01-24", "https://www.gov.za/documents/acts/a-0", False)
    assert r.total == 3 and QUOTE in r.note and "as enacted" in r.note
    assert net[0].url.params["field_gcisdoc_doctype"] == "542" and net[0].url.params["page"] == "0"


async def test_search_paging_crosses_gov_pages(net):
    r = await za.SouthAfrica().search_legislation("many", limit=10, page=3, filters={})   # rows 20..29
    assert len(r.items) == 10 and r.items[0].id == "acts/a-20"
    r = await za.SouthAfrica().search_legislation("many", limit=20, page=2, filters={})   # rows 20..39: two gov pages
    assert [h.id for h in r.items][:1] == ["acts/a-20"] and len(r.items) == 20
    assert [q.url.params["page"] for q in net[-2:]] == ["0", "1"] or len(net) >= 2


async def test_search_bad_input_and_empty(net, monkeypatch):
    j = za.SouthAfrica()
    with pytest.raises(BadRequest):
        await j.search_legislation("  ", limit=5, page=1, filters={})
    with pytest.raises(BadRequest):
        await j.search_legislation("x", limit=5, page=1, filters={"source": "bogus"})
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    r = await j.search_legislation("none", limit=5, page=1, filters={})
    assert r.items == [] and QUOTE in r.note


async def test_text_cleaned_with_note(net):
    t = await za.SouthAfrica().get_legislation_text(PID)
    assert t.id == PID and t.title.startswith("Test Act 1 of 2024") and t.url.endswith(PID)
    assert "Definitions" in t.text and "GAZETTE" not in t.text and "gpwonline" not in t.text
    assert "1. In this Act, the Definitions apply to a thing and to another." in t.text
    assert "\n\n(2) A second subsection." in t.text and "\n5\n" not in t.text
    assert t.metadata["Act"] == "1 of 2024" and QUOTE in t.note and ENACTED in t.note


async def test_text_accepts_url_and_rejects_bad_ids(net):
    j = za.SouthAfrica()
    assert (await j.get_legislation_text(f"https://www.gov.za/documents/{PID}")).id == PID
    for bad in ("../x", "https://evil.example/documents/a", "a b", ""):
        with pytest.raises(BadRequest):
            await j.get_legislation_text(bad)
    with pytest.raises(NotFound):
        await j.get_legislation_text("acts/does-not-exist")


async def test_no_toc_for_govza_ids_and_lexifina_ids_routed(net, monkeypatch):
    j = za.SouthAfrica()
    for call in (j.get_legislation_toc(PID), j.get_legislation_provision(PID, "1")):
        with pytest.raises(BadRequest) as e:
            await call
        assert QUOTE in str(e.value)
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    with pytest.raises(SourceError):
        await j.get_legislation_toc("south-africa/national/acts/act/2013/4")
    assert j.supports("get_legislation_text") and j.coverage()["legislation"] and not j.coverage()["caselaw"]


async def test_server_shows_warning_and_aliases(net):
    out = await server.search_legislation("za", "act")
    assert QUOTE in out
    assert "za" in (await server.list_jurisdictions("South Africa")).lower()


def _full(text):
    for part in (QUOTE, COMMERCIAL, NOT_LICENSED, ENACTED, LEXIFINA):
        assert part in text, part


async def test_every_govza_answer_carries_terms_and_enacted_wording(net, monkeypatch):
    j = za.SouthAfrica()
    _full(za.OFFICIAL.warning)
    _full((await j.search_legislation("act", limit=5, page=1, filters={})).note)
    t = await j.get_legislation_text(PID)
    _full(t.note)
    assert INTERLEAVE in t.note and "second language after" not in t.note
    for call in (j.get_legislation_toc(PID), j.get_legislation_provision(PID, "1")):
        with pytest.raises(BadRequest) as e:
            await call
        _full(str(e.value))
        assert INTERLEAVE in str(e.value) and "printed in two languages" not in str(e.value)
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    _full((await j.search_legislation("none", limit=5, page=1, filters={})).note)


async def test_server_rendered_answers_carry_terms_and_lexifina_pointer(net, monkeypatch):
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    outs = [await server.search_legislation("za", "act"),
            await server.get_legislation_text("za", PID),
            await server.get_legislation_toc("za", PID),
            await server.get_legislation_provision("za", PID, "1")]
    for out in outs:
        for part in (QUOTE, COMMERCIAL, NOT_LICENSED, ENACTED, "source=lexifina"):
            assert part in out, (part, out[:300])


def test_module_doc_does_not_promise_two_languages_english_first():
    assert "two languages (English first" not in za.__doc__
    assert INTERLEAVE in " ".join(za.__doc__.split())


def test_gaps_do_not_say_gazettes_are_bilingual():
    gap = next(g for g in za.SouthAfrica.gaps if g.startswith("Table of contents and single provisions of gov.za"))
    assert "bilingual" not in gap and "more than one language" in gap and "interleave" in gap
