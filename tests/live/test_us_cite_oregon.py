"""Live check of an Oregon citation through the state search (run only this file, one process). At most 2 requests to
www.oregonlegislature.gov (chapter 163, once; the module caches it for 10 minutes) plus whatever the record lookup of
Lexifina does (one call per second, set by lexifina.py). Oregon answers live first: the hit id is us-live/oregon/163."""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.us_law import oregon

_http.set_min_interval(oregon.HOST, oregon.MIN_INTERVAL[oregon.HOST])

from datetime import datetime, timezone

import httpx
import pytest


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time just before it is sent, URL, status). Never a header, body or key."""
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


async def test_ors_citation_is_answered_live_and_unofficial():
    r = await U.UnitedStatesStates().search_legislation("ORS 163.005", limit=5, page=1, filters={"state": "OR"})
    assert r.items and r.items[0].id == "us-live/oregon/163" and r.items[0].snippet == "provision: 163.005"
    assert r.items[0].type == "unofficial, live"
    p = await U.UnitedStatesStates().get_legislation_provision("us-live/oregon/163", "163.005")
    assert p.text.startswith("**163.005 Criminal homicide.**") and "not the official text of Oregon law" in p.note
