"""Wiring of the live state modules (us_law, us_courts) into the us-states jurisdiction, offline."""
import types

import pytest

from world_legal_mcp import _http, lexifina, registry, us_courts, us_law
from world_legal_mcp.base import BadRequest, NotFound, Source, SourceError
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import Decision, DecisionHit, LawHit, LawText, Provision, Results, Toc


def test_every_module_is_merged_into_min_interval_and_sources():
    j = U.UnitedStatesStates()
    for mod in (*us_law.live().values(), *us_courts.COURTS.values()):
        assert mod.SOURCE in j.sources
        for host, secs in mod.MIN_INTERVAL.items():
            assert j.min_interval[host] == secs
    assert j.min_interval["www.courtlistener.com"] == 1.0
    assert set(us_law.MIN_INTERVALS) <= set(j.min_interval)


def _fake(monkeypatch, fail=False):
    src = Source("Fake Legislature", "https://example.gov/", covers=("legislation",))

    async def prov(id, provision):
        if fail:
            raise SourceError("boom", 503)
        if provision == "1.1":
            return Provision(law_id=id, law_title="Ch 1", provision="1.1", text="x", url="https://example.gov/1.1")
        raise NotFound(provision)

    async def toc(id):
        if fail:
            raise SourceError("boom", 503)
        return Toc(id=id, title="Ch 1", entries=[], url="https://example.gov/")

    async def text(id):
        if fail:
            raise SourceError("boom", 503)
        return LawText(id=id, title="Ch 1", text="t", url="https://example.gov/")

    async def search(query, *, limit, page, filters):
        if fail:
            raise SourceError("boom", 503)
        return Results(items=[LawHit(id="1", title="1.1 A", number="1.1", snippet="s")], total=1, note="n")

    mod = types.SimpleNamespace(SOURCE=src, MIN_INTERVAL={"example.gov": 2.0}, get_legislation_provision=prov,
                                get_legislation_toc=toc, get_legislation_text=text, search_legislation=search)
    monkeypatch.setitem(us_law.LAW, "texas", mod)
    monkeypatch.setitem(us_law.CITE_TO_ID, "texas", lambda s: s.split(".")[0])
    return mod


async def test_live_id_answers_from_the_official_site_and_says_so(monkeypatch):
    _fake(monkeypatch)
    p = await U.UnitedStatesStates().get_legislation_provision("us-live/texas/1", "1.1")
    assert "Official source, read live: Fake Legislature" in p.note
    with pytest.raises(NotFound):
        await U.UnitedStatesStates().get_legislation_provision("us-live/texas/1", "1.2")


async def test_live_failure_is_a_failure_with_the_record_offered_separately(monkeypatch):
    _fake(monkeypatch, fail=True)
    with pytest.raises(SourceError) as e:
        await U.UnitedStatesStates().get_legislation_provision("us-live/texas/1", "1.1")
    assert "separate, unofficial option" in str(e.value)


async def test_live_search_hits_carry_live_ids(monkeypatch):
    _fake(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation("anything", limit=5, page=1, filters={"state": "TX"})
    assert r.items[0].id == "us-live/texas/1" and "provision: 1.1" in r.items[0].snippet
    assert "Official source" in r.note


async def test_unknown_live_state_and_bad_ids(monkeypatch):
    j = U.UnitedStatesStates()
    for bad in ("us-live/atlantis/1", "us-live/texas/../x", "us-live/texas/"):
        with pytest.raises(BadRequest):
            await j.get_legislation_toc(bad)


async def test_record_ids_stay_strict_and_off_with_lexifina_off(monkeypatch):
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    with pytest.raises(BadRequest):
        await U.UnitedStatesStates().get_legislation_toc("united-states/texas/acts/penal-code")
    monkeypatch.delenv("WLM_LEXIFINA")
    with pytest.raises(BadRequest):
        await U.UnitedStatesStates().get_legislation_toc("not-an-id")


async def test_court_ids_route_to_the_court_module(monkeypatch):
    async def get_decision(id):
        return Decision(id=id, title="T", text="body", url="https://example.gov/d")
    src = Source("Fake Court", "https://example.gov/", covers=("caselaw",))
    mod = types.SimpleNamespace(SOURCE=src, MIN_INTERVAL={}, get_decision=get_decision)
    monkeypatch.setitem(us_courts.COURTS, "texas", mod)
    monkeypatch.delenv(U.ENV, raising=False)
    d = await U.UnitedStatesStates().get_decision("us-court/texas/abc")
    assert d.id == "abc" and "Fake Court" in d.metadata["Source"]
    with pytest.raises(BadRequest):      # CourtListener ids need the user's key
        await U.UnitedStatesStates().get_decision("12345")


@pytest.fixture
def no_record(monkeypatch):
    """Any call to Lexifina's record fails the test: live answers must never touch it."""
    async def boom(*a, **k):
        raise AssertionError("the record was called")
    monkeypatch.setattr(lexifina, "call", boom)


async def test_every_live_failure_is_reported_and_never_reaches_the_record(monkeypatch, no_record):
    _fake(monkeypatch, fail=True)
    j = U.UnitedStatesStates()
    calls = [j.get_legislation_provision("us-live/texas/1", "1.1"), j.get_legislation_toc("us-live/texas/1"),
             j.get_legislation_text("us-live/texas/1"),
             j.search_legislation("anything", limit=5, page=1, filters={"state": "TX"}),
             j.search_legislation("Tex. Code 1.1", limit=5, page=1, filters={"state": "TX"})]
    for c in calls:
        with pytest.raises(SourceError) as e:
            await c
        assert "separate, unofficial option" in str(e.value)


async def test_live_toc_text_and_citation_hit_are_labelled_official(monkeypatch, no_record, empty_record):
    _fake(monkeypatch)
    j = U.UnitedStatesStates()
    for r in (await j.get_legislation_toc("us-live/texas/1"), await j.get_legislation_text("us-live/texas/1")):
        assert r.note.startswith("Official source, read live: Fake Legislature")
        assert "Lexifina" not in r.note
    r = await j.search_legislation("Tex. Code 1.1", limit=5, page=1, filters={"state": "TX"})
    assert [h.id for h in r.items] == ["us-live/texas/1"] and r.items[0].type == "official, live"


@pytest.fixture
def empty_record(monkeypatch):
    """A citation on a live state also asks the record (us_cite.rows); here it holds nothing. Every other call to
    Lexifina still fails the test (no_record)."""
    async def rows(*a):
        return []
    monkeypatch.setattr(U.us_cite, "rows", rows)


def test_registering_the_jurisdiction_hands_every_module_interval_to_the_throttle(monkeypatch):
    seen = {}
    monkeypatch.setattr(registry, "_all", {})
    monkeypatch.setattr(registry, "_aliases", {})
    monkeypatch.setattr(_http, "set_min_interval", lambda host, secs: seen.__setitem__(host, secs))
    j = U.UnitedStatesStates()
    registry.register(j)
    for mod in (*us_law.LAW.values(), *us_courts.COURTS.values()):
        for host, secs in mod.MIN_INTERVAL.items():
            assert seen[host] == secs


def _fake_rec(monkeypatch):
    seen = {}
    src = Source("Lexifina state record", lexifina.REPO, covers=("caselaw",), official=False)

    async def search(query, *, limit, page, filters):
        seen["filters"] = filters
        return Results(items=[], total=0, note="ends 2018.")

    async def get_decision(id):
        seen["id"] = id
        return Decision(id=id, title="T", text="body", url="https://example.org/")
    rec = types.SimpleNamespace(SOURCE=src, MIN_INTERVAL={"global-law.example": 1.0},
                                search_caselaw=search, get_decision=get_decision)
    monkeypatch.setattr(U, "_REC", rec)
    return seen


async def test_keyless_search_goes_to_lexifina_record_labelled(monkeypatch):
    seen = _fake_rec(monkeypatch)
    monkeypatch.delenv(U.ENV, raising=False)
    j = U.UnitedStatesStates()
    r = await j.search_caselaw("duty", limit=5, page=1, filters={"state": "New York", "court": "appellate"})
    assert seen["filters"] == {"state": "new-york", "court": "appellate"}
    assert r.note.startswith("Lexifina's record of OLDER decisions (not the official publisher")
    with pytest.raises(BadRequest):      # the state is required there
        await j.search_caselaw("duty", limit=5, page=1, filters={})
    d = await j.get_decision("lexifina-court/x/y/2001/z")
    assert seen["id"] == "lexifina-court/x/y/2001/z"


async def test_lexifina_record_is_off_with_wlm_lexifina_0(monkeypatch):
    _fake_rec(monkeypatch)
    monkeypatch.delenv(U.ENV, raising=False)
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    j = U.UnitedStatesStates()
    with pytest.raises(BadRequest):
        await j.search_caselaw("duty", limit=5, page=1, filters={"state": "TX"})
    with pytest.raises(BadRequest):
        await j.get_decision("lexifina-court/x/y/2001/z")


async def test_courtlistener_key_still_wins_by_default_and_failures_do_not_fall_back(monkeypatch):
    seen = _fake_rec(monkeypatch)
    monkeypatch.setenv(U.ENV, "t")

    async def boom(path, params):
        raise SourceError("CourtListener down", 503)
    monkeypatch.setattr(U, "_api", boom)
    with pytest.raises(SourceError):
        await U.UnitedStatesStates().search_caselaw("duty", limit=5, page=1, filters={"state": "TX"})
    assert "filters" not in seen          # the record was not asked


def test_lexifina_record_module_is_merged():
    j = U.UnitedStatesStates()
    if U._REC is not None:
        assert U._REC.SOURCE in j.sources and j.min_interval[next(iter(U._REC.MIN_INTERVAL))] == 1.0


# ---- warnings name only the sources an answer used ------------------------------------------

from world_legal_mcp import render, server


def _warns(j, method, args, record, fn, *a, **kw):
    """The rendered answer, through the same narrowing the server applies."""
    jj = server._scoped(j, method, args, record)
    return fn(jj, *a, record, **kw) if a else fn(jj, record, **kw)


def _marks(text):
    """Which sources' warnings an answer carries."""
    sources = {"courtlistener": U.SOURCE, "law-record": U.LAW_SOURCE}
    if U._REC is not None:
        sources["court-record"] = U._REC.SOURCE
    sources.update({f"court-{k}": m.SOURCE for k, m in us_courts.COURTS.items()})
    sources.update({f"law-{k}": m.SOURCE for k, m in us_law.LAW.items()})
    return {k for k, s in sources.items() if s.warning and f"> ⚠ {s.name}: {s.warning}" in text}


def test_lexifina_court_record_answer_carries_only_its_own_warning():
    assert U._REC is not None and U._REC.SOURCE.warning
    j = U.UnitedStatesStates()
    d = Decision(id="lexifina-court/x/y/2001/z", title="T", text="b", url="https://x/")
    assert _marks(_warns(j, "get_decision", (d.id,), d, render.decision, max_chars=9999, offset=0)) == {"court-record"}
    r = Results(items=[DecisionHit(id=d.id, title="T", url="https://x/")], total=1)
    assert _marks(_warns(j, "search_caselaw", ("q", {}), r, render.caselaw_results, "q", limit=5, page_no=1)) == {"court-record"}
    empty = Results(items=[], total=0, note="Lexifina's record of OLDER decisions (not the official publisher). x")
    assert _marks(_warns(j, "search_caselaw", ("q", {}), empty, render.caselaw_results, "q", limit=5, page_no=1)) == {"court-record"}


def test_live_court_answer_carries_only_that_courts_warning():
    j = U.UnitedStatesStates()
    il = us_courts.COURTS["illinois"]
    d = Decision(id="us-court/illinois/abc", title="T", text="b", url="https://x/")
    assert _marks(_warns(j, "get_decision", (d.id,), d, render.decision, max_chars=9999, offset=0)) == {"court-illinois"}
    r = Results(items=[DecisionHit(id="us-court/illinois/abc", title="T", url="https://x/")], total=1)
    assert _marks(_warns(j, "search_caselaw", ("q", {}), r, render.caselaw_results, "q", limit=5, page_no=1)) == {"court-illinois"}
    empty = Results(items=[], total=0, note=f"Official court site, read live: {il.SOURCE.name} ({il.SOURCE.url}).")
    assert _marks(_warns(j, "search_caselaw", ("q", {}), empty, render.caselaw_results, "q", limit=5, page_no=1)) == {"court-illinois"}


def test_live_statute_answer_carries_only_that_states_warning():
    # Florida's source is official and has no warning of its own: its answer carries none at all
    assert not us_law.LAW["florida"].SOURCE.warning and us_law.LAW["florida"].SOURCE.official
    j = U.UnitedStatesStates()
    p = Provision(law_id="768", law_title="Ch 768", provision="768.81", text="x", url="https://x/")
    assert _marks(_warns(j, "get_legislation_provision", ("us-live/florida/768",), p, render.provision)) == set()
    t = LawText(id="768", title="Ch 768", text="x", url="https://x/")
    assert _marks(_warns(j, "get_legislation_text", ("us-live/florida/768",), t, render.law_text, max_chars=9999, offset=0)) == set()
    r = Results(items=[LawHit(id="us-live/florida/768", title="Ch 768")], total=1)
    assert _marks(_warns(j, "search_legislation", ("q", {}), r, render.legislation_results, "q", limit=5, page_no=1)) == set()


def test_record_statute_answer_carries_only_the_law_record_warning():
    j = U.UnitedStatesStates()
    r = Results(items=[LawHit(id="united-states/texas/acts/penal-code", title="Penal Code")], total=1)
    out = _warns(j, "search_legislation", ("q", {}), r, render.legislation_results, "q", limit=5, page_no=1)
    assert _marks(out) == {"law-record"} and U.LAW_SOURCE.warning in out
    mixed = Results(items=[LawHit(id="us-live/florida/768", title="a"),
                           LawHit(id="united-states/florida/acts/x", title="b")], total=2)
    assert _marks(_warns(j, "search_legislation", ("q", {}), mixed, render.legislation_results, "q", limit=5, page_no=1)) \
        == {"law-record"}


def test_courtlistener_answer_carries_only_courtlistener_warning():
    j = U.UnitedStatesStates()
    d = Decision(id="10348460", title="T", text="b", url="https://x/")
    out = _warns(j, "get_decision", ("10348460",), d, render.decision, max_chars=9999, offset=0)
    assert _marks(out) == {"courtlistener"} and "Unofficial source: CourtListener" in out
    r = Results(items=[DecisionHit(id="10348460", title="T", url="https://x/")], total=1)
    assert _marks(_warns(j, "search_caselaw", ("q", {}), r, render.caselaw_results, "q", limit=5, page_no=1)) == {"courtlistener"}


def test_other_jurisdictions_render_unchanged():
    """No hook: the same jurisdiction object goes to render, so output is byte-identical."""
    for code in ("nl", "in"):
        j = registry.get(code)
        assert j is not None and not hasattr(j, "sources_used")
        assert server._scoped(j, "get_decision", ("1",), None) is j


# Florida live citations (the validator's defects, 2026-12-01)

def _fl(monkeypatch, found=("95.11",), calls=None):
    """The real Florida module's wiring with a fake site: sections in `found` exist; the word search is counted."""
    calls = calls if calls is not None else []
    mod = us_law.LAW["florida"]

    async def prov(id, provision):
        calls.append(("prov", id, provision))
        if provision in found:
            return Provision(law_id=id, law_title=f"Florida Statutes chapter {id}", provision=provision, text="x",
                             url="https://example.gov/" + provision)
        raise NotFound(provision)

    async def search(query, *, limit, page, filters):
        calls.append(("search", query))
        return Results(items=[LawHit(id="145", title="145.031 Unrelated", number="145.031", snippet="s")], total=1000)
    monkeypatch.setattr(mod, "get_legislation_provision", prov)
    monkeypatch.setattr(mod, "search_legislation", search)
    return calls


async def _fl_search(q, page=1):
    return await U.UnitedStatesStates().search_legislation(q, limit=10, page=page, filters={"state": "FL"})


async def test_florida_citation_not_found_is_an_empty_answer_not_unrelated_hits(monkeypatch, no_record):
    calls = _fl(monkeypatch)
    r = await _fl_search("Fla. Stat. 95.9999")
    assert r.items == [] and r.total == 0
    assert "95.9999 was not found on the official site" in r.note and "separate, unofficial option" in r.note
    assert not [c for c in calls if c[0] == "search"]


async def test_florida_citation_failure_stays_a_failure(monkeypatch, no_record):
    _fl(monkeypatch)

    async def boom(id, provision):
        raise SourceError("boom", 503)
    monkeypatch.setattr(us_law.LAW["florida"], "get_legislation_provision", boom)
    with pytest.raises(SourceError):
        await _fl_search("Fla. Stat. 95.11")


@pytest.mark.parametrize("q", ["Fla. Stat. 95.11", "F.S. 95.11", "s. 95.11", "§ 95.11", "Florida Statutes 95.11(3)(a)"])
async def test_florida_citation_forms_give_the_live_hit(monkeypatch, no_record, empty_record, q):
    _fl(monkeypatch)
    r = await _fl_search(q)
    assert [h.id for h in r.items] == ["us-live/florida/95"]


async def test_florida_leading_zero_chapter_is_normalised(monkeypatch, no_record, empty_record):
    calls = _fl(monkeypatch, found=("095.11",))
    r = await _fl_search("Fla. Stat. 095.11")
    assert [h.id for h in r.items] == ["us-live/florida/95"] and calls[0][1] == "95"


async def test_other_code_name_is_not_answered_from_the_florida_statutes(monkeypatch):
    calls = _fl(monkeypatch, found=("782.04",))
    seen = []

    async def rows(*a):
        seen.append(a)
        return []
    monkeypatch.setattr(U.us_cite, "rows", rows)
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    with pytest.raises(BadRequest) as e:     # reached the record path, not the live statutes
        await _fl_search("Fla. Penal Code 782.04")
    assert not calls
    msg = str(e.value)
    assert "names a code" in msg and "does not hold" in msg and "Online Sunshine" in msg and "WLM_LEXIFINA=0" in msg
    assert "no key-free live source" not in msg      # Florida has a live source


async def test_record_off_wording_for_a_state_with_no_live_source(monkeypatch):
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    with pytest.raises(BadRequest, match="no key-free live source for Texas and Lexifina's record is off"):
        await U.UnitedStatesStates().search_legislation("Texas Penal Code 19.02", limit=10, page=1, filters={"state": "TX"})


# --- the stale-copy line on past dates (get_law_on_date) ---
_IN_RECORD = "# Sec. 1\n\nText as in force on 2021-03-01. (the record runs to 2026-11-01)"
_BEFORE = "Sec. 1 was not yet in force on 2021-03-01. It first appears on 2022-08-10 (first version)."


@pytest.mark.parametrize("slug,word", [("tennessee", "archive.org"), ("colorado", "archive.org"),
                                       ("georgia", "third-party dataset")])
@pytest.mark.parametrize("date,body,shown", [
    ("2021-03-01", _BEFORE, False),                 # before the record starts: no text, no stale copy to warn of
    ("2022-08-10", _IN_RECORD, True),               # at the start
    ("2024-05-05", _IN_RECORD, True),               # inside the record
    ("2030-01-01", "x (the record runs to 2026-11-01)", True),   # after it
    ("today", _IN_RECORD, True),
])
async def test_stale_copy_note_on_any_date_the_record_answers(slug, word, date, body, shown):
    from world_legal_mcp import server
    out = await server._live_check(f"united-states/{slug}/acts/x/sec-1.md", date, body)
    assert (word in out) is shown


async def test_past_date_note_only_for_us_states_with_a_note():
    from world_legal_mcp import server
    assert await server._live_check("united-states/texas/acts/x/sec-1.md", "2024-05-05", _IN_RECORD) == ""
    assert await server._live_check("germany/bund/acts/x/001.md", "2021-03-01", "x") == ""


# 'negligence 2024' is a word search, not a citation (E). On Florida, a number alone ("section 5") is a chapter number.
@pytest.mark.parametrize("q", ["negligence 2024", "statute of limitations 6"])
async def test_trailing_number_is_a_word_search_on_the_live_state(monkeypatch, no_record, q):
    calls = _fl(monkeypatch, found=("2024", "6", "5"))
    r = await _fl_search(q)
    assert [c[0] for c in calls] == ["search"] and r.items[0].id == "us-live/florida/145"


@pytest.mark.parametrize("q", ["negligence 2024", "statute of limitations 6", "section 5"])
async def test_trailing_number_is_a_word_search_on_the_record(monkeypatch, q):
    seen = {"rows": 0, "search": []}

    async def rows(*a):
        seen["rows"] += 1
        return [{"path": "united-states/texas/acts/x/sec-1.md", "heading": "x"}]

    class Law:
        async def search_legislation(self, query, *, limit, page, filters):
            seen["search"].append(query)
            return Results(items=[], total=0, note="")
    monkeypatch.setattr(U.us_cite, "rows", rows)
    monkeypatch.setattr(U, "_law", lambda slug: Law())
    monkeypatch.setattr(lexifina, "enabled", lambda: True)
    await U.UnitedStatesStates().search_legislation(q, limit=10, page=1, filters={"state": "TX"})
    assert seen == {"rows": 0, "search": [q]}


async def test_a_code_name_and_number_still_goes_to_the_record_rows(monkeypatch):
    seen = []

    async def rows(*a):
        seen.append(a)
        return []

    class Law:
        async def search_legislation(self, query, *, limit, page, filters):
            return Results(items=[], total=0, note="")
    monkeypatch.setattr(U.us_cite, "rows", rows)
    monkeypatch.setattr(U, "_law", lambda slug: Law())
    monkeypatch.setattr(lexifina, "enabled", lambda: True)
    await U.UnitedStatesStates().search_legislation("Penal Code 19.02", limit=10, page=1, filters={"state": "TX"})
    assert seen and seen[0][3] == "19.02"


# Live citation: the live id first, then the record's hit, each labelled (amendment 2)

REC_ROW = {"path": "united-states/florida/acts/chapter-95/95.11.md", "heading": "95.11 Limitations (record)"}


def _rows(monkeypatch, result=None, exc=None):
    calls = []

    async def rows(*a):
        calls.append(a)
        if exc:
            raise exc
        return result or []
    monkeypatch.setattr(U.us_cite, "rows", rows)
    return calls


async def test_citation_returns_live_hit_then_record_hit_each_labelled(monkeypatch, no_record):
    _fl(monkeypatch)
    calls = _rows(monkeypatch, [REC_ROW])
    r = await _fl_search("Fla. Stat. 95.11")
    assert [h.id for h in r.items] == ["us-live/florida/95", "united-states/florida/acts/chapter-95"]
    assert r.items[0].type == "official, live" and "not official" in r.items[1].type
    assert "Lexifina's record, not the official publisher" in r.items[1].snippet and "95.11" in r.items[1].snippet
    assert r.note.startswith("Official source, read live:") and "Lexifina's record, not official" in r.note
    assert r.total == 2 and calls == [("florida", [], [], "95.11")]


async def test_citation_live_hit_and_record_empty_says_so(monkeypatch, no_record):
    _fl(monkeypatch)
    _rows(monkeypatch, [])
    r = await _fl_search("Fla. Stat. 95.11")
    assert [h.id for h in r.items] == ["us-live/florida/95"] and r.total == 1
    assert "Lexifina's record has no hit for it" in r.note


@pytest.mark.parametrize("exc", [SourceError("down", 503), NotFound("x"), BadRequest("x")])
async def test_citation_live_hit_and_record_error_still_answers(monkeypatch, no_record, exc):
    _fl(monkeypatch)
    _rows(monkeypatch, exc=exc)
    r = await _fl_search("Fla. Stat. 95.11")
    assert [h.id for h in r.items] == ["us-live/florida/95"]
    assert "could not be checked" in r.note and "down" not in r.note


async def test_citation_live_not_found_stays_empty_and_never_asks_the_record(monkeypatch, no_record):
    _fl(monkeypatch)
    calls = _rows(monkeypatch, [REC_ROW])
    r = await _fl_search("Fla. Stat. 95.9999")
    assert r.items == [] and "separate, unofficial option" in r.note and not calls


async def test_citation_live_failure_never_falls_back_to_the_record(monkeypatch, no_record):
    _fl(monkeypatch)

    async def boom(id, provision):
        raise SourceError("boom", 503)
    monkeypatch.setattr(us_law.LAW["florida"], "get_legislation_provision", boom)
    calls = _rows(monkeypatch, [REC_ROW])
    with pytest.raises(SourceError) as e:
        await _fl_search("Fla. Stat. 95.11")
    assert "separate, unofficial option" in str(e.value) and not calls


async def test_citation_with_lexifina_off_skips_the_record(monkeypatch, no_record):
    _fl(monkeypatch)
    calls = _rows(monkeypatch, [REC_ROW])
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    r = await _fl_search("Fla. Stat. 95.11")
    assert [h.id for h in r.items] == ["us-live/florida/95"] and not calls
    assert "WLM_LEXIFINA=0" in r.note


async def test_citation_record_hits_never_exceed_the_limit(monkeypatch, no_record):
    _fl(monkeypatch)
    _rows(monkeypatch, [REC_ROW])
    r = await U.UnitedStatesStates().search_legislation("Fla. Stat. 95.11", limit=1, page=1, filters={"state": "FL"})
    assert [h.id for h in r.items] == ["us-live/florida/95"] and "not listed" in r.note


async def test_chapter_only_citation_names_the_id_to_use(monkeypatch, no_record):
    async def no_net(url, **kw):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", no_net)
    with pytest.raises(BadRequest) as e:
        await _fl_search("F.S. 768")
    assert "us-live/florida/768" in str(e.value) and "get_legislation_toc" in str(e.value)


# Florida search wording through the wiring, with Online Sunshine's real abstract shape

ABSTRACT_PAGE = ('<html><body><b>Search Results for: "x"<br>(1000 returns)</b> - 10 returns per page<table>'
                 '<tr valign="top"><td>1. <b><a href="index.cfm?mode=View%20Statutes&SubMenu=1&App_mode=Display_Statute'
                 '&URL=0100-0199/0120/Sections/0120.536.html"><b> 120.536 f.s.</b></a></b></td><td><b>Abstract:</b> '
                 'F.S. 120.536 120.536 Rulemaking authority; repeal; challenge.—(1) A grant of rulemaking '
                 'authority is necessary<br></td></tr></table></body></html>')


async def test_florida_word_search_snippet_has_the_number_once(monkeypatch, no_record):
    import httpx

    async def fake(url, **kw):
        return httpx.Response(200, text=ABSTRACT_PAGE, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    r = await _fl_search("repealed by s.")
    assert r.items[0].snippet.startswith("provision: 120.536. Rulemaking authority; repeal; challenge.")
    assert "536. .536" not in r.items[0].snippet and r.items[0].snippet.count("120.536") == 1
    assert r.total == 1000 and "may be larger" in r.note and "not verified" in r.note


# New York: registered always (delay and source merged), live only while the user's own key is set (read at call time)

from world_legal_mcp.us_law import new_york as ny    # noqa: E402

NY_KEY = "FAKE-SENTINEL-NYKEY-5c2e91"
NY_DOC = {"success": True, "message": "", "responseType": "law-doc-info-detail", "result": {
    "lawId": "PEN", "lawName": "Penal", "locationId": "130.35", "title": "Sample heading", "docType": "SECTION",
    "docLevelId": "130.35", "activeDate": "2024-01-02", "text": "Sample body text.", "parentLocationIds": [],
    "parents": []}}
NY_TREE = {"success": True, "message": "", "responseType": "law-tree", "result": {
    "lawVersion": {"lawId": "PEN", "activeDate": "2024-01-02"},
    "info": {"lawId": "PEN", "name": "Penal", "lawType": "CONSOLIDATED", "chapter": "40"},
    "documents": {"lawId": "PEN", "locationId": "-CH40", "title": "Penal", "docType": "CHAPTER", "docLevelId": "40",
                  "text": "Chapter text.", "repealed": False, "documents": {"size": 0, "items": []}}}}


def _nokey(*texts):
    """Fail without printing the key (a plain assert would show the text that holds it)."""
    for t in texts:
        if NY_KEY in str(t):
            pytest.fail("the New York key appeared in an answer, error, note or listing")


def _ny_serve(monkeypatch, handler):
    import httpx
    seen = []

    def h(request):
        seen.append(request)
        return handler(request)
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(h), follow_redirects=True))
    _http.set_min_interval(ny.HOST, 0)
    return seen


def _ny_env(monkeypatch, key_set):
    if key_set:
        monkeypatch.setenv(ny.ENV, NY_KEY)
    else:
        monkeypatch.delenv(ny.ENV, raising=False)


def _no_request(req):
    raise AssertionError("a request was made")


def test_new_york_is_registered_and_its_delay_is_merged_with_or_without_the_key(monkeypatch):
    for key_set in (False, True):
        _ny_env(monkeypatch, key_set)
        j = U.UnitedStatesStates()
        assert us_law.STATES["new-york"] == "new_york" and us_law.LAW["new-york"] is ny
        assert us_law.MIN_INTERVALS[ny.HOST] == ny.MIN_INTERVAL[ny.HOST] == j.min_interval[ny.HOST]
        assert ny.SOURCE in us_law.SOURCES
        assert "new-york" not in us_law.CITE_TO_ID and "new-york" in us_law.PROVISION_IN_ID


def test_without_the_key_new_york_is_not_live_and_names_no_source(monkeypatch):
    for blank in (None, "", "   "):
        monkeypatch.delenv(ny.ENV, raising=False)
        if blank is not None:
            monkeypatch.setenv(ny.ENV, blank)
        j = U.UnitedStatesStates()
        assert us_law.live("new-york") is None and "new-york" not in us_law.live()
        assert {"florida", "pennsylvania", "virginia"} <= set(us_law.live()) and "new-york" not in us_law.live()
        assert ny.SOURCE not in j.sources and ny.SOURCE.name not in server._sources_line(j, "search_legislation")
        assert ny.SOURCE.warning not in j.notes and "new-york" not in j.notes.split("Live from")[1].split(".")[0]


def test_with_the_key_new_york_is_live_and_its_source_is_listed(monkeypatch):
    _ny_env(monkeypatch, True)
    j = U.UnitedStatesStates()
    assert us_law.live("new-york") is ny and {"florida", "new-york", "pennsylvania", "virginia"} <= set(us_law.live())
    assert ny.SOURCE in j.sources and "new-york" in j.notes.split("Live from")[1].split(". ")[0]
    assert ny.SOURCE.name in server._sources_line(j, "get_legislation_toc")
    assert (j.sources[:2]) == (U.SOURCE, U.LAW_SOURCE)
    _nokey(j.notes, j.sources, server._sources_line(j, "search_legislation"))


@pytest.mark.parametrize("lex", ["1", "0"])
def test_notes_say_a_free_key_gives_new_york_live_text_and_what_answers_without_it(monkeypatch, lex):
    monkeypatch.setenv("WLM_LEXIFINA", lex)
    for key_set in (False, True):
        _ny_env(monkeypatch, key_set)
        n = U.UnitedStatesStates().notes
        assert "New York live text needs a free key from the NY Senate Open Legislation site, set as WLM_US_NY_KEY" in n
        tail = n.split("New York live text")[1]
        assert ("Lexifina's record answers" in tail) is (lex == "1")
        assert ("WLM_LEXIFINA=0" in tail) is (lex == "0")
        _nokey(n)


@pytest.mark.parametrize("key_set", [False, True])
async def test_list_jurisdictions_names_new_york_only_with_its_key(monkeypatch, key_set):
    _ny_env(monkeypatch, key_set)
    out = await server.list_jurisdictions("us-states")
    assert (ny.SOURCE.name in out) is key_set
    _nokey(out)


async def test_without_the_key_a_new_york_live_id_asks_for_the_key_and_makes_no_request(monkeypatch, no_record):
    _ny_env(monkeypatch, False)
    seen = _ny_serve(monkeypatch, _no_request)
    j = U.UnitedStatesStates()
    for call in (lambda: j.get_legislation_provision("us-live/new-york/PEN", "130.35"),
                 lambda: j.get_legislation_provision("us-live/new-york/PEN/130.35", ""),
                 lambda: j.get_legislation_toc("us-live/new-york/PEN"),
                 lambda: j.get_legislation_text("us-live/new-york/PEN")):
        with pytest.raises(BadRequest, match="needs your own free key"):
            await call()
    assert not seen


async def test_with_a_key_new_york_live_ids_route_and_are_labelled_official(monkeypatch, no_record):
    import httpx
    _ny_env(monkeypatch, True)
    seen = _ny_serve(monkeypatch, lambda req: httpx.Response(200, json=NY_DOC if "130.35" in req.url.path else NY_TREE))
    j = U.UnitedStatesStates()
    p = await j.get_legislation_provision("us-live/new-york/PEN", "130.35")
    p2 = await j.get_legislation_provision("us-live/new-york/PEN/130.35", "")
    p3 = await j.get_legislation_provision("us-live/new-york/PEN/130.35", "130.35")
    assert p.provision == p2.provision == p3.provision == "130.35"
    assert p.note.startswith("Official source, read live: NY Senate")
    assert [r.url.path for r in seen] == ["/api/3/laws/PEN/130.35"] * 3
    with pytest.raises(BadRequest):
        await j.get_legislation_provision("us-live/new-york/PEN/130.35", "99")
    t = await j.get_legislation_toc("us-live/new-york/PEN")
    assert t.note.startswith("Official source, read live") and t.id == "us-live/new-york/PEN"
    _nokey(p, p2, t)


@pytest.mark.parametrize("key_set", [False, True])
async def test_new_york_citations_and_searches_stay_on_the_record(monkeypatch, no_record, key_set):
    _ny_env(monkeypatch, key_set)
    seen = _ny_serve(monkeypatch, _no_request)
    row = {"path": "united-states/new-york/acts/penal-law/125.25.md", "heading": "125.25 Murder in the second degree"}
    _rows(monkeypatch, [row])
    j = U.UnitedStatesStates()
    r = await j.search_legislation("N.Y. Penal Law 125.25", limit=5, page=1, filters={"state": "NY"})
    assert [h.id for h in r.items] == ["united-states/new-york/acts/penal-law"]
    assert "Official source" not in r.note and "us-live" not in str(r.items) and not seen
    assert j.sources_used("search_legislation", ("q", {}), r) == [U.LAW_SOURCE]
    assert ("free key" in r.note) is (not key_set)
    _nokey(r)


def test_a_new_york_record_answer_says_a_free_key_gives_the_live_text_only_without_the_key(monkeypatch):
    _ny_env(monkeypatch, False)
    n = U._note("new-york", "x")
    assert "NY Senate Open Legislation" in n and ny.ENV in n and "live" in n and n.endswith("x")
    assert "free key" not in U._note("texas") and "free key" not in U._note("florida")
    _ny_env(monkeypatch, True)
    assert "free key" not in U._note("new-york")


def test_supports_follows_the_new_york_key_when_the_record_is_off(monkeypatch):
    monkeypatch.setattr(us_law, "LAW", {"new-york": ny})
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    j = U.UnitedStatesStates()
    _ny_env(monkeypatch, False)
    assert not j.supports("search_legislation")
    _ny_env(monkeypatch, True)
    assert j.supports("search_legislation")


def test_narrowing_still_works_on_the_sources_property(monkeypatch):
    _ny_env(monkeypatch, True)
    j = U.UnitedStatesStates()
    r = Results(items=[LawHit(id="us-live/florida/768", title="a")], total=1)
    assert server._scoped(j, "search_legislation", ("q", {}), r).sources == (us_law.LAW["florida"].SOURCE,)
    assert us_law.LAW["florida"].SOURCE in j.sources and ny.SOURCE in j.sources         # the original is not narrowed


async def test_the_new_york_warning_shows_only_on_answers_that_used_new_york_live(monkeypatch, no_record):
    _ny_env(monkeypatch, True)
    j = U.UnitedStatesStates()
    p = Provision(law_id="PEN", law_title="Penal", provision="130.35", text="x", url="https://x/")
    assert _marks(_warns(j, "get_legislation_provision", ("us-live/new-york/PEN",), p, render.provision)) == {"law-new-york"}
    p = Provision(law_id="768", law_title="Ch 768", provision="768.81", text="x", url="https://x/")
    assert _marks(_warns(j, "get_legislation_provision", ("us-live/florida/768",), p, render.provision)) == set()
    rec = Provision(law_id="united-states/new-york/acts/penal-law", law_title="Penal", provision="125.25", text="x", url="https://x/")
    assert _marks(_warns(j, "get_legislation_provision", ("united-states/new-york/acts/penal-law",), rec,
                         render.provision)) == {"law-record"}


async def test_the_new_york_key_never_appears_in_any_answer_or_error(monkeypatch, no_record):
    import httpx
    _ny_env(monkeypatch, True)
    j = U.UnitedStatesStates()
    texts = []

    async def run():
        for call in (lambda: j.get_legislation_provision("us-live/new-york/PEN", "130.35"),
                     lambda: j.get_legislation_toc("us-live/new-york/PEN"),
                     lambda: j.get_legislation_text("us-live/new-york/PEN")):
            try:
                texts.append(repr(await call()))
            except Exception as e:      # every failure path is also rendered
                texts.append(f"{type(e).__name__}: {e}")
    ok = lambda req: httpx.Response(200, json=NY_DOC if "130.35" in req.url.path else NY_TREE)
    echo = lambda status: (lambda req: httpx.Response(status, json={"success": False, "message": f"bad {NY_KEY}"}))
    redirect = lambda req: httpx.Response(302, headers={"Location": f"https://evil.example/?key={NY_KEY}"})

    def boom(req):
        raise httpx.ConnectError(f"cannot reach {req.url} key={NY_KEY}")
    for handler in (ok, echo(401), echo(404), echo(429), echo(500), redirect, boom):
        _ny_serve(monkeypatch, handler)
        await run()
    assert len(texts) == 21 and any("Official source" in t for t in texts) and any("HTTP 401" in t for t in texts)
    _nokey(*texts)


async def test_florida_answer_never_carries_new_york_warning(monkeypatch, no_record):
    monkeypatch.setenv(ny.ENV, NY_KEY)
    j = U.UnitedStatesStates()
    p = Provision(law_id="768", law_title="Ch 768", provision="768.81", text="x", url="https://x/")
    out = _warns(j, "get_legislation_provision", ("us-live/florida/768",), p, render.provision)
    assert ny.SOURCE.warning not in out and ny.SOURCE.name not in out


async def test_empty_live_notfound_answer_is_attributed_to_the_live_source_only(monkeypatch, no_record):
    _fl(monkeypatch)
    j = U.UnitedStatesStates()
    r = await _fl_search("Fla. Stat. 95.9999")
    assert r.items == [] and "Lexifina's record" in r.note       # the note mentions the record, as it should
    assert j.sources_used("search_legislation", ("q", {}), r) == [us_law.LAW["florida"].SOURCE]


async def test_empty_record_search_is_attributed_to_the_law_record_not_the_court_record(monkeypatch):
    class Law:
        async def search_legislation(self, query, *, limit, page, filters):
            return Results(items=[], total=0, note="Searched Lexifina's record: nothing found.")
    monkeypatch.setattr(U, "_law", lambda slug: Law())
    monkeypatch.setattr(lexifina, "enabled", lambda: True)
    j = U.UnitedStatesStates()
    r = await j.search_legislation("zzzz", limit=5, page=1, filters={"state": "TX"})
    assert r.items == [] and U._REC is not None
    assert j.sources_used("search_legislation", ("zzzz", {"state": "TX"}), r) == [U.LAW_SOURCE]


async def test_empty_record_citation_search_is_attributed_to_the_law_record(monkeypatch):
    class Law:
        async def search_legislation(self, query, *, limit, page, filters):
            return Results(items=[], total=0, note="")

    async def rows(*a):
        return []
    monkeypatch.setattr(U, "_law", lambda slug: Law())
    monkeypatch.setattr(U.us_cite, "rows", rows)
    monkeypatch.setattr(lexifina, "enabled", lambda: True)
    j = U.UnitedStatesStates()
    r = await j.search_legislation("Penal Code 19.02", limit=5, page=1, filters={"state": "TX"})
    assert j.sources_used("search_legislation", ("q", {}), r) == [U.LAW_SOURCE]


@pytest.mark.parametrize("q", ["768", "Section 768", "section 768", "Sec. 768", "s. 768", "§ 768", "§768", "F.S. 768",
                               "Fla. Stat. 768", "768."])
async def test_florida_chapter_number_alone_is_the_chapter_message(monkeypatch, no_record, q):
    calls = _fl(monkeypatch)
    with pytest.raises(BadRequest) as e:
        await _fl_search(q)
    assert "'768' is a chapter, not a section" in str(e.value) and "us-live/florida/768" in str(e.value)
    assert not calls


@pytest.mark.parametrize("q,n", [("0768", "768"), ("Fla. Stat. 0768", "768"), ("Section 0095", "95"), ("1", "1")])
async def test_chapter_message_strips_leading_zeros(monkeypatch, no_record, q, n):
    _fl(monkeypatch)
    with pytest.raises(BadRequest) as e:
        await _fl_search(q)
    assert f"'{n}' is a chapter" in str(e.value) and f"us-live/florida/{n}'" in str(e.value) and f"{n}.81" in str(e.value)
    assert "0" + n + "." not in str(e.value) or n.startswith("0")


@pytest.mark.parametrize("q,n", [("2000", "2000"), ("Fla. Stat. 2000", "2000"), ("F.S. 9999", "9999"), ("0", "0"), ("Section 0000", "0")])
async def test_chapter_number_out_of_range_is_not_pointed_to(monkeypatch, no_record, q, n):
    _fl(monkeypatch)
    with pytest.raises(BadRequest) as e:
        await _fl_search(q)
    m = str(e.value)
    assert f"'{n}'" in m and "out of range" in m and "1 to 1999" in m and "us-live/florida" not in m


@pytest.mark.parametrize("q", ["12345", "Section 12345", "negligence 768", "section 5 duty", "768.81"])
async def test_longer_numbers_and_words_are_not_the_chapter_message(monkeypatch, no_record, empty_record, q):
    _fl(monkeypatch, found=("768.81",))
    try:
        await _fl_search(q)
    except BadRequest as e:
        assert "is a chapter" not in str(e)


async def test_chapter_only_for_another_state_is_unchanged(monkeypatch):
    seen = []

    class Law:
        async def search_legislation(self, query, *, limit, page, filters):
            seen.append(query)
            return Results(items=[], total=0, note="")
    monkeypatch.setattr(U, "_law", lambda slug: Law())
    monkeypatch.setattr(lexifina, "enabled", lambda: True)
    await U.UnitedStatesStates().search_legislation("768", limit=5, page=1, filters={"state": "TX"})
    assert seen == ["768"]


@pytest.mark.parametrize("slug,ident", [("florida", "768"), ("new-york", "PEN")])
async def test_live_toc_hint_names_an_id_the_wiring_accepts(monkeypatch, no_record, slug, ident):
    got = []

    async def toc(id):
        return Toc(id=ident, title="T", entries=[], url="https://example.gov/")

    async def prov(id, provision):
        got.append((id, provision))
        return Provision(law_id=id, law_title="T", provision=provision, text="x", url="https://example.gov/")
    real = us_law.LAW[slug]
    mod = types.SimpleNamespace(SOURCE=real.SOURCE, MIN_INTERVAL={}, get_legislation_toc=toc, get_legislation_provision=prov)
    monkeypatch.setitem(us_law.LAW, slug, mod)
    j = U.UnitedStatesStates()
    t = await j.get_legislation_toc(f"us-live/{slug}/{ident}")
    out = render.toc(j, t, keyword=None)
    assert f'get_legislation_provision("us-states", "us-live/{slug}/{ident}", "<provision>")' in out
    await j.get_legislation_provision(f"us-live/{slug}/{ident}", "1.1")      # the hinted form works
    assert got == [(ident, "1.1")]


async def test_live_read_errors_have_no_double_period(monkeypatch, no_record):
    _fake(monkeypatch, fail=True)
    mod = us_law.LAW["texas"]

    async def boom(*a, **k):
        raise SourceError("the site said no.", 503)
    for fn in ("get_legislation_provision", "get_legislation_toc", "get_legislation_text", "search_legislation"):
        monkeypatch.setattr(mod, fn, boom)
    j = U.UnitedStatesStates()
    for c in (j.get_legislation_provision("us-live/texas/1", "1.1"), j.get_legislation_toc("us-live/texas/1"),
              j.get_legislation_text("us-live/texas/1"),
              j.search_legislation("anything", limit=5, page=1, filters={"state": "TX"}),
              j.search_legislation("Tex. Code 1.1", limit=5, page=1, filters={"state": "TX"})):
        with pytest.raises(SourceError) as e:
            await c
        assert ".." not in str(e.value).replace("...", "") and "no. Lexifina" in str(e.value)


async def test_citation_note_says_how_many_record_rows_are_listed_and_hidden(monkeypatch, no_record):
    _fl(monkeypatch)
    row2 = {"path": "united-states/florida/acts/other/95.11.md", "heading": "Second"}
    _rows(monkeypatch, [REC_ROW, row2, dict(row2, path="united-states/florida/acts/third/95.11.md")])
    j = U.UnitedStatesStates()
    r = await j.search_legislation("Fla. Stat. 95.11", limit=2, page=1, filters={"state": "FL"})
    assert len(r.items) == 2
    assert "3 codes or titles in the record have a section with that number" in r.note
    assert "1 is listed here and 2 are hidden by the limit" in r.note
    r = await j.search_legislation("Fla. Stat. 95.11", limit=1, page=1, filters={"state": "FL"})
    assert len(r.items) == 1 and "3 codes or titles" in r.note and "not listed (limit reached)" in r.note
    r = await j.search_legislation("Fla. Stat. 95.11", limit=10, page=1, filters={"state": "FL"})
    assert len(r.items) == 4 and "hidden" not in r.note and "3 codes or titles" in r.note


# --- Virginia turned on (2026-12-01) ---

def _va(monkeypatch, found=("18.2-32",), calls=None):
    """The Virginia module's wiring with a fake site: sections in `found` exist."""
    calls = calls if calls is not None else []
    mod = us_law.LAW["virginia"]

    async def prov(id, provision):
        calls.append(("prov", id, provision))
        if provision in found:
            return Provision(law_id="18.2/4", law_title="Code of Virginia, Title 18.2 Crimes, Chapter 4", provision=provision,
                             text="**x**", url="https://law.lis.virginia.gov/vacode/title18.2/chapter4/section" + provision + "/")
        raise NotFound(provision)

    async def toc(id):
        calls.append(("toc", id))
        return Toc(id=id, title="T", entries=[], url="https://law.lis.virginia.gov/vacode/")
    monkeypatch.setattr(mod, "get_legislation_provision", prov)
    monkeypatch.setattr(mod, "get_legislation_toc", toc)
    return calls


async def _va_search(q, page=1):
    return await U.UnitedStatesStates().search_legislation(q, limit=10, page=page, filters={"state": "VA"})


VA_ROW = {"path": "united-states/virginia/acts/title-18-2/018-002-032.md", "heading": "§ 18.2-32. First and second degree murder"}


def test_virginia_is_live_with_its_source_and_delay_merged_and_florida_still_is():
    j = U.UnitedStatesStates()
    va = us_law.LAW["virginia"]
    assert us_law.live("virginia") is va and {"florida", "virginia"} <= set(us_law.live())
    assert va.SOURCE in j.sources and j.min_interval[va.HOST] == 10.0
    assert all(n in j.notes.split("Live from the state's own site, not always the official version: ")[1] for n in ("florida", "pennsylvania", "virginia"))
    assert j.supports("get_legislation_provision") and j.supports("get_legislation_toc")
    assert getattr(va, "search_legislation", None) is None and getattr(va, "get_legislation_text", None) is None


async def test_virginia_citation_live_first_then_record(monkeypatch, no_record):
    calls = _va(monkeypatch)
    rec = _rows(monkeypatch, [VA_ROW])
    r = await _va_search("Va. Code Ann. § 18.2-32")
    assert [h.id for h in r.items] == ["us-live/virginia/18.2", "united-states/virginia/acts/title-18-2"]
    assert r.items[0].type == "official, live" and "not official" in r.items[1].type
    assert r.note.startswith("Official source, read live:") and "Lexifina's record, not official" in r.note
    assert calls == [("prov", "18.2", "18.2-32")] and rec == [("virginia", [], [], "18.2-32")]


@pytest.mark.parametrize("q", ["Va. Code Ann. § 18.2-32", "Va. Code § 18.2-32", "Code of Virginia § 18.2-32",
                               "Virginia Code 18.2-32", "§ 18.2-32", "Section 18.2-32", "18.2-32"])
async def test_virginia_citation_forms_give_the_live_hit(monkeypatch, no_record, empty_record, q):
    calls = _va(monkeypatch)
    r = await _va_search(q)
    assert [h.id for h in r.items] == ["us-live/virginia/18.2"] and calls == [("prov", "18.2", "18.2-32")]


@pytest.mark.parametrize("q,section", [("Va. Code Ann. § 8.01-229", "8.01-229"), ("Va. Code 18.2-308.2:1", "18.2-308.2:1"),
                                       ("Va. Code 2.2-3700", "2.2-3700")])
async def test_virginia_title_with_a_point_and_colon_sections_are_kept_whole(monkeypatch, no_record, empty_record, q, section):
    calls = _va(monkeypatch, found=(section,))
    r = await _va_search(q)
    assert r.items[0].id == "us-live/virginia/" + section.split("-")[0] and calls == [("prov", section.split("-")[0], section)]


async def test_virginia_other_code_name_is_not_answered_from_the_virginia_code(monkeypatch):
    calls = _va(monkeypatch)
    mod = us_law.LAW["virginia"]
    for q in ("Va. Crim. Code 18.2-32", "Va. Civ. Code 8.01-229"):
        cite = U.us_cite.parse(q, "virginia")
        assert await U.UnitedStatesStates()._search_live(mod, "virginia", q, cite, 10, 1) is None
    assert calls == []


async def test_virginia_not_found_is_empty_and_never_asks_the_record(monkeypatch, no_record):
    _va(monkeypatch)
    r = await _va_search("Va. Code § 18.2-9999")
    assert r.items == [] and "not found on the official site" in r.note and "Lexifina's record" in r.note


async def test_virginia_failure_stays_a_failure_with_the_record_offered(monkeypatch, no_record):
    async def boom(id, provision):
        raise SourceError("down", 503)
    monkeypatch.setattr(us_law.LAW["virginia"], "get_legislation_provision", boom)
    with pytest.raises(SourceError) as e:
        await _va_search("Va. Code § 18.2-32")
    assert "separate, unofficial option" in str(e.value)


@pytest.mark.parametrize("q", ["18", "Section 18", "768", "Va. Code 18"])
async def test_virginia_bare_number_is_not_the_florida_chapter_message(monkeypatch, no_record, empty_record, q):
    _va(monkeypatch)
    try:
        await _va_search(q)
    except Exception as e:
        assert "is a chapter, not a section" not in str(e) and "1 to 1999" not in str(e)


async def test_virginia_word_search_is_the_record_labelled_not_the_live_site(monkeypatch, empty_record):
    seen = []

    async def rec(self, query, *, limit, page, filters):
        seen.append(query)
        return Results(items=[LawHit(id="united-states/virginia/acts/x", title="x")], total=1, note="Searched Lexifina's record.")
    monkeypatch.setattr(U._StateLaw, "search_legislation", rec, raising=False)
    monkeypatch.setattr(lexifina, "enabled", lambda: True)
    r = await _va_search("felony murder")
    assert seen == ["felony murder"] and "Official source" not in r.note
    assert [h.id for h in r.items] == ["united-states/virginia/acts/x"]


async def test_virginia_toc_and_provision_via_live_ids_are_labelled_official(monkeypatch, no_record):
    calls = _va(monkeypatch)
    j = U.UnitedStatesStates()
    t = await j.get_legislation_toc("us-live/virginia/18.2")
    assert t.id == "us-live/virginia/18.2" and t.note.startswith("Official source, read live:") and "Lexifina" not in t.note
    t = await j.get_legislation_toc("us-live/virginia/18.2/4")
    assert t.id == "us-live/virginia/18.2/4"
    p = await j.get_legislation_provision("us-live/virginia/18.2/4", "18.2-32")
    assert p.note.startswith("Official source, read live:") and "Lexifina" not in p.note
    assert calls == [("toc", "18.2"), ("toc", "18.2/4"), ("prov", "18.2/4", "18.2-32")]


async def test_virginia_text_is_not_faked_from_the_record(monkeypatch, no_record):
    with pytest.raises(BadRequest) as e:
        await U.UnitedStatesStates().get_legislation_text("us-live/virginia/18.2/4")
    assert "no 'get_legislation_text'" in str(e.value) and "not faked" in str(e.value)


async def test_virginia_answers_carry_no_key_from_the_environment(monkeypatch, no_record, empty_record):
    monkeypatch.setenv(ny.ENV, NY_KEY)
    _va(monkeypatch)
    j = U.UnitedStatesStates()
    r = await _va_search("Va. Code § 18.2-32")
    assert NY_KEY not in repr(r) and ny.SOURCE.name not in " ".join(s.name for s in j.sources_used("search_legislation", ("q", {}), r))
    assert j.sources_used("search_legislation", ("q", {}), r) == [us_law.LAW["virginia"].SOURCE]


# --- a citation the record does not hold by number, but whose chapter it has (Iowa 562A.12) ---

def _ia_not_live(monkeypatch):
    """Iowa has a live module now; these tests are about the record's answer for a state without one."""
    real = us_law.live
    monkeypatch.setattr(us_law, "live", lambda slug=None: None if slug == "iowa" else real(slug))


def _ia_record(monkeypatch, items):
    async def search(query, *, limit, page, filters):
        return Results(items=list(items), total=len(items), note="Lexifina's record; it can lag the official text.")
    monkeypatch.setattr(U, "_law", lambda slug: types.SimpleNamespace(search_legislation=search))
    monkeypatch.setattr(lexifina, "enabled", lambda: True)


async def test_a_chapter_hit_for_a_citation_not_found_by_number_says_so_and_comes_first(monkeypatch, empty_record):
    _ia_not_live(monkeypatch)
    _ia_record(monkeypatch, [LawHit(id="united-states/iowa/acts/ch-331", title="Iowa Code chapter 331", snippet="1 matching provisions"),
                             LawHit(id="united-states/iowa/acts/ch-562a", title="Iowa Code chapter 562A", snippet="1 matching provisions")])
    r = await U.UnitedStatesStates().search_legislation("Iowa Code § 562A.12", limit=5, page=1, filters={"state": "IA"})
    assert r.note.startswith("No section with that number was found")
    first, other = r.items
    assert first.id == "united-states/iowa/acts/ch-562a"          # an id get_legislation_text accepts
    assert first.snippet.startswith("chapter containing this number may hold it; the section was not found by its number")
    assert "get_legislation_text" in first.snippet and "found by section" not in first.snippet
    assert other.id.endswith("ch-331") and other.snippet == "1 matching provisions"      # unrelated hit untouched


async def test_no_chapter_label_when_no_hit_is_the_cited_chapter(monkeypatch, empty_record):
    _ia_not_live(monkeypatch)
    _ia_record(monkeypatch, [LawHit(id="united-states/iowa/acts/ch-331", title="x", snippet="s")])
    r = await U.UnitedStatesStates().search_legislation("Iowa Code § 562A.12", limit=5, page=1, filters={"state": "IA"})
    assert [h.snippet for h in r.items] == ["s"] and r.note.startswith("No section with that number was found")


async def test_a_citation_found_by_number_is_not_relabelled(monkeypatch):
    _ia_not_live(monkeypatch)
    _rows(monkeypatch, [{"path": "united-states/iowa/acts/ch-562a/562A.12.md", "heading": "562A.12 Rental deposits"}])
    monkeypatch.setattr(lexifina, "enabled", lambda: True)
    monkeypatch.setattr(U, "_law", lambda slug: types.SimpleNamespace())
    r = await U.UnitedStatesStates().search_legislation("Iowa Code § 562A.12", limit=5, page=1, filters={"state": "IA"})
    assert "chapter containing" not in repr(r) and "Matched by section number" in r.note


# --- Pennsylvania turned on (2026-12-01) ---

def _pa(monkeypatch, found=("2502",), calls=None):
    """The Pennsylvania module's wiring with a fake site: sections in `found` exist."""
    calls = calls if calls is not None else []
    mod = us_law.LAW["pennsylvania"]

    async def prov(id, provision):
        calls.append(("prov", id, provision))
        if provision in found:
            return Provision(law_id=id, law_title=f"Pennsylvania Consolidated Statutes, Title {id}", provision=provision,
                             text="x", url="https://www.palegis.us/statutes/consolidated/view-statute?x")
        raise NotFound(provision)
    monkeypatch.setattr(mod, "get_legislation_provision", prov)
    return calls


async def _pa_search(q, page=1):
    return await U.UnitedStatesStates().search_legislation(q, limit=10, page=page, filters={"state": "PA"})


PA_ROW = {"path": "united-states/pennsylvania/acts/title-18/18-2502.md", "heading": "2502. Murder"}


def test_pennsylvania_is_live_with_its_source_and_delay_and_the_others_are_unchanged():
    j = U.UnitedStatesStates()
    pa = us_law.LAW["pennsylvania"]
    assert us_law.live("pennsylvania") is pa and {"florida", "pennsylvania", "virginia"} <= set(us_law.live())
    assert pa.SOURCE in j.sources and j.min_interval["www.palegis.us"] == 2.0 and us_law.MIN_INTERVALS["www.palegis.us"] == 2.0
    assert j.min_interval["law.lis.virginia.gov"] == 10.0 and j.min_interval["www.leg.state.fl.us"] == us_law.LAW["florida"].MIN_INTERVAL["www.leg.state.fl.us"]
    assert all(n in j.notes.split("Live from the state's own site, not always the official version: ")[1] for n in ("florida", "pennsylvania", "virginia"))
    assert getattr(pa, "search_legislation", None) is None and getattr(pa, "get_legislation_text", None) is None


def test_pennsylvania_registry_interval_reaches_the_throttle(monkeypatch):
    seen = {}
    monkeypatch.setattr(registry, "_all", {})
    monkeypatch.setattr(registry, "_aliases", {})
    monkeypatch.setattr(_http, "set_min_interval", lambda host, secs: seen.__setitem__(host, secs))
    registry.register(U.UnitedStatesStates())
    assert seen["www.palegis.us"] == 2.0


@pytest.mark.parametrize("q,title,section", [
    ("18 Pa.C.S. § 2502", "18", "2502"), ("18 Pa. C.S. § 2702.1", "18", "2702.1"), ("42 Pa.C.S. 5524", "42", "5524"),
    ("42 Pa. Cons. Stat. § 5524", "42", "5524"), ("18 Pa.C.S.A. § 2502", "18", "2502"),
    ("Pennsylvania 18 Pa.C.S. § 2502", "18", "2502"), ("01 Pa.C.S. § 101", "1", "101")])
async def test_pennsylvania_citation_passes_the_title_and_gives_the_live_hit(monkeypatch, no_record, empty_record, q, title, section):
    calls = _pa(monkeypatch, found=(section,))
    r = await _pa_search(q)
    assert [h.id for h in r.items] == [f"us-live/pennsylvania/{title}"] and r.items[0].type == "web copy, live"
    assert calls == [("prov", title, section)] and r.note.startswith("Read live from the state's own site (web copy, not always the official version):")


async def test_pennsylvania_citation_live_first_then_record(monkeypatch, no_record):
    _pa(monkeypatch)
    rec = _rows(monkeypatch, [PA_ROW])
    r = await _pa_search("18 Pa.C.S. § 2502")
    assert [h.id for h in r.items] == ["us-live/pennsylvania/18", "united-states/pennsylvania/acts/title-18"]
    assert "not official" in r.items[1].type and "Lexifina's record, not official" in r.note
    assert rec == [("pennsylvania", [], ["18"], "2502")]


@pytest.mark.parametrize("q", ["35 P.S. § 780-113", "Pa. Stat. tit. 35 § 780", "18 Pa. Crim. Code 2502", "§ 2502", "Pa. Cons. Stat. § 2502",
                               "19 Pa.C.S. § 2502", "55 Pa.C.S. § 101"])
async def test_pennsylvania_other_citations_are_not_answered_live(monkeypatch, q):
    calls = _pa(monkeypatch)
    async def rec(self, query, *, limit, page, filters):
        return Results(items=[], total=0, note="Searched Lexifina's record.")
    monkeypatch.setattr(U._StateLaw, "search_legislation", rec, raising=False)
    monkeypatch.setattr(lexifina, "enabled", lambda: True)
    monkeypatch.setattr(U.us_cite, "rows", lambda *a: _empty())
    r = await _pa_search(q)
    assert calls == [] and "Official source" not in r.note


async def _empty():
    return []


async def test_pennsylvania_not_found_is_empty_and_never_asks_the_record(monkeypatch, no_record):
    _pa(monkeypatch)
    r = await _pa_search("18 Pa.C.S. § 2599")
    assert r.items == [] and "not found on the official site" in r.note


async def test_pennsylvania_failure_stays_a_failure_with_the_record_offered(monkeypatch, no_record):
    async def boom(id, provision):
        raise SourceError("down", 503)
    monkeypatch.setattr(us_law.LAW["pennsylvania"], "get_legislation_provision", boom)
    with pytest.raises(SourceError) as e:
        await _pa_search("18 Pa.C.S. § 2502")
    assert "separate, unofficial option" in str(e.value)


async def test_pennsylvania_unverified_chapter_is_refused_not_guessed(monkeypatch, no_record, empty_record):
    with pytest.raises(BadRequest) as e:
        await _pa_search("18 Pa.C.S. § 10001")
    assert "unverified" in str(e.value)


async def test_pennsylvania_live_ids_are_labelled_official_and_the_toc_never_lists_below_titles(monkeypatch, no_record):
    calls = _pa(monkeypatch)
    j = U.UnitedStatesStates()
    p = await j.get_legislation_provision("us-live/pennsylvania/18", "2502")
    assert p.note.startswith("Read live from the state's own site (web copy, not always the official version):") and "Lexifina" not in p.note and calls == [("prov", "18", "2502")]
    t = await j.get_legislation_toc("us-live/pennsylvania/titles")
    assert t.id == "us-live/pennsylvania/titles" and len(t.entries) == 74 and t.note.startswith("Read live from the state's own site (web copy, not always the official version):")
    with pytest.raises(BadRequest) as e:
        await j.get_legislation_toc("us-live/pennsylvania/18")
    assert "5 MB" in str(e.value)
    with pytest.raises(BadRequest) as e:
        await j.get_legislation_text("us-live/pennsylvania/18")
    assert "not faked" in str(e.value)


def test_pennsylvania_answer_carries_the_site_warning_and_only_it():
    j = U.UnitedStatesStates()
    pa = us_law.LAW["pennsylvania"]
    assert j.sources_used("get_legislation_provision", ("us-live/pennsylvania/18", "2502"),
                          Provision(law_id="18", law_title="t", provision="2502", text="x", url="u")) == [pa.SOURCE]
    assert "not intended to replace official versions" in pa.SOURCE.warning


# New York with the key set: a citation answered from the record says how to read the live text (no request, no guessed code)

_NY_ID_FORM = "us-live/new-york/<code>/<section>"
_NY_TOC_CALL = "get_legislation_toc with the id us-live/new-york/<code>"


def _record_words(monkeypatch):
    """The record's own word search (used on page 2 and for a query without a citation) answers with nothing."""
    async def search(self, query, limit, page, filters):
        return Results(items=[], total=0, note="")
    monkeypatch.setattr(U._StateLaw, "search_legislation", search)


@pytest.mark.parametrize("limit,page", [(5, 1), (1, 1), (5, 2)])
async def test_new_york_citation_with_the_key_names_the_live_id_form_and_the_toc_call(monkeypatch, no_record, limit, page):
    _ny_env(monkeypatch, True)
    seen = _ny_serve(monkeypatch, _no_request)
    _rows(monkeypatch, [{"path": "united-states/new-york/acts/penal-law/125.25.md", "heading": "125.25 Murder"}])
    _record_words(monkeypatch)
    j = U.UnitedStatesStates()
    r = await j.search_legislation("N.Y. Penal Law § 125.25", limit=limit, page=page, filters={"state": "NY"})
    assert _NY_ID_FORM in r.note and _NY_TOC_CALL in r.note and "get_legislation_provision" in r.note
    assert "free key" not in r.note and "none was guessed" in r.note and "  " not in r.note
    assert "Official source" not in r.note and "us-live" not in str(r.items) and not seen
    _nokey(r)


async def test_new_york_citation_without_the_key_keeps_the_free_key_hint_only(monkeypatch, no_record):
    _ny_env(monkeypatch, False)
    seen = _ny_serve(monkeypatch, _no_request)
    _rows(monkeypatch, [{"path": "united-states/new-york/acts/penal-law/125.25.md", "heading": "125.25 Murder"}])
    r = await U.UnitedStatesStates().search_legislation("N.Y. Penal Law § 125.25", limit=5, page=1, filters={"state": "NY"})
    assert "A free key from the NY Senate Open Legislation" in r.note and ny.ENV in r.note
    assert "us-live" not in r.note and _NY_ID_FORM not in r.note and not seen
    _nokey(r)


async def test_new_york_word_search_with_the_key_gets_no_live_id_hint(monkeypatch, no_record):
    _ny_env(monkeypatch, True)
    _ny_serve(monkeypatch, _no_request)
    _rows(monkeypatch, [])
    _record_words(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation("murder", limit=5, page=1, filters={"state": "NY"})
    assert _NY_ID_FORM not in r.note
    _nokey(r)


async def test_other_states_citations_get_no_new_york_hint_even_with_the_key(monkeypatch, no_record):
    _ny_env(monkeypatch, True)
    seen = _ny_serve(monkeypatch, _no_request)
    _rows(monkeypatch, [])
    _record_words(monkeypatch)
    j = U.UnitedStatesStates()
    for q, st in (("Fla. Penal Code 782.04", "FL"), ("Va. Penal Code 18.2-32", "VA"), ("Pa. Penal Code 2502", "PA"),
                  ("Texas Penal Code 19.02", "TX")):
        r = await j.search_legislation(q, limit=5, page=1, filters={"state": st})
        assert "us-live/new-york" not in r.note and "get_legislation_toc with" not in r.note
    assert not seen


async def test_new_york_citation_with_the_record_off_still_refuses_as_before(monkeypatch, no_record):
    _ny_env(monkeypatch, True)
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    _ny_serve(monkeypatch, _no_request)
    with pytest.raises(BadRequest, match="no key-free live source"):
        await U.UnitedStatesStates().search_legislation("N.Y. Penal Law 125.25", limit=5, page=1, filters={"state": "NY"})


_WRONG_CODE = {"VA": ("Va. Penal Code 18.2-32", "Virginia Law, Code of Virginia"),
               "FL": ("Fla. Penal Code 782.04", "Online Sunshine, Florida Statutes"),
               "PA": ("Pa. Penal Code 2502", "Pennsylvania Consolidated Statutes")}


def _wrong_code_text(held, named):
    return (f'No live lookup was made: the citation names the "{named}", which is not the code this source holds '
            f"({held}), so nothing was looked up there for that number. Search again with the state's own citation form, "
            "or with words from the section.")


@pytest.mark.parametrize("st", ["VA", "FL", "PA"])
async def test_wrong_code_name_says_the_code_is_not_held_and_nothing_was_looked_up(monkeypatch, no_record, st):
    q, held = _WRONG_CODE[st]
    named = q.rsplit(" ", 1)[0]
    _rows(monkeypatch, [])
    _record_words(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation(q, limit=5, page=1, filters={"state": st})
    assert _wrong_code_text(held, named) in r.note
    assert "was found" not in r.note and "not found" not in r.note


@pytest.mark.parametrize("st", ["VA", "FL", "PA"])
async def test_wrong_code_name_with_a_record_hit_still_says_nothing_was_looked_up(monkeypatch, no_record, st):
    q, held = _WRONG_CODE[st]
    named = q.rsplit(" ", 1)[0]
    _rows(monkeypatch, [{"path": "united-states/x/acts/penal-code/1.md", "heading": "1 Murder"}])
    r = await U.UnitedStatesStates().search_legislation(q, limit=5, page=1, filters={"state": st})
    assert _wrong_code_text(held, named).split(" Search again")[0] in r.note
    assert "Matched by section number in Lexifina's record." in r.note and "was found" not in r.note


@pytest.mark.parametrize("key_set", [False, True])
async def test_new_york_citation_with_nothing_in_the_record_names_the_record_and_claims_no_live_lookup(monkeypatch, no_record, key_set):
    _ny_env(monkeypatch, key_set)
    seen = _ny_serve(monkeypatch, _no_request)
    _rows(monkeypatch, [])
    _record_words(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation("N.Y. Penal Law 125.25", limit=5, page=1, filters={"state": "NY"})
    assert "No section with that number was found in Lexifina's record; these only contain the words." in r.note
    assert "live lookup" not in r.note and "No live" not in r.note and not seen
    _nokey(r)


async def test_new_york_citation_on_page_two_does_not_say_the_record_was_searched(monkeypatch, no_record):
    _ny_env(monkeypatch, True)
    _ny_serve(monkeypatch, _no_request)
    calls = _rows(monkeypatch, [])
    _record_words(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation("N.Y. Penal Law 125.25", limit=5, page=2, filters={"state": "NY"})
    assert not calls and "No section with that number" not in r.note and "was found" not in r.note
    _nokey(r)


# Failure lines from server._fetch: the record is never listed as official, and the HTTP status is printed once

async def _ny_fetch_failure(monkeypatch, status):
    import httpx
    from world_legal_mcp import server
    _ny_env(monkeypatch, True)
    _ny_serve(monkeypatch, lambda req: httpx.Response(status, json={}))
    return await server._fetch(U.UnitedStatesStates(), "get_legislation_provision", "us-live/new-york/PEN", "130.35")


@pytest.mark.parametrize("status", [401, 403, 429, 500, 503])
async def test_new_york_failure_prints_the_http_status_once(monkeypatch, status):
    out = await _ny_fetch_failure(monkeypatch, status)
    assert out.startswith("Error (us-states):") and f"HTTP {status}" in out
    assert out.count(f"HTTP {status}") == 1, out


async def test_new_york_failure_does_not_list_lexifina_as_official(monkeypatch):
    out = await _ny_fetch_failure(monkeypatch, 429)
    official = out.split(". Not official:")[0].split("Official source: ")[1]
    assert "NY Senate" in official and "Lexifina" not in official and "CourtListener" not in official, out
    assert "Not official:" in out and "[not the official publisher]" in out


@pytest.mark.parametrize("msg", [
    "Online Sunshine failed for chapter 95 (HTTP 500)",
    "The Virginia Law site failed for title 18.2 (HTTP 500)",
    "The Pennsylvania General Assembly site failed for title 18 (HTTP 500); open https://www.palegis.us",
    "NY Senate Open Legislation refused law PEN (HTTP 429); stopped, not retried. Wait before trying again."])
async def test_a_status_already_in_a_module_message_is_not_added_again(monkeypatch, msg):
    from world_legal_mcp import server
    status = 429 if "429" in msg else 500
    mod = _fake(monkeypatch)

    async def boom(*a, **k):
        raise SourceError(msg, status)
    monkeypatch.setattr(mod, "get_legislation_provision", boom)
    out = await server._fetch(U.UnitedStatesStates(), "get_legislation_provision", "us-live/texas/1", "1.1")
    assert out.count(f"HTTP {status}") == 1, out


async def test_a_status_the_message_lacks_is_still_added_once(monkeypatch):
    from world_legal_mcp import server
    mod = _fake(monkeypatch, fail=True)       # "boom", 503
    out = await server._fetch(U.UnitedStatesStates(), "get_legislation_provision", "us-live/texas/1", "1.1")
    assert out.count("HTTP 503") == 1, out


# --- a provision inside the id: only New York reads it; the other live states answer a clear BadRequest ---
@pytest.mark.parametrize("slug,law,prov", [("florida", "768", "768.81"), ("virginia", "18.2", "18.2-32"),
                                           ("pennsylvania", "18", "2502")])
@pytest.mark.parametrize("given", ["", "with-provision"])
async def test_provision_in_id_is_a_bad_request_outside_new_york_and_asks_the_site_nothing(monkeypatch, slug, law, prov, given):
    import httpx
    seen = []
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(
        lambda r: seen.append(r) or httpx.Response(500))))
    with pytest.raises(BadRequest) as e:
        await U.UnitedStatesStates().get_legislation_provision(f"us-live/{slug}/{law}/{prov}", prov if given else "")
    assert seen == [] and f"{law}/{prov}" in str(e.value)


# --- through the server: a live answer names only the source that answered ---
_NY_DOC = {"success": True, "message": "", "responseType": "law-doc-info-detail", "result": {
    "lawId": "PEN", "lawName": "Penal", "locationId": "130.35", "title": "Sample heading", "docType": "SECTION",
    "docLevelId": "130.35", "activeDate": "2024-01-02", "text": "Sample body text.", "parentLocationIds": [], "parents": []}}
_NY_TREE = {"success": True, "message": "", "responseType": "law-tree", "result": {
    "lawVersion": {"lawId": "PEN", "activeDate": "2024-01-02"},
    "info": {"lawId": "PEN", "name": "Penal", "lawType": "CONSOLIDATED", "chapter": "40"},
    "documents": {"lawId": "PEN", "locationId": "-CH40", "title": "Penal", "docType": "CHAPTER", "docLevelId": "40",
                  "text": None, "repealed": False, "documents": {"size": 1, "items": [
                      {"lawId": "PEN", "locationId": "130.35", "title": "Sample heading", "docType": "SECTION",
                       "docLevelId": "130.35", "text": "Body.", "repealed": False,
                       "documents": {"items": [], "size": 0}}]}}}}


@pytest.fixture
def live_ny_and_pa(monkeypatch, no_record):
    import httpx
    from world_legal_mcp import server
    from world_legal_mcp.models import TocEntry
    from world_legal_mcp.us_law import new_york as ny
    monkeypatch.setenv(ny.ENV, "FAKEKEY-sentinel-0000")
    monkeypatch.setenv("WLM_LEXIFINA", "1")
    _http.set_min_interval(ny.HOST, 0)
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(
        lambda r: httpx.Response(200, json=_NY_TREE if r.url.path.endswith("/PEN") else _NY_DOC))))
    pa = us_law.LAW["pennsylvania"]

    async def pa_prov(id, provision):
        return Provision(law_id=id, law_title="Pa law", provision=provision, text="body", url="https://x/" + id)

    async def pa_toc(id):
        return Toc(id=id, title="Pa law", url="https://x/" + id, entries=[TocEntry("e", 0, "1")])
    monkeypatch.setattr(pa, "get_legislation_provision", pa_prov)
    monkeypatch.setattr(pa, "get_legislation_toc", pa_toc)
    server._cache.clear()
    return server


@pytest.mark.parametrize("args", [("us-live/new-york/PEN", "130.35"), ("us-live/new-york/PEN/130.35", "")])
async def test_new_york_live_provision_names_no_lexifina_and_no_pennsylvania(live_ny_and_pa, args):
    out = await live_ny_and_pa.get_legislation_provision("us-states", *args)
    assert "Sample body text." in out and "NY Senate Open Legislation" in out
    assert "Lexifina" not in out and "Pennsylvania" not in out


async def test_new_york_live_toc_names_no_lexifina_and_no_pennsylvania(live_ny_and_pa):
    out = await live_ny_and_pa.get_legislation_toc("us-states", "us-live/new-york/PEN")
    assert "Sample heading" in out and "NY Senate Open Legislation" in out
    assert "Lexifina" not in out and "Pennsylvania" not in out


async def test_pennsylvania_live_answers_name_no_new_york(live_ny_and_pa):
    for out in (await live_ny_and_pa.get_legislation_provision("us-states", "us-live/pennsylvania/18", "2502"),
                await live_ny_and_pa.get_legislation_toc("us-states", "us-live/pennsylvania/18")):
        assert "Pennsylvania Consolidated Statutes" in out
        assert "New York" not in out and "NY Senate" not in out and "Lexifina" not in out


# ---- the exact set of live states ----

def test_the_exact_set_of_live_states(monkeypatch):
    # A new state is added to these lists on purpose, in the same change that wires it: an unexpected extra state fails here.
    from world_legal_mcp.us_law import new_york as ny
    assert set(us_law.STATES) == {"florida", "minnesota", "montana", "new-york", "pennsylvania", "virginia", "west-virginia",
                                    "south-dakota", "maryland", "wyoming", "south-carolina", "utah",
                                    "delaware", "iowa", "north-dakota", "louisiana", "washington", "hawaii",
                                    "missouri", "connecticut", "kentucky", "maine",
                                    "vermont", "rhode-island", "new-jersey",
                                    "michigan", "illinois", "nebraska", "massachusetts", "oregon", "idaho"}
    keyless = {"florida", "minnesota", "montana", "pennsylvania", "virginia", "west-virginia",
               "south-dakota", "maryland", "wyoming", "south-carolina", "utah",
               "delaware", "iowa", "north-dakota", "louisiana", "washington", "hawaii",
               "missouri", "connecticut", "kentucky", "maine",
               "vermont", "rhode-island", "new-jersey",
               "michigan", "illinois", "nebraska", "massachusetts", "oregon", "idaho"}
    for blank in (None, "", "   "):
        monkeypatch.delenv(ny.ENV, raising=False)
        if blank is not None:
            monkeypatch.setenv(ny.ENV, blank)
        assert set(us_law.live()) == keyless
    monkeypatch.setenv(ny.ENV, "dummy-not-a-key")      # only read at call time; nothing is requested
    monkeypatch.setattr(_http, "get", _no_request)
    assert set(us_law.live()) == keyless | {"new-york"}


# ---- a citation that names two sections is never answered as only the last one ----

def _fake_live(monkeypatch, slug, found):
    """The live module of `slug` with a fake site: a section in `found` exists; every call is recorded."""
    calls = []

    async def prov(id, provision):
        calls.append((id, provision))
        if provision in found:
            return Provision(law_id=id, law_title=f"{slug} {id}", provision=provision, text="x", url="https://example.gov/" + provision)
        raise NotFound(provision)
    monkeypatch.setattr(us_law.LAW[slug], "get_legislation_provision", prov)
    return calls


async def _state_search(code, q, page=1):
    return await U.UnitedStatesStates().search_legislation(q, limit=10, page=page, filters={"state": code})


TWO = [("montana", "MT", "Mont. Code Ann. 45-5-102 and 45-5-103", "45", "45-5-102", ["45-5-103"]),
       ("minnesota", "MN", "Minn. Stat. 609.02 and 609.03", "609", "609.02", ["609.03"]),
       ("florida", "FL", "Fla. Stat. 768.81 and 768.82", "768", "768.81", ["768.82"]),
       ("virginia", "VA", "Va. Code 18.2-32 and 18.2-33", "18.2", "18.2-32", ["18.2-33"]),
       ("pennsylvania", "PA", "18 Pa.C.S. 2502 and 2503", "18", "2502", ["2503"]),
       ("minnesota", "MN", "Minn. Stat. §§ 609.02, 609.03", "609", "609.02", ["609.03"]),
       ("florida", "FL", "Fla. Stat. 768.81(1) and 768.82(2)", "768", "768.81", ["768.82"]),
       ("montana", "MT", "Mont. Code Ann. § 45-5-102; § 45-5-103", "45", "45-5-102", ["45-5-103"]),
       ("montana", "MT", "MCA 45-5-102, 45-5-103 & 45-5-104", "45", "45-5-102", ["45-5-103", "45-5-104"]),
       ("florida", "FL", "Fla. Stat. 768.81 through 768.83", "768", "768.81", ["768.83"])]


@pytest.mark.parametrize("slug,code,q,chapter,first,others", TWO)
async def test_a_citation_naming_two_sections_answers_the_first_and_says_so(monkeypatch, no_record, empty_record,
                                                                          slug, code, q, chapter, first, others):
    calls = _fake_live(monkeypatch, slug, {first, *others})
    r = await _state_search(code, q)
    assert calls == [(chapter, first)]                      # only the first section was read
    assert [h.id for h in r.items] == [f"us-live/{slug}/{chapter}"] and r.items[0].snippet == f"provision: {first}"
    assert "names more than one section" in r.note and f"only the first, {first}, was read" in r.note
    assert "Not read: " + ", ".join(others) in r.note


async def test_two_sections_first_not_found_is_still_said(monkeypatch, no_record, empty_record):
    calls = _fake_live(monkeypatch, "montana", {"45-5-103"})      # only the second exists: it must not be returned
    r = await _state_search("MT", "Mont. Code Ann. 45-5-102 and 45-5-103")
    assert calls == [("45", "45-5-102")] and r.items == []
    assert "more than one section" in r.note and "Not read: 45-5-103" in r.note


@pytest.mark.parametrize("slug,code,q,chapter,section", [
    ("montana", "MT", "Mont. Code Ann. 45-5-102", "45", "45-5-102"),
    ("montana", "MT", "Mont. Code Ann. §§ 1-1-101", "1", "1-1-101"),
    ("minnesota", "MN", "Minn. Stat. 609.02", "609", "609.02"),
    ("minnesota", "MN", "Minn. Stat. § 609.02(2)", "609", "609.02"),
    ("florida", "FL", "Fla. Stat. 768.81", "768", "768.81"),
    ("florida", "FL", "Florida Statutes 768.81(3)(a)", "768", "768.81"),
    ("virginia", "VA", "Va. Code Ann. § 18.2-32", "18.2", "18.2-32"),
    ("pennsylvania", "PA", "18 Pa.C.S. 2502", "18", "2502"),
    ("pennsylvania", "PA", "18 Pa.C.S. § 2502(a)", "18", "2502")])
async def test_a_single_citation_is_answered_as_before_with_no_extra_note(monkeypatch, no_record, empty_record,
                                                                         slug, code, q, chapter, section):
    calls = _fake_live(monkeypatch, slug, {section})
    r = await _state_search(code, q)
    assert calls == [(chapter, section)] and [h.id for h in r.items] == [f"us-live/{slug}/{chapter}"]
    assert "more than one section" not in r.note and "Not read" not in r.note


# Count rule: any two section numbers in the citation, whatever sits between them.
MISSES = [("florida", "FL", "Fla. Stat. 768.81 / 768.82", "768", "768.81", ["768.82"]),
          ("florida", "FL", "Fla. Stat. 768.81 768.82", "768", "768.81", ["768.82"]),
          ("montana", "MT", "MCA 45-5-102 and, 45-5-103", "45", "45-5-102", ["45-5-103"]),
          ("florida", "FL", "Fla. Stat. 768.81 or 768.82", "768", "768.81", ["768.82"]),
          ("florida", "FL", "Fla. Stat. 768.81 and Fla. Stat. 768.82", "768", "768.81", ["768.82"]),
          ("florida", "FL", "Fla. Stat. 768.81 plus 768.82", "768", "768.81", ["768.82"]),
          ("florida", "FL", "Fla. Stat. 768.81 and 768.82 vs 768.83", "768", "768.81", ["768.82", "768.83"]),
          ("montana", "MT", "MCA 45-5-102 and also 45-5-103", "45", "45-5-102", ["45-5-103"]),
          ("pennsylvania", "PA", "18 Pa.C.S. 2502 and 42 Pa.C.S. 5524", "18", "2502", ["5524"]),
          ("minnesota", "MN", "Minn. Stat. 609.02, 609.03 subd. 2", "609", "609.02", ["609.03"]),
          ("minnesota", "MN", "Minn. Stat. 609.02 subd. 1 and 609.03", "609", "609.02", ["609.03"]),
          ("florida", "FL", "FLA. STAT. 768.81 AND 768.82", "768", "768.81", ["768.82"]),
    ("florida", "FL", "Fla. Stat. 2024 768.81 and 768.82", "768", "768.81", ["768.82"])]


MISSES += [
    ("virginia", "VA", "Va. Code 18.2-32/18.2-33", "18.2", "18.2-32", ["18.2-33"]),
    ("florida", "FL", "Fla. Stat. 768.81/768.82", "768", "768.81", ["768.82"]),
    ("montana", "MT", "MCA 45-5-102/45-5-103", "45", "45-5-102", ["45-5-103"]),
    ("minnesota", "MN", "Minn. Stat. 609.02/609.03", "609", "609.02", ["609.03"]),
    ("pennsylvania", "PA", "1 Pa.C.S. 1921/1922", "1", "1921", ["1922"]),
    ("pennsylvania", "PA", "18 Pa.C.S. 2502/42 Pa.C.S. 5524", "18", "2502", ["5524"]),
    ("pennsylvania", "PA", "1 Pa.C.S. 1921 and 1922", "1", "1921", ["1922"]),
    ("pennsylvania", "PA", "1 Pa.C.S. 1921 and 2502", "1", "1921", ["2502"]),
    ("pennsylvania", "PA", "18 Pa.C.S. 2502 and 1 Pa.C.S. 1921", "18", "2502", ["1921"]),
    ("pennsylvania", "PA", "1 Pa.C.S. 1921, 1 Pa.C.S. 1922", "1", "1921", ["1922"]),
    ("pennsylvania", "PA", "18 Pa.C.S. 2502 and 42 Pa.C.S. 2001", "18", "2502", ["2001"])]


MISSES += [
    ("virginia", "VA", "Va. Code 18.2-32/33", "18.2", "18.2-32", ["33"]),
    ("florida", "FL", "Fla. Stat. 768.81/768.82/768.83", "768", "768.81", ["768.82", "768.83"]),
    ("florida", "FL", "Fla. Stat. 768.81/.82", "768", "768.81", [".82"]),
    ("minnesota", "MN", "Minn. Stat. 609.02/609.03/609.04", "609", "609.02", ["609.03", "609.04"]),
    ("minnesota", "MN", "Minn. Stat. 609.02/.03", "609", "609.02", [".03"]),
    ("montana", "MT", "MCA 45-5-102/103", "45", "45-5-102", ["103"]),
    # short slash tails are listed as written, never composed into a section number
    ("virginia", "VA", "Va. Code 18.2-32.1/33", "18.2", "18.2-32.1", ["33"]),
    ("virginia", "VA", "Va. Code 18.2-32/.82", "18.2", "18.2-32", [".82"]),
    ("montana", "MT", "MCA 45-5-102/.103", "45", "45-5-102", [".103"]),
    ("montana", "MT", "MCA 45-5-102/3", "45", "45-5-102", ["3"]),
    ("florida", "FL", "Fla. Stat. 782.04/7", "782", "782.04", ["7"]),
    ("minnesota", "MN", "Minn. Stat. 609.02/3", "609", "609.02", ["3"]),
    ("virginia", "VA", "Va. Code 18.2-32/18.2-33", "18.2", "18.2-32", ["18.2-33"]),
    ("pennsylvania", "PA", "42 Pa.C.S. 5524/25", "42", "5524", ["25"]),
    ("pennsylvania", "PA", "18 Pa.C.S. 2502/2503/2504", "18", "2502", ["2503", "2504"]),
    ("pennsylvania", "PA", "42 Pa.C.S. 5524/5525/5526", "42", "5524", ["5525", "5526"])]


@pytest.mark.parametrize("slug,code,q,chapter,first,others", MISSES)
async def test_count_rule_two_sections_whatever_sits_between(monkeypatch, no_record, empty_record,
                                                             slug, code, q, chapter, first, others):
    calls = _fake_live(monkeypatch, slug, {first, *others})
    r = await _state_search(code, q)
    assert calls == [(chapter, first)]
    assert f"only the first, {first}, was read" in r.note and "Not read: " + ", ".join(others) in r.note


@pytest.mark.parametrize("slug,code,q,chapter,section", [
    ("pennsylvania", "PA", "18 Pa.C.S. 2502", "18", "2502"),
    ("virginia", "VA", "Va. Code 18.2-32", "18.2", "18.2-32"),
    ("florida", "FL", "Fla. Stat. 768.81(1)(a)", "768", "768.81"),
    ("florida", "FL", "Fla. Stat. 2024 768.81", "768", "768.81"),
    ("montana", "MT", "Mont. Code Ann. §§ 1-1-101", "1", "1-1-101"),
    ("florida", "FL", "2023-2024 Fla. Stat. 768.81", "768", "768.81"),
    ("florida", "FL", "2022-23 Fla. Stat. 768.81", "768", "768.81"),
    ("florida", "FL", "2023-24 Fla. Stat. 768.81", "768", "768.81"),
    ("virginia", "VA", "2023-2024 Va. Code 18.2-32", "18.2", "18.2-32"),
    ("pennsylvania", "PA", "1 Pa.C.S. 1921", "1", "1921"),
    ("pennsylvania", "PA", "1 Pa.C.S. § 1921 (2024)", "1", "1921")])
async def test_count_rule_single_citations_stay_single(monkeypatch, no_record, empty_record, slug, code, q, chapter, section):
    calls = _fake_live(monkeypatch, slug, {section})
    r = await _state_search(code, q)
    assert calls == [(chapter, section)] and "more than one section" not in r.note


@pytest.mark.parametrize("slug,code,q,chapter,section", [
    ("virginia", "VA", "Va. Code Title 18.2, 18.2-32", "18.2", "18.2-32"),
    ("montana", "MT", "Mont. Code Ann. Title 45, 45-5-102", "45", "45-5-102"),
    ("pennsylvania", "PA", "Pa.C.S. 18 \u00a7 2502", "18", "2502"),
    ("pennsylvania", "PA", "Pa.C.S. Title 18, Section 2502", "18", "2502"),
    ("pennsylvania", "PA", "Pa. Stat. Ann. tit. 18, \u00a7 2502", "18", "2502"),
    ("florida", "FL", "Fla. Stat. 893.13(1)(a)1.", "893", "893.13"),
    ("florida", "FL", "Fla. Stat. 775.082(3)(a)1.b.", "775", "775.082"),
    ("florida", "FL", "Fla. Stat. 768.81(1)(a)1", "768", "768.81")])
async def test_count_rule_wrapper_leaves_single_citation_answer_alone(monkeypatch, no_record, empty_record, slug, code, q, chapter, section):
    """The query the live search gets is the one it gets without the wrapper, and there is no note."""
    from world_legal_mcp.jurisdictions import us_states
    seen = []

    async def fake(self, query, *, limit, page, filters):
        seen.append(query)
        return Results(items=[], total=0, note="")
    monkeypatch.setattr(us_states.UnitedStatesStates, "_search_legislation", fake)
    calls = _fake_live(monkeypatch, slug, {section})
    r = await _state_search(code, q)
    assert seen == [q] and "more than one section" not in (r.note or "")


@pytest.mark.parametrize("q,lead", [
    ("N.Y. Penal Law 125.25", False), ("Minn. Stat. 609.02 subd. 2", False), ("720 ILCS 5/9-1", False),
    ("Tex. Penal Code 19.02", False), ("Alaska Stat. 11.41.100", False), ("Tex. Bus. & Com. Code 17.46", False),
    ("Fla. Stat. 768.81 and 2024", False), ("Fla. Stat. 768.81(1) and (2)", False), ("18 Pa.C.S. 2502", True), ("Va. 18.2-32.1", False), ("Mont. 45-5-102", False),
    ("Mont. 1-13-101", False), ("Mont. 2-15-1001", False),
    ("murder and manslaughter", False), ("negligence", False), ("Fla. Stat. 768.81 chapter 768", False),
    ("Va. Code 18.2-32-18.2-33", False), ("2023-2024 Fla. Stat. 768.81", False), ("2022-23 Fla. Stat. 768.81", False),
    ("1 Pa.C.S. 1921", True), ("18 Pa.C.S. 2502, 2024", True), ("1 Pa.C.S. 1921 eff. 2023", True), ("18 Pa.C.S. 2502 and 2024", True),
    ("Fla. Stat. 768.81, 2024", False), ("Va. Code Title 18.2, 18.2-32", False), ("Mont. Code Ann. Title 45, 45-5-102", False),
    ("Pa.C.S. 18 \u00a7 2502", True), ("Pa.C.S. Title 18, Section 2502", True), ("Pa. Stat. Ann. tit. 18, \u00a7 2502", True),
    ("Fla. Stat. 893.13(1)(a)1.", False), ("Fla. Stat. 775.082(3)(a)1.b.", False), ("Fla. Stat. 768.81(1)(a)1", False), ("Fla. Stat. 768.81 and 2024", False), ("Fla. Stat. 768.81 eff. 2023", False)])
def test_count_rule_several_is_none_for_one_section_or_words(q, lead):
    from world_legal_mcp import us_cite
    assert us_cite.several(q, lead) is None


async def test_count_rule_words_and_other_state_pass_through_untouched(monkeypatch, no_record, empty_record):
    calls = _fake_live(monkeypatch, "florida", {"768.81"})
    seen = []

    async def search(query, *, limit, page, filters):
        seen.append(query)
        return Results(items=[], total=0, note="")
    monkeypatch.setattr(us_law.LAW["florida"], "search_legislation", search)
    r = await _state_search("FL", "murder and manslaughter")
    assert calls == [] and seen == ["murder and manslaughter"] and "more than one section" not in (r.note or "")


@pytest.mark.parametrize("q,lead,expect", [
    ("MCA 45-5-102a/103", False, ("MCA 45-5-102a", "45-5-102a", ["103"])),
    ("Va. Code 18.2-32.1/33", False, ("Va. Code 18.2-32.1", "18.2-32.1", ["33"])),
    ("18 Pa.C.S. 2502/2503/2504", True, ("18 Pa.C.S. 2502", "2502", ["2503", "2504"])),
    ("Fla. Stat. 782.04/7", False, ("Fla. Stat. 782.04", "782.04", ["7"]))])
def test_short_slash_tails_are_listed_as_written(q, lead, expect):
    from world_legal_mcp import us_cite
    assert us_cite.several(q, lead) == expect


# ---- Delaware, Iowa, North Dakota, Louisiana ----

W3 = ("delaware", "iowa", "north-dakota", "louisiana")


@pytest.mark.parametrize("slug", W3)
def test_w3_state_is_registered_and_merged(slug):
    m = us_law.LAW[slug]
    assert us_law.live(slug) is m and m.SOURCE in us_law.SOURCES and m.SOURCE in U.UnitedStatesStates().sources
    assert us_law.MIN_INTERVALS[m.HOST] == m.MIN_INTERVAL[m.HOST]


@pytest.mark.parametrize("slug, q, ident, sec", [
    ("delaware", "8 Del. C. § 102", "8", "102"), ("delaware", "6 Del. C. § 2-301", "6", "2-301"),
    ("delaware", "6 Del. C. 2A-101", "6", "2A-101"), ("delaware", "Del. Code Ann. tit. 8, § 102", "8", "102"),
    ("iowa", "Iowa Code § 714.16", "714", "714.16"), ("iowa", "I.C.A. § 714.16", "714", "714.16"),
    ("iowa", "Iowa Code 2.4", "2", "2.4"),
    ("north-dakota", "N.D.C.C. § 12.1-16-01", "12.1-16", "12.1-16-01"),
    ("north-dakota", "NDCC 12.1-16-01", "12.1-16", "12.1-16-01"),
    ("north-dakota", "North Dakota Century Code 12.1-16-01", "12.1-16", "12.1-16-01"),
    ("north-dakota", "N.D. Cent. Code § 1-01-01", "1-01", "1-01-01"),
    ("louisiana", "La. R.S. 14:30", "14", "14:30"), ("louisiana", "R.S. 14:30", "14", "14:30"),
    ("louisiana", "RS 14:30", "14", "14:30"), ("louisiana", "LSA-R.S. 14:30.1", "14", "14:30.1"),
    ("louisiana", "La. Rev. Stat. 9:2800.6", "9", "9:2800.6")])
async def test_w3_citation_gives_the_live_hit_then_the_record(monkeypatch, no_record, q, slug, ident, sec):
    calls = _fake_live(monkeypatch, slug, {sec})
    rec = _rows(monkeypatch, [])
    code = U._NAMES[slug.replace("-", " ")]
    r = await _state_search(code, q)
    assert [h.id for h in r.items] == [f"us-live/{slug}/{ident}"] and r.items[0].snippet == f"provision: {sec}"
    assert calls == [(ident, sec)] and len(rec) == 1


@pytest.mark.parametrize("slug, bad", [
    ("north-dakota", ["12.1-16", "12.1", "12", "1-01-01-01", "12.1.16.01"]),
    ("louisiana", ["14", "14:", "123:5", ":30", "R.S. 14", "14.30"]),
    ("iowa", ["714", "714.16.1", "x.1"])])
def test_w3_other_shapes_have_no_live_id(slug, bad):
    for s in bad:
        assert us_law.CITE_TO_ID[slug](s) == ""


@pytest.mark.parametrize("slug, q", [("delaware", "Del. Penal Code 8 § 102"), ("iowa", "Iowa Penal Code 714.16"),
                                     ("north-dakota", "ND Penal Code 12.1-16-01"), ("louisiana", "La. Civ. Code 14:30")])
async def test_w3_other_code_name_is_not_answered_live(monkeypatch, slug, q):
    calls = _fake_live(monkeypatch, slug, set())
    monkeypatch.setattr(lexifina, "enabled", lambda: False)      # the record is off: nothing but the live site could answer
    try:
        await _state_search(U._NAMES[slug.replace("-", " ")], q)
    except (BadRequest, NotFound):
        pass
    assert calls == []


async def test_w3_delaware_title_needs_a_single_number():
    from world_legal_mcp import us_cite
    f = us_law.CITE_TO_ID["delaware"]
    assert "delaware" in us_law.CITE_LEAD and f("102", []) == "" and f("102", ["8", "9"]) == "" and f("102", ["0"]) == ""
    assert f("102", ["8"]) == "8" and us_cite.parse("8 Del. C. § 102", "delaware") == ("delaware", [], ["8"], "102")


async def test_louisiana_answer_never_says_official(monkeypatch, no_record):
    calls = _fake_live(monkeypatch, "louisiana", {"14:30"})
    _rows(monkeypatch, [])
    j = U.UnitedStatesStates()
    r = await j.search_legislation("La. R.S. 14:30", limit=5, page=1, filters={"state": "LA"})
    assert "Official source" not in r.note and r.note.startswith("Unofficial source, read live:")
    assert r.items[0].type == "unofficial, live" and "official, live" not in r.items[0].type.replace("unofficial", "")
    r = await j.search_legislation("La. R.S. 14:99", limit=5, page=1, filters={"state": "LA"})
    assert "Official source" not in r.note
    p = await j.get_legislation_provision("us-live/louisiana/14", "14:30")
    assert p.note.startswith("Unofficial source, read live:") and "Official source" not in p.note
    async def toc(id):
        return Toc(id=id, title="t", entries=[], url="https://example.gov/t")
    monkeypatch.setattr(us_law.LAW["louisiana"], "get_legislation_toc", toc)
    t = await j.get_legislation_toc("us-live/louisiana/14")
    assert "Official source" not in t.note and t.note.startswith("Unofficial source, read live:")


async def test_a_web_copy_state_is_not_called_official(monkeypatch, no_record):
    _fake_live(monkeypatch, "iowa", {"714.16"})
    _rows(monkeypatch, [])
    r = await _state_search("IA", "Iowa Code 714.16")
    assert r.note.startswith("Read live from the state's own site (web copy, not always the official version):") and r.items[0].type == "web copy, live"


def test_the_live_label_follows_each_modules_own_source_data():
    """Derived from SOURCE, not hard-coded: official=False says Unofficial; an official=True module whose name or
    warning calls its text a web copy or not the official version never says Official; the rest say Official."""
    seen = set()
    for slug, mod in us_law.LAW.items():
        head = U._official(mod).split(":")[0]
        src = mod.SOURCE
        webcopy = bool(U._NOT_OFFICIAL.search(f"{src.name} {src.warning}"))
        seen.add(head)
        if not src.official:
            assert head == "Unofficial source, read live", slug
        elif webcopy:
            assert head == "Read live from the state's own site (web copy, not always the official version)", slug
        else:
            assert head == "Official source, read live", slug
            assert "unofficial" not in src.warning.lower() and "not the official" not in src.warning.lower(), slug
    assert len(seen) == 3


async def test_a_live_hit_type_follows_the_same_rule_as_the_note_label(monkeypatch, empty_record):
    """Every live module's citation hit says the same three-way thing as the note: official, web copy or unofficial."""
    word = {"Official source, read live": "official, live",
            "Read live from the state's own site (web copy, not always the official version)": "web copy, live",
            "Unofficial source, read live": "unofficial, live"}
    seen = set()
    for slug, mod in us_law.LAW.items():
        src = mod.SOURCE
        expect = ("unofficial" if not src.official
                  else "web copy" if U._NOT_OFFICIAL.search(f"{src.name} {src.warning}") else "official") + ", live"

        async def prov(id, provision, mod=mod):
            return Provision(law_id=id, law_title="T", provision=provision, text="x", url="https://x.example/")
        monkeypatch.setattr(mod, "get_legislation_provision", prov)
        monkeypatch.setitem(us_law.CITE_TO_ID, slug, lambda *a: "9")
        r = await U.UnitedStatesStates()._search_live(mod, slug, "q", (slug, [], [], "5-A"), 5, 1)
        assert r.items[0].type == expect, slug
        assert word[r.note.split(":")[0]] == r.items[0].type, slug
        seen.add(r.items[0].type)
    assert seen == set(word.values())


def test_louisiana_rs_is_a_code_word_only_for_louisiana():
    from world_legal_mcp import us_cite
    assert us_cite.parse("R.S. 14:30", "louisiana") == ("louisiana", ["rs"], [], "14:30")
    assert us_cite.parse("RS 14:30", "missouri") is None and us_cite.parse("R.S. 14:30", "") is None
    assert us_cite.parse("LSA-R.S. 14:30", "") == ("louisiana", [], [], "14:30")


# ---- Missouri, Connecticut ----

@pytest.mark.parametrize("slug", ("missouri", "connecticut"))
def test_w3b_state_is_registered_and_merged(slug):
    m = us_law.LAW[slug]
    assert us_law.live(slug) is m and m.SOURCE in us_law.SOURCES and m.SOURCE in U.UnitedStatesStates().sources
    assert us_law.MIN_INTERVALS[m.HOST] == m.MIN_INTERVAL[m.HOST]
    assert us_law.MIN_INTERVALS["revisor.mo.gov"] == 2.0


@pytest.mark.parametrize("slug, q, ident, sec", [
    ("missouri", "Mo. Rev. Stat. \u00a7 565.020", "565", "565.020"),
    ("missouri", "Mo. Rev. Stat. \u00a7 565.020.2(1)", "565", "565.020.2"),
    ("missouri", "RSMo 400.2A-103", "400", "400.2A-103"), ("missouri", "V.A.M.S. 1.010", "1", "1.010"),
    ("missouri", "Mo. Ann. Stat. \u00a7 565.020", "565", "565.020"),
    ("connecticut", "Conn. Gen. Stat. \u00a7 53a-54a", "53a", "53a-54a"), ("connecticut", "C.G.S. 53a-54a", "53a", "53a-54a"),
    ("connecticut", "C.G.S.A. \u00a7 53a-54a", "53a", "53a-54a"), ("connecticut", "CGS 52-557b", "52", "52-557b")])
async def test_w3b_citation_gives_the_live_hit_then_the_record(monkeypatch, no_record, slug, q, ident, sec):
    calls = _fake_live(monkeypatch, slug, {sec})
    rec = _rows(monkeypatch, [])
    r = await _state_search(U._NAMES[slug.replace("-", " ")], q)
    assert [h.id for h in r.items] == [f"us-live/{slug}/{ident}"] and r.items[0].snippet == f"provision: {sec}"
    assert calls == [(ident, sec)] and len(rec) == 1


def test_w3b_other_shapes_have_no_live_id():
    for s in ["565", "565.", "5.01", "5650.020", "565.020.123", "x.020", "53a-54a"]:
        assert us_law.CITE_TO_ID["missouri"](s) == "", s
    for s in ["53a", "53a-", "-54a", "54", "1-2-3", "42a-2-201", "42A-2-201", "565.020"]:
        assert us_law.CITE_TO_ID["connecticut"](s) == "", s


def test_w3b_connecticut_title_and_missouri_chapter():
    assert us_law.CITE_TO_ID["connecticut"]("53a-54a") == "53a" and us_law.CITE_TO_ID["connecticut"]("52-557b") == "52"
    assert us_law.CITE_TO_ID["connecticut"]("53A-54A") == "53a"
    assert us_law.CITE_TO_ID["missouri"]("565.020.2") == "565" and us_law.CITE_TO_ID["missouri"]("400.2A-103") == "400"


async def test_w3b_connecticut_42a_stays_on_the_record_not_a_hard_error(monkeypatch):
    calls = _fake_live(monkeypatch, "connecticut", set())
    rec = _rows(monkeypatch, [])
    asked = []

    async def record(*a, **k):
        asked.append(a)
        raise NotFound("not in the record")
    monkeypatch.setattr(lexifina, "call", record)
    with pytest.raises(NotFound):                  # the record answered (here: not found), not a BadRequest from the module
        await _state_search("CT", "Conn. Gen. Stat. 42a-2-201")
    assert calls == [] and asked                   # the module (which raises BadRequest for 42a) is never called


async def test_w3b_other_code_name_is_not_answered_live(monkeypatch):
    for slug, q in (("missouri", "Mo. Penal Code 565.020"), ("connecticut", "Conn. Penal Code 53a-54a")):
        calls = _fake_live(monkeypatch, slug, set())
        monkeypatch.setattr(lexifina, "enabled", lambda: False)
        try:
            await _state_search(U._NAMES[slug.replace("-", " ")], q)
        except (BadRequest, NotFound):
            pass
        assert calls == []


async def test_missouri_answer_never_says_official(monkeypatch, no_record):
    _fake_live(monkeypatch, "missouri", {"565.020"})
    _rows(monkeypatch, [])
    j = U.UnitedStatesStates()
    r = await j.search_legislation("Mo. Rev. Stat. 565.020", limit=5, page=1, filters={"state": "MO"})
    assert "Official source" not in r.note and r.note.startswith("Unofficial source, read live:")
    assert r.items[0].type == "unofficial, live"
    r = await j.search_legislation("Mo. Rev. Stat. 565.099", limit=5, page=1, filters={"state": "MO"})
    assert "Official source" not in r.note
    p = await j.get_legislation_provision("us-live/missouri/565", "565.020")
    assert p.note.startswith("Unofficial source, read live:") and "Official source" not in p.note


# ---- Kentucky ----

def test_w3c_kentucky_is_registered_and_merged():
    m = us_law.LAW["kentucky"]
    assert us_law.live("kentucky") is m and m.SOURCE in us_law.SOURCES and m.SOURCE in U.UnitedStatesStates().sources
    assert us_law.MIN_INTERVALS["apps.legislature.ky.gov"] == 3.0 == m.MIN_INTERVAL[m.HOST]
    assert m.SOURCE.official is False


@pytest.mark.parametrize("q, ident, sec", [
    ("KRS 507.020", "507", "507.020"), ("Ky. Rev. Stat. 507.020", "507", "507.020"),
    ("Ky. Rev. Stat. Ann. \u00a7 507.020(1)", "507", "507.020"), ("Kentucky Revised Statutes 446.010", "446", "446.010"),
    ("KRS 304.12-230", "304", "304.12-230"), ("K.R.S. 202A.011", "202A", "202A.011")])
async def test_w3c_kentucky_citation_gives_the_live_hit_then_the_record(monkeypatch, no_record, q, ident, sec):
    calls = _fake_live(monkeypatch, "kentucky", {sec})
    rec = _rows(monkeypatch, [])
    r = await _state_search("KY", q)
    assert [h.id for h in r.items] == [f"us-live/kentucky/{ident}"] and r.items[0].snippet == f"provision: {sec}"
    assert r.items[0].type == "unofficial, live" and calls == [(ident, sec)] and len(rec) == 1


def test_w3c_kentucky_other_shapes_have_no_live_id():
    f = us_law.CITE_TO_ID["kentucky"]
    for s in ["507", "507.", "5070.020", "507.02.0", "x.020", ".020", "1234.010", "304.12-", "507:020"]:
        assert f(s) == "", s
    assert f("507.020") == "507" and f("304.12-230") == "304" and f("202a.011") == "202A"


async def test_w3c_kentucky_other_code_name_is_not_answered_live(monkeypatch):
    calls = _fake_live(monkeypatch, "kentucky", set())
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    try:
        await _state_search("KY", "Ky. Penal Code 507.020")
    except (BadRequest, NotFound):
        pass
    assert calls == []


async def test_w3c_kentucky_answer_never_says_official(monkeypatch, no_record):
    _fake_live(monkeypatch, "kentucky", {"507.020"})
    _rows(monkeypatch, [])

    async def record(*a, **k):
        raise NotFound("not in the record")
    monkeypatch.setattr(lexifina, "call", record)
    j = U.UnitedStatesStates()
    r = await j.search_legislation("KRS 507.020", limit=5, page=1, filters={"state": "KY"})
    assert "Official source" not in r.note and r.note.startswith("Unofficial source, read live:")
    r = await j.search_legislation("KRS 507.099", limit=5, page=1, filters={"state": "KY"})
    assert "Official source" not in r.note
    p = await j.get_legislation_provision("us-live/kentucky/507", "507.020")
    assert p.note.startswith("Unofficial source, read live:") and "Official source" not in p.note


# ---- Michigan, Illinois (wave 4) ----

def test_w4_michigan_illinois_are_registered_and_merged():
    for slug, host, gap in (("michigan", "legislature.mi.gov", 2.0), ("illinois", "ftp.ilga.gov", 10.0)):
        m = us_law.LAW[slug]
        assert us_law.live(slug) is m and m.SOURCE in us_law.SOURCES and m.SOURCE in U.UnitedStatesStates().sources
        assert us_law.MIN_INTERVALS[host] == gap == m.MIN_INTERVAL[m.HOST]
        assert m.SOURCE.official is False
    assert "illinois" in us_law.CITE_LEAD and "michigan" not in us_law.CITE_LEAD


@pytest.mark.parametrize("q, ident, sec", [
    ("MCL 750.316", "750", "750.316"), ("M.C.L. 750.316", "750", "750.316"), ("MCLA 750.317a", "750", "750.317a"),
    ("Mich. Comp. Laws § 750.316", "750", "750.316"), ("Mich. Comp. Laws Ann. 600.2591", "600", "600.2591"),
    ("MCL 8.3", "8", "8.3")])
async def test_w4_michigan_citation_gives_the_live_hit_then_the_record(monkeypatch, no_record, q, ident, sec):
    calls = _fake_live(monkeypatch, "michigan", {sec})
    rec = _rows(monkeypatch, [])
    r = await _state_search("MI", q)
    assert [h.id for h in r.items] == [f"us-live/michigan/{ident}"] and r.items[0].snippet == f"provision: {sec}"
    assert r.items[0].type == "unofficial, live" and calls == [(ident, sec)] and len(rec) == 1


def test_w4_michigan_other_shapes_have_no_live_id():
    f = us_law.CITE_TO_ID["michigan"]
    for s in ["750", "750.", "7500.316", ".316", "x.316", "750.3.16", "750-316", "750:316", "750.316abcd", "0750.316", "750.31 6"]:
        assert f(s) == "", s
    assert f("750.316") == "750" and f("750.317A") == "750" and f("8.3") == "8"


@pytest.mark.parametrize("q, ident, sec", [
    ("720 ILCS 5/9-1", "720/5", "9-1"), ("720 ILCS 5/9-1.2", "720/5", "9-1.2"),
    ("750 ILCS 5/401", "750/5", "401"), ("35 ILCS 5/201", "35/5", "201"), ("5 ILCS 140/7", "5/140", "7")])
async def test_w4_illinois_citation_gives_the_live_hit_then_the_record(monkeypatch, no_record, q, ident, sec):
    calls = _fake_live(monkeypatch, "illinois", {sec})
    rec = _rows(monkeypatch, [])
    r = await _state_search("IL", q)
    assert [h.id for h in r.items] == [f"us-live/illinois/{ident}"] and r.items[0].snippet == f"provision: {sec}"
    assert r.items[0].type == "unofficial, live" and calls == [(ident, sec)] and len(rec) == 1


def test_w4_illinois_other_shapes_have_no_live_id():
    f = us_law.CITE_TO_ID["illinois"]
    assert f("9-1", ["720", "5"]) == "720/5" and f("9-1.2", ["720", "5"]) == "720/5"
    for sec, lead in [("9-1", []), ("9-1", ["5"]), ("9-1", ["720", "5", "1"]),            # no chapter/act pair
                      ("1-1", ["5", "5.5"]), ("5.5", ["5"]),                              # decimal Act (the module refuses it)
                      ("9-1", ["0", "5"]), ("9-1", ["720", "0"]), ("9-1", ["7200", "5"]),  # not a chapter or Act
                      ("9-1", ["720", "5/9-1"]), ("", ["720", "5"]), ("x", ["720", "5"]), ("9 1", ["720", "5"])]:
        assert f(sec, lead) == "", (sec, lead)


async def test_w4_illinois_decimal_act_is_not_answered_live(monkeypatch):
    calls = _fake_live(monkeypatch, "illinois", {"1-1"})
    _rows(monkeypatch, [])

    async def record(*a, **k):
        raise NotFound("not in the record")
    monkeypatch.setattr(lexifina, "call", record)
    try:
        await _state_search("IL", "5 ILCS 5.5/1-1")
    except (BadRequest, NotFound):
        pass
    assert calls == []


def test_w4_illinois_act_slash_section_is_one_section_not_two():
    assert U.us_cite.several("5 ILCS 140/7", True) is None and U.us_cite.several("820 ILCS 105/4", True) is None
    assert U.us_cite.several("5 ILCS 140/7 and 5 ILCS 140/8", True)[1:] == ("140/7", ["140/8"])


async def test_w4_michigan_illinois_other_code_name_is_not_answered_live(monkeypatch):
    calls = [_fake_live(monkeypatch, "michigan", set()), _fake_live(monkeypatch, "illinois", set())]
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    for code, q in (("MI", "Mich. Penal Code 750.316"), ("IL", "Ill. Criminal Code 720 ILCS 5/9-1")):
        try:
            await _state_search(code, q)
        except (BadRequest, NotFound):
            pass
    assert calls == [[], []]


@pytest.mark.parametrize("slug, code, q, ident, sec", [
    ("michigan", "MI", "MCL 750.316", "750", "750.316"), ("illinois", "IL", "720 ILCS 5/9-1", "720/5", "9-1")])
async def test_w4_michigan_illinois_answer_never_says_official(monkeypatch, no_record, slug, code, q, ident, sec):
    _fake_live(monkeypatch, slug, {sec})
    _rows(monkeypatch, [])

    async def record(*a, **k):
        raise NotFound("not in the record")
    monkeypatch.setattr(lexifina, "call", record)
    j = U.UnitedStatesStates()
    r = await j.search_legislation(q, limit=5, page=1, filters={"state": code})
    assert "Official source" not in r.note and r.note.startswith("Unofficial source, read live:")
    p = await j.get_legislation_provision(f"us-live/{slug}/{ident}", sec)
    assert p.note.startswith("Unofficial source, read live:") and "Official source" not in p.note


# ---- Nebraska (wave 4) ----

def test_w4_nebraska_is_registered_and_merged():
    m = us_law.LAW["nebraska"]
    assert us_law.live("nebraska") is m and m.SOURCE in us_law.SOURCES and m.SOURCE in U.UnitedStatesStates().sources
    assert us_law.MIN_INTERVALS["nebraskalegislature.gov"] == 3.0 == m.MIN_INTERVAL[m.HOST]
    assert m.SOURCE.official is False and "nebraska" not in us_law.CITE_LEAD


@pytest.mark.parametrize("q, ident, sec", [
    ("Neb. Rev. Stat. 28-303", "28", "28-303"), ("R.R.S. Neb. 28-303", "28", "28-303"),
    ("Neb. Rev. Stat. Ann. § 28-303(1)", "28", "28-303"), ("Neb. Rev. Stat. 28-105.01", "28", "28-105.01"),
    ("Neb. Rev. Stat. 28-3,100", "28", "28-3,100"), ("R.R.S. Neb. § 77-27,119", "77", "77-27,119")])
async def test_w4_nebraska_citation_gives_the_live_hit_then_the_record(monkeypatch, no_record, q, ident, sec):
    calls = _fake_live(monkeypatch, "nebraska", {sec})
    rec = _rows(monkeypatch, [])
    r = await _state_search("NE", q)
    assert [h.id for h in r.items] == [f"us-live/nebraska/{ident}"] and r.items[0].snippet == f"provision: {sec}"
    assert r.items[0].type == "unofficial, live" and calls == [(ident, sec)] and len(rec) == 1
    assert r.note.startswith("Unofficial source, read live:") and "more than one section" not in r.note


def test_w4_nebraska_other_shapes_have_no_live_id():
    f = us_law.CITE_TO_ID["nebraska"]
    for s in ["28", "28-", "-303", "28.303", "28:303", "0028-303", "28-303-1", "28-3,", "28-3,12345", "x-303", "28-303a", "28 303"]:
        assert f(s) == "", s
    assert f("28-303") == "28" and f("28-3,100") == "28" and f("28-105.01") == "28" and f("77-27,119") == "77"


async def test_w4_nebraska_two_sections_still_read_only_the_first(monkeypatch, no_record):
    calls = _fake_live(monkeypatch, "nebraska", {"28-303", "28-3,100"})
    _rows(monkeypatch, [])
    r = await _state_search("NE", "Neb. Rev. Stat. 28-303 and 28-3,100")
    assert calls == [("28", "28-303")] and "Not read: 28-3,100" in r.note


async def test_w4_nebraska_other_code_name_is_not_answered_live(monkeypatch):
    calls = _fake_live(monkeypatch, "nebraska", set())
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    try:
        await _state_search("NE", "Neb. Penal Code 28-303")
    except (BadRequest, NotFound):
        pass
    assert calls == []


async def test_w4_nebraska_answer_says_official(monkeypatch, no_record):
    _fake_live(monkeypatch, "nebraska", {"28-303"})
    _rows(monkeypatch, [])

    async def record(*a, **k):
        raise NotFound("not in the record")
    monkeypatch.setattr(lexifina, "call", record)
    j = U.UnitedStatesStates()
    r = await j.search_legislation("Neb. Rev. Stat. 28-303", limit=5, page=1, filters={"state": "NE"})
    assert r.note.startswith("Unofficial source, read live:")
    p = await j.get_legislation_provision("us-live/nebraska/28", "28-303")
    assert p.note.startswith("Unofficial source, read live:")


# ---- Massachusetts ----

def test_ma_is_registered_and_merged():
    m = us_law.LAW["massachusetts"]
    assert us_law.live("massachusetts") is m and m.SOURCE in us_law.SOURCES and m.SOURCE in U.UnitedStatesStates().sources
    assert us_law.MIN_INTERVALS["malegislature.gov"] == 1.0 == m.MIN_INTERVAL[m.HOST]
    assert m.SOURCE.official is False and "massachusetts" in us_law.CITE_LEAD
    assert us_law.CITE_WORDS["massachusetts"] == {"gl", "mgla"}


@pytest.mark.parametrize("q, ident, sec", [
    ("M.G.L. c. 266, § 30", "266", "30"), ("Mass. Gen. Laws ch. 93A, § 2", "93A", "2"),
    ("G.L. c. 266, § 30", "266", "30"), ("M.G.L.A. c. 90, § 24L", "90", "24L")])
async def test_ma_citation_gives_the_live_hit_then_the_record(monkeypatch, no_record, q, ident, sec):
    calls = _fake_live(monkeypatch, "massachusetts", {sec})
    rec = _rows(monkeypatch, [])
    r = await _state_search("MA", q)
    assert [h.id for h in r.items] == [f"us-live/massachusetts/{ident}"] and r.items[0].snippet == f"provision: {sec}"
    assert calls == [(ident, sec)] and len(rec) == 1
    assert r.note.startswith("Unofficial source, read live:")


def test_ma_other_shapes_have_no_live_id():
    f = us_law.CITE_TO_ID["massachusetts"]
    for lead, s in [([], "30"), (["266", "3"], "4"), (["0266"], "30"), (["266"], "x"), (["266"], "30-1"), (["2660"], "30"),
                    (["266"], "")]:
        assert f(s, lead) == "", (lead, s)
    assert f("30", ["266"]) == "266" and f("2", ["93a"]) == "93A" and f("24L", ["90"]) == "90"


async def test_ma_other_code_name_is_not_answered_live(monkeypatch):
    calls = _fake_live(monkeypatch, "massachusetts", set())
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    try:
        await _state_search("MA", "Mass. Penal Code c. 266, § 30")
    except (BadRequest, NotFound):
        pass
    assert calls == []


# ---- Oregon ----

def test_or_is_registered_and_merged():
    m = us_law.LAW["oregon"]
    assert us_law.live("oregon") is m and m.SOURCE in us_law.SOURCES and m.SOURCE in U.UnitedStatesStates().sources
    assert us_law.MIN_INTERVALS["www.oregonlegislature.gov"] == 1.0 == m.MIN_INTERVAL[m.HOST]
    assert m.SOURCE.official is False and "oregon" not in us_law.CITE_LEAD


@pytest.mark.parametrize("q, ident, sec", [
    ("ORS 163.005", "163", "163.005"), ("O.R.S. 163.005", "163", "163.005"), ("Or. Rev. Stat. 646A.075", "646A", "646A.075"),
    ("ORS \u00a7 163.005(1)", "163", "163.005"), ("Or Rev Stat 1.002", "1", "1.002")])
async def test_or_citation_gives_the_live_hit_then_the_record(monkeypatch, no_record, q, ident, sec):
    calls = _fake_live(monkeypatch, "oregon", {sec})
    rec = _rows(monkeypatch, [])
    r = await _state_search("OR", q)
    assert [h.id for h in r.items] == [f"us-live/oregon/{ident}"] and r.items[0].snippet == f"provision: {sec}"
    assert r.items[0].type == "unofficial, live" and calls == [(ident, sec)] and len(rec) == 1


def test_or_other_shapes_have_no_live_id():
    f = us_law.CITE_TO_ID["oregon"]
    for s in ["163", "163.", "1630.005", ".005", "x.005", "163.0", "163.00", "163-005", "163:005", "0163.005", "163.005.1",
              "163.005ab", "163.0000001", "163 .005"]:
        assert f(s) == "", s
    assert f("163.005") == "163" and f("646A.075") == "646A" and f("646a.075") == "646A" and f("1.002") == "1"


async def test_or_other_code_name_is_not_answered_live(monkeypatch):
    calls = _fake_live(monkeypatch, "oregon", set())
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    try:
        await _state_search("OR", "Or. Penal Code 163.005")
    except (BadRequest, NotFound):
        pass
    assert calls == []
