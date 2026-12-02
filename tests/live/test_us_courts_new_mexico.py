"""New Mexico Supreme Court and Court of Appeals opinions against nmonesource.com.

Request budget for the file: about 14 requests: Supreme Court 2025 listing (4 pages, read by the name
search; the citation search reads them again), three opinion pages (537901, the 2026 Arias opinion, and
the mismatched Court of Appeals id), the missing-item 404.
"""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import new_mexico as nm

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    _http.set_min_interval(nm.HOST, nm.MIN_INTERVAL[nm.HOST])


async def test_search_then_get_decision():
    r = await nm.search_caselaw("Garcia v. N.M. Human", limit=5, page=1, filters={"court": "nmsc", "year": 2025})
    hit = next(h for h in r.items if h.case_number == "2026-NMSC-001")
    assert hit.id == "nmsc-537901"
    d = await nm.get_decision(hit.id)
    assert d.id == hit.id and d.court == "Supreme Court of New Mexico" and d.date == "2025-07-15"
    assert d.case_number == "S-1-SC-39468" and d.metadata["Official Citation"] == "2026-NMSC-001"
    # passage read on the official page 2026-12-02
    assert "Whistleblower Protection Act" in d.text and "FREDERICK GARCIA" in d.text and len(d.text) > 5000


async def test_unreported_opinion_reads():
    d = await nm.get_decision("nmsc-538815")
    assert d.title == "State v. Arias" and d.case_number == "S-1-SC-40904" and "RAFAEL ARIAS" in d.text


async def test_missing_item_not_found():
    with pytest.raises(NotFound):
        await nm.get_decision("nmsc-99999999")


async def test_item_of_other_court_is_never_returned():
    # 538835 is a Court of Appeals opinion; asked as Supreme Court the site answers 404 (checked 2026-12-02).
    with pytest.raises(NotFound):
        await nm.get_decision("nmsc-538835")


async def test_bad_id_and_filters():
    with pytest.raises(BadRequest):
        await nm.get_decision("2026-NMSC-001")
    with pytest.raises(BadRequest):
        await nm.search_caselaw("x", limit=5, page=1, filters={"court": "federal"})
