"""Live checks of us_law/kentucky.py against the Kentucky Legislative Research Commission's statute site (run only
this file; do not run it more than once an hour, and not while another worker holds apps.legislature.ky.gov).

Server hits (limit 15 per host per file), in file order, the title list being read once and kept for an hour by the module:
test_provision 3 (title list, chapter 507, PDF 507.020), test_repealed 2 (subtitle 12 page, PDF 304.12-015),
test_subtitle_section 2 (subtitle 12 page, PDF 304.12-230), test_toc 1 (chapter 507 page), test_missing_section 1
(chapter 507 page; no PDF request is made), test_missing_chapter 0 (answered from the cached title list). Total 9.
Spacing is the module's MIN_INTERVAL (3 s; apps.legislature.ky.gov has no robots.txt (404), no Crawl-delay known).
Stop on any 403, 429 or challenge page.
Text phrases come from the PDFs and pages saved on 2026-12-02 (507.020, 304.12-015, 304.12-230, chapter 507); if the
Commission amends them the runner updates the phrase.
FROM MEMORY OR GUESSED, never seen on the site: that chapter 999 is absent from the title list (the 2026-12-02 list
read had no CHAPTER 999 row; the highest chapter was not checked), and that 507.999 is absent (the saved chapter 507
page, 2026-12-02, listed no .999 row; the page was cut down and the file was not searched for every row). There is no
search test: the module has no search.
"""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_law import kentucky

_http.set_min_interval(kentucky.HOST, kentucky.MIN_INTERVAL[kentucky.HOST])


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
        print(f"REQ {t} {request.url} -> {r.status_code} ({r.headers.get('content-type', '?')})")
        return r
    monkeypatch.setattr(httpx.AsyncClient, "send", send)


async def test_provision():
    p = await kentucky.get_legislation_provision("507", "507.020")
    assert p.provision == "507.020" and p.law_id == "507"
    assert p.url.startswith("https://apps.legislature.ky.gov/law/statutes/statute.aspx?id=")
    assert p.text.startswith("**507.020 Murder.**\n\n(1) A person is guilty of murder when:")
    assert "Murder is a capital offense." in p.text
    assert "History:" not in p.text and "Ky. Acts" not in p.text
    assert "unverified" in p.note and "All rights Reserved" in p.note and "stray space" in p.note
    assert kentucky.SOURCE.official is False


async def test_repealed():
    p = await kentucky.get_legislation_provision("304", "304.12-015")
    assert p.text.startswith("**304.12-015 Repealed, effective July 15, 1986.**")
    assert "Catchline at repeal" in p.text and "History:" not in p.text


async def test_subtitle_section():
    p = await kentucky.get_legislation_provision("304", "304.12-230")
    assert p.provision == "304.12-230" and p.text.startswith("**304.12-230 Unfair claims settlement practices.**")
    assert "It is an unfair claims settlement practice for any person" in p.text
    assert "Misrepresenting pertinent facts or insurance policy provisions" in p.text
    assert "murder" not in p.text.lower() and "History:" not in p.text


async def test_toc():
    t = await kentucky.get_legislation_toc("507")
    assert t.id == "507" and t.title == "Kentucky Revised Statutes, Chapter 507 CRIMINAL HOMICIDE"
    provs = [e.provision for e in t.entries]
    assert provs[:3] == ["507.010", "507.020", "507.030"]
    assert t.entries[1].title == "507.020 Murder."


async def test_missing_section():
    with pytest.raises(NotFound, match="507.999"):
        await kentucky.get_legislation_provision("507", "507.999")


async def test_missing_chapter():
    with pytest.raises(NotFound, match="not in the Kentucky site's list"):
        await kentucky.get_legislation_provision("999", "999.010")
