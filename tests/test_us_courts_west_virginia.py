"""West Virginia opinions adapter, offline: tiny list pages built in the test, PDFs are stubs."""
import pytest

from world_legal_mcp import _http, us_courts
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import west_virginia as wv

PDIR = "/sites/default/pubfilesmnt/"


def _page(rows, total=None):
    body = "".join(
        f"<tr><td>{d}</td><td>{c}</td><td><a href=\"{u}\"><p>{n}</p></a></td><td>CIV</td><td>{t}</td></tr>"
        for d, c, n, u, t in rows)
    return (f"<html><body><p>Total Opinions: {total or len(rows)}</p><table class=\"views-table\"><tbody>"
            f"{body}</tbody></table></body></html>").encode()


SCA_ROWS = [
    ("11/30/2026", "25-399", "Fayette BOE v. Robert L.", PDIR + "2026-11/25-399%20Memorandum%20Decision.pdf", "MD"),
    ("11/30/2026", "24-81", "State v. Smith", PDIR + "2026-11/24-81%20Signed%20Opinion_0.pdf", "Signed"),
    ("11/30/2026", "24-81", "State v. Smith (separate)", PDIR + "2026-11/24-81%20Separate%20Opinion_2.pdf", "SEP"),
    ("11/29/2026", "25-500", "Wrong v. Header", PDIR + "2026-11/25-500%20Memorandum%20Decision.pdf", "MD"),
    ("11/28/2026", "25-600", "Off Site v. Row", "https://example.com/x.pdf", "MD"),
]
ICA_ROWS = [("12/01/2026", "26-ICA-9", "Doe v. Roe", PDIR + "2026-12/26-ICA-9_MD.pdf", "MD")]
ARCH_ROWS = [("12/20/2019", "19-0030", "Gravely vs. Majestro", PDIR + "2023-12/19-0030memo.pdf", "MD")]

PDFS = {
    "25-399%20Memorandum%20Decision": "FILED November 30, 2026\nv.) No. 25-399 (Greenbrier County)\nbody",
    "24-81%20Signed%20Opinion_0": "State v. Smith No. 24-81 (Kanawha)\nbody",
    "24-81%20Separate%20Opinion_2": "Separate No. 24-81\nbody",
    "25-500%20Memorandum%20Decision": "No. 25-501 (County)\nsomething else",
    "26-ICA-9_MD": "No. 26-ICA-9 (Circuit)\nbody",
    "19-0030memo": "No. 19-0030 (Circuit)\nold body",
}


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    wv._cache.clear()
    calls = []

    async def get(url, **kw):
        calls.append(url)
        assert "/search" not in url.split("courtswv.gov", 1)[-1][:8]
        if url == wv.SCA_LIST:
            return _R(_page(SCA_ROWS))
        if url == wv.ICA_LIST:
            return _R(_page(ICA_ROWS))
        if url.startswith(wv.ARCHIVE):
            return _R(_page(ARCH_ROWS if "19-0030" in url or "gravely" in url.lower() else [], total=1 if "19-0030" in url or "gravely" in url.lower() else 0))
        return _R(b"%PDF-stub " + url.rsplit("/", 1)[1][:-4].encode())

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: PDFS.get(b.decode().split(" ", 1)[1], ""))
    yield calls
    wv._cache.clear()


def test_registered_and_source():
    assert us_courts.COURTS["west-virginia"] is wv
    assert wv.SOURCE in us_courts.SOURCES and wv.MIN_INTERVAL == {}
    assert wv.SOURCE.official and wv.SOURCE.auth == "none" and wv.SOURCE.commercial_use is None
    assert "other " in wv.SOURCE.warning and "than intended purposes" in wv.SOURCE.warning
    assert "West Virginia Reports" in wv.SOURCE.warning and wv.SOURCE.terms_url.endswith("/terms-use")


async def test_get_decision_sca_header_checked(_fake):
    d = await wv.get_decision("25-399")
    assert d.id == "25-399" and d.date == "2026-11-30" and d.court == wv.SCA and d.case_number == "25-399"
    assert d.url.endswith("25-399%20Memorandum%20Decision.pdf") and "West Virginia Reports" in d.note
    assert _fake == [wv.SCA_LIST, d.url]       # list, then the PDF taken from the row


async def test_ica_docket_uses_ica_list(_fake):
    d = await wv.get_decision("26-ica-9")
    assert d.court == wv.ICA and d.id == "26-ICA-9" and wv.SCA_LIST not in _fake


async def test_several_documents_need_a_pick():
    with pytest.raises(BadRequest) as e:
        await wv.get_decision("24-81")
    assert "24-81@24-81 Signed Opinion_0" in str(e.value)
    d = await wv.get_decision("24-81@24-81 Separate Opinion_2")
    assert d.title == "State v. Smith (separate)" and d.id == "24-81@24-81 Separate Opinion_2"
    with pytest.raises(NotFound):
        await wv.get_decision("24-81@nothing")


async def test_archive_docket_found_by_list_row(_fake):
    d = await wv.get_decision("19-0030")
    assert d.date == "2019-12-20" and d.url.endswith("2023-12/19-0030memo.pdf")
    assert any(u.startswith(wv.ARCHIVE) and "combine=19-0030" in u for u in _fake)
    assert "archive" in d.metadata["Searched"]


async def test_missing_docket_not_found_and_no_pdf_guessed(_fake):
    with pytest.raises(NotFound) as e:
        await wv.get_decision("25-9999")
    assert "not in the pages searched" in str(e.value)
    assert not any(u.endswith(".pdf") for u in _fake)      # nothing guessed
    with pytest.raises(NotFound):
        await wv.get_decision("26-ICA-9999")


async def test_bad_id_and_off_site_row():
    with pytest.raises(BadRequest):
        await wv.get_decision("State v. Smith")
    with pytest.raises(NotFound):               # row linking outside the court's PDF folder is dropped
        await wv.get_decision("25-600")


async def test_header_mismatch_returns_nothing():
    with pytest.raises(SourceError) as e:
        await wv.get_decision("25-500")
    assert "header does not show that docket" in str(e.value)


async def test_search_and_disclosure(_fake):
    r = await wv.search_caselaw("smith", limit=10, page=1, filters={})
    assert sorted(h.id for h in r.items) == ["24-81@24-81 Separate Opinion_2", "24-81@24-81 Signed Opinion_0"]
    assert r.incomplete and r.total == 2 and "not the text" in r.note and "West Virginia Reports" in r.note
    assert "Nothing matched" not in r.note
    r = await wv.search_caselaw("26-ICA-9", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["26-ICA-9"] and r.items[0].court == wv.ICA
    none = await wv.search_caselaw("nosuchcase", limit=5, page=1, filters={})
    assert none.items == [] and none.incomplete
    assert ("Nothing matched in the pages searched. This is NOT a finding that no opinion deals with the "
            "subject: only case names and dockets were searched, not the text of opinions.") in none.note
    assert not any("/search" in u.replace(wv.BASE, "")[:8] for u in _fake)


async def test_search_path_is_refused():
    with pytest.raises(BadRequest):
        await wv._page(wv.BASE + "/search?search=x", wv.SCA, "x")


EMPTY = (b"<html><body><div class=\"view-header\"><h5>Total Opinions: 0</h5></div><form></form>"
         b"<div class=\"view-empty\">  No Entries Found.  </div></body></html>")


async def test_empty_filter_page_is_zero_rows(monkeypatch, _fake):
    real = _http.get

    async def get(url, **kw):
        if "combine=" in url and "99-9999" in url or "combine=nosuchcase" in url:
            return _R(EMPTY)
        return await real(url, **kw)
    monkeypatch.setattr(_http, "get", get)
    with pytest.raises(NotFound):
        await wv.get_decision("99-9999")
    r = await wv.search_caselaw("nosuchcase", limit=5, page=1, filters={})
    assert r.items == [] and r.incomplete and "NOT a finding" in r.note


async def test_page_without_table_or_empty_marker_is_an_error(monkeypatch):
    async def get(url, **kw):
        return _R(b"<html><body><p>Total Opinions: 0</p><p>maintenance</p></body></html>")
    monkeypatch.setattr(_http, "get", get)
    with pytest.raises(SourceError):
        await wv.get_decision("25-399")
