import asyncio
from types import SimpleNamespace

import pytest

from world_legal_mcp.base import SourceError
from world_legal_mcp.jurisdictions import mz

TURNSTILE = ('<html><head><title>Security Check - RynGuard</title></head><body>'
             '<div class="cf-turnstile" data-sitekey="x"></div>Verifying you are human</body></html>')


@pytest.fixture(autouse=True)
def _blocked(monkeypatch):
    mz._cache.clear()

    async def get(url, **kw):
        if mz.TS_HOST in url:
            return SimpleNamespace(status_code=200, text=TURNSTILE, content=TURNSTILE.encode(), headers={})
        raise AssertionError(f"unexpected request {url}")
    monkeypatch.setattr(mz._http, "get", get)
    yield
    mz._cache.clear()


def test_ts_search_says_bot_check():
    with pytest.raises(SourceError) as e:
        asyncio.run(mz.Mozambique().search_caselaw("arrendamento", limit=5, page=1, filters={"court": "ts"}))
    msg = str(e.value)
    assert "2026-12-03" in msg and "bot check" in msg and "ts.gov.mz" in msg and "Supreme Court" in msg


def test_ts_decision_says_bot_check():
    with pytest.raises(SourceError) as e:
        asyncio.run(mz.Mozambique().get_decision("2024/01/Processo-2"))
    assert "bot check" in str(e.value) and "2026-12-03" in str(e.value)


def test_mixed_search_keeps_cc_hits_and_notes_block(monkeypatch):
    hit = mz.DecisionHit(id="slug", title="CC", court=mz.CC_NAME, date="2024-01-01")

    async def feed(q, n):
        return [hit]
    monkeypatch.setattr(mz, "_cc_feed", feed)
    r = asyncio.run(mz.Mozambique().search_caselaw("arrendamento", limit=5, page=1, filters={}))
    assert [h.id for h in r.items] == ["slug"]
    assert "bot check" in r.note and "2026-12-03" in r.note and "Supreme Court" in r.note


def test_docstring_not_stale():
    assert "verified 2026-11-06" not in mz.__doc__ and "RynGuard" in mz.__doc__


def _redirect_mock(monkeypatch, first_status=302, location="https://d6.rynshield.com/challenge?x=1"):
    calls = []

    async def get(url, **kw):
        calls.append((url, kw.get("follow_redirects")))
        if url.endswith("/acordaos-do-tribunal-supremo/"):
            return SimpleNamespace(status_code=first_status, text="", content=b"",
                                   headers={"location": location})
        if url.endswith("/acordaos-ok/"):
            return SimpleNamespace(status_code=200, text="<html>ok</html>", content=b"", headers={})
        if "rynshield" in url:
            return SimpleNamespace(status_code=200, text=TURNSTILE, content=b"", headers={})
        raise AssertionError(f"unexpected request {url}")
    monkeypatch.setattr(mz._http, "get", get)
    return calls


def test_cross_host_redirect_is_bot_check_and_not_followed(monkeypatch):
    calls = _redirect_mock(monkeypatch)
    with pytest.raises(SourceError) as e:
        asyncio.run(mz.Mozambique().search_caselaw("x", limit=5, page=1, filters={"court": "ts"}))
    assert "bot check" in str(e.value) and "2026-12-03" in str(e.value)
    assert [u for u, _ in calls] == [mz.TS + "/acordaos-do-tribunal-supremo/"]
    assert all(f is False for _, f in calls)          # the redirect is never followed by _http


def test_same_host_redirect_still_followed(monkeypatch):
    calls = _redirect_mock(monkeypatch, 301, "/acordaos-ok/")
    html = asyncio.run(mz._get_html(mz.TS + "/acordaos-do-tribunal-supremo/", "TS"))
    assert html == "<html>ok</html>"
    assert [u for u, _ in calls] == [mz.TS + "/acordaos-do-tribunal-supremo/", mz.TS + "/acordaos-ok/"]


def test_ts_source_carries_bot_check_warning():
    ts, cc = mz.Mozambique.sources
    assert ts.warning == mz.BOT_CHECK
    assert not cc.warning
