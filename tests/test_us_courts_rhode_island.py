"""Rhode Island Supreme Court adapter, offline: the listing fixture is four rows copied from the court's page, the PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import rhode_island as ri

LIST = (Path(__file__).parent / "fixtures" / "us_ri_listing.html").read_bytes()


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    ri._list = None
    calls = []
    pdfs = {
        "Opinions/Supreme-25-247.pdf": "Supreme Court\nNo. 2025-0247-Appeal.\n(PC 19-1)\nHorsman\nbody",
        "Opinions/Supreme-24-219.pdf": "Supreme Court\nNo. 2024-219-Appeal.\n(PC 17-1105)\nGalindez\nbody",
        "Opinions/Supreme-22-300.pdf": "Supreme Court\nNo. 2022-300-Appeal.\nolder body",
        "Opinions/Supreme-23-5.pdf": "Supreme Court\nNo. 2023-999-Appeal.\nwrong header",
        "Opinions/Supreme-23-6.pdf": "",
    }

    async def get(url, **kw):
        calls.append(url)
        if url == ri.PAGE:
            return _R(LIST)
        tail = url.split("courts.ri.gov/", 1)[1]
        if tail in pdfs:
            return _R(b"%PDF-stub " + tail.encode())
        return _R(b"<html>File Not Found</html>", 404)

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: pdfs.get(b.decode().split(" ", 1)[1], ""))
    yield calls
    ri._list = None


def test_source_and_interval():
    assert ri.MIN_INTERVAL[ri.HOST] >= 1
    assert ri.SOURCE.official and ri.SOURCE.auth == "none" and ri.SOURCE.covers == ("caselaw",)
    assert "Rhode Island Reporter" in ri.SOURCE.warning and "No terms-of-use" in ri.SOURCE.warning


async def test_get_decision_listed_and_id_forms(_fake):
    d = await ri.get_decision("2025-247")
    assert d.id == "2025-247" and d.court == ri.COURT and d.date == "2026-07-30"
    assert d.title.startswith("Shilo D. Horsman") and d.case_number == "2025-247-Appeal"
    assert d.url == "https://www.courts.ri.gov/Opinions/Supreme-25-247.pdf" and "Rhode Island Reporter" in d.note
    for form in ("2025-0247-Appeal", "No. 2025-247", "Supreme-25-247", "Supreme-25-247.pdf"):
        assert (await ri.get_decision(form)).url == d.url


async def test_get_decision_unlisted_has_no_invented_title_or_date():
    d = await ri.get_decision("2022-300")
    assert d.date == "" and d.title == "No. 2022-300-Appeal" and "older body" in d.text


async def test_not_found_bad_request_and_wrong_header():
    with pytest.raises(NotFound):
        await ri.get_decision("2019-12345")
    with pytest.raises(BadRequest):
        await ri.get_decision("not a docket")
    with pytest.raises(BadRequest):
        await ri.get_decision("1850-12")
    with pytest.raises(SourceError) as e:
        await ri.get_decision("2023-5")
    assert "does not show docket" in str(e.value)
    with pytest.raises(SourceError):
        await ri.get_decision("2023-6")   # PDF without text layer


async def test_search_matches_names_and_dockets_only_opinions():
    r = await ri.search_caselaw("horsman travelers", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2025-247"] and r.incomplete
    assert r.items[0].date == "2026-07-30"
    assert (await ri.search_caselaw("2024-219", limit=10, page=1)).total == 1
    assert (await ri.search_caselaw("dougan", limit=10, page=1)).total == 0   # an order, not an opinion
    miss = await ri.search_caselaw("zzz", limit=10, page=1)
    assert miss.total == 0 and "NOT a finding" in miss.note
