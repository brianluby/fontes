"""Iowa Supreme Court and Court of Appeals opinions against www.iowacourts.gov.

The host sets Crawl-delay: 30, so every request takes 30 s. Request budget for the whole file: 7
requests (about 4 minutes): one search; the Supreme Court case page and PDF (24-1568), read once
and kept; the Court of Appeals case page and PDF (22-1671); a docket that does not
exist; and a Court of Appeals-only docket asked for as a Supreme Court opinion.
"""
import re

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_courts import iowa

pytestmark = pytest.mark.asyncio(loop_scope="module")


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s)


@pytest.fixture(scope="module", autouse=True)
def _interval():
    _http.set_min_interval(iowa.HOST, iowa.MIN_INTERVAL[iowa.HOST])


_cache = {}


async def _supreme():
    if "d" not in _cache:
        _cache["d"] = await iowa.get_decision("supreme-24-1568")
    return _cache["d"]


async def test_search_finds_the_supreme_court_opinion():
    r = await iowa.search_caselaw("Schultz estate", limit=10, page=1, filters={})
    ids = [h.id for h in r.items]
    assert "supreme-24-1568" in ids and r.incomplete
    hit = next(h for h in r.items if h.id == "supreme-24-1568")
    assert "Schultz" in hit.title and hit.court == iowa.COURT_SUPREME and hit.case_number == "24-1568"


async def test_supreme_opinion_text_matches_the_court_pdf():
    d = await _supreme()
    assert d.id == "supreme-24-1568" and d.court == iowa.COURT_SUPREME and d.date == "2026-11-20"
    assert d.url == "https://www.iowacourts.gov/courtcases/24833/embed/SupremeCourtOpinion"
    flat = _flat(d.text)
    assert re.search(r"No\.\s*24.1568", flat[:600]) and "In the Iowa Supreme Court" in flat[:600]
    # Passage read in the court's own PDF (pdftotext, 2026-12-02), not copied into the repo beyond this phrase.
    assert "late-filed under Iowa Code § 633.309" in flat and len(d.text) > 5000


async def test_court_of_appeals_opinion():
    d = await iowa.get_decision("appeals-22-1671")
    assert d.court == iowa.COURT_APPEALS and d.date == "2024-03-06" and d.case_number == "22-1671"
    flat = _flat(d.text)
    assert "COURT OF APPEALS OF IOWA" in flat[:300] and "No. 22-1671" in flat[:300]
    assert "beneficiaries under a will enter into a Family Settlement Agreement (FSA)" in flat


async def test_missing_docket_is_not_found():
    with pytest.raises(NotFound):
        await iowa.get_decision("supreme-99-9999")


async def test_docket_without_a_supreme_court_opinion_never_returns_another_opinion():
    # 22-1671 exists only as a Court of Appeals opinion: asking for it as a Supreme Court opinion must
    # fail, not hand back the Court of Appeals PDF.
    with pytest.raises(NotFound):
        await iowa.get_decision("supreme-22-1671")
