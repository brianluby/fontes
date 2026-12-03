"""Offline tests for us_law/massachusetts.py. The pages are small invented stand-ins in the shape of the malegislature.gov
pages saved on 2026-12-03 (h2#skipTo, <title> "General Law - Part, Title, Chapter, Section", paragraphs after the h2,
ul.generalLawsList on a chapter page, table#searchTable on the search page); none of the text is statute text."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import massachusetts as ma

FULL = "https://malegislature.gov/Laws/GeneralLaws/PartIV/TitleI/Chapter266"


def sec_page(num, heading, body="<p>Section 30. Sample sentence one.</p>\n\n<p>(2) item two.</p>", chapter="266"):
    return (f"<html><head><title>General Law - Part IV, Title I, Chapter {chapter}, Section {num}</title></head><body><main>"
            f'<div class="col-xs-12"><h2 id="skipTo" class="h3 genLawHeading hidden-print">Section {num}: <small>{heading}</small>\n'
            f"</h2><p>{body}</p></div></main></body></html>")


SEC = sec_page("30", "Sample heading; general part")
REPEALED = sec_page("6", "Repealed, 1932, 192, Sec. 3", body="")
ODD = sec_page("3, 4", "Repealed, 1932, 192, Sec. 3", body="")


def li(href_tail, label, title):
    return (f'<li><a href="/Laws/GeneralLaws/PartIV/TitleI/Chapter266/{href_tail}"><span class="section">{label}</span>'
            f'<span class="sectionTitle">{title}</span></a></li>')


CHAPTER = ('<html><body><main><h2 id="skipTo" class="h3">Chapter 266: <small>SAMPLE CRIMES</small></h2>'
           '<ul class="generalLawsList">' + li("Section1", "Section 1", "First heading") + li("Section3,%204", "Section 3, 4", "Repealed, 1932")
           + li("Section30", "Section 30", "Sample heading; general part") + li("Section102A1~2", "Section 102A1/2", "Half section") + li("Section44%20to%2046", "Section 44 to 46", "Range")
           + "</ul></main></body></html>")


def hit(ch, sec, title, snip):
    return (f'<tr><td class="lawCol"><small><a href="/Laws/GeneralLaws/PartIV">Part IV</a>'
            f'<a href="/Laws/GeneralLaws/PartIV/TitleI/Chapter{ch}">Chapter {ch}</a></small>'
            f'<a href="/Laws/GeneralLaws/PartIV/TitleI/Chapter{ch}/Section{sec}">Section {sec}</a></td>'
            f'<td class="longTitle"><a href="/Laws/GeneralLaws/PartIV/TitleI/Chapter{ch}/Section{sec}">{title}</a>'
            f"<p>{snip}</p></td></tr>")


def search_page(rows, total):
    return ('<html><body><div class="searchResultSummary">Showing results 1 to 25 of <em>about ' + str(total) + ' results.</em></div>'
            '<table id="searchTable"><thead><tr><th>Law</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></body></html>")


@pytest.fixture(autouse=True)
def _clear_cache():
    ma._CACHE.clear()


def serve(monkeypatch, pages):
    """pages: url -> body, or (status, body, headers). Short chapter URLs redirect to the full Part/Title path."""
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        assert kw.get("follow_redirects") is False
        if url.startswith(ma.GL + "/Chapter"):
            return httpx.Response(301, headers={"Location": url.replace(ma.GL + "/", "/Laws/GeneralLaws/PartIV/TitleI/")},
                                  request=httpx.Request("GET", url))
        got = pages(url) if callable(pages) else pages
        status, body = (got if isinstance(got, tuple) else (200, got))
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert ma.HOST == "malegislature.gov" and ma.MIN_INTERVAL == {ma.HOST: 1.0}
    s = ma.SOURCE
    assert s.official is False and s.auth == "none" and s.terms_url == "https://malegislature.gov/StateHouse/TermsAndConditions"
    assert s.commercial_use is None and s.ai_use is None and s.needs_permission is False and s.covers == ("legislation",)


def test_terms_are_quoted_in_the_source_and_every_note():
    for text in (ma.SOURCE.warning, ma.NOTE):
        assert "NOTICE: This is NOT the official version of the General Laws of Massachusetts." in text
        assert ("the General Court forbids any copying or use other than \"fair use\" under the Copyright Act" in text)
        assert "strictly at your own risk" in text.replace("therefore ", "") or "at your own risk" in text
        assert "outside the United States was not tested" in text and "do not mention bots" in text
    assert "forbids any copying or use other than \"fair use\"" in ma.SOURCE.licence


@pytest.mark.parametrize("label, num", [("30", "30"), ("Section 30", "30"), ("§ 30", "30"), ("c. 266, § 30", "30"),
                                          ("M.G.L. c. 266, § 30", "30"), ("G.L. c. 266 s. 30", "30"), ("24l", "24L"),
                                          ("3, 4", "3, 4"), ("102A1/2", "102A1/2"), ("44 to 46", "44 TO 46"), ("85R 1/2", "85R 1/2")])
def test_section_labels(label, num):
    assert ma._section(label, "266") == num


@pytest.mark.parametrize("label", ["", "x", "30-1", "30.1", "c. 90, § 30", "§§ 30, x", "300000"])
def test_bad_section_labels(label):
    with pytest.raises(BadRequest):
        ma._section(label, "266")


@pytest.mark.parametrize("bad", ["", "0266", "266/30", "abc", "2666666", "93-A"])
def test_bad_chapter_ids(bad):
    with pytest.raises(BadRequest):
        ma._chapter(bad)


def test_chapter_forms():
    assert ma._chapter("266") == "266" and ma._chapter("Chapter 93a") == "93A" and ma._chapter("c. 6") == "6"


async def test_section_follows_the_redirect_by_hand_and_reads_the_text(monkeypatch):
    seen = serve(monkeypatch, SEC)
    p = await ma.get_legislation_provision("266", "§ 30")
    assert seen == [f"{ma.GL}/Chapter266/Section30", f"{FULL}/Section30"] and p.url == f"{FULL}/Section30"
    assert p.provision == "30" and p.law_id == "266" and p.as_of == ""
    assert p.law_title == "Massachusetts General Laws, Part IV, Title I, Chapter 266"
    assert p.text.startswith("**Section 30: Sample heading; general part**\n\nSection 30. Sample sentence one.\n\n(2) item two.")
    assert "NOTICE: This is NOT the official version" in p.note and "forbids any copying or use other than" in p.note


async def test_letter_section_is_upper_case_in_the_url(monkeypatch):
    seen = serve(monkeypatch, sec_page("24L", "Letter heading", chapter="90"))
    p = await ma.get_legislation_provision("90", "24l")
    assert seen[0] == f"{ma.GL}/Chapter90/Section24L" and p.provision == "24L"


async def test_repealed_section_shows_its_heading_and_says_so(monkeypatch):
    serve(monkeypatch, REPEALED)
    p = await ma.get_legislation_provision("266", "6")
    assert p.text == "**Section 6: Repealed, 1932, 192, Sec. 3**" and p.note.startswith("The page's own heading says")


async def test_odd_section_label_takes_its_href_from_the_chapter_page(monkeypatch):
    seen = serve(monkeypatch, lambda u: CHAPTER if u.endswith("Chapter266") else ODD)
    p = await ma.get_legislation_provision("266", "Section 3, 4")
    assert seen[-1] == f"{FULL}/Section3,%204" and p.provision == "3, 4"
    with pytest.raises(NotFound):
        await ma.get_legislation_provision("266", "9, 10")


async def test_missing_section_is_not_found(monkeypatch):
    serve(monkeypatch, lambda u: (404, "") if "Section999" in u else SEC)
    with pytest.raises(NotFound):
        await ma.get_legislation_provision("266", "999")


async def test_other_status_and_network_failure_are_source_errors(monkeypatch):
    serve(monkeypatch, (503, "x"))
    with pytest.raises(SourceError) as e:
        await ma.get_legislation_provision("266", "30")
    assert "outside the United States" in str(e.value)

    async def boom(url, **kw):
        raise httpx.ConnectError("refused")
    monkeypatch.setattr(_http, "get", boom)
    ma._CACHE.clear()
    with pytest.raises(SourceError) as e:
        await ma.get_legislation_provision("266", "30")
    assert "ConnectError" in str(e.value) and "outside the United States" in str(e.value)


@pytest.mark.parametrize("page", [SEC.replace("Section 30:", "Section 31:"),
                                  SEC.replace("Chapter 266,", "Chapter 267,"), "<html><body>nothing</body></html>"])
async def test_a_page_for_another_section_or_shape_is_refused(monkeypatch, page):
    serve(monkeypatch, page)
    with pytest.raises(SourceError):
        await ma.get_legislation_provision("266", "30")


async def test_redirect_to_another_host_is_refused(monkeypatch):
    async def fake(url, **kw):
        return httpx.Response(301, headers={"Location": "https://example.com/Laws/x"}, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    with pytest.raises(SourceError):
        await ma.get_legislation_provision("266", "30")


async def test_toc_lists_sections_with_provision_labels(monkeypatch):
    seen = serve(monkeypatch, CHAPTER)
    t = await ma.get_legislation_toc("Chapter 266")
    assert seen == [f"{ma.GL}/Chapter266", FULL] and t.url == FULL and t.id == "266"
    assert t.title == "Massachusetts General Laws, Chapter 266: SAMPLE CRIMES"
    assert [(e.title, e.provision) for e in t.entries] == [
        ("Section 1: First heading", "1"), ("Section 3, 4: Repealed, 1932", "3, 4"),
        ("Section 30: Sample heading; general part", "30"), ("Section 102A1/2: Half section", "102A1/2"), ("Section 44 to 46: Range", "44 to 46")]
    assert "forbids any copying" in t.note


async def test_toc_row_not_read_is_refused(monkeypatch):
    serve(monkeypatch, CHAPTER.replace("Section 30", "Sec 30"))
    with pytest.raises(SourceError):
        await ma.get_legislation_toc("266")


async def test_search_reads_rows_and_total(monkeypatch):
    rows = [hit("266", "30", "Larceny; general", "shall be guilty of <strong>larceny</strong>"),
            hit("277", "58", "Larceny; venue", "<strong>Larceny</strong>, whether")]
    seen = serve(monkeypatch, search_page(rows, 54))
    r = await ma.search_legislation("larceny", limit=10, page=1, filters={})
    assert seen == ["https://malegislature.gov/Laws/Search?SearchTerms=larceny&Page=1&Refinements%5Blawslawtype%5D="
                    "47656e6572616c204c6177"]
    assert r.total == 54 and [(h.id, h.number) for h in r.items] == [("266", "30"), ("277", "58")]
    assert r.items[0].title == "Chapter 266, Section 30: Larceny; general" and r.items[0].snippet == "shall be guilty of larceny"
    assert r.items[0].url == f"{FULL}/Section30" or r.items[0].url.endswith("/Chapter266/Section30")
    assert "forbids any copying" in r.note


async def test_search_page_two_with_limit_ten_reads_site_page_one_then_two(monkeypatch):
    def pages(u):
        n = 25 if "Page=1" in u else 3
        return search_page([hit("1", str(i), f"T{i}", "x") for i in range(n)], 28)
    seen = serve(monkeypatch, pages)
    r = await ma.search_legislation("tax", limit=10, page=3, filters={})     # offset 20: items 20..29
    assert [h.number for h in r.items] == ["20", "21", "22", "23", "24", "0", "1", "2"] and len(seen) == 2


async def test_search_empty_and_bad_input(monkeypatch):
    serve(monkeypatch, search_page([], 0))
    r = await ma.search_legislation("zzzz", limit=5, page=1, filters={})
    assert r.items == [] and r.total == 0
    for q, f in (("", {}), ("x", {"a": "b"})):
        with pytest.raises(BadRequest):
            await ma.search_legislation(q, limit=5, page=1, filters=f)
    serve(monkeypatch, "<html><body>odd</body></html>")
    with pytest.raises(SourceError):
        await ma.search_legislation("x", limit=5, page=1, filters={})


async def test_results_are_cached_for_a_second_lookup(monkeypatch):
    seen = serve(monkeypatch, SEC)
    await ma.get_legislation_provision("266", "30")
    await ma.get_legislation_provision("266", "30")
    assert len(seen) == 2
