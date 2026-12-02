"""A word query for Washington (the live court list matches names and dockets only): the live answer is returned
and Lexifina's record of older decisions is searched too. Offline: both sources are faked."""
import pytest

from world_legal_mcp.base import SourceError
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import DecisionHit, Results
from world_legal_mcp.us_courts import washington

J = U.UnitedStatesStates()


class FakeRec:
    SOURCE = U.us_courts.LEXIFINA_STATE.SOURCE
    calls = []
    result = None

    @classmethod
    async def search_caselaw(cls, query, *, limit, page, filters):
        cls.calls.append((query, filters))
        if isinstance(cls.result, Exception):
            raise cls.result
        return cls.result


def _live(items):
    async def search(query, *, limit=10, page=1, filters=None):
        return Results(items=items, total=len(items), note="Names and dockets only.", incomplete=True)
    return search


def _rec_result(n):
    items = [DecisionHit(id=f"lexifina-court/washington/main/2007/{i}-Wn2d-1", title=f"Old {i}") for i in range(n)]
    return Results(items=items, total=n or None, note="From Lexifina's record (Washington), end date 2018-03-01.")


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.delenv("WLM_LEXIFINA", raising=False)
    monkeypatch.setattr(U, "_REC", FakeRec)
    FakeRec.calls = []
    FakeRec.result = _rec_result(1)
    monkeypatch.setattr(washington, "search_caselaw", _live([DecisionHit(id="1045794", title="Bradshaw v. L&I")]))


async def _search(q="negligence", **f):
    return await J.search_caselaw(q, limit=10, page=1, filters={"state": "Washington", **f})


async def test_live_and_record_both():
    r = await _search()
    assert [h.id for h in r.items] == ["us-court/washington/1045794", "lexifina-court/washington/main/2007/0-Wn2d-1"]
    assert r.items[1].title.startswith("[Lexifina's record, not official]") and not r.items[0].title.startswith("[")
    assert FakeRec.calls == [("negligence", {"state": "washington"})]
    assert "Official court site, read live" in r.note and "not the official publisher" in r.note
    assert "end date 2018-03-01" in r.note
    assert r.total is None and r.incomplete
    assert f"{washington.SOURCE.name}: 1 matched; Lexifina's corpus: 1" in r.note
    assert r.note.startswith("INCOMPLETE: only part of each source was searched. ")   # Washington has two corpora
    assert {s.name for s in J.sources_used("search_caselaw", (), r)} == {washington.SOURCE.name, FakeRec.SOURCE.name}


async def test_decision_id_routes_to_live_source():
    names = {s.name for s in J.sources_used("get_decision", ("us-court/washington/1045794",), Results(items=[], note=""))}
    assert names == {washington.SOURCE.name}


async def test_live_empty_record_hits(monkeypatch):
    monkeypatch.setattr(washington, "search_caselaw", _live([]))
    r = await _search()
    assert [h.id.split("/")[0] for h in r.items] == ["lexifina-court"]
    assert "not the official publisher" in r.note and "Official court site, read live" in r.note


async def test_lexifina_failure_disclosed_live_kept():
    FakeRec.result = SourceError("Lexifina said 429", 429)
    r = await _search()
    assert [h.id for h in r.items] == ["us-court/washington/1045794"]
    assert "FAILED" in r.note and "Lexifina said 429" in r.note


async def test_court_filter_reaches_record_not_live(monkeypatch):
    seen = {}

    async def live(query, *, limit=10, page=1, filters=None):
        seen["filters"] = filters
        return Results(items=[], total=0, note="Names and dockets only.", incomplete=True)

    monkeypatch.setattr(washington, "search_caselaw", live)
    r = await _search(court="appellate")
    assert FakeRec.calls == [("negligence", {"state": "washington", "court": "appellate"})]
    assert "court" not in seen["filters"] and "went to Lexifina's record only" in r.note
