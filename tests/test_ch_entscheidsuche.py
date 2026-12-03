"""Offline tests for the Swiss Federal Supreme Court copy at entscheidsuche.ch (unofficial).
Fixtures in tests/fixtures/ch were recorded live on 2026-12-03: _search.php answers for
'Mietzinsherabsetzung' (CH_BGer, 2011-2012) and for the freshness aggregation, and the .json/.html
files of decision CH_BGer_004_4A-739-2011_2012-04-03."""
import json
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.models import Decision, Results
from world_legal_mcp.jurisdictions import ch

FIX = Path(__file__).parent / "fixtures" / "ch"
DOC = "CH_BGer_004_4A-739-2011_2012-04-03"


class Mock:
    def __init__(self):
        self.calls: list[httpx.Request] = []

    def __call__(self, req: httpx.Request) -> httpx.Response:
        self.calls.append(req)
        if req.url.path == "/_search.php":
            body = json.loads(req.content)
            name = "es_fresh.json" if body.get("size") == 0 else "es_search.json"
            return httpx.Response(200, content=(FIX / name).read_bytes())
        if req.url.path == f"/docs/CH_BGer/{DOC}.json":
            return httpx.Response(200, content=(FIX / "es_decision.json").read_bytes())
        if req.url.path == f"/docs/CH_BGer/{DOC}.html":
            return httpx.Response(200, content=(FIX / "es_decision.html").read_bytes())
        return httpx.Response(404)


@pytest.fixture
def es(monkeypatch):
    mock = Mock()
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(mock)))
    monkeypatch.setattr(_http, "_intervals", {})
    monkeypatch.setattr(ch, "_fresh", {})
    return mock


async def _search(**filters):
    return await ch.Switzerland().search_caselaw(
        "Mietzinsherabsetzung", limit=3, page=1, filters={"collection": "entscheidsuche", **filters})


async def test_search_hits_and_unofficial_note(es):
    r = await _search(date_from="2011", date_to="2012-12-31")
    assert r.total == 6 and len(r.items) == 3
    h = r.items[0]
    assert h.id == DOC and h.case_number == "4A_739/2011" and h.date == "2012-04-03"
    assert h.court == "Bundesgericht I. Zivilrechtliche Abteilung"
    assert "<em>" not in h.snippet and "Mietzinsherabsetzung" in h.snippet
    assert h.url.startswith("https://entscheidsuche.ch/docs/CH_BGer/")
    assert "UNOFFICIAL" in r.note and "entscheidsuche.ch" in r.note
    assert "2026-11-23" in r.note and "2026-12-02" in r.note  # freshness read live


async def test_search_request_shape(es):
    await _search(date_from="2011", date_to="2012-12-31")
    sent = [json.loads(c.content) for c in es.calls if c.url.path == "/_search.php"]
    q = next(b for b in sent if b.get("size") != 0)
    assert q["size"] == 3 and q["from"] == 0
    assert {"term": {"hierarchy": "CH_BGer"}} in q["query"]["bool"]["filter"]
    rng = next(f for f in q["query"]["bool"]["filter"] if "range" in f)["range"]["date"]
    assert rng == {"gte": "2011-01-01", "lte": "2012-12-31"}
    assert "attachment.content" not in json.dumps(q.get("_source", {}).get("includes", []))
    assert len(sent) == 2  # one search + one freshness read


async def test_freshness_cached_per_process(es):
    await _search()
    await _search()
    assert sum(1 for c in es.calls if json.loads(c.content).get("size") == 0) == 1


async def test_get_decision_roundtrip(es):
    d = await ch.Switzerland().get_decision(DOC)
    assert d.id == DOC and d.case_number == "4A_739/2011" and d.date == "2012-04-03"
    assert d.url.startswith("https://entscheidsuche.ch/docs/CH_BGer/") and d.url.endswith(f"{DOC}.html")
    assert d.metadata["Official URL at the court"] == "http://relevancy.bger.ch/cgi-bin/JumpCGI?id=03.04.2012_4A_739/2011"
    assert "Hinterlegung" in d.text and "<div" not in d.text
    assert "UNOFFICIAL" in d.note and "entscheidsuche.ch" in d.note and "2026-11-23" in d.note
    assert d.metadata["Copy at entscheidsuche.ch"].endswith(f"{DOC}.html")


async def test_get_decision_unknown_is_not_found(es):
    with pytest.raises(NotFound):
        await ch.Switzerland().get_decision("CH_BGer_004_4A-1-1999_1999-01-01")


async def test_unknown_collection_lists_entscheidsuche():
    with pytest.raises(BadRequest) as e:
        await ch.Switzerland().search_caselaw("x", limit=3, page=1, filters={"collection": "zzz"})
    assert "entscheidsuche" in str(e.value)


def test_source_declared_unofficial():
    src = [s for s in ch.Switzerland.sources if "entscheidsuche" in s.name.lower()]
    assert len(src) == 1 and src[0].official is False and src[0].covers == ("caselaw",)
    assert src[0].documented_api == "https://entscheidsuche.ch/pdf/EntscheidsucheAPI.pdf"
    assert "be kind to our server" in src[0].licence
    assert ch.Switzerland.min_interval["entscheidsuche.ch"] >= 2.0


# ---- banner only on entscheidsuche answers; automatic fallback when bger.ch bot-checks ---- #
from world_legal_mcp import render, server  # noqa: E402

BOT = "<html><script src='/_Incapsula_Resource?x=1'></script></html>"
BANNER = "Unofficial source"


class BotMock(Mock):
    """bger.ch answers with the bot-check page; entscheidsuche answers as recorded."""
    def __call__(self, req):
        if req.url.host == "search.bger.ch":
            self.calls.append(req)
            return httpx.Response(200, text=BOT)
        return super().__call__(req)


@pytest.fixture
def bot(monkeypatch):
    mock = BotMock()
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(mock)))
    monkeypatch.setattr(_http, "_intervals", {})
    monkeypatch.setattr(ch, "_fresh", {})
    return mock


def _banner(j, method, args, rec, shown):
    return BANNER in "\n".join(render._warnings(server._scoped(j, method, args, rec), "caselaw"))


def test_banner_all_sources_unscoped_is_the_bug():
    assert BANNER in "\n".join(render._warnings(ch.Switzerland(), "caselaw"))


async def test_banner_on_entscheidsuche_search_only(es):
    j = ch.Switzerland()
    r = await _search()
    assert _banner(j, "search_caselaw", ("x", {}), r, None)


async def test_no_banner_on_official_results():
    j = ch.Switzerland()
    official = Results(items=[], total=0, note="Decisions are anonymised and in the language of the case (DE/FR/IT).")
    assert not _banner(j, "search_caselaw", ("x", {}), official, None)
    d = Decision(id="aza://03-04-2012-4A_739-2011", title="t", text="x", url="u", court="c",
                 date="2012-04-03", case_number="4A_739/2011")
    assert not _banner(j, "get_decision", ("aza://03-04-2012-4A_739-2011",), d, None)


async def test_banner_on_entscheidsuche_decision(es):
    d = await ch.Switzerland().get_decision(DOC)
    assert _banner(ch.Switzerland(), "get_decision", (DOC,), d, None)


async def test_search_falls_back_when_bger_bot_checks(bot):
    r = await ch.Switzerland().search_caselaw("Mietzinsherabsetzung", limit=3, page=1, filters={})
    assert r.items and r.items[0].id == DOC
    assert "bot check" in r.note and "bger.ch" in r.note and "UNOFFICIAL" in r.note
    assert "2026-11-23" in r.note
    assert _banner(ch.Switzerland(), "search_caselaw", ("x", {}), r, None)


async def test_bge_collection_also_falls_back(bot):
    r = await ch.Switzerland().search_caselaw("Mietzinsherabsetzung", limit=3, page=1,
                                              filters={"collection": "bge"})
    assert r.items and "bot check" in r.note and "UNOFFICIAL" in r.note


async def test_get_decision_by_case_number_falls_back(bot):
    d = await ch.Switzerland().get_decision("4A_739/2011")
    assert d.id == DOC and "bot check" in d.note and "UNOFFICIAL" in d.note
    assert _banner(ch.Switzerland(), "get_decision", ("4A_739/2011",), d, None)


async def test_get_decision_aza_id_falls_back(bot):
    d = await ch.Switzerland().get_decision("aza://03-04-2012-4A_739-2011")
    assert d.id == DOC and "bot check" in d.note and "UNOFFICIAL" in d.note


async def test_aza_fallback_without_copy_reports_both(bot):
    with pytest.raises(SourceError) as e:
        await ch.Switzerland().get_decision("aza://01-01-2012-4A_1-2011")
    assert "bot check" in str(e.value)


async def test_other_bger_errors_do_not_fall_back(monkeypatch):
    mock = lambda req: httpx.Response(500)  # noqa: E731
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(mock)))
    monkeypatch.setattr(_http, "_intervals", {})
    with pytest.raises(SourceError):
        await ch.Switzerland().search_caselaw("x", limit=3, page=1, filters={})


# ---- BGE (leading cases): entscheidsuche.ch scraper CH_BGE as fallback when bger.ch bot-checks ---- #
# Fixtures es_bge_* recorded live 2026-12-03: record of BGE 150 III 71 (id CH_BGE_005_BGE-150-III-71_2024),
# three CH_BGE_004 hits, and the CH_BGE freshness aggregation.
BGE_DOC = "CH_BGE_005_BGE-150-III-71_2024"


class BgeBotMock(BotMock):
    def __call__(self, req):
        if req.url.host == "search.bger.ch":
            return super().__call__(req)
        self.calls.append(req)
        if req.url.path == "/_search.php":
            body = json.loads(req.content)
            if "CH_BGE" not in json.dumps(body):
                return httpx.Response(200, content=(FIX / "es_search.json").read_bytes())
            if body.get("size") == 0:
                return httpx.Response(200, content=(FIX / "es_bge_fresh.json").read_bytes())
            if "BGE 150 III 71" in json.dumps(body):
                return httpx.Response(200, content=(FIX / "es_bge_ref.json").read_bytes())
            if "BGE 1 I 1" in json.dumps(body):
                return httpx.Response(200, content=b'{"hits":{"total":{"value":0,"relation":"eq"},"hits":[]}}')
            return httpx.Response(200, content=(FIX / "es_bge_search.json").read_bytes())
        if req.url.path == f"/docs/CH_BGE/{BGE_DOC}.json":
            return httpx.Response(200, content=(FIX / "es_bge_decision.json").read_bytes())
        if req.url.path == f"/docs/CH_BGE/{BGE_DOC}.html":
            return httpx.Response(200, content=(FIX / "es_bge_decision.html").read_bytes())
        return httpx.Response(404)


@pytest.fixture
def bgebot(monkeypatch):
    mock = BgeBotMock()
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(mock)))
    monkeypatch.setattr(_http, "_intervals", {})
    monkeypatch.setattr(ch, "_fresh", {})
    return mock


async def test_bge_citation_falls_back_to_entscheidsuche(bgebot):
    d = await ch.Switzerland().get_decision("BGE 150 III 71")
    assert d.id == BGE_DOC and d.case_number == "BGE 150 III 71" and d.date == "2024-01-01"
    assert "Mietzinsanpassungen" in d.text and "<div" not in d.text
    assert d.url == f"https://entscheidsuche.ch/docs/CH_BGE/{BGE_DOC}.html"
    assert "bot check" in d.note and "UNOFFICIAL" in d.note and "entscheidsuche.ch" in d.note
    assert "scraper CH_BGE" in d.note and "2026-11-12" in d.note and "2026-11-27" in d.note
    assert "highlight_docid=atf" in d.metadata["Official page at bger.ch (not reachable when checked)"]
    assert _banner(ch.Switzerland(), "get_decision", ("BGE 150 III 71",), d, None)


async def test_bge_lookup_uses_the_reference_field(bgebot):
    await ch.Switzerland().get_decision("ATF 150 III 71")  # same citation, other language prefix
    q = next(json.loads(c.content) for c in bgebot.calls
             if c.url.path == "/_search.php" and json.loads(c.content).get("size") != 0)
    flt = q["query"]["bool"]["filter"]
    assert {"term": {"hierarchy": "CH_BGE"}} in flt and {"term": {"reference": "BGE 150 III 71"}} in flt


async def test_bge_id_from_search_reads_back(bgebot):
    d = await ch.Switzerland().get_decision(BGE_DOC)
    assert d.id == BGE_DOC and "UNOFFICIAL" in d.note


async def test_bge_collection_search_falls_back_to_bge_scraper(bgebot):
    r = await ch.Switzerland().search_caselaw("Tierarten", limit=3, page=1, filters={"collection": "bge"})
    assert [h.id for h in r.items][0] == "CH_BGE_004_BGE-152-II-124_2026"
    assert r.items[0].title == "BGE 152 II 124" and r.items[0].case_number == "BGE 152 II 124"
    assert r.items[0].url.startswith("https://entscheidsuche.ch/docs/CH_BGE/")
    assert "bot check" in r.note and "UNOFFICIAL" in r.note and "scraper CH_BGE" in r.note
    assert "2026-11-27" in r.note and "year" in r.note  # decision dates are year-only there
    sent = [json.loads(c.content) for c in bgebot.calls if c.url.path == "/_search.php"]
    assert {"term": {"hierarchy": "CH_BGE"}} in next(b for b in sent if b.get("size") != 0)["query"]["bool"]["filter"]
    assert _banner(ch.Switzerland(), "search_caselaw", ("x", {}), r, None)


async def test_bge_search_hit_id_is_readable(bgebot):
    r = await ch.Switzerland().search_caselaw("Tierarten", limit=3, page=1, filters={"collection": "bge"})
    assert ch._ES_ID_RE.match(r.items[0].id)


async def test_bge_without_copy_says_so_and_points_to_case_number(bgebot):
    with pytest.raises(SourceError) as e:
        await ch.Switzerland().get_decision("BGE 1 I 1")
    msg = str(e.value)
    assert "bot check" in msg and "entscheidsuche.ch" in msg and "BGE 1 I 1" in msg
    assert "case number" in msg and "4A_739/2011" in msg


async def test_bge_freshness_cached_per_scraper(bgebot):
    await ch.Switzerland().search_caselaw("Tierarten", limit=3, page=1, filters={"collection": "bge"})
    await ch.Switzerland().search_caselaw("Tierarten", limit=3, page=1, filters={"collection": "bge"})
    assert sum(1 for c in bgebot.calls if c.url.path == "/_search.php"
               and json.loads(c.content).get("size") == 0) == 1


def _unofficial(text):
    return text.lower().count("unofficial")


async def test_fallback_says_unofficial_once_in_the_note_and_labels_the_court_link(bot):
    j = ch.Switzerland()
    for d in (await j.get_decision("4A_739/2011"), await j.get_decision("aza://03-04-2012-4A_739-2011")):
        assert _unofficial(d.note) == 1
        assert "Official page at bger.ch (not reachable when checked)" in d.metadata
        assert "Official URL at the court" not in d.metadata
    r = await j.search_caselaw("Mietzinsherabsetzung", limit=3, page=1, filters={})
    assert _unofficial(r.note) == 1


async def test_direct_entscheidsuche_read_keeps_the_normal_court_link_label(es):
    d = await ch.Switzerland().get_decision(DOC)
    assert "Official URL at the court" in d.metadata
    assert "Official page at bger.ch (not reachable when checked)" not in d.metadata
