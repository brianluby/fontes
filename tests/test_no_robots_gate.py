"""Fontes does not treat robots.txt as a bar: no adapter fetches robots.txt to refuse a request
(written terms, rate limits, the honest User-Agent and bot checks still bind)."""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.jurisdictions import ee, hr


class _R:
    def __init__(self, status=200, content=b"", headers=None, text=""):
        self.status_code, self.content, self.headers, self.text = status, content, headers or {}, text

    def json(self):
        raise ValueError


def test_no_robots_helpers_left():
    assert not hasattr(ee, "_robots_blocked") and not hasattr(hr, "_allowed")


async def test_ee_act_is_fetched_without_reading_robots(monkeypatch):
    seen = []

    async def get(url, **kw):
        seen.append(url)
        return _R(404)

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(ee, "_laws", {})
    with pytest.raises(NotFound):
        await ee._law("120062026018")
    assert seen and not any("robots.txt" in u for u in seen)


async def test_hr_act_is_fetched_without_reading_robots(monkeypatch):
    seen = []

    async def get(url, **kw):
        seen.append(url)
        if "robots.txt" in url or "/clanci/" in url:
            return _R(404)
        return _R(302, headers={"location": "/clanci/sluzbeni/2005_03_35_707.html"})

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(hr, "_docs", {})
    with pytest.raises(NotFound):
        await hr.Croatia()._doc("2005/35/707")
    assert any("/clanci/sluzbeni/" in u for u in seen) and not any("robots.txt" in u for u in seen)


def test_mauritius_supreme_court_site_is_not_gated_by_robots():
    from world_legal_mcp.base import blocked_sources
    from world_legal_mcp.jurisdictions import mu
    j = mu.Mauritius()
    assert not any(s.needs_permission for s in j.sources)
    assert not hasattr(mu, "GATED")
    for m in ("search_caselaw", "get_decision", "search_legislation", "get_legislation_text"):
        assert blocked_sources(j, m) == []
