"""Ohio courts adapter, offline: the pages are trimmed copies of supremecourt.ohio.gov answers, the PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import ohio

FX = Path(__file__).parent / "fixtures"
FORM = (FX / "us_oh_form.html").read_text()
SEARCH = (FX / "us_oh_search.html").read_text()
WC = {("2026", "4747"): (FX / "us_oh_wc_supreme.html").read_text(),
      ("2026", "4574"): (FX / "us_oh_wc_appeals.html").read_text()}
NONE = (FX / "us_oh_wc_none.html").read_text()


class _R:
    def __init__(self, text="", status=200, content=b""):
        self.text, self.status_code, self.content = text, status, content or text.encode()


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    log = {"get": [], "post": []}

    async def get(url, **kw):
        log["get"].append(url)
        if url == ohio.FORM_URL:
            return _R(FORM)
        return _R(content=b"%PDF-stub " + url.encode())

    async def post(url, **kw):
        data = kw["data"]
        log["post"].append(data)
        assert url == ohio.FORM_URL and data["__VIEWSTATE"] == "VS+/="
        y, n = data.get("ctl00$MainContent$tbWebCiteYear"), data.get("ctl00$MainContent$tbWebCiteNumber")
        if y or n:
            return _R(WC.get((y, n), NONE))
        return _R(SEARCH)

    pdfs = {
        "https://www.supremecourt.ohio.gov/rod/docs/pdf/0/2026/2026-Ohio-4747.pdf":
            "[Until this opinion appears ...]\nSLIP OPINION NO. 2026-OHIO-4747\nTHE STATE EX REL. CLEAVENGER v. MASON\nbody",
        "https://www.supremecourt.ohio.gov/rod/docs/pdf/8/2026/2026-Ohio-4574.pdf":
            "[Cite as Jardine v. Jardine, 2026-Ohio-4574.]\nCOURT OF APPEALS\nbody",
    }
    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "post", post)
    monkeypatch.setattr(_http, "pdf_text", lambda b: pdfs.get(b.decode().split(" ", 1)[1], "[Cite as X, 2026-Ohio-1.]\nwrong"))
    yield log


def test_source_and_intervals():
    assert ohio.MIN_INTERVAL["www.supremecourt.ohio.gov"] >= 1
    assert ohio.SOURCE.official and ohio.SOURCE.auth == "none" and ohio.SOURCE.covers == ("caselaw",)
    assert "All rights reserved" in ohio.SOURCE.warning and "no terms" in ohio.SOURCE.warning.lower()
    assert ohio.HOSTS == [ohio.HOST]


async def test_get_decision_supreme(_fake):
    d = await ohio.get_decision("2026-Ohio-4747")
    assert d.id == "2026-Ohio-4747" and d.title == "State ex rel. Cleavenger v. Mason"
    assert d.court == "Supreme Court of Ohio" and d.date == "2026-12-02"
    assert d.case_number == "2025-0372, 2025-0382, and 2025-0434"
    assert d.url.endswith("/pdf/0/2026/2026-Ohio-4747.pdf") and "CLEAVENGER" in d.text
    assert d.metadata["Citation"] == "2026-Ohio-4747"
    assert len(_fake["get"]) == 2 and len(_fake["post"]) == 1     # form, PDF; one lookup


@pytest.mark.parametrize("form", ["2026 Ohio 4747", "2026-ohio-04747", " 2026-Ohio-4747 "])
async def test_id_forms(form):
    assert (await ohio.get_decision(form)).id == "2026-Ohio-4747"


async def test_court_of_appeals():
    d = await ohio.get_decision("2026-Ohio-4574")
    assert d.court == "Eighth District Court of Appeals" and d.date == "2026-11-19"
    assert d.case_number == "115967" and d.metadata["County"] == "Cuyahoga"


async def test_missing_is_not_found(_fake):
    with pytest.raises(NotFound):
        await ohio.get_decision("2026-Ohio-9999")
    assert len(_fake["get"]) == 1          # form only: no PDF was asked for


@pytest.mark.parametrize("bad", ["", "State v. Smith", "2026-Ohio-", "Ohio-4747"])
async def test_bad_id(bad):
    with pytest.raises(BadRequest):
        await ohio.get_decision(bad)


async def test_wrong_header_is_refused(monkeypatch):
    monkeypatch.setattr(_http, "pdf_text", lambda b: "SLIP OPINION NO. 2026-OHIO-4000\nsomebody else")
    with pytest.raises(SourceError) as e:
        await ohio.get_decision("2026-Ohio-4747")
    assert "nothing is returned" in str(e.value)


async def test_search_skips_announcements_and_uses_filters(_fake):
    r = await ohio.search_caselaw("public records request", limit=10, page=1, filters={})
    ids = [h.id for h in r.items]
    assert ids == ["2026-Ohio-4747", "2026-Ohio-4711"] and r.total == 1000 and r.incomplete
    assert r.items[0].court == "Supreme Court of Ohio" and r.items[0].date == "2026-12-02"
    sent = _fake["post"][0]
    assert sent["ctl00$MainContent$tbQueryText"] == "public records request"
    assert sent["ctl00$MainContent$ddlCourt"] == "0" and sent["ctl00$MainContent$ddlRowsPerPage"] == "10"


async def test_search_court_and_year_filters(_fake):
    await ohio.search_caselaw("divorce", limit=5, page=1, filters={"court": "8", "year_from": 2020, "year_to": 2026})
    s = _fake["post"][0]
    assert s["ctl00$MainContent$ddlCourt"] == "8" and s["ctl00$MainContent$ddlRowsPerPage"] == "5"
    assert s["ctl00$MainContent$ddlDecidedYearMin"] == "2020"


async def test_search_refuses_paging_and_bad_filters():
    with pytest.raises(BadRequest):
        await ohio.search_caselaw("x", limit=10, page=2, filters={})
    with pytest.raises(BadRequest):
        await ohio.search_caselaw("x", limit=10, page=1, filters={"court": "99"})
    with pytest.raises(BadRequest):
        await ohio.search_caselaw("  ", limit=10, page=1, filters={})
