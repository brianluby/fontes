"""Live checks of us_law/massachusetts.py against malegislature.gov (at most 9 requests to the host; run only this file).

Requests (each short chapter or section URL costs two: the site's 301, then the page): test_section 2 (chapter 266
section 30), test_repealed_section 2 (section 6), test_missing_section 2 (section 9999: the site's 404 after its 301), test_toc 2 (chapter 266), test_search 1 (larceny, page 1).
Spacing is the module's MIN_INTERVAL, 1 s (robots.txt: "User-agent: *", empty "Disallow:", no Crawl-delay).
All text phrases come from the pages saved on 2026-12-03 (chapter 266 section 30, section 6, the chapter 266 list and the
"larceny" search, 54 results that day). If the General Court amends section 30 the phrase may need the runner to update it.
Not tested: whether the site refuses addresses outside the United States.
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_law import massachusetts as ma

_http.set_min_interval(ma.HOST, ma.MIN_INTERVAL[ma.HOST])


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time just before sending, URL, status) to show the spacing.
    Never prints a header, a body or a key."""
    for name in ("get", "post"):
        real = getattr(_http, name)

        def wrap(url, *a, _real=real, **k):
            async def run():
                t = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
                try:
                    r = await _real(url, *a, **k)
                except Exception as e:
                    print(f"REQ {t} {url} -> {type(e).__name__}")
                    raise
                print(f"REQ {t} {url} -> {r.status_code}")
                return r
            return run()
        monkeypatch.setattr(_http, name, wrap)


async def test_section():
    p = await ma.get_legislation_provision("266", "M.G.L. c. 266, § 30")
    assert p.url == "https://malegislature.gov/Laws/GeneralLaws/PartIV/TitleI/Chapter266/Section30"
    assert p.provision == "30" and p.law_id == "266" and p.law_title.endswith("Part IV, Title I, Chapter 266")
    assert p.text.startswith("**Section 30: Larceny; general provisions and penalties**")
    assert "shall be guilty of larceny" in p.text and "(6) A law enforcement officer may arrest" in p.text
    assert "NOTICE: This is NOT the official version" in p.note and "forbids any copying or use other than" in p.note


async def test_repealed_section():
    p = await ma.get_legislation_provision("266", "6")
    assert p.text == "**Section 6: Repealed, 1932, 192, Sec. 3**" and "Repealed" in p.note


async def test_missing_section():
    with pytest.raises(NotFound):
        await ma.get_legislation_provision("266", "9999")


async def test_toc():
    t = await ma.get_legislation_toc("266")
    assert t.url == "https://malegislature.gov/Laws/GeneralLaws/PartIV/TitleI/Chapter266" and t.id == "266"
    assert t.title == "Massachusetts General Laws, Chapter 266: CRIMES AGAINST PROPERTY"
    by = {e.provision: e.title for e in t.entries}
    assert by["30"] == "Section 30: Larceny; general provisions and penalties" and by["6"].startswith("Section 6: Repealed")
    assert "3, 4" in by and "102A1/2" in by


async def test_search():
    r = await ma.search_legislation("larceny", limit=5, page=1, filters={})
    assert r.total and r.total > 5 and len(r.items) == 5
    assert all(h.url.startswith("https://malegislature.gov/Laws/GeneralLaws/Part") and h.number for h in r.items)
    assert "forbids any copying" in r.note
