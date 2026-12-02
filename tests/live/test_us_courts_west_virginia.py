"""West Virginia opinions against www.courtswv.gov (about 10 requests: two lists, archive filters, three PDFs)."""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound, SourceError
from world_legal_mcp.us_courts import west_virginia as wv

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _fresh():
    wv._cache.clear()      # the project default spacing applies: no interval of our own


async def _unique_rows(url, court):
    rows, _ = await wv._page(url, court, "list")
    return [r for r in rows if sum(1 for x in rows if r["dockets"][0] in x["dockets"]) == 1]


async def test_recent_docket_read_and_header_matches_list():
    row = (await _unique_rows(wv.SCA_LIST, wv.SCA))[0]
    d = await wv.get_decision(row["dockets"][0])
    assert d.id == row["dockets"][0] and d.url == row["url"] and d.court == wv.SCA
    assert f"No. {row['dockets'][0]}" in d.text[:3000] and len(d.text) > 2000
    assert d.date == row["date"] and "West Virginia Reports" in d.note


async def test_archive_docket_read_with_header_and_text():
    d = await wv.get_decision("19-0030")
    assert "No. 19-0030" in d.text[:3000] and "Gravely" in d.text[:3000] and d.date == "2019-12-20"
    assert d.url.endswith(".pdf") and "archive" in d.metadata["Searched"]


async def test_ica_docket_read():
    row = (await _unique_rows(wv.ICA_LIST, wv.ICA))[0]
    d = await wv.get_decision(row["dockets"][0])
    assert d.court == wv.ICA and row["dockets"][0] in d.text[:3000]


async def test_search_by_name_and_by_docket():
    r = await wv.search_caselaw("marple", limit=10, page=1, filters={})
    assert r.incomplete and r.items and all("marple" in h.title.lower() for h in r.items)
    assert "24-204" in [h.id for h in r.items] and "not the text" in r.note
    r = await wv.search_caselaw("19-0030", limit=10, page=1, filters={})
    assert "19-0030" in [h.id for h in r.items]


async def test_missing_docket_not_found():
    with pytest.raises(NotFound):
        await wv.get_decision("99-999999")


async def test_wrong_item_is_refused():
    rows = await _unique_rows(wv.SCA_LIST, wv.SCA)
    a, b = rows[0], rows[1]
    assert a["dockets"] != b["dockets"]
    cached = wv._cache[wv.SCA_LIST]
    swapped = [dict(r, url=b["url"]) if r is a else r for r in cached[1]]
    wv._cache[wv.SCA_LIST] = (cached[0], swapped, cached[2])      # list says docket A, the PDF is B's
    try:
        with pytest.raises(SourceError) as e:
            await wv.get_decision(a["dockets"][0])
        assert "header does not show that docket" in str(e.value)
    finally:
        wv._cache[wv.SCA_LIST] = cached


async def test_zero_hit_is_disclosed():
    r = await wv.search_caselaw("zzqxjvwk", limit=5, page=1, filters={})
    assert r.items == [] and r.incomplete
    assert "NOT a finding" in r.note and "case names and dockets" in r.note
