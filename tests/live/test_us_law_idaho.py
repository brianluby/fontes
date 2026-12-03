"""Live checks of us_law/idaho.py against the Idaho Legislature's website (run only this file; NOT yet run).

Server hits (limit 15 per host per file): test_provision 1 (18-4001), test_provision_letter_suffix 1 (18-4004A),
test_chapter_toc 1 (18/40), test_title_toc 1 (Title 18), test_missing_section 1 (18-4008), test_missing_chapter 1
(18/999). Total 6 (about 7 including one site redirect if the closing slash is ever dropped). Spacing is the module's
MIN_INTERVAL (3 s; robots.txt has no Crawl-delay and allows /statutesrules/). The site answered the 2026-12 research only
through a US VPN; without one these tests fail with a SourceError (timeout), which is a limit, not a module bug.
Phrases come from pages read on 2026-12-03 (the saved raw pages of the research). Memory-sourced or UNVERIFIED
assertions, never seen on the site: that 18-4001's wording is unchanged (it was read on 2026-12-03; an amendment by the
Legislature would change the phrase, so the runner updates it), that /Title18/T18CH999/ is a 404 with the trailing
slash. NOT OBSERVED: the 404 for the trailing-slash form these two missing tests request was never seen (the research saw
it only on the form without the slash); the tests test_missing_section and test_missing_chapter rest on that guess and a
failure there may be the guess, not the module. Also unverified: that 18-4008 is still absent from chapter 40 (it was absent on 2026-12-03), and that "Chapter 40 HOMICIDE" is still listed
in Title 18.
"""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_law import idaho

_http.set_min_interval(idaho.HOST, idaho.MIN_INTERVAL[idaho.HOST])


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time just before sending, URL, status) to show the spacing. Never prints a
    header, a body or a key."""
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
    p = await idaho.get_legislation_provision("18/40", "18-4001")
    assert p.provision == "18-4001" and p.law_id == "18/40"
    assert p.url == "https://legislature.idaho.gov/statutesrules/idstat/Title18/T18CH40/SECT18-4001/"
    assert p.text.startswith("**18-4001 Murder defined.**")
    assert "Murder is the unlawful killing of a human being" in p.text
    assert "malice aforethought" in p.text
    assert "added 1972" not in p.text and "pecnv" not in p.text and "History" not in p.text
    assert "LEXIS Publishing" in p.note and "current through the 2026 Legislative Session" in p.note
    assert idaho.SOURCE.official is False


async def test_provision_letter_suffix():
    p = await idaho.get_legislation_provision("18/40", "18-4004A")
    assert p.provision == "18-4004A" and p.text.startswith("**18-4004A Notice of intent to seek death penalty.**")
    assert "\n\n(2) " in p.text


async def test_chapter_toc():
    t = await idaho.get_legislation_toc("18/40")
    assert t.id == "18/40" and t.title == "Idaho Code, Title 18 Crimes And Punishments, Chapter 40 Homicide"
    provs = [e.provision for e in t.entries]
    assert provs[:5] == ["18-4001", "18-4002", "18-4003", "18-4004", "18-4004A"]
    assert "18-4008" not in provs and "18-4009" in provs
    assert t.entries[0].title == "18-4001 MURDER DEFINED."


async def test_title_toc():
    t = await idaho.get_legislation_toc("18")
    titles = [e.title for e in t.entries]
    assert "Chapter 40 HOMICIDE (id 18/40)" in titles
    assert any(x.startswith("Chapter 12 BILLIARD, POOL AND CARD ROOMS") and "[REPEALED]" in x and "(id" not in x
               for x in titles)


async def test_missing_section():
    with pytest.raises(NotFound):
        await idaho.get_legislation_provision("18/40", "18-4008")


async def test_missing_chapter():
    with pytest.raises(NotFound):
        await idaho.get_legislation_toc("18/999")
