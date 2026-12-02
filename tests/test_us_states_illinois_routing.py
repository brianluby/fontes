"""A word query for a state whose live court has no text search (Illinois): the live listing is returned, and
Lexifina's record of older decisions is searched too. Offline: both sources are faked."""
import pytest

from world_legal_mcp import render
from world_legal_mcp.base import SourceError
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import DecisionHit, Results
from world_legal_mcp.us_courts import illinois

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
        return Results(items=items, total=len(items), note="Title match only.", incomplete=True)
    return search


def _rec_result(n):
    items = [DecisionHit(id=f"lexifina-court/illinois/illinois-supreme-court/2007/{i}-Ill-2d-1", title=f"Old {i}")
             for i in range(n)]
    return Results(items=items, total=n or None, note="From Lexifina's record (Illinois), end date 2018-03-01.")


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.delenv("WLM_LEXIFINA", raising=False)
    monkeypatch.setattr(U, "_REC", FakeRec)
    FakeRec.calls = []
    FakeRec.result = _rec_result(1)
    monkeypatch.setattr(illinois, "search_caselaw", _live([DecisionHit(id="2026 IL 1", title="People v. X")]))


async def _search(q="negligence"):
    return await J.search_caselaw(q, limit=10, page=1, filters={"state": "Illinois"})


async def test_live_and_record_both():
    r = await _search()
    ids = [h.id for h in r.items]
    assert ids == ["us-court/illinois/2026 IL 1", "lexifina-court/illinois/illinois-supreme-court/2007/0-Ill-2d-1"]
    assert r.items[1].title.startswith("[Lexifina's record, not official]")
    assert not r.items[0].title.startswith("[")
    assert FakeRec.calls == [("negligence", {"state": "illinois"})]
    assert "Official court site, read live" in r.note and "Lexifina's record" in r.note
    assert "not the official publisher" in r.note and "end date 2018-03-01" in r.note
    assert r.total is None and r.incomplete    # record hits were added: no total for the mixed list
    assert f"{illinois.SOURCE.name}: 1 matched; Lexifina's corpus: 1" in r.note
    names = {s.name for s in J.sources_used("search_caselaw", (), r)}
    assert names == {illinois.SOURCE.name, FakeRec.SOURCE.name}


async def test_live_empty_record_hits(monkeypatch):
    monkeypatch.setattr(illinois, "search_caselaw", _live([]))
    r = await _search()
    assert [h.id.split("/")[0] for h in r.items] == ["lexifina-court"]
    assert "searched too and shows 1 on this page." in r.note and "not the official publisher" in r.note
    assert "'s own" not in r.note
    names = {s.name for s in J.sources_used("search_caselaw", (), r)}
    assert names == {illinois.SOURCE.name, FakeRec.SOURCE.name}


async def test_record_off_no_hits_does_not_name_lexifina(monkeypatch):
    monkeypatch.setattr(illinois, "search_caselaw", _live([]))
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    r = await _search()
    assert r.items == [] and "NOT searched" in r.note
    names = {s.name for s in J.sources_used("search_caselaw", (), r)}
    assert names == {illinois.SOURCE.name}
    monkeypatch.delenv("WLM_LEXIFINA")
    monkeypatch.setattr(U, "_REC", None)
    r = await _search()
    names = {s.name for s in J.sources_used("search_caselaw", (), r)}
    assert names == {illinois.SOURCE.name}


async def test_live_empty_record_empty_says_so(monkeypatch):
    monkeypatch.setattr(illinois, "search_caselaw", _live([]))
    FakeRec.result = _rec_result(0)
    r = await _search()
    assert r.items == []
    assert "searched too and found nothing" in r.note
    names = {s.name for s in J.sources_used("search_caselaw", (), r)}
    assert names == {illinois.SOURCE.name, FakeRec.SOURCE.name}


async def test_lexifina_failure_disclosed_live_kept(monkeypatch):
    FakeRec.result = SourceError("Lexifina said 429", 429)
    r = await _search()
    assert [h.id for h in r.items] == ["us-court/illinois/2026 IL 1"]
    assert "FAILED" in r.note and "Lexifina said 429" in r.note and "Lexifina's record" in r.note
    monkeypatch.setattr(illinois, "search_caselaw", _live([]))
    r = await _search()
    assert r.items == [] and "FAILED" in r.note
    assert {s.name for s in J.sources_used("search_caselaw", (), r)} == {illinois.SOURCE.name, FakeRec.SOURCE.name}


async def test_lexifina_switched_off(monkeypatch):
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    r = await _search()
    assert [h.id for h in r.items] == ["us-court/illinois/2026 IL 1"]
    assert FakeRec.calls == []
    assert "NOT searched" in r.note and "WLM_LEXIFINA=0" in r.note


async def test_hyphenated_state_slug():
    r = await J.search_caselaw("negligence", limit=10, page=1, filters={"state": "illinois"})
    assert len(r.items) == 2
    assert U._state("new-york") == "NY" and U._state("south-dakota") == "SD"


async def test_shows_n_on_this_page_wording():
    FakeRec.result = _rec_result(4)
    r = await _search()
    assert "searched too and shows 4 on this page." in r.note and "found 4" not in r.note


async def test_court_filter_reaches_record_not_live(monkeypatch):
    seen = {}

    async def live(query, *, limit=10, page=1, filters=None):
        seen["filters"] = filters
        return Results(items=[], total=0, note="Title match only.", incomplete=True)

    monkeypatch.setattr(illinois, "search_caselaw", live)
    r = await J.search_caselaw("negligence", limit=10, page=1, filters={"state": "Illinois", "court": "appellate"})
    assert FakeRec.calls == [("negligence", {"state": "illinois", "court": "appellate"})]
    assert "court" not in seen["filters"]       # the live module never sees the Lexifina-only filter
    assert "court=appellate filter went to Lexifina's record only" in r.note
    assert "Official court site, read live" in r.note


async def test_record_only_titles_prefixed_once(monkeypatch):
    tag = "[Lexifina's record, not official] "
    FakeRec.result = _rec_result(2)
    FakeRec.result.items[1].title = tag + "Already tagged"
    r = await J.search_caselaw("negligence", limit=10, page=1, filters={"state": "Michigan", "source": "lexifina"})
    assert [h.title for h in r.items] == [tag + "Old 0", tag + "Already tagged"]


async def test_mixed_titles_prefixed_once():
    tag = "[Lexifina's record, not official] "
    FakeRec.result = _rec_result(1)
    FakeRec.result.items[0].title = tag + "Old"
    r = await _search()
    assert r.items[0].title == "People v. X" and r.items[1].title == tag + "Old"


def _header(r):
    return render.caselaw_results(J, "negligence", r, limit=10, page_no=1).splitlines()[0]


async def test_mixed_answer_has_no_total_and_both_counts_in_note(monkeypatch):
    # live 0, record 4: the header must not say "0 decisions found" above 4 listed decisions
    monkeypatch.setattr(illinois, "search_caselaw", _live([]))
    FakeRec.result = _rec_result(4)
    r = await _search()
    assert len(r.items) == 4 and r.total is None
    assert f"{illinois.SOURCE.name}: 0 matched; Lexifina's corpus: 4" in r.note
    assert "not part of the total above" not in r.note
    head = _header(r)
    assert "0 decisions" not in head and "found so far" not in head and "count not reported" in head


async def test_live_3_record_4_header(monkeypatch):
    live = [DecisionHit(id=f"2026 IL {i}", title=f"P v. {i}") for i in range(3)]
    monkeypatch.setattr(illinois, "search_caselaw", _live(live))
    FakeRec.result = _rec_result(4)
    r = await _search()
    assert len(r.items) == 7 and r.total is None
    assert f"{illinois.SOURCE.name}: 3 matched; Lexifina's corpus: 4" in r.note
    assert "3 decisions" not in _header(r) and "count not reported" in _header(r)


async def test_live_372_record_0_total_stays(monkeypatch):
    async def live(query, *, limit=10, page=1, filters=None):
        return Results(items=[DecisionHit(id="2026 IL 1", title="P v. X")], total=372, note="Title match only.", incomplete=True)
    monkeypatch.setattr(illinois, "search_caselaw", live)
    FakeRec.result = _rec_result(0)
    r = await _search()
    assert r.total == 372
    assert "372 decisions found so far" in _header(r)


async def test_record_failed_total_stays_live():
    FakeRec.result = SourceError("Lexifina said 429", 429)
    r = await _search()
    assert r.total == 1 and "1 decisions found so far" in _header(r)


async def test_record_off_total_stays_live(monkeypatch):
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    r = await _search()
    assert r.total == 1 and "1 decisions found so far" in _header(r)


async def test_unknown_counts_say_not_counted(monkeypatch):
    async def live(query, *, limit=10, page=1, filters=None):
        return Results(items=[DecisionHit(id="2026 IL 1", title="P v. X")], total=None, note="Title match only.", incomplete=True)
    monkeypatch.setattr(illinois, "search_caselaw", live)
    FakeRec.result = _rec_result(1)
    FakeRec.result.total = None
    r = await _search()
    assert r.total is None and f"{illinois.SOURCE.name}: not counted; Lexifina's corpus: not counted" in r.note


async def test_corpus_count_goes_in_note_with_its_source():
    FakeRec.result = _rec_result(1)
    FakeRec.result.total = 15234
    r = await _search()
    assert r.total is None
    assert f"{illinois.SOURCE.name}: 1 matched; Lexifina's corpus: 15,234" in r.note
    assert "separate" in r.note
    FakeRec.result.note += " 15,234 decisions in this corpus contain the phrase."
    r = await _search()
    assert r.total is None and r.note.count("15,234") == 2 and "corpus holds" not in r.note


async def test_mixed_note_starts_with_incomplete_both_partial():
    # Illinois: the live listing is partial and Lexifina's record has three corpora, one searched
    r = await _search()
    assert r.total is None
    assert r.note.startswith("INCOMPLETE: only part of each source was searched. ")


async def test_incomplete_sentence_names_record_when_only_record_partial():
    live = Results(items=[DecisionHit(id="2026 IL 1", title="People v. X")], total=1, note="Official.")
    await J._with_record(live, illinois, "illinois", "negligence", 10, 1)
    assert live.total is None
    assert live.note.startswith("INCOMPLETE: Lexifina's record searched one corpus only. ")


async def test_no_incomplete_sentence_when_total_stays_live(monkeypatch):
    FakeRec.result = _rec_result(0)
    r = await _search()
    assert r.total == 1 and not r.note.startswith("INCOMPLETE")
    assert "INCOMPLETE: only part" not in r.note
