"""Colorado Supreme Court adapter, offline: the list fixture is rows copied from the court's list (trimmed),
the node page is a stub with one PDF link and the PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import colorado as co

FIX = Path(__file__).parent / "fixtures"
LIST = (FIX / "us_co_listing.html").read_bytes()
NODE = (FIX / "us_co_node.html").read_bytes()
P72 = "https://www.coloradojudicial.gov/system/files/opinions-2026-11/25SC165_1.pdf"


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    co._list = None
    calls = []

    def node(pdf):
        return b'<html><body><a href="%s">x</a></body></html>' % pdf.encode()

    async def get(url, **kw):
        calls.append(url)
        if url == co.LISTING:
            return _R(LIST)
        if url.endswith("/node/18490"):
            return _R(NODE)
        if url.endswith("/node/18489"):      # page whose PDF carries another opinion's header
            return _R(node("/system/files/opinions-2026-11/26SA212.pdf"))
        if url.endswith("/node/17160"):
            return _R(node("/system/files/opinions-2026-06/26SA126%2C%2026SA153.pdf"))
        if url.endswith("/node/16901"):
            return _R(node("/system/files/opinions-2026-06/24SA315.pdf"))
        if url.endswith("/node/18364"):      # no PDF linked
            return _R(b"<html><body>nothing</body></html>")
        if url.endswith(".pdf"):
            return _R(b"%PDF-stub " + url.encode())
        return _R(b"", 404)

    pdfs = {
        P72: "The Supreme Court of the State of Colorado\n2026 CO 72\nSupreme Court Case No. 25SC165\nen banc\nNovember 23, 2026\nbody",
        "https://www.coloradojudicial.gov/system/files/opinions-2026-11/26SA212.pdf": "2026 CO 99\nSupreme Court Case No. 26SA212\nwrong header",
        "https://www.coloradojudicial.gov/system/files/opinions-2026-06/26SA126, 26SA153.pdf": "2026 CO 57\nSupreme Court Case Nos. 26SA126 and 26SA153\nJune 29, 2026\nbody",
        "https://www.coloradojudicial.gov/system/files/opinions-2026-06/24SA315.pdf": "2026 CO 37\nSupreme Court Case No. 24SA315\nbody",
    }
    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: pdfs.get(__import__("urllib.parse").parse.unquote(b.decode().split(" ", 1)[1]), ""))
    yield calls
    co._list = None


def test_source_and_interval():
    assert co.MIN_INTERVAL[co.HOST] >= 1 and co.HOSTS == [co.HOST]
    assert co.SOURCE.official and co.SOURCE.auth == "none" and co.SOURCE.covers == ("caselaw",)
    assert "No terms-of-use page was found" in co.SOURCE.warning and "vLex" in co.SOURCE.warning


async def test_get_decision_forms_and_fields(_fake):
    d = await co.get_decision("2026-CO-72")
    assert d.id == "2026-CO-72" and d.title == "Crabtree, Charles v. People" and d.case_number == "25SC165"
    assert d.date == "2026-11-23" and d.court == co.COURT and d.url == P72
    for form in ("2026 CO 72", "26CO72", "26 co 072"):
        assert (await co.get_decision(form)).url == P72
    assert _fake.count(co.LISTING) == 1


async def test_modified_and_year_forms():
    keys = {i["key"] for i in await co._items()}
    assert {"2026-CO-67M-2", "2025-CO-42M", "2026-CO-68", "2026-CO-73"} <= keys
    with pytest.raises(NotFound):
        await co.get_decision("2026-CO-67")      # the plain citation is not the modified one


async def test_not_found_and_bad_id():
    with pytest.raises(NotFound) as e:
        await co.get_decision("2026-CO-9999")
    assert "Court of Appeals" in str(e.value)
    with pytest.raises(NotFound):                # 26 CO 18 shares a paragraph, has no link: not addressable
        await co.get_decision("2026-CO-18")
    with pytest.raises(NotFound):                # /media/ link is skipped
        await co.get_decision("2025-CO-62")
    with pytest.raises(BadRequest):
        await co.get_decision("Crabtree v. People")
    with pytest.raises(BadRequest):
        await co.get_decision("25SC165")


async def test_wrong_header_returns_nothing():
    with pytest.raises(SourceError) as e:
        await co.get_decision("2026-CO-73")
    assert "nothing is returned" in str(e.value)


async def test_page_without_pdf_is_an_error():
    with pytest.raises(SourceError):
        await co.get_decision("2026-CO-68")


async def test_same_citation_two_pages_needs_docket():
    with pytest.raises(BadRequest) as e:
        await co.get_decision("2026-CO-37")
    assert "2026-CO-37@24SA315" in str(e.value) and "2026-CO-37@25SA256" in str(e.value)
    d = await co.get_decision("2026-CO-37@24SA315")
    assert d.id == "2026-CO-37@24SA315" and "Lengerich" in d.title
    with pytest.raises(NotFound):
        await co.get_decision("2026-CO-37@99SA999")


async def test_two_dockets_one_page():
    d = await co.get_decision("2026-CO-57")
    assert d.case_number == "26SA126, 26SA153" and "#240" in d.title and "#327" in d.title
    assert d.date == "2026-06-29"


async def test_search_and_disclosure():
    r = await co.search_caselaw("crabtree", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2026-CO-72"] and r.total == 1 and r.incomplete
    assert r.items[0].date == "2026-11-23" and r.items[0].case_number == "2026 CO 72"
    assert "not the text" in r.note and "Court of Appeals" in r.note
    r = await co.search_caselaw("25SC165", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2026-CO-72"]
    r = await co.search_caselaw("2026 CO 37", limit=10, page=1, filters={})
    assert sorted(h.id for h in r.items) == ["2026-CO-37@24SA315", "2026-CO-37@25SA256"]
    none = await co.search_caselaw("nosuchcase", limit=5, page=1, filters={})
    assert none.items == [] and "NOT a finding" in none.note
    assert (await co.search_caselaw("", limit=2, page=2, filters={})).total == len(await co._items())
