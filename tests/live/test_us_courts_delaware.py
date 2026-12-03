"""Delaware courts against courts.delaware.gov.

Request budget for the whole file: 5 requests: two searches (Bradley, Flagler), two PDFs (404010,
404290) and one made-up id. The bad id and the over-long query
fail before any request.
Passages checked against the court's own PDFs read on 2026-12-03 (Bradley v. State order, Supreme
Court No. 319, 2026; Flagler Holdings VI Beta v. Airline Accommodations Solutions, Chancery C.A. No.
2023-0050-SKR).
"""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import delaware as de

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    _http.set_min_interval(de.HOST, de.MIN_INTERVAL[de.HOST])


async def test_search_then_get_decision_supreme():
    r = await de.search_caselaw("Bradley", limit=10, page=1, filters={"court": "supreme", "year": 2026})
    hit = next(h for h in r.items if h.id == "404010")
    assert hit.title.startswith("Bradley v. State") and hit.case_number == "319, 2026"
    d = await de.get_decision(hit.id)
    assert d.id == "404010" and d.court == "Supreme Court" and d.case_number == "319, 2026"
    assert "DEMARIUS BRADLEY" in d.text[:500] and "Murphy v. State, 632 A.2d 1150" in d.text
    assert d.date == "2026-11-30"


async def test_chancery_opinion_reads():
    r = await de.search_caselaw("Flagler", limit=10, page=1, filters={"court": "chancery", "year": 2026})
    assert any(h.id == "404290" for h in r.items)
    d = await de.get_decision("404290")
    assert d.court == "Court of Chancery" and d.case_number == "2023-0050-SKR"
    assert "Shanley received $75 million upfront" in " ".join(d.text.split()) and len(d.text) > 50000


async def test_missing_id_is_not_found():
    with pytest.raises(NotFound):
        await de.get_decision("9999999")


async def test_never_fetches_bad_ids():
    with pytest.raises(BadRequest):
        await de.get_decision("404290/../x")
    with pytest.raises(BadRequest):
        await de.search_caselaw("x" * 26, limit=10, page=1)
