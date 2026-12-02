"""Offline tests for us_law/hawaii.py. The pages under tests/fixtures/us_law/hi_*.html are the real pages of
data.capitol.hawaii.gov saved 2026-12-02 (annotation blocks of the section pages cut after the first rows): sections
707-701, 707-701.5, 707-723 (repealed), 103D-101 and 1-1, the table of contents of chapter 707, the /hrscurrent
volume listing and the 404 page of a missing file. Cases the real pages do not cover use small hand-built HTML marked
HAND-BUILT."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http, lexifina, us_cite, us_law
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import Provision
from world_legal_mcp.us_law import hawaii as hi

FIX = Path(__file__).parent / "fixtures" / "us_law"
V = "https://data.capitol.hawaii.gov/hrscurrent"
V14 = f"{V}/Vol14_Ch0701-0853/HRS0707"


def fx(name):
    return (FIX / f"hi_{name}.html").read_text()


PAGES = {V: fx("hrscurrent_listing"),
         f"{V14}/HRS_0707-0701.htm": fx("sec_707_701"),
         f"{V14}/HRS_0707-0701_0005.htm": fx("sec_707_701_5"),
         f"{V14}/HRS_0707-0723.htm": fx("sec_707_723_repealed"),
         f"{V14}/HRS_0707-.htm": fx("chapter_707"),
         f"{V}/Vol02_Ch0046-0115/HRS0103D/HRS_0103D-0101.htm": fx("sec_103D_101"),
         f"{V}/Vol01_Ch0001-0042F/HRS0001/HRS_0001-0001.htm": fx("sec_1_1")}


def serve(monkeypatch, pages=PAGES, status=200):
    """Real pages for known URLs; the listing and everything else as given; a missing file answers a real 404."""
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        if isinstance(pages, dict):
            if url in pages:
                return httpx.Response(status, text=pages[url], request=httpx.Request("GET", url))
            if url == V:
                return httpx.Response(200, text=PAGES[V], request=httpx.Request("GET", url))
            return httpx.Response(404, text=fx("missing_404"), request=httpx.Request("GET", url))
        if url == V:
            return httpx.Response(200, text=PAGES[V], request=httpx.Request("GET", url))
        return httpx.Response(status, text=pages, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert hi.HOST == "data.capitol.hawaii.gov" and hi.MIN_INTERVAL == {hi.HOST: 2.0}
    s = hi.SOURCE
    assert s.auth == "none" and s.commercial_use is None and s.ai_use is None
    assert "no terms found on data.capitol.hawaii.gov as of 2026-12-02" in s.licence
    assert "do not say whether it is official or unofficial" in s.warning and "no terms found as of 2026-12-02" in s.warning
    assert "Hawaii Revised Statutes 2025" in s.warning
    assert not hasattr(hi, "search_legislation")


async def test_section_real_page(monkeypatch):
    seen = serve(monkeypatch)
    p = await hi.get_legislation_provision("707", "HRS § 707-701")
    assert seen == [V, f"{V14}/HRS_0707-0701.htm"] and p.url == seen[1]
    assert p.provision == "707-701" and p.law_id == "707" and p.law_title == "Hawaii Revised Statutes, chapter 707"
    assert p.text.startswith("**§707-701 Murder in the first degree.**\n\n(1) A person commits the offense of murder")
    assert "(i) A person whom the defendant restrained with intent to:" in p.text
    assert p.text.rstrip().endswith("am L 2016, c 214, §1]")
    assert "PART II" not in p.text and "Cross References" not in p.text and "General analysis" not in p.text
    assert "annotations" in p.note and "not included" in p.note
    assert "do not say whether this copy is official or unofficial" in p.note and "no terms found on this host as of 2026-12-02" in p.note
    assert p.as_of == ""


async def test_decimal_section_and_cut_paragraphs(monkeypatch):
    seen = serve(monkeypatch)
    p = await hi.get_legislation_provision("707", "Haw. Rev. Stat. 707-701.5(1)")
    assert seen[1] == f"{V14}/HRS_0707-0701_0005.htm" and p.provision == "707-701.5"
    assert p.text.startswith("**§707-701.5 Murder in the second degree.**")
    assert "whole section is returned" in p.note


async def test_repealed_section_page(monkeypatch):
    serve(monkeypatch)
    p = await hi.get_legislation_provision("707", "707-723")
    assert p.text == "**§707-723 REPEALED.**\n\nL 1981, c 171, §3." and "repealed" in p.note


async def test_letter_chapter_and_bare_forms(monkeypatch):
    seen = serve(monkeypatch)
    p = await hi.get_legislation_provision("103d", "Hawaii Revised Statutes §103d-101")
    assert seen[1] == f"{V}/Vol02_Ch0046-0115/HRS0103D/HRS_0103D-0101.htm" and p.law_id == "103D"
    assert p.provision == "103D-101" and p.text.startswith("**§103D-101 Requirements of ethical public procurement.**")
    p = await hi.get_legislation_provision("1", "1-1")
    assert seen[-1] == f"{V}/Vol01_Ch0001-0042F/HRS0001/HRS_0001-0001.htm"
    assert p.text.startswith("**§1-1 Common law of the State; exceptions.**\n\nThe common law of England")
    assert "Attorney General Opinions" not in p.text


async def test_missing_section_is_a_real_404(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="707-9999"):
        await hi.get_legislation_provision("707", "707-9999")


async def test_chapter_outside_every_volume(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound, match="No volume"):
        await hi.get_legislation_provision("44", "44-1")
    assert seen == [V]


async def test_wrong_section_is_never_returned(monkeypatch):
    # the host answers the URL of 707-701 with the page of 707-701.5 (a fault, not seen): nothing is returned
    serve(monkeypatch, {f"{V14}/HRS_0707-0701.htm": fx("sec_707_701_5")})
    with pytest.raises(SourceError, match="nothing is returned"):
        await hi.get_legislation_provision("707", "707-701")


async def test_page_without_a_heading_is_refused(monkeypatch):
    # HAND-BUILT
    serve(monkeypatch, {f"{V14}/HRS_0707-0701.htm":
                        "<html><body><div class='WordSection1'><p class='RegularParagraphs'><b>Murder.</b> x</p></div></body></html>"})
    with pytest.raises(SourceError, match="nothing is returned"):
        await hi.get_legislation_provision("707", "707-701")


@pytest.mark.parametrize("body", ["", "   \n\t ", "\x00\x00", "<html><body>Hello</body></html>"])
async def test_empty_or_unparsable_body(monkeypatch, body):
    serve(monkeypatch, body)
    with pytest.raises(SourceError):
        await hi.get_legislation_provision("707", "707-701")


async def test_http_errors(monkeypatch):
    serve(monkeypatch, "boom", status=503)
    with pytest.raises(SourceError):
        await hi.get_legislation_provision("707", "707-701")


async def test_volume_listing_in_an_unknown_layout(monkeypatch):
    serve(monkeypatch, {V: "<html>nothing here</html>"})
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        return httpx.Response(200, text="<html>nothing here</html>", request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    with pytest.raises(SourceError, match="list of volumes"):
        await hi.get_legislation_provision("707", "707-701")
    assert seen == [V]


async def test_only_the_legislature_host_is_fetched(monkeypatch):
    seen = serve(monkeypatch)
    await hi.get_legislation_provision("707", "707-701")
    await hi.get_legislation_toc("707")
    assert seen and all(u.startswith("https://data.capitol.hawaii.gov/") for u in seen)
    with pytest.raises(SourceError, match="only data.capitol.hawaii.gov"):
        await hi._get("https://portal.ehawaii.gov/page/terms-of-use/", "x")


@pytest.mark.parametrize("label", ["", "707", "103D", "707-", "707-701-2", "707.701", "../707-701", "707-701?x=1",
                                   "https://example.com/707-701", "abc", "707-701abc", "707-701.25",
                                   "431:1-101", "490:2-201"])
async def test_bad_section_shapes_make_no_request(monkeypatch, label):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await hi.get_legislation_provision("707", label)
    assert seen == []


@pytest.mark.parametrize("ident", ["", "abc", "707-701-1", "../707", "7070", "707/701", "431:1"])
async def test_bad_ids_make_no_request(monkeypatch, ident):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await hi.get_legislation_toc(ident)
    assert seen == []


async def test_section_outside_the_id_makes_no_request(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest, match="not inside"):
        await hi.get_legislation_provision("706", "707-701")
    with pytest.raises(BadRequest, match="not inside"):
        await hi.get_legislation_provision("707-702", "707-701")
    assert seen == []


async def test_chapter_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await hi.get_legislation_toc("707")
    assert seen == [V, f"{V14}/HRS_0707-.htm"] and t.id == "707"
    assert t.title == "Hawaii Revised Statutes, CHAPTER 707 OFFENSES AGAINST THE PERSON"
    by = {e.provision: e.title for e in t.entries if e.provision}
    assert by["707-701"] == "707-701 Murder in the first degree" and "707-701.5" in by and "707-733.6" in by
    assert by["707-712.5"] == "707-712.5 Assault against a law enforcement officer in the first degree"
    assert by["707-733.5"] == "707-733.5 Repealed"
    titles = [e.title for e in t.entries]
    assert "Part II. Criminal Homicide" in titles and "Part I. General Provisions Relating to Offenses Against the Person" in titles
    assert "707-723 to 725 Repealed" in titles and "707-739, 740 Repealed" in titles
    assert not any("Case Notes" in x or "H. 115" in x for x in titles)
    assert next(e for e in t.entries if e.title == "707-723 to 725 Repealed").provision == ""
    assert "no terms found on this host as of 2026-12-02" in t.note


async def test_toc_of_a_section_id_is_refused(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await hi.get_legislation_toc("707-701")
    assert seen == []


async def test_toc_of_another_chapters_page_is_refused(monkeypatch):
    serve(monkeypatch, {f"{V14}/HRS_0707-.htm": fx("chapter_707").replace("707", "708")})
    with pytest.raises(SourceError, match="nothing is returned"):
        await hi.get_legislation_toc("707")


async def test_missing_chapter_toc(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await hi.get_legislation_toc("708")


async def test_text_of_a_section_and_not_of_a_chapter(monkeypatch):
    seen = serve(monkeypatch)
    t = await hi.get_legislation_text("707-701")
    assert seen[-1] == f"{V14}/HRS_0707-0701.htm" and t.id == "707-701"
    assert t.text.startswith("**§707-701 Murder in the first degree.**") and "official" in t.note
    with pytest.raises(BadRequest, match="no page with a whole chapter"):
        await hi.get_legislation_text("707")
    assert len(seen) == 2


# wiring (offline)

def test_registered_and_merged():
    assert us_law.LAW["hawaii"] is hi and us_law.live("hawaii") is hi
    assert us_law.MIN_INTERVALS[hi.HOST] == 2.0
    j = U.UnitedStatesStates()
    assert hi.SOURCE in j.sources and j.min_interval[hi.HOST] == 2.0


@pytest.mark.parametrize("q, chapter, section", [("HRS § 707-701", "707", "707-701"),
                                                 ("Haw. Rev. Stat. 707-701.5(1)", "707", "707-701.5"),
                                                 ("Hawaii Revised Statutes § 103D-101", "103D", "103D-101"),
                                                 ("H.R.S. 1-1", "1", "1-1"),
                                                 ("707-701", "707", "707-701")])
def test_citation_forms_map_to_the_chapter(q, chapter, section):
    cite = us_cite.parse(q, "hawaii")
    assert cite and cite[3] == section
    assert us_law.CITE_TO_ID["hawaii"](cite[3]) == chapter
    assert set(cite[1]) <= us_law.CITE_WORDS.get("hawaii", frozenset())


@pytest.mark.parametrize("s", ["707", "707-", "707.701", "707-701.25", "431:1-101", "x-21", "707-701-1"])
def test_other_shapes_stay_on_the_record(s):
    assert us_law.CITE_TO_ID["hawaii"](s) == ""


@pytest.fixture
def no_record(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("the record was called")
    monkeypatch.setattr(lexifina, "call", boom)

    async def rows(*a):
        return []
    monkeypatch.setattr(U.us_cite, "rows", rows)


async def test_citation_search_gives_the_live_hit_first(monkeypatch, no_record):
    serve(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation("HRS § 707-701", limit=5, page=1, filters={"state": "HI"})
    assert [h.id for h in r.items] == ["us-live/hawaii/707"] and r.items[0].snippet == "provision: 707-701"
    assert "Hawaii Revised Statutes, web copy" in r.note


async def test_missing_cited_section_lists_nothing(monkeypatch, no_record):
    serve(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation("HRS § 707-9999", limit=5, page=1, filters={"state": "HI"})
    assert r.items == [] and "not found on the official site" in r.note


async def test_live_ids_through_the_state_tools(monkeypatch):
    serve(monkeypatch)
    j = U.UnitedStatesStates()
    p = await j.get_legislation_provision("us-live/hawaii/707", "707-701")
    assert isinstance(p, Provision) and "no terms found" in p.note
    t = await j.get_legislation_toc("us-live/hawaii/707")
    assert t.id == "us-live/hawaii/707" and "no terms found" in t.note
    x = await j.get_legislation_text("us-live/hawaii/707-701.5")
    assert x.text.startswith("**§707-701.5")


async def test_word_search_is_not_answered_live(monkeypatch):
    seen = serve(monkeypatch)
    live = us_law.live("hawaii")
    assert await U.UnitedStatesStates()._search_live(live, "hawaii", "murder", None, 5, 1) is None
    assert seen == []
