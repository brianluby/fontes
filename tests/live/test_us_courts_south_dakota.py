"""South Dakota Supreme Court opinions against ujs.sd.gov.

Request budget for the whole file: 6 requests: the feed once (cached for the file) and five PDFs
(McFate twice, 2014 S.D. 55, Moran, and the 2015 S.D. 14 duplicate that is read and then refused on
its header). The citation search, zero-hit search and wrong-citation tests make no request: they use the
cached feed and fail before any PDF is fetched.
"""
import re

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import south_dakota as sd

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    sd._feed = None
    _http.set_min_interval(sd.HOST, sd.MIN_INTERVAL[sd.HOST])


async def test_search_by_name_then_get_decision():
    r = await sd.search_caselaw("mcfate", limit=5, page=1, filters={})
    hit = next(h for h in r.items if h.case_number == "2026 S.D. 59")
    d = await sd.get_decision(hit.id)
    assert d.id == hit.id == "2026-SD-59" and "MCFATE" in d.title.upper()
    assert "S.D. 59" in d.text[:1500] and len(d.text) > 5000


async def test_oldest_in_feed_reads():
    d = await sd.get_decision("2014-SD-55")
    assert "2014 S.D. 55" in d.text[:1500] and d.court == sd.COURT


async def test_duplicate_citation_and_feed_typo():
    r = await sd.search_caselaw("2015 S.D. 14", limit=10, page=1, filters={})
    assert sorted(h.id for h in r.items) == ["2015-SD-14@27112", "2015-SD-14@27342"]
    moran = await sd.get_decision("2015-SD-14@27112")
    assert "2015 S.D. 14" in moran.text[:1500] and "MORAN" in moran.title
    with pytest.raises(SourceError):   # the feed calls this PDF 2015 S.D. 14, its header says 2016
        await sd.get_decision("2015-SD-14@27342")


async def test_unknown_citation_not_found():
    with pytest.raises(NotFound):
        await sd.get_decision("2026-SD-9999")


async def test_known_opinion_header_matches_its_own_pdf():
    d = await sd.get_decision("2026-SD-59")
    assert d.court == sd.COURT and d.metadata["Citation"] == "2026 S.D. 59"
    assert d.url.startswith("https://ujs.sd.gov/") and d.url.lower().endswith(".pdf")
    # Every citation in the PDF's own header is this one: the court never hands back a neighbour.
    head = re.findall(r"(\d{4})\s*S\.\s*D\.\s*(\d+)", d.text[:1500])
    assert head and all((y, n) == ("2026", "59") for y, n in head)
    fm = re.search(r"OPINION\s+FILED\s+(\d{1,2})/(\d{1,2})/(\d{2,4})", d.text[:2500], re.I)
    if fm:     # the date field is the filing date printed in the PDF, not a guess
        yy = int(fm[3]) + (2000 if int(fm[3]) < 100 else 0)
        assert d.date == f"{yy:04d}-{int(fm[1]):02d}-{int(fm[2]):02d}"
    assert "slip opinion" in d.note.lower() and "North Western Reporter" in d.note


async def test_citation_search_returns_only_that_citation():
    r = await sd.search_caselaw("2026 S.D. 59", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2026-SD-59"] and r.items[0].case_number == "2026 S.D. 59"
    assert r.incomplete and "case names and citations only" in r.note


async def test_zero_hit_search_is_disclosed_not_denied():
    r = await sd.search_caselaw("zzqxv plugh wibble", limit=10, page=1, filters={})
    assert r.items == [] and r.total == 0 and r.incomplete
    assert "NOT a finding that no opinion deals with the subject" in r.note


async def test_wrong_citation_is_never_answered_with_another_opinion():
    with pytest.raises(NotFound):      # right citation, a PDF name the feed does not list for it
        await sd.get_decision("2026-SD-59@0")
    with pytest.raises(NotFound):      # a citation older than anything in the feed
        await sd.get_decision("1999-SD-1")
    with pytest.raises(BadRequest):    # not a citation at all
        await sd.get_decision("59")
