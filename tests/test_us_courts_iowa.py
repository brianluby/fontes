"""Iowa courts adapter, offline: case pages and search page are trimmed copies of the court's HTML, the PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import iowa

FX = Path(__file__).parent / "fixtures"
SUP = (FX / "us_ia_case_supreme.html").read_bytes()
COA = (FX / "us_ia_case_appeals.html").read_bytes()
SEARCH = (FX / "us_ia_search.html").read_bytes()
B = iowa.BASE


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


PDFS = {
    "https://www.iowacourts.gov/courtcases/24833/embed/SupremeCourtOpinion":
        "In the Iowa Supreme Court\nNo. 24–1568\nSubmitted October 13, 2026—Filed November 20, 2026\nbody",
    "https://www.iowacourts.gov/courtcases/19184/embed/CourtAppealsOpinion":
        "IN THE COURT OF APPEALS OF IOWA\nNo. 22-1671\nFiled March 6, 2024\nbody",
}


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    calls = []
    pages = {
        B + "/iowa-courts/supreme-court/supreme-court-opinions/case/24-1568": SUP,
        B + "/iowa-courts/court-of-appeals/court-of-appeals-court-opinions/case/22-1671": COA,
        # a page whose title shows another docket than the one asked for
        B + "/iowa-courts/supreme-court/supreme-court-opinions/case/11-1111": SUP,
        # a Supreme Court page for a docket that has only a Court of Appeals opinion (as the court's site does)
        B + "/iowa-courts/supreme-court/supreme-court-opinions/case/22-2222": SUP.replace(
            b"24-1568", b"22-2222").replace(b"SupremeCourtOpinion", b"FurtherReviewResistance"),
        # a Court of Appeals page whose PDF is another docket's
        B + "/iowa-courts/court-of-appeals/court-of-appeals-court-opinions/case/24-1568": COA.replace(
            b"22-1671", b"24-1568"),
    }

    async def get(url, **kw):
        calls.append(url)
        if url.startswith(B + "/search"):
            return _R(SEARCH)
        if url in pages:
            return _R(pages[url])
        if url in PDFS:
            return _R(b"%PDF-stub " + url.encode())
        return _R(b"gone", 404)

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: PDFS.get(b.decode().split(" ", 1)[1], ""))
    yield calls


def test_module_surface():
    assert iowa.HOST in iowa.HOSTS and iowa.MIN_INTERVAL[iowa.HOST] == 30.0
    assert iowa.SOURCE.official and iowa.SOURCE.auth == "none" and iowa.SOURCE.covers == ("caselaw",)
    assert "30" in iowa.SOURCE.rate_limit and iowa.SOURCE.warning and iowa.SOURCE.terms_url


async def test_supreme_round_trip(_fake):
    d = await iowa.get_decision("supreme-24-1568")
    assert d.id == "supreme-24-1568" and d.court == iowa.COURT_SUPREME and d.case_number == "24-1568"
    assert d.title == "In the Matter of the Estate of Lorraine Schultz, deceased" and d.date == "2026-11-20"
    assert d.url == "https://www.iowacourts.gov/courtcases/24833/embed/SupremeCourtOpinion"
    assert d.text.startswith("In the Iowa Supreme Court")
    assert len(_fake) == 2          # the case page and the PDF, nothing else
    assert (await iowa.get_decision("Supreme 24–1568")).id == d.id


async def test_appeals_round_trip():
    d = await iowa.get_decision("appeals-22-1671")
    assert d.court == iowa.COURT_APPEALS and d.date == "2024-03-06" and d.title == "In re Estate of Schultz"
    assert d.url.endswith("/courtcases/19184/embed/CourtAppealsOpinion")


async def test_unknown_docket_not_found():
    with pytest.raises(NotFound):
        await iowa.get_decision("supreme-99-9999")


@pytest.mark.parametrize("bad", ["", "24-1568", "other-24-1568", "supreme-24-15", "supreme-x"])
async def test_bad_id(bad):
    with pytest.raises(BadRequest):
        await iowa.get_decision(bad)


async def test_page_for_another_docket_is_refused():
    with pytest.raises(SourceError) as e:
        await iowa.get_decision("supreme-11-1111")
    assert "docket" in str(e.value)


async def test_pdf_with_other_docket_is_refused():
    with pytest.raises(SourceError) as e:      # the page says 24-1568 but the PDF header says 22-1671
        await iowa.get_decision("appeals-24-1568")
    assert "own header" in str(e.value)


async def test_wrong_court_in_header_is_refused(monkeypatch):
    monkeypatch.setitem(PDFS, "https://www.iowacourts.gov/courtcases/24833/embed/SupremeCourtOpinion",
                        "IN THE COURT OF APPEALS OF IOWA\nNo. 24-1568\nbody")
    with pytest.raises(SourceError):
        await iowa.get_decision("supreme-24-1568")


async def test_search_keeps_only_opinion_pages():
    r = await iowa.search_caselaw("schultz", limit=10, page=2, filters={})
    assert [h.id for h in r.items] == ["appeals-22-1671", "supreme-24-1568"]
    assert r.items[1].court == iowa.COURT_SUPREME and r.items[1].case_number == "24-1568"
    assert r.items[0].url.endswith("/court-of-appeals-court-opinions/case/22-1671")
    assert r.incomplete and "not search the text" in r.note
    with pytest.raises(BadRequest):
        await iowa.search_caselaw("  ", limit=10, page=1, filters={})


async def test_search_uses_page_and_limit(_fake):
    r = await iowa.search_caselaw("estate schultz", limit=1, page=3, filters={})
    assert len(r.items) == 1 and _fake[0] == f"{B}/search?q=estate+schultz&sortby=relevance&page=3"


async def test_page_without_this_courts_pdf_is_not_found(_fake):
    with pytest.raises(NotFound):
        await iowa.get_decision("supreme-22-2222")
    assert len(_fake) == 1      # no PDF was fetched
