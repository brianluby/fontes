"""Illinois court opinions: offline checks with tiny saved RSS fixtures and a mocked _http."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import COURTS, illinois

FIX = Path(__file__).parent / "fixtures" / "us_courts"
BLOB = "https://ilcourtsaudio.blob.core.windows.net/antilles-resources/resources/aaaa/People%20v.%20Finney%202026%20IL%20132703.pdf"


def _resp(url, status=200, content=b"", headers=None):
    return httpx.Response(status, content=content, headers=headers or {}, request=httpx.Request("GET", url))


@pytest.fixture(autouse=True)
def fake_http(monkeypatch):
    illinois._feeds.clear()
    calls = []

    async def get(url, **kw):
        calls.append((url, kw))
        if url == illinois.FEEDS["supreme"]:
            return _resp(url, content=(FIX / "illinois_supreme.xml").read_bytes())
        if url == illinois.FEEDS["appellate"]:
            return _resp(url, content=(FIX / "illinois_appellate.xml").read_bytes())
        if url.startswith("https://www.illinoiscourts.gov/resources/aaaa/"):
            return _resp(url, 302, headers={"location": BLOB})
        if url == BLOB:
            return _resp(url, content=b"%PDF-fake")
        if url.startswith("https://www.illinoiscourts.gov/resources/"):
            return _resp(url, content=b"%PDF-other")
        raise AssertionError(url)

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda data: PDF_TEXT[0])
    PDF_TEXT[0] = "2026 IL 132703\nIN THE SUPREME COURT\nPeople v. Finney"
    return calls


PDF_TEXT = [""]


def test_registered_and_interface():
    assert COURTS["illinois"] is illinois
    assert set(illinois.MIN_INTERVAL) == set(illinois.HOSTS)
    assert illinois.SOURCE.official and illinois.SOURCE.auth == "none"
    assert "100" in illinois.SOURCE.warning


async def test_get_decision_by_citation(fake_http):
    d = await illinois.get_decision("2026  IL 132703")
    assert d.id == "2026 IL 132703" and d.title == "People v. Finney"
    assert d.date == "2026-11-19" and d.court == "Supreme Court"
    assert "IN THE SUPREME COURT" in d.text
    assert d.metadata["Official summary (PDF)"].endswith("Finney%20SUM.pdf")
    # redirect followed by hand: the first request is not auto-followed, the PDF address is encoded
    pdf_calls = [c for c in fake_http if "/resources/" in c[0]]
    assert pdf_calls[0][1]["follow_redirects"] is False and "%20" in pdf_calls[0][0]


async def test_appellate_rule23_note():
    PDF_TEXT[0] = "2026 IL App (2d) 260451-U\nPeople v. Myers"
    d = await illinois.get_decision("2026 IL App (2d) 260451-U")
    assert d.court == "Second District Appellate Court" and "Rule 23" in d.note


async def test_missing_citation_is_not_found_and_never_a_neighbour():
    with pytest.raises(NotFound):
        await illinois.get_decision("2026 IL 132704")      # one digit off a real citation
    with pytest.raises(NotFound):
        await illinois.get_decision("2026 IL App (1st) 252208-U")


async def test_bad_id():
    for bad in ("", "People v. Finney", "../etc", "2026 IL"):
        with pytest.raises(BadRequest):
            await illinois.get_decision(bad)


async def test_pdf_of_another_opinion_is_refused():
    PDF_TEXT[0] = "2026 IL 999999\nSomebody v. Else"
    with pytest.raises(SourceError):
        await illinois.get_decision("2026 IL 132703")


async def test_foreign_redirect_refused(monkeypatch):
    real = _http.get

    async def get(url, **kw):
        if url.startswith("https://www.illinoiscourts.gov/resources/aaaa/"):
            return _resp(url, 302, headers={"location": "https://evil.example/x.pdf"})
        return await real(url, **kw)

    monkeypatch.setattr(_http, "get", get)
    with pytest.raises(SourceError):
        await illinois.get_decision("2026 IL 132703")


async def test_search_is_title_match_with_disclosure():
    r = await illinois.search_caselaw("finney", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2026 IL 132703"] and r.total == 1
    assert r.incomplete and "No full-text search" in r.note
    r = await illinois.search_caselaw("", limit=2, page=1, filters={})
    assert [h.id for h in r.items][0] == "2026 IL App (2d) 260451-U"   # newest first
    assert r.total == 4
    r = await illinois.search_caselaw("second district", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2026 IL App (2d) 260451-U"]


async def test_every_emitted_url_is_encoded_the_same_way():
    d = await illinois.get_decision("2026 IL 132703")
    hits = (await illinois.search_caselaw("", limit=10, page=1, filters={})).items
    app = next(h for h in hits if "App" in h.id)
    urls = [d.url, d.metadata["Official summary (PDF)"], *(h.url for h in hits)]
    for u in urls:
        assert " " not in u and "(" not in u and ")" not in u, u
    assert "%28" in app.url and "%29" in app.url
    same = next(h for h in hits if h.id == d.id)
    assert same.url == d.url                      # search and get_decision agree
    assert illinois._enc(illinois._enc(app.url)) == app.url   # idempotent: no double encoding


async def test_double_escaped_case_name_is_plain_everywhere():
    r = await illinois.search_caselaw("smith", limit=10, page=1, filters={})
    assert [h.title for h in r.items] == ["People ex rel. Smith v. Tobin"]
    r = await illinois.search_caselaw("ex rel. smith", limit=10, page=1, filters={})
    assert r.total == 1 and "&" not in r.items[0].title and "<" not in r.items[0].title
    none = await illinois.search_caselaw("nosuchcase", limit=5, page=1, filters={})
    assert none.items == [] and "Nothing matched in the listing. This is NOT a finding that no opinion deals with the subject: only case names and citations were searched, not the text of opinions." in none.note
    assert "Nothing matched" not in r.note
    PDF_TEXT[0] = "2025 IL 131213\nPeople ex rel. Smith v. Tobin"
    d = await illinois.get_decision("2025 IL 131213")
    assert d.title == "People ex rel. Smith v. Tobin"


@pytest.mark.parametrize("head,want", [
    ("2026 IL 132703\nIN THE\nSUPREME COURT\nOF\nTHE STATE OF ILLINOIS\n(Docket No. 132703)\nTHE PEOPLE", "132703"),
    ("2026 IL App (2d) 260451-U\nNo. 2-26-0451\nOrder filed\nAppeal from the Circuit Court.\nNo. 26-CF-353\nJUSTICE", "2-26-0451"),
    ("2026 IL App (1st) 252208-U\nNo. 1-25-2208 & 1-25-2209\nOrder", "1-25-2208 & 1-25-2209"),
    ("2026 IL App (2d) 260451-U\nAppeal from the Circuit Court.\nNo. 26-CF-353\nJUSTICE", ""),
    ("2026 IL App (5th) 250603-U\nNO. 5-25-0603\nOrder\nNo. 11-D-894\nJUSTICE", "5-25-0603"),
    ("2026 IL App (5th) 250603-U\nOrder\nNo. 11-D-894\nJUSTICE", ""),
    ("no docket anywhere", ""),
    ("x" * 1600 + "\n(Docket No. 999999)", ""),
])
def test_docket_from_pdf_head(head, want):
    assert illinois._docket(head) == want


async def test_docket_in_metadata_and_case_number_stays_citation():
    PDF_TEXT[0] = "2026 IL 132703\n(Docket No. 132703)\nPeople v. Finney"
    d = await illinois.get_decision("2026 IL 132703")
    assert d.metadata["Docket"] == "132703" and d.case_number == "2026 IL 132703"
    PDF_TEXT[0] = "2026 IL 132703\nPeople v. Finney"
    assert "Docket" not in (await illinois.get_decision("2026 IL 132703")).metadata
