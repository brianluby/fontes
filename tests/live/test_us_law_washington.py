"""Live checks of us_law/washington.py against the Legislature's file server (6 requests to lawfilesext.leg.wa.gov;
run only this file). No key is needed.

Every call costs three requests, because nothing is cached and the folder names are read from the directory
listings (the root listing, the title listing, then the page): test_section 3 (9A.36.031) and
test_missing_section 3 (9A.36.999, a real HTTP 404 on the section file). The tables of contents (3 requests each)
are covered offline against the real pages saved on 2026-12-02. Spacing is the module's MIN_INTERVAL (2 s; the
server's robots.txt is a 404). Phrases come from the pages saved on 2026-12-02; if the Code Reviser amends the
section a phrase may need updating.
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_law import washington as wa

_http.set_min_interval(wa.HOST, wa.MIN_INTERVAL[wa.HOST])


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
    p = await wa.get_legislation_provision("9A.36", "Wash. Rev. Code 9A.36.031(1)(a)")
    assert p.provision == "9A.36.031" and p.url.startswith("https://lawfilesext.leg.wa.gov/Law/RCW/")
    assert p.text.startswith("**RCW 9A.36.031. Assault in the third degree.**")
    assert "A person is guilty of assault in the third degree" in p.text and "**History:**" in p.text
    assert "claims copyright for both codes" in p.note and "once a year, usually by October 1" in p.note
    assert p.as_of == ""


async def test_missing_section():
    with pytest.raises(NotFound):
        await wa.get_legislation_provision("9A.36", "9A.36.999")
