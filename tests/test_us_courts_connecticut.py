"""Connecticut Supreme and Appellate Court adapter, offline: tiny list pages copied from the court's lists, PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import connecticut as ct

FIX = Path(__file__).parent / "fixtures"
SUP = (FIX / "us_ct_sup_list.html").read_bytes()
AP = (FIX / "us_ct_ap_list.html").read_bytes()
PDFS = {
    "https://www.jud.ct.gov/external/supapp/Cases/AROcr/CR355/CR355.2.pdf":
        "****\nnotice\n****\nState v. Sharpley\nSTATE OF CONNECTICUT v.\nSHAMON SHARPLEY\n(SC 21169)\n"
        "Argued October 19--officially released November 24, 2026\nProcedural History\nSYLLABUS-SECRET text.\n"
        "Opinion\nPER CURIAM. The opinion body.",
    "https://www.jud.ct.gov/external/supapp/Cases/AROap/AP243/AP243.387.pdf":
        "State v. Other\n(SC 21000)\nofficially released December 1, 2026\nOpinion\nwrong docket",
    "https://www.jud.ct.gov/external/supapp/Cases/AROap/AP240/AP240.302.pdf":
        "Crossen v. Diehl\n(AC 46951)\nofficially released June 2, 2026\nSyllabus\nSYLLABUS-SECRET\nOpinion\nbody",
    "https://www.jud.ct.gov/external/supapp/Cases/AROap/AP240/AP240.305.pdf":
        "Majkut v. Majkut\n(AC 48812, AC 48835)\nArgued March 3--officially released June 2, 2026\nOpinion\nbody",
}


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    calls = []
    monkeypatch.setattr(ct, "_year", lambda: 2026)

    async def get(url, **kw):
        calls.append(url)
        if url == ct._list_url("supreme", 2026):
            return _R(SUP)
        if url == ct._list_url("appellate", 2026):
            return _R(AP)
        if url in PDFS:
            return _R(b"%PDF-stub " + url.encode())
        return _R(b"", 404)

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: PDFS.get(b.decode().split(" ", 1)[1], ""))
    return calls


def test_layout_fixture_has_the_boundary_line():
    lines = (FIX / "us_ct_layout.txt").read_text().splitlines()
    assert "Opinion" in lines and "Procedural History" in lines


def test_source_and_interval():
    assert ct.MIN_INTERVAL["www.jud.ct.gov"] >= 2
    s = ct.SOURCE
    assert s.official and s.auth == "none" and s.terms_url == "https://www.jud.ct.gov/terms.htm"
    assert "high volume automated searches such as data mining" in s.warning
    assert "one at a time on behalf of a user" in s.warning
    assert "copyrighted by the Secretary of the State" in s.warning and "are left out" in s.warning


async def test_get_decision_forms_and_header(_fake):
    d = await ct.get_decision("2026-SC21169")
    assert d.id == "2026-SC21169" and d.title == "State v. Sharpley" and d.date == "2026-11-24"
    assert d.court == "Supreme Court of Connecticut" and d.case_number == "SC21169"
    assert (await ct.get_decision("SC 21169")).url == d.url
    assert (await ct.get_decision("2026 sc-21169")).url == d.url
    assert _fake.count(ct._list_url("supreme", 2026)) == 3    # nothing is kept between calls


async def test_text_starts_at_the_opinion_and_leaves_out_the_syllabus():
    d = await ct.get_decision("2026-SC21169")
    assert d.text == "PER CURIAM. The opinion body."
    assert "SYLLABUS-SECRET" not in d.text and "Procedural History" not in d.text and "****" not in d.text
    assert "left out" in d.note
    d = await ct.get_decision("2026-AC46951")
    assert d.text == "body" and "SYLLABUS-SECRET" not in d.text


async def test_boundary_not_found_gives_the_link_only(monkeypatch):
    url = "https://www.jud.ct.gov/external/supapp/Cases/AROcr/CR355/CR355.2.pdf"
    monkeypatch.setitem(PDFS, url, "State v. Sharpley\n(SC 21169)\nProcedural History\nSYLLABUS-SECRET\nno marker")
    d = await ct.get_decision("2026-SC21169")
    assert d.text == f"Syllabus boundary not found; read the opinion at {url}" and d.url == url
    assert "SYLLABUS-SECRET" not in d.text and "SYLLABUS-SECRET" not in d.note
    assert d.metadata["Source file"] == url and "could not be found" in d.note


async def test_opinion_line_far_into_the_pdf_is_not_trusted(monkeypatch):
    url = "https://www.jud.ct.gov/external/supapp/Cases/AROcr/CR355/CR355.2.pdf"
    monkeypatch.setitem(PDFS, url, "(SC 21169)\n" + "syllabus line\n" * 2000 + "Opinion\nlate")
    assert (await ct.get_decision("2026-SC21169")).text.startswith("Syllabus boundary not found")


async def test_separate_opinions_are_metadata_not_opinions():
    r = await ct.search_caselaw("diehl", limit=5, page=1, filters={"court": "appellate"})
    assert [h.id for h in r.items] == ["2026-AC46951"]       # one hit, the dissent entry is not a second one
    d = await ct.get_decision("2026-AC46951")
    assert d.metadata["Concurrence & Dissent"].endswith("AP240.302E.pdf") and d.url.endswith("AP240.302.pdf")
    with pytest.raises(NotFound):                             # the list names a file the court lacks: no other opinion
        await ct.get_decision("2026-AC47650")


async def test_joint_docket_found_by_either():
    d = await ct.get_decision("2026-AC48835")
    assert d.id == "2026-AC48812" and d.case_number == "AC48812, AC48835" and d.date == "2026-06-02"


async def test_wrong_header_is_refused():
    with pytest.raises(SourceError) as e:
        await ct.get_decision("2026-AC48345")
    assert "does not show" in str(e.value)


async def test_missing_and_bad_ids():
    with pytest.raises(NotFound):
        await ct.get_decision("2026-SC29999")
    with pytest.raises(NotFound):
        await ct.get_decision("SC29999")       # bare: this year, then last year (404 here)
    with pytest.raises(NotFound):
        await ct.get_decision("2031-SC21169")
    with pytest.raises(BadRequest):
        await ct.get_decision("State v. Sharpley")


async def test_search_by_name_and_docket_reads_two_lists(_fake):
    r = await ct.search_caselaw("sharpley", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2026-SC21169"] and r.items[0].date == "2026-11-24"
    assert r.incomplete and "names and docket numbers only" in r.note
    assert _fake == [ct._list_url("supreme", 2026), ct._list_url("appellate", 2026)]
    r = await ct.search_caselaw("AC48835", limit=10, page=1, filters={"year": 2026})
    assert [h.id for h in r.items] == ["2026-AC48812"]


async def test_zero_hits_disclosed_and_bad_filters():
    r = await ct.search_caselaw("zzqxv", limit=10, page=1, filters={})
    assert r.items == [] and "NOT a finding" in r.note
    with pytest.raises(BadRequest):
        await ct.search_caselaw("x", limit=10, page=1, filters={"court": "superior"})
    with pytest.raises(BadRequest):
        await ct.search_caselaw("x", limit=10, page=1, filters={"year": "abcd"})
