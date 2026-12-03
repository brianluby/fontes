"""Wiring of the Vermont, Rhode Island and New Jersey modules into the us-states jurisdiction. Offline."""
import pytest

from world_legal_mcp import _http, us_cite, us_law
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import Provision


@pytest.fixture(autouse=True)
def _no_requests(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)


@pytest.mark.parametrize("slug", ["vermont", "rhode-island", "new-jersey"])
def test_registered_and_merged(slug):
    m = us_law.LAW[slug]
    assert us_law.live(slug) is m and slug in us_law.live()
    j = U.UnitedStatesStates()
    assert m.SOURCE in us_law.SOURCES and m.SOURCE in j.sources
    assert us_law.MIN_INTERVALS[m.HOST] == m.MIN_INTERVAL[m.HOST] == j.min_interval[m.HOST]


def test_vermont_is_unofficial_and_slow():
    m = us_law.LAW["vermont"]
    assert m.SOURCE.official is False and m.MIN_INTERVAL[m.HOST] == 30.0


@pytest.mark.parametrize("q, slug, lead, section, expect", [
    ("12 V.S.A. § 512", "vermont", ["12"], "512", "12"),
    ("9A V.S.A. § 2-201", "vermont", ["9A"], "2-201", ""),
    ("R.I. Gen. Laws § 11-23-1", "rhode-island", [], "11-23-1", "11-23"),
    ("R.I. Gen. Laws § 11-9.1-3", "rhode-island", [], "11-9.1-3", "11-9.1"),
    ("R.I. Gen. Laws § 6A-2.1-101", "rhode-island", [], "6A-2.1-101", "6A-2.1"),
    ("N.J.S.A. 2C:11-3", "new-jersey", [], "2C:11-3", "2C")])
def test_citation_maps_to_the_live_id(q, slug, lead, section, expect):
    cite = us_cite.parse(q, slug)
    assert cite == (slug, [], lead, section)
    f = us_law.CITE_TO_ID[slug]
    got = f(cite[3], cite[2]) if slug in us_law.CITE_LEAD else f(cite[3])
    assert got == expect
    assert (slug in us_law.CITE_LEAD) == (slug == "vermont")


def test_vermont_bad_shapes_give_no_id():
    f = us_law.CITE_TO_ID["vermont"]
    assert f("512", []) == "" and f("512", ["12", "1"]) == "" and f("512", ["012"]) == "" and f("512", ["123"]) == ""
    for bad in ("", "2-201", "512.", "A512", "5 12"):
        assert f(bad, ["12"]) == ""
    assert f("512", ["12"]) == "12" and f("512", ["9a"]) == "9A" and f("1a", ["12"]) == "12"


def test_rhode_island_bad_shapes_give_no_id():
    f = us_law.CITE_TO_ID["rhode-island"]
    for bad in ("", "11", "x", "11.2"):
        assert f(bad) == ""


def test_new_jersey_bad_shapes_give_no_id():
    f = us_law.CITE_TO_ID["new-jersey"]
    assert f("11-3") == "" and f("") == "" and f("2C:11-3") == "2C" and f("39:4-50") == "39"


async def test_a_citation_reaches_the_module(monkeypatch):
    seen = []

    async def prov(id, provision):
        seen.append((id, provision))
        return Provision(law_id=id, law_title=f"t {id}", provision=provision, text="x", url="https://example.gov/p")
    for slug in ("vermont", "rhode-island", "new-jersey"):
        monkeypatch.setattr(us_law.LAW[slug], "get_legislation_provision", prov)
    j = U.UnitedStatesStates()
    for q, st in (("12 V.S.A. § 512", "VT"), ("R.I. Gen. Laws § 11-23-1", "RI"), ("N.J.S.A. 2C:11-3", "NJ")):
        assert (await j.search_legislation(q, limit=5, page=1, filters={"state": st})).items
    assert seen == [("12", "512"), ("11-23", "11-23-1"), ("2C", "2C:11-3")]
