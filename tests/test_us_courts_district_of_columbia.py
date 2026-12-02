"""District of Columbia Court of Appeals adapter, offline: the list fixture holds five rows copied from the
court's pages (four opinions, one MOJ without a PDF); the PDFs are stubs."""
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import district_of_columbia as dc

FIX = Path(__file__).parent / "fixtures"
LIST = (FIX / "us_dc_list.html").read_bytes()
EMPTY = (FIX / "us_dc_empty.html").read_bytes()

PDFS = {
    "Wood%20v.%20US%20%2C%2023-CF-0331.pdf": "DISTRICT OF COLUMBIA COURT OF APPEALS\nNo. 23-CF-0331\nGREGORY WOOD\n(Argued October 23, 2024 Decided November 25, 2026)\nbody",
    "06-FM-1556p.PDF": "DISTRICT OF COLUMBIA COURT OF APPEALS\nNos. 06-FM-1556, 07-FM-745 & 07-FM-906\nBERAKI\n(Argued November 17, 2009 Decided September 16, 2010)\nbody",
    "07-CV-650_MTD.PDF": "DISTRICT OF COLUMBIA COURT OF APPEALS\nNo. 99-CV-111\nsome other case",
    "06-PR-665_MTD.PDF": "DISTRICT OF COLUMBIA COURT OF APPEALS\nNo. 08-PR-665\nIN RE ESTATE OF DRAKE\n(Argued November 23, 2009 Decided September 16, 2010)\nbody",
}


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    calls = []

    async def get(url, **kw):
        calls.append(url)
        sp = urlsplit(url)
        if sp.path.endswith("-judgments"):
            q = parse_qs(sp.query).get("search", [""])[0]
            return _R(EMPTY if q == "nosuch" else LIST)
        return _R(b"%PDF-stub " + sp.path.rsplit("/", 1)[1].encode())

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: PDFS.get(b.decode().split(" ", 1)[1], ""))
    return calls


def test_source_and_interval():
    assert dc.MIN_INTERVAL[dc.HOST] >= 1 and dc.HOSTS == [dc.HOST]
    assert dc.SOURCE.official and dc.SOURCE.auth == "none" and dc.SOURCE.covers == ("caselaw",)
    assert "Atlantic and Maryland Reporters" in dc.SOURCE.warning and "nothing about automated access" in dc.SOURCE.warning


def test_parse_list_keeps_only_rows_with_pdf():
    rows, total = dc._parse_list(LIST)
    assert total == 16436
    assert [r["label"] for r in rows] == ["23-CF-0331", "06-FM-1556+", "07-CV-650", "08-PR-665"]
    assert rows[0]["date"] == "2026-11-25" and rows[0]["name"] == "Wood v. United States"
    assert rows[0]["url"].startswith("https://www.dccourts.gov/sites/default/files/2026-11/")


async def test_get_decision_and_id_forms(_fake):
    d = await dc.get_decision("23-CF-0331")
    assert d.id == "23-CF-0331" and d.title == "Wood v. United States" and d.date == "2026-11-25"
    assert d.court == dc.COURT and d.case_number == "23-CF-0331" and "Atlantic and Maryland" in d.note
    assert d.url.endswith(".pdf") and d.text.startswith("DISTRICT OF COLUMBIA")
    assert (await dc.get_decision("23-cf-331")).url == d.url
    assert any("type=Opinions" in c and "search=23-CF-0331" in c for c in _fake)


async def test_consolidated_caption_and_plus_label():
    d = await dc.get_decision("06-FM-1556")
    assert d.id == "06-FM-1556" and d.date == "2010-09-16"
    assert d.case_number == "06-FM-1556, 07-FM-745, 07-FM-906"


async def test_file_name_differs_from_appeal_number_but_caption_matches():
    d = await dc.get_decision("08-PR-665")
    assert d.title.startswith("In re Estate of Carthur") and "DRAKE" in d.text


async def test_header_mismatch_returns_nothing():
    with pytest.raises(SourceError) as e:
        await dc.get_decision("07-CV-650")
    assert "does not show" in str(e.value)


async def test_missing_id_is_not_found(monkeypatch):
    with pytest.raises(NotFound):
        await dc.get_decision("19-CV-9999")      # not in the list rows
    with pytest.raises(NotFound):
        await dc.get_decision("23-CF-0331@other")  # wrong file name for this number


async def test_bad_id():
    for bad in ("Wood v. United States", "23-CF", "", "2026 D.C. 5"):
        with pytest.raises(BadRequest):
            await dc.get_decision(bad)


async def test_duplicate_needs_file_name(monkeypatch):
    rows, _ = dc._parse_list(LIST)
    twin = dict(rows[1], stem="06-FM-1556q", url=rows[1]["url"].replace("p.PDF", "q.PDF"))

    async def fake(q, p):
        return rows + [twin], None
    monkeypatch.setattr(dc, "_list", fake)
    with pytest.raises(BadRequest) as e:
        await dc.get_decision("06-FM-1556")
    assert "06-FM-1556@06-FM-1556p" in str(e.value) and "06-FM-1556@06-FM-1556q" in str(e.value)
    assert (await dc.get_decision("06-FM-1556@06-FM-1556p")).id == "06-FM-1556"


async def test_search_hits_and_disclosure(_fake):
    r = await dc.search_caselaw("wood", limit=2, page=1, filters={})
    assert [h.id for h in r.items] == ["23-CF-0331", "06-FM-1556"] and r.total == 16436 and r.incomplete
    assert r.items[0].case_number == "23-CF-0331" and r.items[0].court == dc.COURT
    assert "not on the text" in r.note and "Memorandum" in r.note
    assert "type=Opinions" in _fake[0] and "search=wood" in _fake[0]


async def test_search_zero_hits_is_disclosed_not_denied():
    r = await dc.search_caselaw("nosuch", limit=5, page=1, filters={})
    assert r.items == [] and "NOT a finding that no opinion deals with the subject" in r.note


async def test_search_page_two_asks_site_page_zero_based(_fake):
    await dc.search_caselaw("x", limit=10, page=3, filters={})
    assert "page=2" in _fake[0]
