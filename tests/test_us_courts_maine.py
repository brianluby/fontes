"""Maine Supreme Judicial Court adapter, offline: the lists are trimmed copies of the court's pages, the PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import maine as me

FIX = Path(__file__).parent / "fixtures"
CUR = (FIX / "us_me_current.html").read_bytes()
Y25 = (FIX / "us_me_2025.html").read_bytes()
B = "https://www.courts.maine.gov/courts/sjc/"

PDFS = {
    B + "lawcourt/2026/26me001.pdf": "MAINE SUPREME JUDICIAL COURT Reporter of Decisions\nDecision: 2026 ME 1\nDocket: BCD-24-539\nDecided: January 13, 2026\nPanel: STANFILL, C.J., and MEAD, J.\nbody",
    B + "lawcourt/2026/26me002.pdf": "Reporter of Decisions\nDecision: 2026 ME 3\nDocket: X\nwrong header",
    B + "lawcourt/2026/26me028OLD.pdf": "Reporter of Decisions\nDecision: 2026 ME 28\nDocket: Y\nDecided: March 19, 2026\nbody",
    B + "lawcourt/2025/25me098.pdf": "Reporter of Decisions\nDecision: 2025 ME 98\nDocket: Z-25-1\nbody without a decided line",
}


class _R:
    def __init__(self, content=b""):
        self.content, self.status_code = content, 200


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    me._cache.clear()
    calls = []

    async def get(url, **kw):
        calls.append(url)
        if url == me.PAGE:
            return _R(CUR)
        if url == B + "lawcourt/2025/index.html":
            return _R(Y25)
        return _R(b"%PDF-stub " + url.encode())

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: PDFS.get(b.decode().split(" ", 1)[1], ""))
    yield calls
    me._cache.clear()


def test_source_and_interval():
    assert me.MIN_INTERVAL[me.HOST] >= 1
    assert me.SOURCE.official and me.SOURCE.auth == "none" and me.SOURCE.covers == ("caselaw",)
    assert "Atlantic Reporter" in me.SOURCE.warning and "no terms-of-use" in me.SOURCE.warning


async def test_get_decision_forms_and_header_fields(_fake):
    d = await me.get_decision("2026-ME-1")
    assert d.id == "2026-ME-1" and d.date == "2026-01-13" and d.case_number == "BCD-24-539"
    assert d.title == "Richard G. Tappen et al. v. Clark T. Hill et al." and d.court == me.COURT
    assert d.url == B + "lawcourt/2026/26me001.pdf" and d.metadata["Panel"].startswith("STANFILL")
    assert "Atlantic Reporter" in d.note
    for form in ("2026 ME 1", "2026-me-001"):
        assert (await me.get_decision(form)).url == d.url
    assert _fake.count(me.PAGE) == 1          # the list is read once and kept


async def test_older_year_uses_its_own_list_and_list_date(_fake):
    d = await me.get_decision("2025 ME 98")
    assert d.id == "2025-ME-98" and d.date == "2025-12-23" and d.url.endswith("/lawcourt/2025/25me098.pdf")
    assert B + "lawcourt/2025/index.html" in _fake


async def test_old_flag_is_disclosed():
    d = await me.get_decision("2026-ME-28")
    assert "marks this file as OLD" in d.note


async def test_revised_row_uses_first_link():
    r = await me.search_caselaw("hanson", limit=5, page=1, filters={})
    assert r.items[0].id == "2026-ME-96" and r.items[0].url.endswith("26me096re.pdf")
    assert r.items[0].title == "State of Maine v. Duane D. Hanson"


async def test_missing_and_bad_ids():
    with pytest.raises(NotFound):
        await me.get_decision("2026-ME-999")
    with pytest.raises(NotFound):
        await me.get_decision("2003-ME-1")      # a year the court's page does not list
    with pytest.raises(BadRequest):
        await me.get_decision("Tappen v. Hill")


async def test_header_mismatch_returns_nothing():
    with pytest.raises(SourceError) as e:
        await me.get_decision("2026-ME-2")
    assert "does not show that citation" in str(e.value)


async def test_search_name_citation_year_and_disclosure(_fake):
    r = await me.search_caselaw("tappen", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2026-ME-1"] and r.incomplete
    assert "case names and citations only" in r.note and "Nothing matched" not in r.note
    assert [h.id for h in (await me.search_caselaw("2025 ME 97", limit=10, page=1, filters={})).items] == ["2025-ME-97"]
    for q in ("2026 ME 1", "2026-ME-1 ", "2026 me 1"):
        assert [h.id for h in (await me.search_caselaw(q, limit=10, page=1, filters={})).items] == ["2026-ME-1"]
    assert [h.id for h in (await me.search_caselaw("2026 ME 110", limit=10, page=1, filters={})).items] == ["2026-ME-110"]
    assert (await me.search_caselaw("2026 ME 11", limit=10, page=1, filters={})).items == []
    assert (await me.search_caselaw("state", limit=10, page=1, filters={"year": 2025})).total == 2
    assert (await me.search_caselaw("", limit=2, page=2, filters={})).total == 7
    none = await me.search_caselaw("nosuchcase", limit=5, page=1, filters={})
    assert none.items == [] and "NOT a finding that no opinion deals with the subject" in none.note
    with pytest.raises(BadRequest):
        await me.search_caselaw("x", limit=5, page=1, filters={"year": "abc"})
