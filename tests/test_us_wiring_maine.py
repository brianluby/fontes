"""Wiring of the Maine module into the us-states jurisdiction.
Offline: _http.get is replaced by a function that fails if called, and the module's lookups are fakes."""
import pytest

from world_legal_mcp import _http, us_cite, us_law
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import Provision, Toc


@pytest.fixture(autouse=True)
def _no_requests(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)


def test_maine_is_registered_and_merged():
    m = us_law.LAW["maine"]
    assert us_law.live("maine") is m and "maine" in us_law.live()
    j = U.UnitedStatesStates()
    assert m.SOURCE in us_law.SOURCES and m.SOURCE in j.sources
    assert us_law.MIN_INTERVALS["legislature.maine.gov"] == m.MIN_INTERVAL[m.HOST] == j.min_interval[m.HOST]
    assert "All copyrights and other rights to statutory text are reserved by the State of Maine." in m.SOURCE.warning


@pytest.mark.parametrize("q, expect", [("Me. Rev. Stat. tit. 17-A, 201", "17-A"), ("Maine 17-A 207-A", "17-A"),
                                       ("Me. Rev. Stat. Ann. tit. 1, § 302", "1"), ("Me. Rev. Stat. tit. 17-a, 201", "17-A")])
def test_citation_maps_to_the_live_id(q, expect):
    cite = us_cite.parse(q, "maine")
    assert cite and "maine" in us_law.CITE_LEAD
    assert us_law.CITE_TO_ID["maine"](cite[3], cite[2]) == expect
    assert set(cite[1]) <= us_law.CITE_WORDS.get("maine", frozenset())


def test_other_shapes_stay_on_the_record():
    f = us_law.CITE_TO_ID["maine"]
    assert f("201", []) == "" and f("201", ["17-A", "1"]) == "" and f("201", ["017"]) == ""
    assert f("201", ["17-AB"]) == "" and f("201", ["123"]) == ""
    for bad in ("", "201.", "A201", "201-", "20.1", "201-A-1-2-3"):
        assert f(bad, ["17-A"]) == ""
    assert f("201", ["17-A"]) == "17-A" and f("207-A", ["17-A"]) == "17-A"


async def test_a_live_id_reaches_the_module(monkeypatch):
    seen = []

    async def prov(id, provision):
        seen.append(("provision", id, provision))
        return Provision(law_id=id, law_title=f"maine {id}", provision=provision, text="x", url="https://example.gov/p")

    async def toc(id):
        seen.append(("toc", id))
        return Toc(id=id, title=f"maine {id}", entries=[], url="https://example.gov/t")
    monkeypatch.setattr(us_law.LAW["maine"], "get_legislation_provision", prov)
    monkeypatch.setattr(us_law.LAW["maine"], "get_legislation_toc", toc)
    j = U.UnitedStatesStates()
    p = await j.get_legislation_provision("us-live/maine/17-A", "201")
    assert p.provision == "201" and p.note.startswith(U._official(us_law.LAW["maine"]).split(":")[0] + ": ")
    t = await j.get_legislation_toc("us-live/maine/17-A")
    assert t.id == "us-live/maine/17-A"
    assert seen == [("provision", "17-A", "201"), ("toc", "17-A")]
