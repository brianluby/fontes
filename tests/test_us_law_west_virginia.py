"""Offline tests for us_law/west_virginia.py. The pages under tests/fixtures/us_law/wv_*.html are the real pages of
code.wvlegislature.gov saved 2026-12-02 (page chrome, chapter drop-down and images removed): sections 11-21-1,
11-21-94a and 11-21-33 (repealed), the soft 404 for 11-21-9999 (it answers chapter 1's page), article 11-21,
chapter 11 and article 5A-3. Cases the real pages do not cover use small hand-built HTML marked HAND-BUILT."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http, lexifina, us_cite, us_law
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import Provision
from world_legal_mcp.us_law import west_virginia as wv

FIX = Path(__file__).parent / "fixtures" / "us_law"


def fx(name):
    return (FIX / f"wv_{name}.html").read_text()


PAGES = {"https://code.wvlegislature.gov/11-21-1/": fx("sec_11_21_1"),
         "https://code.wvlegislature.gov/11-21-94a/": fx("sec_11_21_94a"),
         "https://code.wvlegislature.gov/11-21-33/": fx("sec_11_21_33_repealed"),
         "https://code.wvlegislature.gov/11-21-9999/": fx("soft404_chapter1"),
         "https://code.wvlegislature.gov/11-21/": fx("article_11_21"),
         "https://code.wvlegislature.gov/11/": fx("chapter_11"),
         "https://code.wvlegislature.gov/5A-3/": fx("article_5A_3"),
         "https://code.wvlegislature.gov/99/": fx("soft404_chapter1"),
         "https://code.wvlegislature.gov/11-99/": fx("chapter_11")}


def serve(monkeypatch, pages=PAGES, status=200):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        body = pages[url] if isinstance(pages, dict) else pages
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert wv.HOST == "code.wvlegislature.gov" and wv.MIN_INTERVAL == {wv.HOST: 2.0}
    s = wv.SOURCE
    assert s.auth == "none" and s.commercial_use is None and s.ai_use is None
    assert s.terms_url == "https://www.wvlegislature.gov/termsofuse.cfm"
    assert "not the official version" in s.warning and "official version is the printed Code" in s.warning
    assert "are not the official versions" in s.warning
    assert not hasattr(wv, "search_legislation")


async def test_section_real_page(monkeypatch):
    seen = serve(monkeypatch)
    p = await wv.get_legislation_provision("11", "W. Va. Code § 11-21-1")
    assert seen == ["https://code.wvlegislature.gov/11-21-1/"] and p.url == seen[0]
    assert p.provision == "11-21-1" and p.law_id == "11" and p.law_title == "West Virginia Code, CHAPTER 11. TAXATION."
    assert p.text.startswith("**§11-21-1. Legislative findings.**\n\nThe Legislature hereby finds and declares")
    assert "The Legislature does, therefore, declare that this article be construed" in p.text
    assert "**Bill history**" in p.text and "1961 Regular Session (SB106)" in p.text and "1959 Regular Session (SB329)" in p.text
    assert "West Virginia Legislature web copy, not the official version; the official version is the printed Code" in p.note
    assert p.as_of == ""


async def test_lettered_section(monkeypatch):
    seen = serve(monkeypatch)
    p = await wv.get_legislation_provision("11-21", "11-21-94A")
    assert seen == ["https://code.wvlegislature.gov/11-21-94a/"] and p.provision == "11-21-94a"
    assert p.text.startswith("**§11-21-94a. Effective date.**")


async def test_repealed_section(monkeypatch):
    serve(monkeypatch)
    p = await wv.get_legislation_provision("11-21", "11-21-33")
    assert p.text.startswith("**§11-21-33.**\n\nRepealed.\n\nActs, 1992 Reg. Sess., Ch. 204.")
    assert "Repealed" in p.note and "1992 Regular Session (HB4633)" in p.text


async def test_missing_section_is_a_soft_404(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="11-21-9999"):
        await wv.get_legislation_provision("11", "11-21-9999")


async def test_wrong_section_is_never_returned(monkeypatch):
    # the site answers the URL of 11-21-1 with the page of 11-21-94a (a fault, not seen): nothing is returned
    serve(monkeypatch, {"https://code.wvlegislature.gov/11-21-1/": fx("sec_11_21_94a")})
    with pytest.raises(SourceError, match="nothing is returned"):
        await wv.get_legislation_provision("11", "11-21-1")
    serve(monkeypatch, {"https://code.wvlegislature.gov/11-21-1/": fx("sec_11_21_33_repealed")})
    with pytest.raises(SourceError, match="nothing is returned"):
        await wv.get_legislation_provision("11", "11-21-1")


async def test_heading_without_number_is_refused(monkeypatch):
    # HAND-BUILT
    serve(monkeypatch, "<html><body><div class='sectiontext hid'><h4>Legislative findings.</h4><p>x</p></div></body></html>")
    with pytest.raises(SourceError, match="nothing is returned"):
        await wv.get_legislation_provision("11", "11-21-1")


async def test_section_page_is_found_by_the_chapter_of_the_article_too(monkeypatch):
    serve(monkeypatch)
    p = await wv.get_legislation_provision("11-21", "11-21-1")
    assert p.law_id == "11-21"


@pytest.mark.parametrize("body", ["", "   \n\t ", "\x00\x00"])
async def test_empty_or_unparsable_body(monkeypatch, body):
    serve(monkeypatch, body)
    with pytest.raises(SourceError):
        await wv.get_legislation_provision("11", "11-21-1")


async def test_http_errors(monkeypatch):
    serve(monkeypatch, "boom", status=503)
    with pytest.raises(SourceError):
        await wv.get_legislation_provision("11", "11-21-1")
    serve(monkeypatch, "gone", status=404)
    with pytest.raises(NotFound):
        await wv.get_legislation_provision("11", "11-21-1")


async def test_chapter_5a_section_url_and_label(monkeypatch):
    # HAND-BUILT: the shape of a real section page for a lettered chapter and lettered section
    page = ("<html><body><div id='chpsel-container'><h3>CHAPTER 5A. DEPARTMENT OF ADMINISTRATION.</h3></div>"
            "<div class='sectiontext hid'><h4>§5A-3-1a. Prescription drug products.</h4><p>Sample text.</p></div></body></html>")
    seen = serve(monkeypatch, {"https://code.wvlegislature.gov/5A-3-1a/": page})
    p = await wv.get_legislation_provision("5a", "West Virginia Code 5a-3-1A(a)(1)")
    assert seen == ["https://code.wvlegislature.gov/5A-3-1a/"] and p.provision == "5A-3-1a" and p.law_id == "5A"
    assert "CHAPTER 5A." in p.law_title and "whole section is returned" in p.note


@pytest.mark.parametrize("label", ["", "11", "5A", "11-21", "11-21-", "11-21-1-2", "11.21.1", "../11-21-1",
                                   "11-21-1?x=1", "https://example.com/11-21-1", "abc", "11-21-1abc"])
async def test_bad_section_shapes_make_no_request(monkeypatch, label):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await wv.get_legislation_provision("11", label)
    assert seen == []


@pytest.mark.parametrize("ident", ["", "abc", "11-21-1-1", "../11", "123", "11/21"])
async def test_bad_ids_make_no_request(monkeypatch, ident):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await wv.get_legislation_toc(ident)
    assert seen == []


async def test_section_outside_the_id_makes_no_request(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest, match="not inside"):
        await wv.get_legislation_provision("12", "11-21-1")
    with pytest.raises(BadRequest, match="not inside"):
        await wv.get_legislation_provision("11-20", "11-21-1")
    assert seen == []


async def test_chapter_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await wv.get_legislation_toc("11")
    assert seen == ["https://code.wvlegislature.gov/11/"] and t.id == "11"
    assert t.title == "West Virginia Code, CHAPTER 11. TAXATION."
    assert t.entries[0].title == "ARTICLE 1. SUPERVISION. [11-1]" and t.entries[0].provision == ""
    assert any(e.title == "ARTICLE 1A. APPRAISAL OF PROPERTY. [11-1A]" for e in t.entries)
    assert "not the official version" in t.note and "square brackets" in t.note


async def test_article_toc_with_letters_repealed_and_reserved(monkeypatch):
    serve(monkeypatch)
    t = await wv.get_legislation_toc("11-21")
    assert t.id == "11-21" and t.title.startswith("West Virginia Code, CHAPTER 11. TAXATION. ARTICLE 21. PERSONAL INCOME TAX.")
    by = {e.provision: e.title for e in t.entries}
    assert by["11-21-1"] == "§11-21-1. Legislative findings."
    assert "11-21-4g" in by and "11-21-3a" in by and "11-21-94a" in by
    assert by["11-21-33"] == "§11-21-33. Repealed. Acts, 1992 Reg. Sess., Ch. 204."
    assert by["11-21-27"] == "§11-21-27. Reserved for future use."


async def test_lettered_chapter_article_toc(monkeypatch):
    serve(monkeypatch)
    t = await wv.get_legislation_toc("5a-3")
    assert t.id == "5A-3" and t.entries[0].provision == "5A-3-1" and "CHAPTER 5A." in t.title
    assert "5A-3-1a" in {e.provision for e in t.entries}


async def test_soft_404_chapter_and_article(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await wv.get_legislation_toc("99")
    with pytest.raises(NotFound):
        await wv.get_legislation_toc("11-99")


async def test_toc_of_a_section_id_is_refused(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await wv.get_legislation_toc("11-21-1")
    assert seen == []


async def test_text_of_a_section_and_not_of_an_article(monkeypatch):
    seen = serve(monkeypatch)
    t = await wv.get_legislation_text("11-21-1")
    assert seen == ["https://code.wvlegislature.gov/11-21-1/"] and t.id == "11-21-1"
    assert t.text.startswith("**§11-21-1. Legislative findings.**") and "not the official version" in t.note
    for ident in ("11", "11-21"):
        with pytest.raises(BadRequest, match="no page with a whole article"):
            await wv.get_legislation_text(ident)
    assert len(seen) == 1


# wiring (offline)

def test_registered_and_merged():
    assert us_law.LAW["west-virginia"] is wv and us_law.live("west-virginia") is wv
    assert us_law.MIN_INTERVALS[wv.HOST] == 2.0
    j = U.UnitedStatesStates()
    assert wv.SOURCE in j.sources and j.min_interval[wv.HOST] == 2.0


@pytest.mark.parametrize("q, chapter, section", [("W. Va. Code § 11-21-1", "11", "11-21-1"),
                                                 ("W. Va. Code 11-21-94a", "11", "11-21-94a"),
                                                 ("West Virginia Code § 5A-3-1", "5A", "5A-3-1"),
                                                 ("W.Va. Code Ann. § 61-2-1", "61", "61-2-1"),
                                                 ("11-21-1", "11", "11-21-1")])
def test_citation_forms_map_to_the_chapter(q, chapter, section):
    cite = us_cite.parse(q, "west-virginia")
    assert cite and cite[3] == section
    assert us_law.CITE_TO_ID["west-virginia"](cite[3]) == chapter
    assert set(cite[1]) <= us_law.CITE_WORDS.get("west-virginia", frozenset())


@pytest.mark.parametrize("s", ["11-21", "11", "11.21.1", "11-21-1-2", "x-21-1"])
def test_other_shapes_stay_on_the_record(s):
    assert us_law.CITE_TO_ID["west-virginia"](s) == ""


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
    r = await U.UnitedStatesStates().search_legislation("W. Va. Code § 11-21-1", limit=5, page=1,
                                                       filters={"state": "WV"})
    assert [h.id for h in r.items] == ["us-live/west-virginia/11"] and r.items[0].snippet == "provision: 11-21-1"
    assert "West Virginia Code, web copy" in r.note


async def test_missing_cited_section_lists_nothing(monkeypatch, no_record):
    serve(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation("W. Va. Code § 11-21-9999", limit=5, page=1,
                                                       filters={"state": "WV"})
    assert r.items == [] and "not found on the official site" in r.note


async def test_two_sections_answer_the_first_and_name_the_others(monkeypatch, no_record):
    seen = serve(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation("W. Va. Code § 11-21-1 and § 11-21-94a", limit=5, page=1,
                                                       filters={"state": "WV"})
    assert [h.id for h in r.items] == ["us-live/west-virginia/11"] and seen == ["https://code.wvlegislature.gov/11-21-1/"]
    assert "only the first, 11-21-1, was read" in r.note and "Not read: 11-21-94a" in r.note


async def test_live_ids_through_the_state_tools(monkeypatch):
    serve(monkeypatch)
    j = U.UnitedStatesStates()
    p = await j.get_legislation_provision("us-live/west-virginia/11", "11-21-1")
    assert isinstance(p, Provision) and "printed Code" in p.note
    t = await j.get_legislation_toc("us-live/west-virginia/11-21")
    assert t.id == "us-live/west-virginia/11-21" and "printed Code" in t.note
    x = await j.get_legislation_text("us-live/west-virginia/11-21-94a")
    assert x.text.startswith("**§11-21-94a.")


async def test_word_search_is_not_answered_live(monkeypatch):
    seen = serve(monkeypatch)
    live = us_law.live("west-virginia")
    assert await U.UnitedStatesStates()._search_live(live, "west-virginia", "negligence", None, 5, 1) is None
    assert seen == []
