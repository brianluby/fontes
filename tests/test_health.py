"""Offline tests for the health logic: robots.txt evaluation, bot walls, status, diff, notices."""
import json

from world_legal_mcp import health, registry, server
from world_legal_mcp.base import Source

ROBOTS = """
User-agent: GPTBot
User-agent: ClaudeBot
Disallow: /

User-agent: *
Crawl-delay: 5
Disallow: /search
Allow: /search/public$
Disallow: /*.pdf$
"""


def test_robots_star_rules_bind_named_ai_bots_do_not():
    assert health.robots_allows(ROBOTS, "https://x.example/laws/1")
    assert not health.robots_allows(ROBOTS, "https://x.example/search?q=a")
    assert health.robots_allows(ROBOTS, "https://x.example/search/public")      # longer Allow wins
    assert not health.robots_allows(ROBOTS, "https://x.example/a/b.pdf")
    assert health.robots_allows(ROBOTS, "https://x.example/a/b.pdf?x=1")       # $ anchors the end


def test_robots_fontes_group_replaces_star():
    txt = "User-agent: *\nDisallow: /\n\nUser-agent: Fontes\nDisallow: /private\n"
    assert health.robots_allows(txt, "https://x.example/laws")
    assert not health.robots_allows(txt, "https://x.example/private/1")
    assert not health.robots_allows("User-agent: *\nDisallow: /\n", "https://x.example/")
    assert health.robots_allows("User-agent: *\nDisallow:\n", "https://x.example/")
    assert health.robots_allows("", "https://x.example/anything")


def test_bot_wall():
    assert health.bot_wall(403, {"cf-mitigated": "challenge"}, "") == "cloudflare challenge"
    assert health.bot_wall(403, {}, "<html><title>Just a moment...</title>") == "cloudflare challenge"
    assert health.bot_wall(200, {}, "<p>Request unsuccessful. Incapsula incident ID</p>") == "imperva/incapsula"
    assert health.bot_wall(404, {}, "captcha") == ""
    assert health.bot_wall(200, {}, "<form>captcha</form>" + "x" * 20000) == ""   # a big real page


def _c(kind, method="search_caselaw", latency=1.0, detail="d"):
    return {"method": method, "kind": kind, "detail": detail, "latency": latency}


OK_REACH = {"status": 200, "latency": 0.5, "error": "", "wall": ""}


def test_classify():
    cl = health.classify
    assert cl(reach=OK_REACH, calls=[_c("ok"), _c("ok", "get_decision")])[0] == "ok"
    assert cl(reach=OK_REACH, calls=[_c("error")])[0] == "down"
    assert cl(reach=OK_REACH, calls=[_c("empty")])[0] == "degraded"
    assert cl(reach=OK_REACH, calls=[_c("ok"), _c("error", "get_decision")]) [0] == "degraded"
    assert cl(reach=OK_REACH, calls=[_c("ok", latency=45)])[1].startswith("slow")
    assert cl(reach=OK_REACH, calls=[_c("blocked")])[0] == "blocked"
    walled = dict(OK_REACH, status=403, wall="captcha")
    assert cl(reach=walled, calls=[])[0] == "blocked"
    assert cl(reach=walled, calls=[_c("ok")])[0] == "degraded"    # API still works
    assert cl(reach={"status": None, "error": "timeout"}, calls=[])[0] == "down"
    assert cl(reach=OK_REACH, calls=[])[0] == "ok"


def _report(when, *rows):
    return {"checked_at": when, "fontes_version": "t", "results": [
        {"jurisdiction": c, "source": s, "status": st, "detail": d, "checked_at": when}
        for c, s, st, d in rows]}


def test_diff_and_since():
    old = health.carry_since(None, _report("2026-11-01T00:00:00", ("nl", "A", "ok", ""),
                                           ("tr", "B", "down", "x"), ("at", "C", "down", "y")))
    new = health.carry_since(old, _report("2026-11-02T00:00:00", ("nl", "A", "down", "timeout"),
                                          ("tr", "B", "ok", ""), ("at", "C", "down", "y")))
    d = health.diff(old, new)
    assert [r["jurisdiction"] for r in d["newly_broken"]] == ["nl"]
    assert [r["jurisdiction"] for r in d["recovered"]] == ["tr"]
    since = {r["jurisdiction"]: r["since"] for r in new["results"]}
    assert since == {"nl": "2026-11-02T00:00:00", "tr": "2026-11-02T00:00:00", "at": "2026-11-01T00:00:00"}
    assert "nl | A: ok -> down" in health.diff_text(d)
    assert "| at | C | down | 2026-11-01 |" in health.markdown(new)


def test_still_broken_needs_two_runs():
    d1 = _report("2026-11-01T00:00:00", ("nl", "A", "ok", ""), ("tr", "B", "ok", ""), ("at", "C", "down", "y"))
    d2 = _report("2026-11-02T00:00:00", ("nl", "A", "down", "x"), ("tr", "B", "down", "x"), ("at", "C", "down", "y"))
    d3 = _report("2026-11-03T00:00:00", ("nl", "A", "blocked", "z"), ("tr", "B", "ok", ""), ("at", "C", "down", "y"))
    assert health.still_broken(d1, d1, d2) == []          # down one day only: no alert yet
    alert = health.still_broken(d1, d2, d3)
    assert [(r["jurisdiction"], r["was"], r["now"]) for r in alert] == [("nl", "ok", "blocked")]


async def test_list_jurisdictions_shows_known_down(tmp_path, monkeypatch):
    registry.discover()
    j = registry.get("gb")
    rep = _report("2026-11-09T06:00:00", ("gb", j.sources[0].name, "down", "timeout"),
                  ("gb", j.sources[-1].name, "blocked", "robots.txt disallows https://x/"))
    p = tmp_path / "h.json"
    p.write_text(json.dumps(health.carry_since(None, rep)))
    monkeypatch.setenv("WLM_HEALTH", str(p))
    monkeypatch.setattr(health, "_loaded", (0.0, {}))
    out = await server.list_jurisdictions("gb")
    assert "health check: down since 2026-11-09" in out
    assert "health check: blocked" not in out                 # a bot wall is shown only to the maintainer
    monkeypatch.delenv("WLM_HEALTH")
    monkeypatch.setattr(health, "_loaded", (0.0, {}))
    assert "health check" not in await server.list_jurisdictions("gb")


def test_source_probe_field_is_optional_and_hashable():
    s = Source("X", "https://x.example", covers=("caselaw",), probe={"caselaw_query": "a"})
    assert s.probe["caselaw_query"] == "a" and Source("Y", "https://y").probe == {}
    hash(s)


def test_nl_legislation_marks_documented_api():
    from world_legal_mcp.jurisdictions.nl import Netherlands
    src = {s.name.split()[0]: s for s in Netherlands.sources}
    assert src["wetten.overheid.nl"].documented_api.startswith("https://data.overheid.nl/")
    assert src["rechtspraak.nl"].documented_api == ""
    assert Source("Y", "https://y").documented_api == ""


def test_classify_answered_counts_api_host_status_as_reachable():
    cl = health.classify
    for st in (401, 403, 404):
        r = {"status": st, "error": "", "wall": "", "latency": 0.3}
        assert cl(reach=r, calls=[])[0] == "down"                      # default unchanged
        assert cl(reach=r, calls=[], answered=True)[0] == "ok"
    walled = {"status": 403, "error": "", "wall": "cloudflare challenge", "latency": 0.3}
    assert cl(reach=walled, calls=[], answered=True)[0] == "blocked"
    assert cl(reach={"status": 502, "error": "", "wall": ""}, calls=[], answered=True)[0] == "down"
    assert cl(reach={"status": None, "error": "ConnectError"}, calls=[], answered=True)[0] == "down"


def _health_script():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("health_script", Path(__file__).parents[1] / "scripts" / "health.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


async def _check_with(monkeypatch, source, status):
    hs = _health_script()
    reached, robots = [], []

    async def fake_reach(url):
        reached.append(url)
        return {"status": status, "latency": 0.1, "error": "", "wall": ""}

    async def fake_robots(urls):
        robots.append(list(urls))
        return [], []

    monkeypatch.setattr(hs, "reach", fake_reach)
    monkeypatch.setattr(hs, "robots_check", fake_robots)

    async def no_probe(*a, **k):
        return [], []

    monkeypatch.setattr(hs, "probe", no_probe)
    j = type("J", (), {"code": "zz", "sources": (source,), "samples": {}})()
    row = await hs.check_source(j, source, "now")
    return row, reached, robots


async def test_reach_override_used_for_probe_and_robots(monkeypatch):
    s = Source("X API", "https://www.x.example", covers=("caselaw",), probe={"reach": "https://api.x.example/"})
    row, reached, robots = await _check_with(monkeypatch, s, 401)
    assert reached == ["https://api.x.example/"] and robots[0] == ["https://api.x.example/"]
    assert row["status"] == "ok" and row["http_status"] == 401 and row["probe"] == "url"


async def test_reach_default_unchanged(monkeypatch):
    s = Source("X", "https://www.x.example", covers=("caselaw",))
    row, reached, robots = await _check_with(monkeypatch, s, 401)
    assert reached == ["https://www.x.example"] and robots[0] == ["https://www.x.example"]
    assert row["status"] == "down"


def test_fr_sources_probe_the_piste_host_keyless():
    from world_legal_mcp.jurisdictions.fr import France
    for s in France.sources:
        if "PISTE" in s.name:
            assert s.probe == {"reach": "https://api.piste.gouv.fr/"}


async def test_robots_disallow_is_information_not_blocked(monkeypatch):
    hs = _health_script()

    async def fake_reach(url):
        return {"status": 200, "latency": 0.1, "error": "", "wall": ""}

    async def fake_robots(urls):
        return list(urls), []

    async def one_probe(*a, **k):
        return [{"method": "search_caselaw", "kind": "ok", "detail": "d", "latency": 0.1,
                 "urls": ["https://x.example/api"]}], []

    monkeypatch.setattr(hs, "reach", fake_reach)
    monkeypatch.setattr(hs, "robots_check", fake_robots)
    monkeypatch.setattr(hs, "probe", one_probe)
    s = Source("X", "https://x.example", covers=("caselaw",), probe={"caselaw_query": "a"})
    j = type("J", (), {"code": "zz", "sources": (s,), "samples": {}})()
    row = await hs.check_source(j, s, "now")
    assert row["status"] == "ok"
    assert "robots.txt: disallows https://x.example (information; not applied)" in row["detail"]
    assert row["http_status"] == 200            # the landing URL is fetched although robots.txt disallows it
