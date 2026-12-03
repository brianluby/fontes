"""Arkansas Supreme Court and Court of Appeals opinions against opinions.arcourts.gov.

Request budget for the whole file: about 9 requests: two opinions (item page + PDF each), one search,
one missing id, one id under the wrong court. Passages were read in the court's own PDFs on 2026-12-03.
"""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import arkansas as ar

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    _http.set_min_interval(ar.HOST, ar.MIN_INTERVAL[ar.HOST])


async def test_court_of_appeals_opinion():
    d = await ar.get_decision("ca-524821")
    assert d.id == "ca-524821" and d.court == "Arkansas Court of Appeals" and d.date == "2026-12-02"
    assert d.case_number == "CV-26-396" and d.metadata["Neutral citation"] == "2026 Ark. App. 578"
    assert "Cite as 2026 Ark. App. 578" in d.text[:300] and "Linker-Flores" in d.text and len(d.text) > 20000


async def test_supreme_court_opinion():
    d = await ar.get_decision("sc-524811")
    assert d.court == "Arkansas Supreme Court" and d.date == "2026-11-19"
    assert "Cite as 2026 Ark. 198" in d.text[:300] and "McCue v. Dir., 2025 Ark. App. 569" in d.text


async def test_search_finds_the_opinion():
    r = await ar.search_caselaw('"Charity Myers"', limit=10, page=1, filters={})
    assert r.total and "ca-524821" in [h.id for h in r.items]
    hit = next(h for h in r.items if h.id == "ca-524821")
    assert hit.date == "2026-12-02" and hit.case_number == "2026 Ark. App. 578" and hit.url.endswith("/524821/1/document.do")


async def test_missing_id_is_not_found():
    with pytest.raises(NotFound):
        await ar.get_decision("sc-9999999")


async def test_id_under_wrong_court_never_returns_another_opinion():
    with pytest.raises((NotFound, SourceError)):     # 524821 is a Court of Appeals item
        await ar.get_decision("sc-524821")


async def test_bad_id():
    with pytest.raises(BadRequest):
        await ar.get_decision("2026 Ark. App. 578")
