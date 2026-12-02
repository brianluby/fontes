"""A word query for Virginia (the courts' listings match names, records and dates only): the live listing is returned
and Lexifina's record of older decisions is searched too, with its three corpora disclosed. Offline: both sources are faked."""
import pytest

from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import DecisionHit, Results
from world_legal_mcp.us_courts import lexifina_state, virginia

J = U.UnitedStatesStates()


class FakeRec:
    SOURCE = U.us_courts.LEXIFINA_STATE.SOURCE
    calls = []

    @classmethod
    async def search_caselaw(cls, query, *, limit, page, filters):
        cls.calls.append((query, filters))
        items = [DecisionHit(id="lexifina-court/virginia/main/2007/1-Va-1", title="Old case")]
        scope = lexifina_state._scope("virginia", "main", {"name": ""})
        return Results(items=items, total=1, note=f"From Lexifina's record (Virginia), end date 2018-03-01. {scope}")


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.delenv("WLM_LEXIFINA", raising=False)
    monkeypatch.setattr(U, "_REC", FakeRec)
    FakeRec.calls = []

    async def live(query, *, limit=10, page=1, filters=None):
        return Results(items=[DecisionHit(id="250051", title="Ginevan v. Commonwealth")], total=1,
                       note="Names, record numbers and dates only.", incomplete=True)
    monkeypatch.setattr(virginia, "search_caselaw", live)


async def test_live_first_then_record_with_its_scope():
    r = await J.search_caselaw("firearm", limit=10, page=1, filters={"state": "Virginia"})
    assert [h.id for h in r.items] == ["us-court/virginia/250051", "lexifina-court/virginia/main/2007/1-Va-1"]
    assert r.items[1].title.startswith("[Lexifina's record, not official]") and not r.items[0].title.startswith("[")
    assert FakeRec.calls == [("firearm", {"state": "virginia"})]
    assert "Official court site, read live" in r.note and "not the official publisher" in r.note
    assert "end date 2018-03-01" in r.note and "only the main (highest) court corpus was searched" in r.note
    assert r.total is None and r.incomplete
    assert f"{virginia.SOURCE.name}: 1 matched; Lexifina's corpus: 1" in r.note
    assert {s.name for s in J.sources_used("search_caselaw", (), r)} == {virginia.SOURCE.name, FakeRec.SOURCE.name}


async def test_both_sources_partial_note_and_decision_route():
    r = await J.search_caselaw("firearm", limit=10, page=1, filters={"state": "virginia"})
    assert r.note.startswith("INCOMPLETE: only part of each source was searched. ")
    refs = ("us-court/virginia/250051",)
    assert {s.name for s in J.sources_used("get_decision", refs, Results(items=[], note=""))} == {virginia.SOURCE.name}
