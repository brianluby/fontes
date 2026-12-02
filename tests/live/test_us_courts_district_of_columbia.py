"""District of Columbia Court of Appeals opinions against www.dccourts.gov.

Request budget for the whole file: about 12 requests (list pages and PDFs: Wood twice, Beraki once, Drake once,
and one list page each for the searches and the missing id). The passages checked were read on the court's own
PDFs on 2026-12-02.
"""
import re

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import district_of_columbia as dc

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    _http.set_min_interval(dc.HOST, dc.MIN_INTERVAL[dc.HOST])


async def test_known_opinion_text_and_header():
    d = await dc.get_decision("23-CF-0331")
    assert d.id == "23-CF-0331" and d.court == dc.COURT and d.title.startswith("Wood v. United States")
    assert "No. 23-CF-0331" in d.text[:2500]
    assert "tampering with physical evidence" in d.text and "22-723(a)" in d.text
    assert d.date == "2026-11-25" and d.url.lower().endswith(".pdf")
    assert "Atlantic and Maryland Reporters" in d.note


async def test_search_by_name_returns_that_opinion():
    r = await dc.search_caselaw("Wood v. United States", limit=10, page=1, filters={})
    assert "23-CF-0331" in [h.id for h in r.items]
    r2 = await dc.search_caselaw("Berake", limit=5, page=1, filters={})
    hit = next(h for h in r2.items if h.case_number == "06-FM-1556")
    d = await dc.get_decision(hit.id)
    assert "06-FM-1556" in d.text[:2500] and d.date == "2010-09-16"


async def test_search_by_appeal_number():
    r = await dc.search_caselaw("23-CF-0331", limit=5, page=1, filters={})
    assert [h.id for h in r.items] == ["23-CF-0331"] and r.incomplete


async def test_file_name_differs_from_appeal_number():
    d = await dc.get_decision("08-PR-665")     # the court's PDF is named 06-PR-665_MTD.PDF
    assert "No. 08-PR-665" in d.text[:2500] and "DRAKE" in d.text.upper()


async def test_zero_hit_search_is_disclosed_not_denied():
    r = await dc.search_caselaw("zzqxv9999", limit=5, page=1, filters={})
    assert r.items == [] and "NOT a finding" in r.note


async def test_missing_and_malformed_ids_never_return_another_opinion():
    with pytest.raises(NotFound):
        await dc.get_decision("99-CV-9999")
    with pytest.raises(NotFound):
        await dc.get_decision("23-CF-0331@no-such-file")
    with pytest.raises(BadRequest):
        await dc.get_decision("Wood v. United States")
