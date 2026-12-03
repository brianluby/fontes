"""Live checks of us_law/nebraska.py against the Nebraska Legislature's site (run only this file; not more than once an
hour; not while another worker holds nebraskalegislature.gov; the site answered only through the user's US VPN so far).

Server hits (limit 15 per host per file), in file order: test_provision 1 (28-303), test_repealed 1 (28-311.09),
test_toc 1 (chapter 28, about 544 KB), test_missing_section 1 (28-9999), test_missing_chapter 1 (chapter 9999). Total 5.
Spacing is the module's MIN_INTERVAL (3 s, the Crawl-delay of robots.txt). Stop on any 403, 429, challenge or timeout.
Text phrases come from the pages saved on 2026-12-03 (28-303, 28-311.09, chapter 28); if the Legislature amends them the
runner updates the phrase.
FROM MEMORY OR GUESSED, never seen on the site: that chapter 28 lists at least 700 sections (789 were counted on
2026-12-03; the number may change with a session), that 28-9999 and chapter 9999 stay absent (each answered the "Unable to
find" messages on 2026-12-03). There is no search test: the module has no search.
"""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_law import nebraska

_http.set_min_interval(nebraska.HOST, nebraska.MIN_INTERVAL[nebraska.HOST])


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time just before sending, URL, status) to show the spacing. Never prints a header,
    a body or a key."""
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
    p = await nebraska.get_legislation_provision("28", "28-303")
    assert p.provision == "28-303" and p.law_id == "28"
    assert p.url == "https://nebraskalegislature.gov/laws/statutes.php?statute=28-303"
    assert p.text.startswith("**28-303. Murder in the first degree; penalty.**\n\nA person commits murder in the first degree")
    assert "to sections 29-2519 to 29-2524" in p.text
    assert "State v. White" not in p.text and "Laws 1977" not in p.text and "Annotations" not in p.text
    assert "printed version of the appropriate official publication" in p.note and "all rights reserved" in p.note
    assert nebraska.SOURCE.official is False


async def test_repealed():
    p = await nebraska.get_legislation_provision("28", "28-311.09")
    assert p.provision == "28-311.09" and p.text == "**28-311.09. Repealed. Laws 2025, LB80, § 52.**"


async def test_toc():
    t = await nebraska.get_legislation_toc("28")
    assert t.id == "28" and t.title == "Nebraska Revised Statutes, Chapter 28 CRIMES AND PUNISHMENTS"
    provs = [e.provision for e in t.entries]
    assert provs[0] == "28-101" and "28-303" in provs and "28-311.09" in provs and len(provs) >= 700   # 789 on 2026-12-03
    assert dict((e.provision, e.title) for e in t.entries)["28-303"] == "28-303 Murder in the first degree; penalty."


async def test_missing_section():
    with pytest.raises(NotFound, match="28-9999"):
        await nebraska.get_legislation_provision("28", "28-9999")


async def test_missing_chapter():
    with pytest.raises(NotFound, match="Chapter 9999"):
        await nebraska.get_legislation_toc("9999")
