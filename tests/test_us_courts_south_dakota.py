"""South Dakota Supreme Court adapter, offline: the feed fixture is six items copied from the feed, the PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp import us_courts
from world_legal_mcp.us_courts import south_dakota as sd

FEED = (Path(__file__).parent / "fixtures" / "us_sd_feed.xml").read_bytes()


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    sd._feed = None
    calls = []

    async def get(url, **kw):
        calls.append(url)
        if url == sd.FEED:
            return _R(FEED)
        return _R(b"%PDF-stub " + url.encode())

    pdfs = {
        "https://ujs.sd.gov/media/ph2mx01m/31134.pdf": "#31134-a-RG\n2026 S.D. 59\nIN THE SUPREME COURT\nOPINION FILED 11/24/26\nbody",
        "https://ujs.sd.gov/media/nvply2tu/27342.pdf": "#27342\n2016 S.D. 14\nmislabelled in the feed",
        "https://ujs.sd.gov/media/b4nn2fz1/27112.pdf": "#27112, #27113-aff in pt\n2015 S.D. 14\nbody",
        "https://ujs.sd.gov/media/ndjdkqfq/31417.pdf": "#31417\n2026 S.D. 99\nwrong header",
    }
    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: pdfs.get(b.decode().split(" ", 1)[1], ""))
    yield calls
    sd._feed = None


def test_registered_with_interval_and_source():
    assert sd.MIN_INTERVAL["ujs.sd.gov"] >= 1
    assert sd.SOURCE.official and sd.SOURCE.auth == "none" and sd.SOURCE.warning
    assert us_courts.COURTS["south-dakota"] is sd
    assert us_courts.MIN_INTERVALS["ujs.sd.gov"] == sd.MIN_INTERVAL["ujs.sd.gov"]
    assert sd.SOURCE in us_courts.SOURCES
    assert sd.SOURCE.commercial_use is None and "KB0010221" in sd.SOURCE.terms_url
    assert "was not read" in sd.SOURCE.warning and "unchecked" not in sd.SOURCE.warning
    assert "North Western Reporter" in sd.SOURCE.warning


async def test_get_decision_by_citation_forms(_fake):
    d = await sd.get_decision("2026-SD-59")
    assert d.id == "2026-SD-59" and d.title == "STATE v. MCFATE" and d.date == "2026-11-24"
    assert d.case_number == "31134" and d.court == "Supreme Court of South Dakota"
    assert "North Western Reporter" in d.note and d.url.endswith("/31134.pdf")
    for form in ("2026 S.D. 59", "2026-sd-059"):
        assert (await sd.get_decision(form)).url == d.url
    assert _fake.count(sd.FEED) == 1          # the feed is read once and kept


async def test_missing_citation_is_not_found():
    with pytest.raises(NotFound):
        await sd.get_decision("2026-SD-60")


async def test_bad_id():
    with pytest.raises(BadRequest):
        await sd.get_decision("State v. McFate")


async def test_duplicate_citation_needs_pdf_name():
    with pytest.raises(BadRequest) as e:
        await sd.get_decision("2015-SD-14")
    assert "2015-SD-14@27342" in str(e.value) and "2015-SD-14@27112" in str(e.value)
    d = await sd.get_decision("2015-SD-14@27112")
    assert d.title == "STATE v. MORAN" and d.id == "2015-SD-14@27112"
    with pytest.raises(SourceError):          # the feed's year is wrong for this PDF: refused
        await sd.get_decision("2015-SD-14@27342")
    with pytest.raises(NotFound):
        await sd.get_decision("2015-SD-14@99999")


async def test_header_mismatch_returns_nothing():
    with pytest.raises(SourceError):
        await sd.get_decision("2026-SD-58")


async def test_search_matches_names_and_citations_and_discloses():
    r = await sd.search_caselaw("mcfate", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2026-SD-59"] and r.total == 1 and r.incomplete
    assert "not the text" in r.note and "North Western Reporter" in r.note
    r = await sd.search_caselaw("2015 S.D. 14", limit=10, page=1, filters={})
    assert sorted(h.id for h in r.items) == ["2015-SD-14@27112", "2015-SD-14@27342"]
    odd = await sd.search_caselaw("strizheus", limit=10, page=1, filters={})
    assert odd.items[0].id == "2022-SD-81"       # the court's own typo "S.D 81" is read, not guessed
    assert (await sd.search_caselaw("", limit=2, page=2, filters={})).total == 6
    none = await sd.search_caselaw("nosuchcase", limit=5, page=1, filters={})
    assert none.items == []
    assert "Nothing matched in the listing. This is NOT a finding that no opinion deals with the subject: only case names and citations were searched, not the text of opinions." in none.note
    assert "Nothing matched" not in r.note


async def test_dates_and_dockets():
    d = await sd.get_decision("2026-SD-59")
    assert d.date == "2026-11-24" and "feed posted it on 2026-11-25" in d.note
    m = await sd.get_decision("2015-SD-14@27112")      # no filed date in the header: feed date, labelled
    assert m.date == "2015-03-18" and "posting date in the court's feed" in m.note
    assert m.case_number == "27112, 27113"
