"""Live checks of us_law/iowa.py against the Iowa Legislature's site (8 requests to www.legis.iowa.gov; run only this file).

Requests: the edition page 1 (read once, kept by the module for the rest of the file), test_provision 1 (1.1),
test_wrong_section_is_never_returned 1 (2.4), test_letter_section 1 (2.12B), test_missing_section 1 (1.99999),
test_toc 1 (chapter 1), test_toc_caption_less_rows 1 (chapter 2), test_reserved_chapter 1 (chapter 6). Total 8 (limit 15 per host per file). Spacing is the
module's MIN_INTERVAL (the project default; robots.txt states no Crawl-delay). The tests after those make no request.
Text phrases come from the PDFs saved on 2026-12-02 (1.1 and 2.4) and the chapter 1 list; if the Legislature amends them
the runner updates the phrase. UNVERIFIED guesses, never seen on the site: test_letter_section (that 2.12B has a PDF
whose heading starts "2.12B"; only its listing in chapter 2 was seen) and test_reserved_chapter (that the sections page
of chapter 6 shows the heading "Chapter 6 - RESERVED" and no rows). There is no search test and no repealed-section
test: the module has no search, and no repealed single section was found to read.
"""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import iowa

_http.set_min_interval(iowa.HOST, iowa.MIN_INTERVAL[iowa.HOST])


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
    p = await iowa.get_legislation_provision("1", "1.1")
    assert p.provision == "1.1" and p.law_id == "1"
    assert p.url == f"https://www.legis.iowa.gov/docs/code/{iowa._CACHE['year'][1]}/1.1.pdf"
    assert p.text.startswith("**1.1 State boundaries.**")
    assert "The boundaries of the state are as defined in the preamble of the Constitution of the State of Iowa." in p.text
    assert "[C51" not in p.text and "Referred to" not in p.text and "Iowa Code 20" not in p.text    # history and footer cut
    assert f"Iowa Code, {iowa._CACHE['year'][1]} edition" in p.note and "unofficial editions" in p.note
    assert "officialAndUnofficialEditions" in p.note


async def test_wrong_section_is_never_returned():
    p = await iowa.get_legislation_provision("2", "2.4")
    assert p.provision == "2.4" and p.url.endswith("/2.4.pdf") and p.text.startswith("**2.4 Certificates of election.**")
    assert "The selected secretary and clerk shall receive and file the certificates of election" in p.text
    assert "boundaries of the state" not in p.text


async def test_letter_section():
    # The chapter 2 list (saved 2026-12-02) shows "2.12B - State capitol maintenance fund — appropriation."
    # UNVERIFIED: its PDF was not seen; the caption below is the list's wording and the runner confirms it
    p = await iowa.get_legislation_provision("2", "2.12B")
    assert p.provision == "2.12B" and p.text.startswith("**2.12B State capitol maintenance fund") and p.url.endswith("/2.12B.pdf")


async def test_missing_section():
    with pytest.raises(NotFound):
        await iowa.get_legislation_provision("1", "1.99999")


async def test_toc():
    t = await iowa.get_legislation_toc("1")
    assert t.id == "1" and t.title == "Iowa Code, Chapter 1 - SOVEREIGNTY AND JURISDICTION OF THE STATE"
    provs = [e.provision for e in t.entries]
    assert len(provs) >= 19 and "1.1" in provs and "1.15A" in provs
    assert provs[:2] == ["1.1", "1.2"] and "1.18" in provs
    assert t.entries[0].title == "1.1 State boundaries."


async def test_toc_caption_less_rows():
    # the chapter 2 page lists rows such as "2.34" with no caption (saved 2026-12-02); they must not break the list
    t = await iowa.get_legislation_toc("2")
    by = {e.provision: e.title for e in t.entries}
    assert by["2.1"].startswith("2.1 Sessions") and by["2.12B"].startswith("2.12B State capitol maintenance fund")
    assert by["2.34"] == "2.34" and "no caption" in t.note


async def test_reserved_chapter():
    # UNVERIFIED: the shape of the sections page of a reserved chapter was not saved
    t = await iowa.get_legislation_toc("6")
    assert t.title == "Iowa Code, Chapter 6 - RESERVED" and t.entries[0].provision == ""


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await iowa.get_legislation_provision("1", "1-1")
    with pytest.raises(BadRequest, match="chapter 2, not chapter 1"):
        await iowa.get_legislation_provision("1", "2.4")


def test_no_search():
    assert not hasattr(iowa, "search_legislation")
