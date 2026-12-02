"""A word query for South Dakota (live court has a listing only, like Illinois): the live listing is returned and
Lexifina's record of older decisions is searched too, in its one corpus. Offline: both sources are faked."""
import pytest

from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import DecisionHit, Results
from world_legal_mcp.us_courts import lexifina_state, south_dakota

J = U.UnitedStatesStates()


class FakeRec:
    SOURCE = U.us_courts.LEXIFINA_STATE.SOURCE
    calls = []

    @classmethod
    async def search_caselaw(cls, query, *, limit, page, filters):
        cls.calls.append((query, filters))
        items = [DecisionHit(id="lexifina-court/south-dakota/supreme-court/2007/1-SD-1", title="Old case")]
        scope = lexifina_state._scope("south-dakota", "main", {"name": ""})
        return Results(items=items, total=1, note=f"From Lexifina's record (South Dakota), end date 2018-03-01. {scope}")


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.delenv("WLM_LEXIFINA", raising=False)
    monkeypatch.setattr(U, "_REC", FakeRec)
    FakeRec.calls = []

    async def live(query, *, limit=10, page=1, filters=None):
        return Results(items=[DecisionHit(id="2026-SD-59", title="STATE v. MCFATE")], total=1,
                       note="Title match only.", incomplete=True)
    monkeypatch.setattr(south_dakota, "search_caselaw", live)


async def test_live_and_record_with_main_only_scope():
    r = await J.search_caselaw("negligence", limit=10, page=1, filters={"state": "South Dakota"})
    assert [h.id for h in r.items] == ["us-court/south-dakota/2026-SD-59",
                                       "lexifina-court/south-dakota/supreme-court/2007/1-SD-1"]
    assert r.items[1].title.startswith("[Lexifina's record, not official]") and not r.items[0].title.startswith("[")
    assert FakeRec.calls == [("negligence", {"state": "south-dakota"})]
    assert "Official court site, read live" in r.note and "Lexifina's record" in r.note
    assert "not the official publisher" in r.note and "end date 2018-03-01" in r.note
    assert "only the main (highest) court corpus was searched" in r.note
    assert "no court filter to offer" in r.note and "court=main" not in r.note
    assert r.total is None and r.incomplete    # record hits were added: no total for the mixed list
    assert f"{south_dakota.SOURCE.name}: 1 matched; Lexifina's corpus: 1" in r.note
    names = {s.name for s in J.sources_used("search_caselaw", (), r)}
    assert names == {south_dakota.SOURCE.name, FakeRec.SOURCE.name}


async def test_hyphenated_slug_and_decision_id_routes_live(monkeypatch):
    r = await J.search_caselaw("negligence", limit=10, page=1, filters={"state": "south-dakota"})
    assert len(r.items) == 2
    assert {s.name for s in J.sources_used("get_decision", ("us-court/south-dakota/2026-SD-59",), Results(items=[], note=""))} \
        == {south_dakota.SOURCE.name}


async def test_mixed_note_starts_with_incomplete_naming_live_source():
    # South Dakota has one Lexifina corpus, so only the live listing is partial
    r = await J.search_caselaw("negligence", limit=10, page=1, filters={"state": "South Dakota"})
    assert r.total is None
    assert r.note.startswith(f"INCOMPLETE: only part of {south_dakota.SOURCE.name} was searched "
                             "(its listing covers case names and citations only). ")
    assert "each source" not in r.note.split(". ")[0]
