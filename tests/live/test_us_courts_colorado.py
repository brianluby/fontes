"""Colorado Supreme Court opinions against www.coloradojudicial.gov.

Request budget for the whole file: 3 requests: the opinions list once (cached for the file), then the
2026 CO 72 page and PDF once (kept in a module fixture). Search, missing-id and bad-id tests make no
request beyond the cached list; the mismatched docket is refused from the list before any page is fetched.
2026 CO 72 (Crabtree v. People, 25SC165, November 23, 2026) is on the court's list while it is among
the current rows; if the court rolls it off the list, pick another row and update the passage.
"""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_courts import colorado as co

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    co._list = None
    _http.set_min_interval(co.HOST, co.MIN_INTERVAL[co.HOST])


_cache = {}


async def crabtree():
    if "d" not in _cache:
        _cache["d"] = await co.get_decision("2026-CO-72")
    return _cache["d"]


async def test_known_opinion_text_and_header():
    d = await crabtree()
    assert d.id == "2026-CO-72" and d.court == co.COURT and d.case_number == "25SC165"
    assert "Crabtree" in d.title and d.date == "2026-11-23"
    assert d.url.startswith("https://www.coloradojudicial.gov/system/files/") and d.url.endswith(".pdf")
    # the PDF's own header names this citation and docket, and a passage read on the official PDF is there
    assert "2026 CO 72" in d.text[:1500] and "25SC165" in d.text[:1500]
    assert "Timing is everything" in d.text and len(d.text) > 10000
    assert "slip opinion" in d.note.lower()


async def test_search_returns_that_opinion_and_gets_it():
    r = await co.search_caselaw("crabtree", limit=5, page=1, filters={})
    hit = next(h for h in r.items if h.case_number == "2026 CO 72")
    assert hit.id == "2026-CO-72" and hit.date == "2026-11-23" and r.incomplete
    assert "not the text" in r.note and "Court of Appeals" in r.note
    by_docket = await co.search_caselaw("25SC165", limit=5, page=1, filters={})
    assert [h.id for h in by_docket.items] == ["2026-CO-72"]


async def test_zero_hit_search_is_disclosed_not_denied():
    r = await co.search_caselaw("zzqxv plugh wibble", limit=10, page=1, filters={})
    assert r.items == [] and r.total == 0 and r.incomplete
    assert "NOT a finding" in r.note


async def test_missing_id_is_not_found():
    with pytest.raises(NotFound):
        await co.get_decision("2026-CO-9999")
    with pytest.raises(NotFound):      # older than anything on the court's list
        await co.get_decision("1999-CO-1")


async def test_mismatched_id_never_returns_another_opinion():
    with pytest.raises(NotFound):      # right citation, a docket the list does not show for it
        await co.get_decision("2026-CO-72@99SA999")
    with pytest.raises(BadRequest):    # not a citation
        await co.get_decision("72")
    with pytest.raises(BadRequest):
        await co.get_decision("25SC165")
