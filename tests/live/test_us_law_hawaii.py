"""Live checks of us_law/hawaii.py against the Hawaii Legislature's data site (7 requests to data.capitol.hawaii.gov;
run only this file). No key is needed.

Every call first reads the /hrscurrent volume listing (1 request), then the page. Requests: test_section 2 (707-701),
test_decimal_section 2 (707-701.5, the file 0701_0005), test_chapter_toc 2 (chapter 707), test_chapter_in_no_volume 1
(chapter 44 lies between two volumes: the listing is read and nothing else). The plain 404 of a missing section file
and the repealed page of 707-723 were read while building (tests/fixtures/us_law/hi_missing_404.html and
hi_sec_707_723_repealed.html) and are covered offline, to stay inside the request budget. Spacing is the module's
MIN_INTERVAL (2 s; robots.txt names no Crawl-delay). Phrases come from pages saved on 2026-12-02; if the Legislature
amends a section a phrase may need updating.
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_law import hawaii as hi

_http.set_min_interval(hi.HOST, hi.MIN_INTERVAL[hi.HOST])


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
    p = await hi.get_legislation_provision("707", "HRS § 707-701")
    assert p.provision == "707-701"
    assert p.url == "https://data.capitol.hawaii.gov/hrscurrent/Vol14_Ch0701-0853/HRS0707/HRS_0707-0701.htm"
    assert p.text.startswith("**§707-701 Murder in the first degree.**")
    assert "intentionally or knowingly causes the death of" in p.text
    assert "no terms found on this host as of 2026-12-02" in p.note


async def test_decimal_section():
    p = await hi.get_legislation_provision("707", "Haw. Rev. Stat. 707-701.5(1)")
    assert p.provision == "707-701.5" and p.url.endswith("/HRS0707/HRS_0707-0701_0005.htm")
    assert p.text.startswith("**§707-701.5 Murder in the second degree.**")
    assert "whole section is returned" in p.note


async def test_chapter_toc():
    t = await hi.get_legislation_toc("707")
    assert t.title == "Hawaii Revised Statutes, CHAPTER 707 OFFENSES AGAINST THE PERSON"
    by = {e.provision: e.title for e in t.entries if e.provision}
    assert by["707-701"] == "707-701 Murder in the first degree" and "707-701.5" in by


async def test_chapter_in_no_volume():
    with pytest.raises(NotFound, match="No volume"):
        await hi.get_legislation_provision("44", "44-1")
