"""GİB özelge is on by default: Fontes does not treat robots.txt as a bar (gib.gov.tr/robots.txt says
'Disallow: /'; recorded in the source's licence). Requests are serial, >= 1 s apart."""
import asyncio

import httpx
import pytest

from world_legal_mcp import _http, registry, server
from world_legal_mcp.base import blocked_sources
from world_legal_mcp.jurisdictions import tr

ROW = {"id": 38890, "title": "Kira geliri", "ozelgeNo": "123", "ozelgeTarih": "2024-05-01T00:00:00.000Z",
       "kanunTitle": "GVK", "kanunNo": "193", "kanunId": 5, "description": "<p>metin</p>"}


@pytest.fixture
def calls(monkeypatch):
    seen = []

    def handler(req):
        seen.append(str(req.url))
        return httpx.Response(200, json={"resultContainer": {"content": [ROW], "totalElements": 1}})

    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    monkeypatch.setattr(_http, "_intervals", {})
    monkeypatch.delenv("WLM_PERMITTED", raising=False)
    return seen


def _gib():
    return next(s for s in tr.Turkey.sources if "gib.gov.tr" in s.url)


def test_gib_source_is_on_and_records_robots_as_information():
    s = _gib()
    assert not s.needs_permission
    assert blocked_sources(tr.Turkey(), "search_caselaw") == []
    assert "Disallow: /" in s.licence and "undocumented" in s.licence
    assert not hasattr(s, "robots_override") and not hasattr(tr, "GIB_NOTICE")
    assert not hasattr(tr, "_require_gib_permission")


async def test_gib_search_and_get_work_without_permission_and_carry_no_notice(calls):
    r = await tr.Turkey().search_caselaw("kira", limit=2, page=1, filters={"court": "gib_ozelge"})
    assert r.items and "robots" not in (r.note or "")
    d = await tr.Turkey().get_decision("gib:38890")
    assert d.text and "robots" not in (d.note or "")
    assert len(calls) == 2 and all("gib.gov.tr" in u for u in calls)


async def test_gib_answers_through_the_server_do_not_mention_robots(calls):
    out = await server.search_caselaw("tr", "kira", limit=2, filters={"court": "gib_ozelge"})
    assert "robots" not in out.lower()
    out = await server.get_decision("tr", "gib:38890")
    assert "robots" not in out.lower()


def test_gib_spacing_is_at_least_one_second():
    assert tr.Turkey.min_interval["gib.gov.tr"] >= 1.0


async def test_gib_requests_are_serial_and_spaced(monkeypatch):
    times, active, peak = [], [0], [0]

    async def handler(req):
        active[0] += 1
        peak[0] = max(peak[0], active[0])
        times.append(asyncio.get_event_loop().time())
        await asyncio.sleep(0.01)
        active[0] -= 1
        return httpx.Response(200, json={"resultContainer": {"content": [ROW], "totalElements": 1}})

    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    _http._last_call.pop("gib.gov.tr", None)
    registry.get("tr")                      # registry applies min_interval to _http
    monkeypatch.setitem(_http._intervals, "gib.gov.tr", 1.0)
    j = tr.Turkey()
    await asyncio.gather(*(j.get_decision("gib:38890") for _ in range(3)))
    assert peak[0] == 1
    assert all(b - a >= 0.95 for a, b in zip(times, times[1:]))
