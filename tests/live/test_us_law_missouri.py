"""Live checks of us_law/missouri.py against the Missouri Revisor of Statutes site (run only this file).

Server hits (limit 15 per host per file): test_provision 1 (565.020), test_wrong_section_is_never_returned 1 (1.010),
test_repealed 1 (1.022), test_toc 1 (chapter 1), test_ucc_section 1 (400.2A-103), test_missing_section 2 (section 1.999, verified missing in the research, is a
302 to the nofish page, which httpx follows: one line printed, two hits at the server), test_missing_chapter 2 (999,
same). Total 9 (under 15). The two missing-id tests are kept apart by a 6 s sleep. The site counts requests for pages that do not exist against the caller, so the two missing-id tests
come last. Spacing is the module's MIN_INTERVAL (2 s; robots.txt redirects to the home page and has no Crawl-delay; the
site's own rule is that gaps under one second, several times in thirty seconds, lead to its block page).
Text phrases come from the pages saved on 2026-12-02 (565.020, 1.010, 1.022, chapter 1); if the Revisor amends them the
runner updates the phrase. UNVERIFIED guesses, never seen on the site: test_ucc_section (that 400.2A-103 exists and its
page has the same layout; only the id shape is from the site's Help page), test_missing_chapter (that chapter 999 is
sent to the nofish page like a missing section; the page says a missing "Section, Chapter, Title, etc." leads there),
and that a 302 to nofish with Speeding 0 is "missing" (the module's reading). There is no search test: the module has no
search (the site's word search is a form POST that was not used).
"""
from datetime import datetime, timezone

import asyncio

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_law import missouri

_http.set_min_interval(missouri.HOST, missouri.MIN_INTERVAL[missouri.HOST])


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
        print(f"REQ {t} {request.url} -> {r.status_code} (final {r.url.path})")
        return r
    monkeypatch.setattr(httpx.AsyncClient, "send", send)


async def test_provision():
    p = await missouri.get_legislation_provision("565", "565.020")
    assert p.provision == "565.020" and p.law_id == "565"
    assert p.url == "https://revisor.mo.gov/main/OneSection.aspx?section=565.020"
    assert p.text.startswith("**565.020 First degree murder, penalty")
    assert "A person commits the offense of murder in the first degree if he or she knowingly causes the death of another person after deliberation upon the matter." in p.text
    assert "class A felony" in p.text
    assert "S.B. 276" not in p.text and "CROSS REFERENCE" not in p.text and "Effective 7-13-16" not in p.text
    assert "uncertified and unofficial posting of RSMo" in p.note and "Terms of Use: TBD" in p.note
    assert missouri.SOURCE.official is False


async def test_wrong_section_is_never_returned():
    p = await missouri.get_legislation_provision("1", "1.010")
    assert p.provision == "1.010" and p.url.endswith("section=1.010") and p.text.startswith("**1.010 Common law in force")
    assert "The common law of England" in p.text
    assert "murder" not in p.text and "Steggall" not in p.text


async def test_repealed():
    p = await missouri.get_legislation_provision("1", "1.022")
    assert p.text == "**1.022 (Repealed L. 1975 H.B. 945 § 1)**"


async def test_toc():
    t = await missouri.get_legislation_toc("1")
    assert t.id == "1" and t.title.startswith("Revised Statutes of Missouri, Chapter 1 Laws in Force and Construction of Statutes")
    provs = [e.provision for e in t.entries if e.provision]
    assert provs[:3] == ["1.010", "1.016", "1.020"] and "1.1001" in provs and len(provs) >= 30
    assert t.entries[0].title.startswith("1.010 Common law in force")
    assert "SEVERABILITY AND NONSEVERABILITY CLAUSES" in [e.title for e in t.entries if not e.provision]


async def test_ucc_section():
    # UNVERIFIED: 400.2A-103 was never fetched; the caption is not asserted, only the number and a layout that parses
    p = await missouri.get_legislation_provision("400", "400.2A-103")
    assert p.provision == "400.2A-103" and p.text.startswith("**400.2A-103 ")


async def test_missing_section():
    with pytest.raises(NotFound):
        await missouri.get_legislation_provision("1", "1.999")


async def test_missing_chapter():
    # UNVERIFIED: that a chapter that does not exist ends on the nofish page like a missing section
    await asyncio.sleep(6)  # keep apart from test_missing_section (two server hits each, not spaced by the throttle)
    with pytest.raises(NotFound):
        await missouri.get_legislation_toc("999")
