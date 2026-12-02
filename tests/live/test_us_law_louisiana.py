"""Live checks of us_law/louisiana.py against the Louisiana Legislature's site (9 requests to legis.la.gov; run only this
file). UNOFFICIAL source: every answer must say so.

Requests: test_provision 3 (RS 14:30), test_missing_section 2 (RS 14:999, the form GET and the POST, which answers
"The law was not found."), test_suffix_section 3 (RS 14:30.1), test_toc 1 (Laws_Toc.aspx titles). Total 9 (limit 15 per
host per file); the tests after those make no request. Spacing is the module's MIN_INTERVAL (1.0 s; only
2.6 s gaps were proved in the research; the site has no robots.txt and no Crawl-delay). Text phrases come from the page saved 2026-12-02 (RS 14:30); if the
Legislature amends the section the runner updates the phrase.
UNVERIFIED guesses, never seen on the site: test_suffix_section (that the form takes "30.1" in its section box and
that the page is RS 14:30.1; if the site refuses the form, the adapter raises SourceError and the runner decides
whether to keep suffix sections or refuse them with BadRequest). The toc phrase "Criminal Law" for TITLE 14 is verified
in the saved Laws_Toc.aspx page (toc75.html, 2026-12-02). There is no search test (the module has no search) and no
repealed-section test (none was found to read).
"""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import louisiana as la

_http.set_min_interval(la.HOST, la.MIN_INTERVAL[la.HOST])
UNOFFICIAL = "not official or authoritative per the site's own disclaimer"


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time taken just before the request is sent, after any throttle sleep, URL,
    status) to show the spacing. Never prints a header, a body, a form field or a key."""
    real = httpx.AsyncClient.send

    async def send(self, request, *a, **k):
        t = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        try:
            r = await real(self, request, *a, **k)
        except Exception as e:
            print(f"REQ {t} {request.method} {request.url} -> {type(e).__name__}")
            raise
        print(f"REQ {t} {request.method} {request.url} -> {r.status_code}")
        return r
    monkeypatch.setattr(httpx.AsyncClient, "send", send)


def test_source_is_marked_unofficial():
    assert la.SOURCE.official is False and UNOFFICIAL in la.SOURCE.warning


async def test_provision():
    p = await la.get_legislation_provision("14", "14:30")
    assert p.provision == "14:30" and p.law_id == "14" and p.url.startswith("https://legis.la.gov/Legis/Law.aspx?d=")
    assert p.text.startswith("**§30. First degree murder**")
    assert "First degree murder is the killing of a human being" in p.text
    assert "When the offender has specific intent to kill or to inflict great bodily harm" in p.text
    assert "Amended by Acts" not in p.text
    assert UNOFFICIAL in p.note and "check the official print or the Secretary of State" in p.note
    assert "Louisiana Legislature website" in p.note


async def test_missing_section():
    with pytest.raises(NotFound):
        await la.get_legislation_provision("14", "14:999")


async def test_suffix_section():
    # UNVERIFIED: that the form accepts "30.1"; the wrong section must never come back whatever happens
    p = await la.get_legislation_provision("14", "14:30.1")
    assert p.provision == "14:30.1" and p.text.startswith("**§30.1.")
    assert "First degree murder is the killing" not in p.text and UNOFFICIAL in p.note


async def test_toc():
    t = await la.get_legislation_toc("RS")
    assert t.id == "RS" and len(t.entries) >= 50
    by = {e.title for e in t.entries}
    assert "Title 1 - General Provisions" in by and "Title 14 - Criminal Law" in by
    assert all(e.provision == "" for e in t.entries)
    assert UNOFFICIAL in t.note


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "request", boom)
    with pytest.raises(BadRequest):
        await la.get_legislation_provision("14", "x")
    with pytest.raises(BadRequest, match="title 15, not title 14"):
        await la.get_legislation_provision("14", "15:30")
    with pytest.raises(BadRequest):
        await la.get_legislation_toc("14")


def test_no_search():
    assert not hasattr(la, "search_legislation")
