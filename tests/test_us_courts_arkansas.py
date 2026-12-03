"""Arkansas opinions adapter, offline: a trimmed search page and item page copied from the site, PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import arkansas as ar

FX = Path(__file__).parent / "fixtures"
SEARCH = (FX / "us_ar_search.html").read_bytes()
ITEM = (FX / "us_ar_item.html").read_bytes()
B = "https://opinions.arcourts.gov"
ITEM_URL = f"{B}/ark/courtofappeals/en/item/524821/index.do?iframe=true"
PDF_URL = f"{B}/ark/courtofappeals/en/524821/1/document.do"


class _Calls(list):
    pass


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    calls = _Calls()
    pdf = {"text": "Cite as 2026 Ark. App. 578\nARKANSAS COURT OF APPEALS\nNo. CV-26-396\nCHARITY MYERS\nbody of the opinion"}

    async def get(url, **kw):
        calls.append(url)
        if url == ITEM_URL:
            return _R(ITEM)
        if url == PDF_URL:
            return _R(b"%PDF-stub")
        if "/a/s/index.do" in url:
            return _R(SEARCH)
        return _R(b"{}", 404)

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: pdf["text"])
    calls.pdf = pdf
    yield calls


def test_source_and_interval():
    assert ar.MIN_INTERVAL[ar.HOST] >= 1 and ar.HOST in ar.HOSTS
    assert ar.SOURCE.official and ar.SOURCE.auth == "none" and ar.SOURCE.covers == ("caselaw",)
    assert "not warrant the accuracy" in ar.SOURCE.warning and ar.SOURCE.terms_url.endswith("/policies")


async def test_get_decision_roundtrip(_fake):
    d = await ar.get_decision("ca-524821")
    assert d.id == "ca-524821" and d.court == "Arkansas Court of Appeals" and d.date == "2026-12-02"
    assert d.title.startswith("CHARITY MYERS") and d.case_number == "CV-26-396"
    assert d.metadata["Neutral citation"] == "2026 Ark. App. 578" and d.url == PDF_URL
    assert "body of the opinion" in d.text and _fake == [ITEM_URL, PDF_URL]


async def test_bad_ids():
    for bad in ("", "524821", "xx-1", "ca-abc", "State v. Myers"):
        with pytest.raises(BadRequest):
            await ar.get_decision(bad)


async def test_missing_id_is_not_found():
    with pytest.raises(NotFound):
        await ar.get_decision("sc-9999999")


async def test_wrong_header_returns_nothing(_fake):
    _fake.pdf["text"] = "Cite as 2026 Ark. App. 999\nsomeone else's opinion"
    with pytest.raises(SourceError) as e:
        await ar.get_decision("ca-524821")
    assert "do not show" in str(e.value)


async def test_empty_pdf_is_error(_fake):
    _fake.pdf["text"] = ""
    with pytest.raises(SourceError):
        await ar.get_decision("ca-524821")


async def test_search_parses_and_discloses(_fake):
    r = await ar.search_caselaw("Linker-Flores", limit=10, page=1, filters={})
    assert r.total == 515 and [h.id for h in r.items] == ["sc-293739", "sc-262974", "sc-293679"]
    h = r.items[0]
    assert h.case_number == "364 ARK. 224" and h.date == "2005-11-17" and h.court == "Arkansas Supreme Court"
    assert "Linker-Flores" in h.snippet and "<b>" not in h.snippet
    assert r.items[2].case_number == "" and h.url.endswith("/ark/supremecourt/en/293739/1/document.do")
    assert "cont=%22Linker-Flores%22" not in _fake[0] and "cont=Linker-Flores" in _fake[0]
    assert "page=" not in _fake[0]


async def test_search_page_two_and_empty(_fake):
    await ar.search_caselaw("tort", limit=10, page=2, filters={})
    assert "page=2" in _fake[-1]
    with pytest.raises(BadRequest):
        await ar.search_caselaw("  ", limit=10, page=1, filters={})


async def test_citation_prefix_is_not_a_match(_fake):
    _fake.pdf["text"] = "Cite as 2026 Ark. App. 5780\nsomeone else's opinion"   # 578 is a prefix of 5780
    with pytest.raises(SourceError):
        await ar.get_decision("ca-524821")


async def test_http_200_error_page_is_not_found(monkeypatch):
    page = b"<html><body><div class='error'><h1>Item not found</h1></div></body></html>"

    async def get(url, **kw):
        return _R(page)

    monkeypatch.setattr(_http, "get", get)
    with pytest.raises(NotFound):
        await ar.get_decision("sc-9999999")


def test_registered_and_flagged_not_tested_live():
    from world_legal_mcp import us_courts
    assert us_courts.COURTS["arkansas"] is ar and ar.SOURCE in us_courts.SOURCES
    assert "Not yet tested live by Fontes; the site was checked by hand on 2026-12-03." in ar.SOURCE.warning


@pytest.mark.parametrize("page", [
    b"<html><body><h3 class='title'>SOME CASE</h3></body></html>",
    b"<html><body><h3 class='title'>SOME CASE</h3><table><tr><td class='label'>Date</td>"
    b"<td class='metadata'>12/02/2026</td></tr></table></body></html>",
    b"<html><body><table><tr><td class='label'>Court</td><td class='metadata'>Court of Appeals</td></tr>"
    b"</table></body></html>"])
async def test_partial_item_page_stays_source_error(monkeypatch, page):
    async def get(url, **kw):
        return _R(page)

    monkeypatch.setattr(_http, "get", get)
    with pytest.raises(SourceError) as e:
        await ar.get_decision("ca-524821")
    assert not isinstance(e.value, NotFound)
