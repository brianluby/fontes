"""Live checks of us_law/north_dakota.py against ndlegis.gov (run only this file).

Requests: test_provision 2 (title page 12.1, chapter PDF 12.1-16; the module keeps the title page for an hour, so later
tests do not fetch it again), test_wrong_section_is_never_returned 1, test_missing_section 1 (same PDF, section 99),
test_missing_chapter 0 or 1 (12.1-99 is not on the title page: no PDF request), test_missing_title 1 (title 99),
test_chapter_toc 1, test_title_toc 0 (title page cached), test_decimal_chapter 1 (12.1-19.1). About 8 in all (limit 15
per host per file). Spacing is the module's MIN_INTERVAL (the project default; robots.txt states no Crawl-delay).
Text phrases come from the chapter 12.1-16 PDF and the title 12.1 page saved on 2026-12-02; if the Legislature amends
them the runner updates the phrase. UNVERIFIED guesses, never seen on the site: test_decimal_chapter (that the PDF
t12-1c19-1.pdf has the heading "12.1-19.1-01" with caption "Definitions."; only the file name and the chapter's name,
Abortion, were seen) and test_missing_title (that title 99 gives HTTP 404, not another answer). There is no search test
(the module has no search: /search/ is disallowed by robots.txt) and no repealed-section test (no repealed single
section was found; the repealed chapter 12.1-19 has a PDF link whose content was not read).
"""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import north_dakota as nd

_http.set_min_interval(nd.HOST, nd.MIN_INTERVAL[nd.HOST])


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time taken just before the request is sent, after any throttle sleep, URL,
    status) to show the spacing. Never prints a header, a body or a key."""
    real = httpx.AsyncClient.send

    async def send(self, request, *a, **k):
        t = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        try:
            r = await real(self, request, *a, **k)
        except Exception as e:
            print(f"REQ {t} {request.url} -> {type(e).__name__}")
            raise
        print(f"REQ {t} {request.url} -> {r.status_code}")
        return r
    monkeypatch.setattr(httpx.AsyncClient, "send", send)


async def test_provision():
    p = await nd.get_legislation_provision("12.1-16", "12.1-16-01")
    assert p.provision == "12.1-16-01" and p.law_id == "12.1-16" and p.url == "https://ndlegis.gov/cencode/t12-1c16.pdf"
    assert p.text.startswith("**12.1-16-01 Murder.**")
    assert "A person is guilty of murder, a class AA felony, if the person:" in p.text
    assert "Intentionally or knowingly causes the death of another human being;" in p.text
    assert "Page No" not in p.text and "Manslaughter" not in p.text and "12.1-16-02" not in p.text
    assert "We do not warrant the accuracy, reliability, or timeliness" in p.note and "no edition date" in p.note


async def test_wrong_section_is_never_returned():
    p = await nd.get_legislation_provision("12.1-16", "12.1-16-02")
    assert p.provision == "12.1-16-02" and p.text.startswith("**12.1-16-02 Manslaughter.**")
    assert "A person is guilty of manslaughter, a class B felony" in p.text
    assert "guilty of murder" not in p.text


async def test_missing_section():
    with pytest.raises(NotFound):
        await nd.get_legislation_provision("12.1-16", "12.1-16-99")


async def test_missing_chapter():
    # 12.1-99 is not on the title 12.1 page, so no PDF is asked for
    with pytest.raises(NotFound):
        await nd.get_legislation_provision("12.1-99", "12.1-99-01")


async def test_missing_title():
    # UNVERIFIED: that a title that does not exist answers HTTP 404; only the chapter 404 was seen, so the title page
    # may answer another way, and then a SourceError (layout not known) is also right
    with pytest.raises((NotFound, SourceError)):
        await nd.get_legislation_toc("99")


async def test_chapter_toc():
    t = await nd.get_legislation_toc("12.1-16")
    assert t.id == "12.1-16" and t.title == "North Dakota Century Code, Chapter 12.1-16 - HOMICIDE"
    assert [e.provision for e in t.entries] == [f"12.1-16-0{i}" for i in range(1, 9)]
    assert t.entries[0].title == "12.1-16-01 Murder." and t.entries[1].title == "12.1-16-02 Manslaughter."
    assert t.entries[3].title.endswith("Penalties.")


async def test_title_toc():
    t = await nd.get_legislation_toc("12.1")
    assert t.id == "12.1" and t.title == "North Dakota Century Code, Title 12.1"
    names = [e.title for e in t.entries]
    assert "12.1-16 Homicide" in names and "12.1-19.1 Abortion" in names and "12.1-19 Abortion [Repealed]" in names


async def test_decimal_chapter():
    # UNVERIFIED: the first section's number and caption of chapter 12.1-19.1 were not seen
    p = await nd.get_legislation_provision("12.1-19.1", "12.1-19.1-01")
    assert p.url == "https://ndlegis.gov/cencode/t12-1c19-1.pdf" and p.text.startswith("**12.1-19.1-01 ")


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await nd.get_legislation_provision("12.1-16", "12.1-16")
    with pytest.raises(BadRequest, match="chapter 12.1-17, not chapter 12.1-16"):
        await nd.get_legislation_provision("12.1-16", "12.1-17-01")


def test_no_search():
    assert not hasattr(nd, "search_legislation")
