"""Offline tests for us_law/washington.py. The pages under tests/fixtures/us_law/wa_*.html are the real pages of
lawfilesext.leg.wa.gov saved 2026-12-02 (directory listings cut to a few rows; the chapter and title tables of
contents cut to a few rows): sections 9A.36.031, 2.08.062 and 1.04.020, the 404 page of a missing section file, the
listings of /Law/RCW/, of title 9A and of title 2, the table of contents of chapter 9A.36 and of title 9A.
Cases the real pages do not cover use small hand-built HTML marked HAND-BUILT."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http, lexifina, us_cite, us_law
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import Provision
from world_legal_mcp.us_law import washington as wa

FIX = Path(__file__).parent / "fixtures" / "us_law"
L = "https://lawfilesext.leg.wa.gov/Law/RCW/"
T9A = L + "RCW%20%20%209A%20TITLE/"
C9A36 = T9A + "RCW%20%20%209A.%2036%20%20CHAPTER/"
T2 = L + "RCW%20%20%202%20%20TITLE/"
C208 = T2 + "RCW%20%20%202%20.%2008%20%20CHAPTER/"


def fx(name):
    return (FIX / f"wa_{name}.html").read_text()


PAGES = {L: fx("root_listing"), T9A: fx("title_9a_listing"), T2: fx("title_2_listing"),
         C9A36 + "RCW%20%20%209A.%2036%20.031.htm": fx("sec_9a_36_031"),
         C208 + "RCW%20%20%202%20.%2008%20.062.htm": fx("sec_2_08_062"),
         C9A36 + "RCW%20%20%209A.%2036%20.999.htm": None,      # 404
         C9A36 + "RCW%20%20%209A.%2036%20%20CHAPTER.htm": fx("chapter_toc_9a_36"),
         T9A + "RCW%20%20%209A%20%20TITLE/RCW%20%20%209A%20%20TITLE.htm": fx("title_toc_9a")}


def serve(monkeypatch, pages=PAGES, status=200):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        assert url.startswith("https://lawfilesext.leg.wa.gov/Law/RCW/"), url
        body = pages[url] if isinstance(pages, dict) else pages
        if body is None:
            return httpx.Response(404, text=fx("missing_404"), request=httpx.Request("GET", url))
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert wa.HOST == "lawfilesext.leg.wa.gov" and wa.MIN_INTERVAL == {wa.HOST: 2.0}
    s = wa.SOURCE
    assert s.auth == "none" and s.commercial_use is None and s.ai_use is None and s.official is True
    assert s.terms_url == "https://leg.wa.gov/disclaimer/"
    assert "claims copyright for both codes" in s.warning and "Code Reviser's Office" in s.warning
    assert "once a year, usually by October 1" in s.warning
    assert not hasattr(wa, "search_legislation")


def test_no_other_host_is_ever_named_for_a_request():
    src = (Path(wa.__file__)).read_text()
    # app./apps./wslwebservices hosts are named only in prose (the docstring), never built into a URL
    code = src.split('"""', 2)[2]
    for host in ("app.leg.wa.gov", "apps.leg.wa.gov", "wslwebservices.leg.wa.gov", "leg.wa.gov/robots"):
        assert host not in code.replace("https://leg.wa.gov/", "")


async def test_get_refuses_other_hosts_and_paths(monkeypatch):
    seen = serve(monkeypatch)
    for path in ("/RCW/default.aspx?cite=9A.36.031", "/Law/RCW/../x"):
        with pytest.raises(SourceError, match="Refused"):
            await wa._get(path, "x")
    assert seen == []


async def test_section_real_page_and_requests(monkeypatch):
    seen = serve(monkeypatch)
    p = await wa.get_legislation_provision("9A.36", "RCW 9A.36.031")
    # root listing -> title listing -> the section file named after the chapter folder of that listing
    assert seen == [L, T9A, C9A36 + "RCW%20%20%209A.%2036%20.031.htm"] and p.url == seen[-1]
    assert p.provision == "9A.36.031" and p.law_id == "9A.36"
    assert p.law_title == "Revised Code of Washington, chapter 9A.36 RCW"
    assert p.text.startswith("**RCW 9A.36.031. Assault in the third degree.**\n\n(1) A person is guilty of assault in the third degree")
    assert "(2) Assault in the third degree is a class C felony." in p.text
    assert "(i) Assaults a nurse, physician, or health care provider" in p.text and "chapter 18.79 RCW" in p.text
    assert "**History:** [2024 c 220 s 1; 2013 c 256 s 1. Prior: 2011 c 336 s 359;" in p.text and "1986 c 257 s 6.]" in p.text
    assert "**Notes:** " in p.text and "Severability—1986 c 257: See note following RCW 9A.56.010." in p.text.replace(" — ", "—")
    assert "NOTES:" not in p.text and "app.leg.wa.gov" not in p.text
    assert p.as_of == ""
    for phrase in ("web copy of the Revised Code of Washington", "published by the Code Reviser's Office and the Statute Law "
                   "Committee", "gives no edition date", "once a year, usually by October 1", "claims copyright for both codes"):
        assert phrase in p.note


async def test_section_without_notes_and_a_title_one_digit(monkeypatch):
    seen = serve(monkeypatch)
    p = await wa.get_legislation_provision("2", "2.08.062")
    assert seen == [L, T2, C208 + "RCW%20%20%202%20.%2008%20.062.htm"]
    assert p.provision == "2.08.062" and p.law_id == "2"
    assert p.text.startswith("**RCW 2.08.062. Judges — Chelan, Douglas, Clark, Grays Harbor, Kitsap, Kittitas, and Lewis counties.**")
    assert "There shall be in the county of Chelan four judges of the superior court" in p.text


async def test_short_section_page_with_no_notes(monkeypatch):
    # the real page of 1.04.020 (no Notes field) under a hand-built listing of title 1 (the hrefs are the real ones)
    root = ('<pre><A HREF="/Law/">[To Parent Directory]</A><br><A HREF="/Law/RCW/RCW%20%20%201%20%20TITLE/">RCW   1  TITLE</A><br></pre>')
    t1 = ('<pre><A HREF="/Law/RCW/">[To Parent Directory]</A><br><A HREF="/Law/RCW/RCW%20%20%201%20%20TITLE/RCW%20%20%201%20.%2004%20%20CHAPTER/">'
          'RCW   1 . 04  CHAPTER</A><br></pre>')
    sec = L + "RCW%20%20%201%20%20TITLE/RCW%20%20%201%20.%2004%20%20CHAPTER/RCW%20%20%201%20.%2004%20.020.htm"
    seen = serve(monkeypatch, {L: root, L + "RCW%20%20%201%20%20TITLE/": t1, sec: fx("sec_1_04_020")})
    p = await wa.get_legislation_provision("1.04", "RCW 1.04.020")
    assert seen[-1] == sec and p.text.startswith("**RCW 1.04.020. Code as evidence of the law")
    assert "**Notes:**" not in p.text and "**History:** [1951 c 5 s 6.]" in p.text


async def test_citation_forms_and_cut_subparagraphs(monkeypatch):
    for label in ("Wash. Rev. Code 9A.36.031(1)(a)", "Revised Code of Washington § 9A.36.031", "rcw 9a.36.031",
                  "RCW 9A.36.031(2)", "Section 9A.36.031"):
        serve(monkeypatch)
        p = await wa.get_legislation_provision("9A", label)
        assert p.provision == "9A.36.031" and p.law_id == "9A"
        assert ("whole section is returned" in p.note) == ("(" in label)


async def test_missing_section_is_a_404(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound, match=r"9A\.36\.999.*repealed, decodified or have expired"):
        await wa.get_legislation_provision("9A.36", "9A.36.999")
    assert seen[-1] == C9A36 + "RCW%20%20%209A.%2036%20.999.htm"


async def test_missing_title_or_chapter(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="Title 99"):
        await wa.get_legislation_provision("99", "99.01.010")
    with pytest.raises(NotFound, match="Chapter 9A.99"):
        await wa.get_legislation_provision("9A", "9A.99.010")


async def test_status_in_the_pages_own_text_is_said(monkeypatch):
    # HAND-BUILT: the shape of a real section page whose text says it is repealed
    page = ("<!DOCTYPE html ><html><body><div><h3>x<!-- field: Citations -->RCW  <a href='http://app.leg.wa.gov/RCW/default.aspx?cite=9A.36.031'>"
            "9A.36.031</a><!-- field: --></h3></div><div><h3><!-- field: CaptionsTitles -->Repealed.<!-- field: --></h3></div>"
            "<div><!-- field: Text --><div style=\"text-indent:0.5in;\">Repealed by 2024 c 1 s 2.</div><!-- TextEnd --><!-- field: --></div>"
            "<div>[<!-- field: History --> 2024 c 1 s 2.<!-- field: -->]</div></body></html>")
    serve(monkeypatch, {**PAGES, C9A36 + "RCW%20%20%209A.%2036%20.031.htm": page})
    p = await wa.get_legislation_provision("9A.36", "9A.36.031")
    assert "marks this section as Repealed" in p.note and p.text.startswith("**RCW 9A.36.031. Repealed.**")


async def test_wrong_section_is_never_returned(monkeypatch):
    serve(monkeypatch, {**PAGES, C9A36 + "RCW%20%20%209A.%2036%20.031.htm": fx("sec_2_08_062")})
    with pytest.raises(SourceError, match="nothing is returned"):
        await wa.get_legislation_provision("9A.36", "9A.36.031")


@pytest.mark.parametrize("body", ["<html><body>no fields here</body></html>", "   \n\t "])
async def test_unknown_layout_or_empty_body(monkeypatch, body):
    serve(monkeypatch, {**PAGES, C9A36 + "RCW%20%20%209A.%2036%20.031.htm": body})
    with pytest.raises(SourceError):
        await wa.get_legislation_provision("9A.36", "9A.36.031")


async def test_http_errors(monkeypatch):
    serve(monkeypatch, "boom", status=503)
    with pytest.raises(SourceError, match="503"):
        await wa.get_legislation_provision("9A.36", "9A.36.031")


async def test_network_error_is_a_source_error(monkeypatch):
    async def boom(url, **kw):
        raise httpx.ConnectError("x")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(SourceError, match="could not be reached"):
        await wa.get_legislation_provision("9A.36", "9A.36.031")


@pytest.mark.parametrize("label", ["", "9A", "9A.36", "9A.36.", "9A.36.031.1", "9A-36-031", "../9A.36.031", "9A.36.031?x=1",
                                   "https://app.leg.wa.gov/RCW/default.aspx?cite=9A.36.031", "abc", "62A.2-201", "9A.36.03"])
async def test_bad_section_shapes_make_no_request(monkeypatch, label):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await wa.get_legislation_provision("9A", label)
    assert seen == []


@pytest.mark.parametrize("ident", ["", "abc", "9A.36.031.1", "../9A", "123", "9A/36", "9A-36"])
async def test_bad_ids_make_no_request(monkeypatch, ident):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await wa.get_legislation_toc(ident)
    assert seen == []


async def test_section_outside_the_id_makes_no_request(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest, match="not inside"):
        await wa.get_legislation_provision("9", "9A.36.031")
    with pytest.raises(BadRequest, match="not inside"):
        await wa.get_legislation_provision("9A.32", "9A.36.031")
    assert seen == []


async def test_chapter_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await wa.get_legislation_toc("9A.36")
    assert seen == [L, T9A, C9A36 + "RCW%20%20%209A.%2036%20%20CHAPTER.htm"] and t.id == "9A.36"
    assert t.title.startswith("Revised Code of Washington, Chapter 9A.36 RCW: ASSAULT")
    assert [e.provision for e in t.entries] == ["9A.36.011", "9A.36.021", "9A.36.031", "9A.36.175"]
    assert t.entries[0].title == "9A.36.011 Assault in the first degree."
    assert "claims copyright for both codes" in t.note and "gives no edition date" in t.note


async def test_title_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await wa.get_legislation_toc("9a")
    assert seen == [L, T9A, T9A + "RCW%20%20%209A%20%20TITLE/RCW%20%20%209A%20%20TITLE.htm"] and t.id == "9A"
    assert t.title == "Revised Code of Washington, Title 9A RCW: WASHINGTON CRIMINAL CODE"
    assert t.entries[0].title == "9A.04 Preliminary article. [9A.04]" and t.entries[0].provision == ""
    assert "9A.32 Homicide. [9A.32]" in [e.title for e in t.entries] and "square brackets" in t.note


async def test_toc_of_the_wrong_page_is_refused(monkeypatch):
    serve(monkeypatch, {**PAGES, C9A36 + "RCW%20%20%209A.%2036%20%20CHAPTER.htm": fx("title_toc_9a")})
    with pytest.raises(SourceError, match="nothing is returned"):
        await wa.get_legislation_toc("9A.36")


async def test_toc_of_a_section_id_is_refused(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await wa.get_legislation_toc("9A.36.031")
    assert seen == []


async def test_text_of_a_section_and_not_of_a_chapter(monkeypatch):
    seen = serve(monkeypatch)
    t = await wa.get_legislation_text("9A.36.031")
    assert seen[-1] == C9A36 + "RCW%20%20%209A.%2036%20.031.htm" and t.id == "9A.36.031"
    assert t.title == "Revised Code of Washington, RCW 9A.36.031: Assault in the third degree."
    assert t.text.startswith("**RCW 9A.36.031. Assault in the third degree.**") and "web copy" in t.note
    n = len(seen)
    for ident in ("9A", "9A.36"):
        with pytest.raises(BadRequest, match="no page with a whole title or chapter"):
            await wa.get_legislation_text(ident)
    assert len(seen) == n


# wiring (offline)

def test_registered_and_merged():
    assert us_law.LAW["washington"] is wa and us_law.live("washington") is wa
    assert us_law.MIN_INTERVALS[wa.HOST] == 2.0
    j = U.UnitedStatesStates()
    assert wa.SOURCE in j.sources and j.min_interval[wa.HOST] == 2.0


@pytest.mark.parametrize("q, chapter, section", [("RCW 9A.36.031", "9A.36", "9A.36.031"),
                                                 ("Wash. Rev. Code 9A.36.031(1)(a)", "9A.36", "9A.36.031"),
                                                 ("Wash. Rev. Code Ann. § 2.08.062", "2.08", "2.08.062"),
                                                 ("Revised Code of Washington 43.21C.030", "43.21C", "43.21C.030"),
                                                 ("Washington Rev. Code 9A.36.031", "9A.36", "9A.36.031"),
                                                 ("9A.36.031", "9A.36", "9A.36.031")])
def test_citation_forms_map_to_the_chapter(q, chapter, section):
    cite = us_cite.parse(q, "washington")
    assert cite and cite[3] == section
    assert us_law.CITE_TO_ID["washington"](cite[3]) == chapter
    assert set(cite[1]) <= us_law.CITE_WORDS.get("washington", frozenset())


@pytest.mark.parametrize("s", ["9A.36", "9A", "9A.36.031.1", "62A.2-201", "9A-36-031", "x.36.031"])
def test_other_shapes_stay_on_the_record(s):
    assert us_law.CITE_TO_ID["washington"](s) == ""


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
    r = await U.UnitedStatesStates().search_legislation("RCW 9A.36.031", limit=5, page=1, filters={"state": "WA"})
    assert [h.id for h in r.items] == ["us-live/washington/9A.36"] and r.items[0].snippet == "provision: 9A.36.031"
    assert "Revised Code of Washington, web copy" in r.note


async def test_missing_cited_section_lists_nothing(monkeypatch, no_record):
    serve(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation("RCW 9A.36.999", limit=5, page=1, filters={"state": "WA"})
    assert r.items == [] and "not found on the official site" in r.note


async def test_live_ids_through_the_state_tools(monkeypatch):
    serve(monkeypatch)
    j = U.UnitedStatesStates()
    p = await j.get_legislation_provision("us-live/washington/9A.36", "9A.36.031")
    assert isinstance(p, Provision) and "Statute Law Committee" in p.note
    t = await j.get_legislation_toc("us-live/washington/9A.36")
    assert t.id == "us-live/washington/9A.36" and "Statute Law Committee" in t.note
    x = await j.get_legislation_text("us-live/washington/9A.36.031")
    assert x.text.startswith("**RCW 9A.36.031.")


async def test_word_search_is_not_answered_live(monkeypatch):
    seen = serve(monkeypatch)
    live = us_law.live("washington")
    assert await U.UnitedStatesStates()._search_live(live, "washington", "assault", None, 5, 1) is None
    assert seen == []
