"""Montana Supreme Court opinions against courts.mt.gov and juddocumentservice.mt.gov.

Request budget for the whole file: 3 requests (the two summaries pages, cached for the file, and the
2026 MT 193 PDF, read once and shared). The other tests use the cached lists and fail before any PDF is fetched.
Passage checked: paragraph 3 of the opinion as read on the court's PDF 2026-12-02 ("a luxury resort community").
"""
import re

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_courts import montana as mt

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    mt._list = None
    for h in mt.HOSTS:
        _http.set_min_interval(h, mt.MIN_INTERVAL[h])


_cache: dict = {}


async def _mcnain():
    if "d" not in _cache:
        _cache["d"] = await mt.get_decision("2026-MT-193")
    return _cache["d"]


async def test_known_opinion_text_and_header():
    d = await _mcnain()
    assert d.id == "2026-MT-193" and d.court == mt.COURT and d.case_number == "DA 25-0686"
    assert d.date == "2026-08-18" and "McNain" in d.title
    assert d.url.startswith("https://juddocumentservice.mt.gov/getDocByCTrackId?DocId=")
    assert "luxury resort community" in re.sub(r"\s+", " ", d.text) and len(d.text) > 10000
    head = re.findall(r"(\d{4})\s*MT\s*(\d+)", d.text[:1500])
    assert head and all((y, n) == ("2026", "193") for y, n in head)


async def test_search_returns_that_opinion():
    r = await mt.search_caselaw("McNain Holdings", limit=5, page=1, filters={})
    hit = next(h for h in r.items if h.id == "2026-MT-193")
    assert hit.case_number == "2026 MT 193" and hit.url == (await _mcnain()).url
    assert r.incomplete and "not the text of the opinions" in r.note


async def test_zero_hit_search_is_disclosed_not_denied():
    r = await mt.search_caselaw("zzqxv plugh wibble", limit=10, page=1, filters={})
    assert r.items == [] and r.total == 0 and "NOT a finding" in r.note


async def test_missing_id_not_found_and_wrong_id_never_answered_with_another():
    with pytest.raises(NotFound):
        await mt.get_decision("2026-MT-99999")
    with pytest.raises(NotFound):      # right citation, a DocId the court's list does not give for it
        await mt.get_decision("2026-MT-193@1")
    with pytest.raises(NotFound):      # older than anything on the court's pages
        await mt.get_decision("1999-MT-1")
    with pytest.raises(BadRequest):
        await mt.get_decision("193")
