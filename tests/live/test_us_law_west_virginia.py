"""Live checks of us_law/west_virginia.py against the West Virginia Legislature's code site (7 requests to
code.wvlegislature.gov; run only this file). No key is needed.

Requests: test_section 1 (11-21-1), test_lettered_section 1 (11-21-94a), test_repealed_section 1 (11-21-33),
test_missing_section 1 (11-21-9999, the site's soft 404: HTTP 200 with a chapter page), test_article_toc 1 (11-21),
test_chapter_toc 1 (chapter 11), test_wrong_section_guard 1 (a section citation inside an article that does not
hold it is refused before any request: 0 requests; the guard on the page's own heading is covered offline), and
test_chapter_5a_section 1 (5A-3-1). Spacing is the module's MIN_INTERVAL (2 s; robots.txt names no Crawl-delay).
Phrases come from the pages saved on 2026-12-02; if the Legislature amends a section a phrase may need updating.
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import west_virginia as wv

_http.set_min_interval(wv.HOST, wv.MIN_INTERVAL[wv.HOST])


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time just before sending, URL, status). Never a header, body or key."""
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
    p = await wv.get_legislation_provision("11", "W. Va. Code § 11-21-1")
    assert p.provision == "11-21-1" and p.url == "https://code.wvlegislature.gov/11-21-1/"
    assert p.text.startswith("**§11-21-1. Legislative findings.**")
    assert "The Legislature hereby finds and declares" in p.text
    assert "**Bill history**" in p.text
    assert "not the official version; the official version is the printed Code" in p.note


async def test_lettered_section():
    p = await wv.get_legislation_provision("11-21", "11-21-94a")
    assert p.provision == "11-21-94a" and p.text.startswith("**§11-21-94a. Effective date.**")


async def test_repealed_section():
    p = await wv.get_legislation_provision("11", "11-21-33")
    assert "Repealed." in p.text and "Acts, 1992 Reg. Sess., Ch. 204." in p.text and "Repealed" in p.note


async def test_missing_section():
    with pytest.raises(NotFound):
        await wv.get_legislation_provision("11", "11-21-9999")


async def test_article_toc():
    t = await wv.get_legislation_toc("11-21")
    by = {e.provision: e.title for e in t.entries}
    assert by["11-21-1"].endswith("Legislative findings.") and "11-21-94a" in by and "11-21-33" in by
    assert "ARTICLE 21. PERSONAL INCOME TAX." in t.title


async def test_chapter_toc():
    t = await wv.get_legislation_toc("11")
    assert t.title.startswith("West Virginia Code, CHAPTER 11. TAXATION.")
    assert "ARTICLE 21. PERSONAL INCOME TAX. [11-21]" in [e.title for e in t.entries]


async def test_wrong_section_guard():
    """A section outside the id is refused before any request; a page for another section is never returned."""
    with pytest.raises(BadRequest, match="not inside"):
        await wv.get_legislation_provision("11-20", "11-21-1")


async def test_chapter_5a_section():
    p = await wv.get_legislation_provision("5A", "5A-3-1")
    assert p.provision == "5A-3-1" and p.law_id == "5A" and p.text.startswith("**§5A-3-1.")
