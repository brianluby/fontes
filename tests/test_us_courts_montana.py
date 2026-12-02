"""Montana Supreme Court adapter, offline: the two list pages are trimmed copies of the court's pages, the PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import montana as mt

FIX = Path(__file__).parent / "fixtures"
PAGE, ARCHIVE = (FIX / "us_mt_summaries.html").read_text(), (FIX / "us_mt_archive.html").read_text()


class _R:
    def __init__(self, content=b"", status=200, text=""):
        self.content, self.status_code, self.text = content, status, text


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    mt._list = None
    calls = []

    async def get(url, **kw):
        calls.append(url)
        if url == mt.PAGE:
            return _R(text=PAGE)
        if url == mt.ARCHIVE:
            return _R(text=ARCHIVE)
        return _R(b"%PDF-stub " + url.rsplit("=", 1)[1].encode())

    pdfs = {
        "580331": "DA 25-0686\nIN THE SUPREME COURT OF THE STATE OF MONTANA\n2026 MT 193\nMCNAIN\nSubmitted on Briefs: May 13, 2026\nDecided: August 18, 2026\nbody",
        "573301": "DA 24-0001\n2026 MT 99\nwrong header",
        "483124": "DA 23-0100\n2024 MT 155\nDecided: June 4, 2024\nbody",
        "483999": "DA 23-0200\n2024 MT 155\nother body",
    }
    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: pdfs.get(b.decode().split(" ", 1)[1], ""))
    yield calls
    mt._list = None


def test_source_and_intervals():
    assert mt.MIN_INTERVAL["courts.mt.gov"] >= 1 and mt.MIN_INTERVAL["juddocumentservice.mt.gov"] >= 1
    assert sorted(mt.HOSTS) == sorted(mt.MIN_INTERVAL)
    assert mt.SOURCE.official and mt.SOURCE.auth == "none" and mt.SOURCE.covers == ("caselaw",)
    assert "summary" in mt.SOURCE.warning and "2021 to 2025" in mt.SOURCE.warning


def test_parse_skips_unaddressable_entries():
    keys = [i["key"] for i in mt._parse_list(PAGE + ARCHIVE)]
    assert "2024-MT-235" in keys                 # "2<strong>024 MT 235</strong>" is read
    assert all(k.count("-MT-") == 1 for k in keys) and len(keys) == 6   # the "2026 MT 9A" entry is skipped


async def test_get_decision_forms_and_fields(_fake):
    d = await mt.get_decision("2026-MT-193")
    assert d.id == "2026-MT-193" and d.title.startswith("McNain Holdings") and d.date == "2026-08-18"
    assert d.case_number == "DA 25-0686" and d.court == mt.COURT
    assert d.url == "https://juddocumentservice.mt.gov/getDocByCTrackId?DocId=580331"
    for form in ("2026 MT 193", "2026-mt-0193"):
        assert (await mt.get_decision(form)).url == d.url
    assert _fake.count(mt.PAGE) == 1 and _fake.count(mt.ARCHIVE) == 1     # lists read once, then kept


async def test_missing_and_bad_ids():
    with pytest.raises(NotFound):
        await mt.get_decision("2026-MT-9")
    with pytest.raises(NotFound):
        await mt.get_decision("2024-MT-155@111")
    with pytest.raises(BadRequest):
        await mt.get_decision("State v. Adams")


async def test_header_mismatch_returns_nothing():
    with pytest.raises(SourceError):
        await mt.get_decision("2026-MT-130")


async def test_repeated_citation_needs_doc_id():
    with pytest.raises(BadRequest) as e:
        await mt.get_decision("2024-MT-155")
    assert "2024-MT-155@483124" in str(e.value) and "2024-MT-155@483999" in str(e.value)
    d = await mt.get_decision("2024-MT-155@483999")
    assert d.id == "2024-MT-155@483999" and d.title == "Weiner v. Other Defendant" and d.date == ""
    assert (await mt.get_decision("2024-MT-155@483124")).date == "2024-06-04"


async def test_search_names_summaries_and_disclosure():
    r = await mt.search_caselaw("wilderness", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2026-MT-193"] and r.incomplete
    assert "not the text of the opinions" in r.note and "2021 to 2025" in r.note
    r = await mt.search_caselaw("claim-splitting", limit=10, page=1, filters={})   # a summary word
    assert {h.case_number for h in r.items} == {"2024 MT 155"} and r.total == 2
    assert (await mt.search_caselaw("", limit=2, page=2, filters={})).total == 6
    none = await mt.search_caselaw("nosuchcase", limit=5, page=1, filters={})
    assert none.items == [] and "NOT a finding" in none.note
    assert "NOT a finding" not in r.note
