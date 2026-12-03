"""Wiring of the South Dakota, Maryland, Wyoming, South Carolina and Utah modules into the us-states jurisdiction.
Offline: _http.get is replaced by a function that fails if called, and the modules' lookups are fakes."""
import pytest

from world_legal_mcp import _http, us_cite, us_law
from world_legal_mcp.base import NotFound
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import Provision, Toc

SLUGS = ("south-dakota", "maryland", "wyoming", "south-carolina", "utah")


@pytest.fixture(autouse=True)
def _no_requests(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)


@pytest.mark.parametrize("slug", SLUGS)
def test_state_is_registered_and_merged(slug):
    m = us_law.LAW[slug]
    assert us_law.live(slug) is m and slug in us_law.live()
    j = U.UnitedStatesStates()
    assert m.SOURCE in us_law.SOURCES and m.SOURCE in j.sources
    assert us_law.MIN_INTERVALS[m.HOST] == m.MIN_INTERVAL[m.HOST] and j.min_interval[m.HOST] == m.MIN_INTERVAL[m.HOST]


def test_utah_keeps_its_crawl_delay():
    assert us_law.MIN_INTERVALS["le.utah.gov"] == 10.0


@pytest.mark.parametrize("slug, q, expect", [
    ("south-dakota", "SDCL 22-18-1", "22"), ("south-dakota", "S.D. Codified Laws § 22-18-1.1", "22"),
    ("south-dakota", "South Dakota 23A-1-1", "23A"),
    ("wyoming", "Wyo. Stat. 35-11-318", "35"), ("wyoming", "Wyo. Stat. Ann. § 6-2-101", "6"),
    ("wyoming", "Wyoming 1-1-123.3", "1"),
    ("south-carolina", "S.C. Code Ann. 15-3-90", "15-3"), ("south-carolina", "SC Code § 36-2A-101", "36-2A"),
    ("utah", "Utah Code 78B-6-201", "78B"), ("utah", "Utah Code Ann. § 76-5-102", "76"),
    ("utah", "Utah 78B-3a-101", "78B")])
def test_citation_maps_to_the_live_id(slug, q, expect):
    cite = us_cite.parse(q, slug)
    assert cite and us_law.CITE_TO_ID[slug](cite[3]) == expect
    assert set(cite[1]) <= us_law.CITE_WORDS.get(slug, frozenset())


@pytest.mark.parametrize("slug, bad", [
    ("south-dakota", ["22-18", "22", "0-1-1", "22-18-", "22.18.1"]),
    ("wyoming", ["35-11", "35", "34.1-1-101", "43-1-1", "97-1-1", "0-1-1"]),
    ("south-carolina", ["15-3", "15", "15-3-90.1", "015-003-090", "15.3.90"]),
    ("utah", ["78B-6", "78B", "78B-6-", "78B.6.201"])])
def test_other_shapes_stay_on_the_record(slug, bad):
    for s in bad:
        assert us_law.CITE_TO_ID[slug](s) == ""


def test_maryland_has_no_citation_mapping():
    # the id is an article code and a section number alone ("3-202") does not name the article
    assert "maryland" not in us_law.CITE_TO_ID
    for q in ("Md. Code, Crim. Law 3-202", "Maryland 3-202", "Md. Code 3-202"):
        assert us_cite.parse(q, "maryland")


@pytest.mark.parametrize("slug, q, other", [
    ("south-dakota", "SD Penal Code 22-18-1", ["sd", "penal"]), ("utah", "Utah Penal Code 76-5-102", ["penal"]),
    ("wyoming", "Wyo. Criminal Code 6-2-101", ["criminal"]), ("south-carolina", "S.C. Penal Code 16-3-10", ["penal"])])
def test_a_citation_naming_another_code_is_not_answered_live(slug, q, other):
    cite = us_cite.parse(q, slug)
    assert cite and cite[1] and not set(cite[1]) <= us_law.CITE_WORDS.get(slug, frozenset())


def _fake(monkeypatch, slug, seen):
    async def prov(id, provision):
        seen.append(("provision", id, provision))
        if provision.endswith("-999"):
            raise NotFound(provision)
        return Provision(law_id=id, law_title=f"{slug} {id}", provision=provision, text="x", url="https://example.gov/p")

    async def toc(id):
        seen.append(("toc", id))
        return Toc(id=id, title=f"{slug} {id}", entries=[], url="https://example.gov/t")
    monkeypatch.setattr(us_law.LAW[slug], "get_legislation_provision", prov)
    monkeypatch.setattr(us_law.LAW[slug], "get_legislation_toc", toc)


@pytest.mark.parametrize("slug, ident, sec", [("south-dakota", "22", "22-18-1"), ("maryland", "gcr", "3-202"),
                                              ("wyoming", "35", "35-11-318"), ("south-carolina", "15-3", "15-3-90"),
                                              ("utah", "78B", "78B-6-201")])
async def test_a_live_id_reaches_the_module(monkeypatch, slug, ident, sec):
    seen = []
    _fake(monkeypatch, slug, seen)
    j = U.UnitedStatesStates()
    p = await j.get_legislation_provision(f"us-live/{slug}/{ident}", sec)
    assert p.provision == sec and p.note.startswith(U._official(us_law.LAW[slug]).split(":")[0] + ": ")
    t = await j.get_legislation_toc(f"us-live/{slug}/{ident}")
    assert t.id == f"us-live/{slug}/{ident}"
    assert seen == [("provision", ident, sec), ("toc", ident)]


@pytest.mark.parametrize("slug, q, ident, sec", [("south-dakota", "SDCL 22-18-1", "22", "22-18-1"),
                                                 ("wyoming", "Wyo. Stat. 35-11-318", "35", "35-11-318"),
                                                 ("south-carolina", "S.C. Code Ann. 15-3-90", "15-3", "15-3-90"),
                                                 ("utah", "Utah Code 78B-6-201", "78B", "78B-6-201")])
async def test_citation_search_gives_the_live_hit_first(monkeypatch, slug, q, ident, sec):
    seen = []
    _fake(monkeypatch, slug, seen)

    async def rows(*a):
        return []
    monkeypatch.setattr(U.us_cite, "rows", rows)
    code = U._NAMES[slug.replace("-", " ")]
    r = await U.UnitedStatesStates().search_legislation(q, limit=5, page=1, filters={"state": code})
    assert [h.id for h in r.items] == [f"us-live/{slug}/{ident}"] and r.items[0].snippet == f"provision: {sec}"
    assert seen == [("provision", ident, sec)]


async def test_maryland_citation_is_not_answered_live(monkeypatch):
    seen = []
    _fake(monkeypatch, "maryland", seen)
    asked = []

    async def record(tool, **args):
        asked.append(tool)
        raise RuntimeError("the record was asked")
    monkeypatch.setattr(U.lexifina, "call", record)

    async def rows(*a):
        return []
    monkeypatch.setattr(U.us_cite, "rows", rows)
    with pytest.raises(Exception):
        await U.UnitedStatesStates().search_legislation("Md. Code, Crim. Law 3-202", limit=5, page=1, filters={"state": "MD"})
    assert not seen      # the live module was never asked: the citation stays on the record


def test_idaho_is_registered():
    m = us_law.LAW["idaho"]
    assert us_law.live("idaho") is m and m.SOURCE in us_law.SOURCES and m.SOURCE in U.UnitedStatesStates().sources
    assert us_law.MIN_INTERVALS["legislature.idaho.gov"] == 3.0 and "idaho" in us_law.CITE_LEAD


@pytest.mark.parametrize("q", ["Idaho Code Title 18, Chapter 40, § 18-4001", "Idaho Code tit. 18 ch. 40 18-4001",
                               "18 Idaho Code 40 18-4001"])
def test_idaho_title_and_chapter_citation_maps_to_the_id(q):
    cite = us_cite.parse(q, "idaho")
    assert cite and us_law.CITE_TO_ID["idaho"](cite[3], cite[2]) == "18/40"


@pytest.mark.parametrize("section, lead", [("18-4001", []), ("18-4001", ["18"]), ("18-4001", ["19", "40"]),
                                           ("18-4001", ["18", "40", "1"]), ("28-2-201", ["28", "2"]),
                                           ("18-4001", ["0", "40"]), ("18-4001", ["18", "x"]), ("18-4001", ["18", "0"])])
def test_idaho_citation_without_a_usable_title_and_chapter_has_no_id(section, lead):
    assert us_law.CITE_TO_ID["idaho"](section, lead) == ""


async def test_idaho_title_chapter_citation_is_answered_live(monkeypatch):
    seen = []
    _fake(monkeypatch, "idaho", seen)

    async def rows(*a):
        return []
    monkeypatch.setattr(U.us_cite, "rows", rows)
    r = await U.UnitedStatesStates().search_legislation("Idaho Code Title 18, Chapter 40, § 18-4001", limit=5, page=1,
                                                        filters={"state": "ID"})
    assert [h.id for h in r.items] == ["us-live/idaho/18/40"] and seen == [("provision", "18/40", "18-4001")]


async def test_idaho_bare_citation_is_not_answered_live(monkeypatch):
    seen = []
    _fake(monkeypatch, "idaho", seen)
    cite = us_cite.parse("Idaho Code § 18-4001", "idaho")
    assert await U.UnitedStatesStates()._search_live(us_law.LAW["idaho"], "idaho", "Idaho Code § 18-4001", cite, 5, 1) is None
    assert not seen

    async def rows(*a):
        return []
    monkeypatch.setattr(U.us_cite, "rows", rows)

    async def record(tool, **args):
        raise RuntimeError("the record was asked")
    monkeypatch.setattr(U.lexifina, "call", record)
    with pytest.raises(Exception):
        await U.UnitedStatesStates().search_legislation("Idaho Code § 18-4001", limit=5, page=1, filters={"state": "ID"})
    assert not seen
