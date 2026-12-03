"""Live checks of us_law/illinois.py against the Illinois General Assembly's file repository (ftp.ilga.gov). Run only
this file, not while another worker holds ftp.ilga.gov, and not more than once a day.

Server hits (limit 15 per host per file), at the module's 10 s spacing (robots.txt Crawl-delay: 10), in file order:
test_provision 2 (720 ILCS 5/9-1, then the readme, which the module reads once and keeps), test_renumbered_stub 1
(5/9-3.1), test_toc 1 (the 720 ILCS 5 listing, about 112 KB), test_missing_section 1 (5/9-99), test_wrong_section_is_never_returned 1
(5/9-3.5, a different section). Total 6 when the file runs whole.
Run one test alone, the readme is not yet kept, so each test that reads a page costs one more request (the first read in
a process also reads the readme, at the 10 s spacing): test_provision 2, test_renumbered_stub 2, test_toc 2,
test_missing_section 1 (a 404 does not read the readme), test_wrong_section_is_never_returned 2.
Text phrases come from the pages saved on 2026-12-03 (9-1, 9-3.1, the 404 page, the readme, the listing); if the
General Assembly updates the copy (it says every Fall) the runner updates the phrase.
FROM MEMORY OR GUESSED, never seen in a fetched page: that 9-3.5 exists and begins "Sec. 9-3.5." (its name appears in the
saved listing and the research saw "Sec. 9-3-1.5. (Renumbered as Section 9-3.5)", but 9-3.5's own page was not read; the
assertion is only that the section returned is 9-3.5 or the call fails, never that another section comes back); that
the readme still carries the "104-854" Public Act number (a newer copy will have another one: only the date shape is
asserted); that the listing has 9-3.5 and 9-1 (both rows are in the saved listing). There is no search test: the module
has no search. The site answered 2026-12-03 only through the user's US VPN; a timeout here means "unverified", not "no".
Stop on any 403, 429 or challenge page.
"""
import re
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_law import illinois

_http.set_min_interval(illinois.HOST, illinois.MIN_INTERVAL[illinois.HOST])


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
    p = await illinois.get_legislation_provision("720 ILCS 5", "9-1")
    assert p.provision == "9-1" and p.law_id == "720 ILCS 5"
    assert p.url == "https://ftp.ilga.gov/ILCS/Ch%200720/Act%200005/072000050K9-1.html"
    assert p.text.startswith("**Sec. 9-1. First degree murder.**")
    assert "(a) A person who kills an individual without lawful justification commits first degree murder if" in p.text
    assert "(Source:" not in p.text and "(Source: P.A." in p.note
    assert re.fullmatch(r"20\d\d-\d\d-\d\d", p.as_of)
    assert "NOT in any sense the \"official\" text" in p.note and "All Rights Reserved" in p.note
    assert illinois.SOURCE.official is False


async def test_renumbered_stub():
    p = await illinois.get_legislation_provision("720 ILCS 5", "9-3.1")
    assert p.text == "**Sec. 9-3.1. (Renumbered).**" and "Renumbered by P.A. 96-710" in p.note


async def test_toc():
    t = await illinois.get_legislation_toc("720 ILCS 5")
    provs = [e.provision for e in t.entries]
    assert t.id == "720 ILCS 5" and len(provs) >= 700 and "9-1" in provs and "9-3.5" in provs
    assert provs.index("9-1") < provs.index("9-3") < provs.index("10-1")
    assert "KB" in t.note and "without captions" in t.note


async def test_missing_section():
    with pytest.raises(NotFound, match="1 January 1993"):
        await illinois.get_legislation_provision("720 ILCS 5", "9-99")


async def test_wrong_section_is_never_returned():
    p = await illinois.get_legislation_provision("720 ILCS 5", "9-3.5")
    assert p.provision == "9-3.5" and p.url.endswith("072000050K9-3.5.html")
    assert not p.text.startswith("**Sec. 9-1.") and "First degree murder" not in p.text.split("\n\n")[0]
