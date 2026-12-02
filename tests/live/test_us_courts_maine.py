"""Maine Supreme Judicial Court opinions against www.courts.maine.gov.

Request budget for the whole file: 5 requests: the current list and the 2025 list (each once, cached), and
three PDFs (2026 ME 1 twice, 2025 ME 98 once). Searches and the not-found ids use the cached lists only.
"""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_courts import maine as me

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _fresh():
    me._cache.clear()
    _http.set_min_interval(me.HOST, me.MIN_INTERVAL[me.HOST])


async def test_known_opinion_and_passage():
    d = await me.get_decision("2026-ME-1")
    assert d.id == "2026-ME-1" and d.court == me.COURT and d.date == "2026-01-13"
    assert d.case_number == "BCD-24-539" and "Decision: 2026 ME 1" in d.text[:1500]
    assert "implied easement by subdivision and sale" in d.text      # passage read on the court's PDF
    assert d.url == "https://www.courts.maine.gov/courts/sjc/lawcourt/2026/26me001.pdf"
    assert "Atlantic Reporter" in d.note


async def test_search_returns_that_opinion():
    r = await me.search_caselaw("Tappen", limit=10, page=1, filters={})
    assert "2026-ME-1" in [h.id for h in r.items] and r.incomplete
    r = await me.search_caselaw("2026 ME 1", limit=10, page=1, filters={})
    assert r.items[0].id == "2026-ME-1" and r.items[0].case_number == "2026 ME 1"


async def test_previous_year_through_its_own_list():
    d = await me.get_decision("2025-ME-98")
    assert "Decision: 2025 ME 98" in d.text[:1500] and d.date == "2025-12-23"


async def test_missing_and_unlisted_ids_are_not_found():
    with pytest.raises(NotFound):
        await me.get_decision("2026-ME-9999")
    with pytest.raises(NotFound):
        await me.get_decision("1999-ME-1")
    with pytest.raises(BadRequest):
        await me.get_decision("1")


async def test_header_always_matches_the_requested_citation():
    d = await me.get_decision("2026-ME-1")
    import re
    assert re.search(r"Decision:\s*2026\s*ME\s*1\b", d.text[:1500])
