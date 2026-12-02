"""Washington slip opinions adapter, offline: the list and feed fixtures are a few rows copied from the court's
pages, the PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http, us_courts
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import washington as wa

FIX = Path(__file__).parent / "fixtures"
LIST = (FIX / "us_wa_recent.html").read_bytes()
SC_FEED = (FIX / "us_wa_feed_sc.xml").read_bytes()
EMPTY = b'<rss version="2.0"><channel><title>Washington Court of Appeals Division I Published Opinions</title></channel></rss>'

PDFS = {
    "/opinions/pdf/1045794.pdf": "IN THE SUPREME COURT\nNo. 104579-4\nEn Banc\nbody",
    "/opinions/pdf/1045212.pdf": "IN THE SUPREME COURT\nNo. 104,521-2\nbody",
    "/opinions/pdf/D2%2060033-1-II%20Published%20Opinion.pdf": "COURT OF APPEALS\nNo. 60033-1-II\nPUBLISHED OPINION\nbody",
    "/opinions/pdf/777777.pdf": "COURT OF APPEALS\nNo. 99999-9-I\nwrong docket",
    "/opinions/pdf/417221_unp.pdf": "COURT OF APPEALS\nNo. 41722-1-III\nUNPUBLISHED",
}


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    wa._cache.clear()
    calls = []

    async def get(url, **kw):
        calls.append(url)
        if url == wa.LIST_URL:
            return _R(LIST)
        if url == wa.FEEDS[0]:
            return _R(SC_FEED)
        if url in wa.FEEDS:
            return _R(EMPTY)
        return _R(b"%PDF-stub " + url.split(wa.HOST)[1].encode())

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: PDFS.get(b.decode().split(" ", 1)[1], ""))
    yield calls
    wa._cache.clear()


def test_registered_with_source_and_default_spacing():
    assert us_courts.COURTS["washington"] is wa and wa.SOURCE in us_courts.SOURCES
    assert wa.MIN_INTERVAL == {} and wa.HOSTS == ["www.courts.wa.gov"]
    s = wa.SOURCE
    assert s.official and s.auth == "none" and s.commercial_use is None and s.warning
    assert "no Crawl-delay" in s.rate_limit and "default spacing" in s.rate_limit
    assert "red asterisk" in s.warning and "no keyword search" in s.warning and "older opinions" in s.warning


async def test_get_decision_from_list_by_file_id_and_docket_forms(_fake):
    d = await wa.get_decision("1045794")
    assert d.id == "1045794" and d.title.startswith("Bradshaw Dev.") and d.date == "2026-11-19"
    assert d.case_number == "104579-4" and d.court == "Washington Supreme Court"
    assert d.url == "https://www.courts.wa.gov/opinions/pdf/1045794.pdf"
    assert "Slip opinions" in d.note and "concurring and dissenting" in d.note and "red asterisk" in d.note
    assert "Maj., Con., and Dis. Opinions" in d.note and "disclaims" in d.note
    for form in ("104,579-4", "104579-4", "No. 104,579-4"):
        assert (await wa.get_decision(form)).url == d.url
    assert _fake.count(wa.LIST_URL) == 1 and not any(u in wa.FEEDS for u in _fake)   # the feeds were not needed


async def test_court_of_appeals_division_and_spaced_pdf_name():
    d = await wa.get_decision("60033-1-II")
    assert d.id == "600331" and d.court == "Washington Court of Appeals, Division II"
    assert d.case_number == "60033-1-II" and d.date == "2026-12-01"
    assert d.url.endswith("/D2%2060033-1-II%20Published%20Opinion.pdf") and "Published opinion." in d.note
    with pytest.raises(NotFound):                 # wrong division for that docket
        await wa.get_decision("60033-1-III")


async def test_feed_only_item_is_found_after_the_list(_fake):
    d = await wa.get_decision("1045212")
    assert d.title == "State v. Amsden" and d.case_number == "104521-2" and d.date == "2026-11-19"
    assert sum(u in wa.FEEDS for u in _fake) == len(wa.FEEDS)


async def test_missing_id_is_not_found_and_says_why():
    with pytest.raises(NotFound) as e:
        await wa.get_decision("9999999")
    assert "14-day" in str(e.value) and "older opinions" in str(e.value)


async def test_bad_id():
    for bad in ("State v. Amsden", "12", "abc-1"):
        with pytest.raises(BadRequest):
            await wa.get_decision(bad)


async def test_header_with_other_docket_returns_nothing():
    with pytest.raises(SourceError) as e:
        await wa.get_decision("777777")
    assert "does not show that docket" in str(e.value)


async def test_search_names_and_dockets_and_discloses():
    r = await wa.search_caselaw("mitchell", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["600331"] and r.total == 1 and r.incomplete
    assert r.items[0].case_number == "60033-1-II"
    assert "not the text" in r.note and "red asterisk" in r.note and "no keyword search" in r.note
    assert "Nothing matched" not in r.note
    by_docket = await wa.search_caselaw("104,579-4", limit=10, page=1, filters={})
    assert [h.id for h in by_docket.items] == ["1045794"]
    feed_only = await wa.search_caselaw("10452-2", limit=10, page=1, filters={})
    assert feed_only.items == []                  # the feed's mangled docket is never matched as a docket
    by_feed_name = await wa.search_caselaw("amsden", limit=10, page=1, filters={})
    assert [h.id for h in by_feed_name.items] == ["1045212"]
    assert (await wa.search_caselaw("", limit=2, page=2, filters={})).total == 5


async def test_search_zero_hit_disclosure():
    none = await wa.search_caselaw("nosuchcase", limit=5, page=1, filters={})
    assert none.items == [] and none.total == 0 and none.incomplete
    assert "This is NOT a finding that no opinion deals with the subject" in none.note
    assert "only case names and docket numbers were searched" in none.note


async def test_failed_feed_is_disclosed(monkeypatch):
    real = _http.get

    async def get(url, **kw):
        if url == wa.FEEDS[3]:
            raise RuntimeError("boom")
        return await real(url, **kw)
    monkeypatch.setattr(_http, "get", get)
    r = await wa.search_caselaw("mitchell", limit=5, page=1, filters={})
    assert "rssDivIIOpinionsFeed.cfm" in r.note and r.total == 1
