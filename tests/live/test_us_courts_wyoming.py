"""Wyoming Supreme Court opinion list against opinions.courts.state.wy.us.

Request budget for the whole file: 1 list request plus about 3 PDF requests (no PDF cache). Expected values were read from the court's own
list on 2026-12-03: 2024 WY 1 is Ware v. State, docket S-23-0182, listed 2024-01-04.
"""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_courts import wyoming as wy

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    wy._list = None
    _http.set_min_interval(wy.HOST, wy.MIN_INTERVAL[wy.HOST])


async def test_search_by_party_then_get_decision():
    r = await wy.search_caselaw("Edward Nathan Ware", limit=5, page=1, filters={})
    hit = next(h for h in r.items if h.case_number == "2024 WY 1")
    d = await wy.get_decision(hit.id)
    assert d.id == hit.id == "2024-WY-1" and "Ware" in d.title
    assert d.case_number == "S-23-0182" and d.date == "2024-01-04" and d.court == wy.COURT
    assert d.url.startswith("https://stwjbopinions.blob.core.usgovcloudapi.net/wsc-opinions/")
    assert "WARE" in d.text[:1500].upper() and len(d.text) > 1000


async def test_text_of_known_opinion():
    d = await wy.get_decision("2026-WY-112")
    assert "A jury found Johnny Angel Munoz guilty of second-degree murder" in " ".join(d.text.split())


async def test_oldest_and_citation_forms():
    d = await wy.get_decision("2006 WY 1")
    assert d.id == "2006-WY-1" and d.date.startswith("2006-01") and len(d.text) > 1000
    assert (await wy.get_decision("2024 WY 1")).id == "2024-WY-1"


async def test_unknown_citation_not_found():
    with pytest.raises(NotFound):
        await wy.get_decision("2024-WY-9999")


async def test_wrong_or_malformed_id_never_returns_another_opinion():
    with pytest.raises(BadRequest):
        await wy.get_decision("Ware v. State")
    with pytest.raises(NotFound):
        await wy.get_decision("1999-WY-1")
