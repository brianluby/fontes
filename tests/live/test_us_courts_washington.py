"""Washington slip opinions against www.courts.wa.gov (about 11 requests: the list, seven feeds, two PDFs).
The court's list holds only about 14 days, so the items are read from the live list at run time, never hard-coded."""
import re

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_courts import washington as wa

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _fresh():
    wa._cache.clear()
    _http.set_min_interval(wa.HOST, _http.DEFAULT_INTERVAL)   # the site states no crawl delay: project default


async def _pick():
    listed = await wa._list()
    return next((i for i in listed if not i["division"]), listed[0])


async def test_known_recent_item_header_matches_pdf_and_list():
    i = await _pick()
    d = await wa.get_decision(i["fid"])
    assert d.id == i["fid"] and d.url == i["url"] and d.court.startswith("Washington")
    head = d.text[:3500].replace(",", "")
    assert re.sub(r"\D", "", d.case_number) == i["fid"] and d.case_number.split("-")[0] in head
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", d.date) and len(d.text) > 3000
    assert "red asterisk" in d.note and "concurring and dissenting" in d.note


async def test_docket_form_returns_the_same_opinion_only():
    i = await _pick()
    docket = i["docket"] + (f"-{i['division']}" if i["division"] else "")
    d = await wa.get_decision(docket)
    assert d.id == i["fid"] and d.url == i["url"]


async def test_search_by_name_and_docket_in_list_and_feeds():
    i = await _pick()
    word = max(re.findall(r"[A-Za-z]{4,}", i["name"]), key=len)
    r = await wa.search_caselaw(word, limit=20, page=1, filters={})
    assert i["fid"] in [h.id for h in r.items] and r.incomplete
    assert "not the text" in r.note and "red asterisk" in r.note
    by_docket = await wa.search_caselaw(i["docket"], limit=20, page=1, filters={})
    assert i["fid"] in [h.id for h in by_docket.items]
    # every hit is one the court's list or a feed shows: ids are file ids, never invented
    assert all(re.fullmatch(r"\d{5,8}(@.+)?", h.id) for h in r.items + by_docket.items)


async def test_missing_id_is_not_found():
    with pytest.raises(NotFound) as e:
        await wa.get_decision("9999999")
    assert "14-day" in str(e.value)


async def test_zero_hit_disclosure():
    r = await wa.search_caselaw("zzqxjvkw", limit=5, page=1, filters={})
    assert r.items == [] and r.total == 0 and r.incomplete
    assert "This is NOT a finding that no opinion deals with the subject" in r.note
