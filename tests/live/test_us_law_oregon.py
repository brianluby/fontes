"""Live checks of us_law/oregon.py against the Oregon Legislature website (run only this file, one process).

Server hits (limit 15 per host per file): the module keeps parsed chapters for 10 minutes, so one chapter costs one hit
per run: chapter 163 (1: provision, repealed section, a section with notes, missing section and the contents list all
read the same cached page), chapter 646A (1), chapter 999 (1, HTTP 404). Total 3. Spacing is the module's MIN_INTERVAL
(1 s; robots.txt states no Crawl-delay). Phrases are from the pages saved on 2026-12-03 (163.005, 163.010, 646A.075 and
the chapter 163 heading). The 2025 Edition may be replaced by a later one: if a phrase moved, read the page first.
"""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_law import oregon

_http.set_min_interval(oregon.HOST, oregon.MIN_INTERVAL[oregon.HOST])

from datetime import datetime, timezone

import httpx
import pytest


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time just before it is sent, URL, status). Never a header, body or key."""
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
    p = await oregon.get_legislation_provision("163", "163.005")
    assert p.provision == "163.005" and p.law_id == "163" and p.url == "https://www.oregonlegislature.gov/bills_laws/ors/ors163.html"
    assert p.text.startswith("**163.005 Criminal homicide.**")
    assert "(1) A person commits criminal homicide if, without justification or excuse" in p.text
    assert "\u201cCriminal homicide\u201d is murder" in p.text       # windows-1252 curly quotes
    assert "163.095" not in p.text.split("[1971", 1)[-1]           # the next section is not in this one
    assert "not the official text of Oregon law" in p.note and "No terms of use" in p.note
    assert oregon.SOURCE.official is False and oregon.SOURCE.commercial_use is None


async def test_repealed():
    p = await oregon.get_legislation_provision("163", "163.010")
    assert p.text.startswith("**163.010**") and "repealed by 1971 c.743" in p.text


async def test_section_with_notes_ends_before_the_next_heading_or_section():
    p = await oregon.get_legislation_provision("163", "163.155")
    assert p.text.startswith("**163.155 ") and "163.160" not in p.text.split("\n\n", 1)[0]
    assert "____" not in p.text


async def test_lettered_chapter():
    p = await oregon.get_legislation_provision("646A", "646A.075")
    assert p.law_id == "646A" and p.text.startswith("**646A.075 ") and p.url.endswith("/ors646A.html")


async def test_toc():
    t = await oregon.get_legislation_toc("163")
    assert t.title.startswith("Oregon Revised Statutes, Chapter 163: Offenses Against Persons")
    assert any(e.provision == "163.005" and e.title.startswith("163.005 Criminal homicide") for e in t.entries)
    assert "not the official text of Oregon law" in t.note


async def test_missing_section():
    with pytest.raises(NotFound):
        await oregon.get_legislation_provision("163", "163.99999")


async def test_missing_chapter():
    with pytest.raises(NotFound):
        await oregon.get_legislation_provision("999", "999.001")
