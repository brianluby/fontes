"""Wiring of us_law/montana.py into the us-states jurisdiction, offline (pages from test_us_law_montana)."""
import pytest

from world_legal_mcp import us_cite, us_law
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.us_law import montana as mt

from .test_us_law_montana import ROUTES, _fresh_cache, serve  # noqa: F401  (autouse fixture is reused)


def test_montana_is_registered_and_merged():
    assert us_law.LAW["montana"] is mt and us_law.live("montana") is mt
    j = U.UnitedStatesStates()
    assert mt.SOURCE in j.sources and j.min_interval[mt.HOST] == mt.MIN_INTERVAL[mt.HOST]
    assert us_law.MIN_INTERVALS[mt.HOST] == mt.MIN_INTERVAL[mt.HOST]


@pytest.mark.parametrize("q, title", [("Mont. Code Ann. 1-13-101", "1"), ("MCA 45-5-102", "45"),
                                      ("Mont. Code Ann. § 45-5-102", "45"), ("Montana 45-5-102", "45")])
def test_citation_forms_map_to_the_title(q, title):
    cite = us_cite.parse(q, "montana")
    assert cite
    assert us_law.CITE_TO_ID["montana"](cite[3]) == title and set(cite[1]) <= us_law.CITE_WORDS.get("montana", frozenset())


def test_other_shapes_stay_on_the_record():
    for s in ("45-5", "45", "01-5-102", "45-5-102a", "45.5.102"):
        assert us_law.CITE_TO_ID["montana"](s) == ""


async def test_live_id_provision_and_toc_are_labelled_official(monkeypatch):
    serve(monkeypatch)
    j = U.UnitedStatesStates()
    p = await j.get_legislation_provision("us-live/montana/1", "1-1-101")
    assert p.note.startswith("Read live from the state's own site (web copy, not always the official version): Montana Code Annotated") and "printed version" in p.note
    t = await j.get_legislation_toc("us-live/montana/1-1")
    assert t.id == "us-live/montana/1-1" and t.entries[0].title.endswith("[1-1-1]")
    with pytest.raises(NotFound):
        await j.get_legislation_provision("us-live/montana/1", "1-1-111")
    with pytest.raises(BadRequest):
        await j.get_legislation_provision("us-live/montana/1", "x")


async def test_citation_search_gives_the_live_hit_first(monkeypatch):
    serve(monkeypatch)

    async def rows(*a):
        return []
    monkeypatch.setattr(U.us_cite, "rows", rows)
    r = await U.UnitedStatesStates().search_legislation("Mont. Code Ann. 1-1-101", limit=5, page=1,
                                                       filters={"state": "MT"})
    assert [h.id for h in r.items] == ["us-live/montana/1"] and r.items[0].snippet == "provision: 1-1-101"
    assert r.note.startswith("Read live from the state's own site (web copy, not always the official version): Montana Code Annotated")


async def test_word_search_is_not_answered_live(monkeypatch):
    seen = serve(monkeypatch)
    live = us_law.live("montana")
    assert await U.UnitedStatesStates()._search_live(live, "montana", "negligence", None, 5, 1) is None
    assert not seen
