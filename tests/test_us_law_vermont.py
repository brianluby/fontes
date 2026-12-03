"""Offline tests for us_law/vermont.py. The pages are small invented stand-ins in the shape of the Vermont Statutes
Online pages saved on 2026-12-03 (banner, breadcrumb, h2.statute-title, h3.statute-chapter, div.statute-citation,
ul.statutes-detail with one div holding a bold heading; the empty page of a missing section); none of the text is
statute text."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import vermont as vt

BANNER = ('<div class="alert alert-warning"><p>The Statutes below now include the actions of the 2026 session of the '
          'General Assembly.<strong><br><br>NOTE</strong>: The Vermont Statutes Online is an unofficial copy of the '
          'Vermont Statutes Annotated that is provided as a convenience.</p></div>')


def wrap(inner):
    return f'<html><head><title>x</title></head><body><div class="main" id="main-content">{BANNER}{inner}</div></body></html>'


def section_page(title, chapter, num, heading, body="Sample sentence one."):
    return wrap(
        f'<div class="breadcrumb statute-breadcrumb"><a href="/statutes">Statutes</a> § {num}</div>'
        f'<h2 class="statute-title"><a href="/statutes/title/{title}">Title <span class="dirty">{int(title[:2])}</span>'
        f' : <span class="caps">Sample Procedure</span></a></h2>'
        f'<h3 class="statute-chapter"><a href="/statutes/chapter/{title}/{chapter}">\n Chapter \n<span class="dirty">\n'
        f' {chapter}\n</span>\n: <span class="caps">\n Sample Chapter\n</span></a></h3>'
        f'<h4 class="statute-section">Subchapter <span class="dirty">002</span>: <span class="caps">Sample Sub</span></h4>'
        f'<div class="statute-citation">\n(Cite as: {int(title[:2])} V.S.A. § {num})\n</div>'
        f'<ul class="item-list statutes-detail"><li><p></p><div>'
        f'<p style="margin-left:0px"><b>§ {num}. {heading}</b></p>'
        f'<p style="text-indent:19.2px">{body}\n   continues here.</p>'
        f'<p style="text-indent:38.4px">(1) item one;</p>'
        f'<p style="text-indent:38.4px">(2) item two. (Amended 1967, No. 32, § 2.)</p>'
        f'</div></li></ul>')


SEC = section_page("12", "023", "512", "Sample heading; second part")
REPEALED = wrap(
    '<div class="breadcrumb statute-breadcrumb">§ 595</div>'
    '<h2 class="statute-title"><a href="/statutes/title/12">Title <span class="dirty">12</span> : <span class="caps">Sample Procedure</span></a></h2>'
    '<h3 class="statute-chapter"><a href="/statutes/chapter/12/023">Chapter <span class="dirty">023</span>: <span class="caps">Sample Chapter</span></a></h3>'
    '<div class="statute-citation">(Cite as: 12 V.S.A. § 595)</div>'
    '<ul class="item-list statutes-detail"><li><p></p><div><p><b>§ 595. Repealed.  1971, No. 185 (Adj. Sess.), § 237.</b></p></div></li></ul>')
MISSING = wrap(
    '<div class="breadcrumb statute-breadcrumb"><a href="/statutes">Statutes</a><a href="/statutes/title/12">Title <span class="dirty"></span></a>'
    '<a href="/statutes/chapter/12/023"> <span class="dirty">023</span></a></div>'
    '<h2 class="statute-title"><a href="/statutes/title/12">Title <span class="dirty"></span> : <span class="caps"></span></a></h2>'
    '<h3 class="statute-chapter"><a href="/statutes/chapter/12/023"><span class="dirty">023</span> : <span class="caps"></span></a></h3>'
    '<div class="statute-citation">(Cite as:  V.S.A. )</div>')

TITLE = wrap(
    '<div class="breadcrumb statute-breadcrumb"><a href="/statutes">Statutes</a> Title <span class="dirty">12</span></div>'
    '<h2 class="statute-header">Title <span class="dirty">12</span>: <span class="caps">Sample Procedure</span></h2>'
    '<ul class="item-list statutes-list">'
    '<li><a href="/statutes/chapter/12/001">Chapter  <span class="dirty">001</span> : <span class="caps">Rules</span></a>'
    '<ul class="item-list"><li>Contains: §§ 1 - 5</li></ul></li>'
    '<li><a href="/statutes/chapter/12/023">Chapter  <span class="dirty">023</span> : <span class="caps">Limits</span></a>'
    '<ul class="item-list"><li>Contains: §§ 461 - 595</li></ul></li>'
    '<li><a href="/statutes/chapter/12/025">Chapter  <span class="dirty">025</span> : <span class="caps">Process</span></a>'
    '<ul class="item-list"><li>Contains: §§ 651 - 916</li></ul></li></ul>')
TITLE_OVERLAP = wrap(
    '<h2 class="statute-header">Title <span class="dirty">9A</span>: <span class="caps">Sample Code</span></h2>'
    '<ul class="item-list statutes-list">'
    '<li><a href="/statutes/chapter/09A/001">Article  <span class="dirty">001</span> : <span class="caps">General</span></a>'
    '<ul class="item-list"><li>Contains: §§ 101 - 310</li></ul></li>'
    '<li><a href="/statutes/chapter/09A/002">Article  <span class="dirty">002</span> : <span class="caps">Sales</span></a>'
    '<ul class="item-list"><li>Contains: §§ 101 - 725</li></ul></li></ul>')
CHAPTER = wrap(
    '<div class="breadcrumb statute-breadcrumb">Chapter  <span class="dirty">023</span></div>'
    '<h2 class="statute-title"><a href="/statutes/title/12">Title <span class="dirty">12</span> : Sample Procedure</a></h2>'
    '<h3 class="statute-chapter">Chapter  <span class="dirty">023</span> : <span class="caps">Limits</span></h3>'
    '<ul class="item-list statutes-list"></ul><br><ul class="item-list statutes-list">'
    '<li><strong>Subchapter <span class="dirty">001</span>: <span class="caps"> Generally</span></strong></li>'
    '<li>  <a href="/statutes/section/12/023/00461">  § 461. Actions by State</a><p><i></i></p></li>'
    '<li>\xa0\xa0<a href="/statutes/section/12/023/00555a">  § 555a. Letter section</a><p><i></i></p></li>'
    '<li>  <a href="/statutes/section/12/023/00595">  § 595. Repealed.  1971, No. 185 (Adj. Sess.), § 237.</a><p><i></i></p></li></ul>')


@pytest.fixture(autouse=True)
def _clear_cache():
    vt._CACHE.clear()


def serve(monkeypatch, pages, status=200):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        body = pages(url) if callable(pages) else pages
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert vt.HOST == "legislature.vermont.gov" and vt.MIN_INTERVAL == {vt.HOST: 30.0}
    s = vt.SOURCE
    assert s.official is False and s.auth == "none" and s.terms_url.startswith("https://") and s.commercial_use is None
    assert "unofficial copy of the Vermont Statutes Annotated" in s.warning and "Crawl-delay" in s.rate_limit
    assert "All rights reserved" in s.licence and s.needs_permission is False


def test_no_search_and_no_whole_text():
    assert not hasattr(vt, "search_legislation") and not hasattr(vt, "get_legislation_text")


async def test_section_by_chapter_id_is_one_request(monkeypatch):
    seen = serve(monkeypatch, SEC)
    p = await vt.get_legislation_provision("12/023", "512")
    assert seen == ["https://legislature.vermont.gov/statutes/section/12/023/00512"] and p.url == seen[0]
    assert p.provision == "512" and p.law_id == "12/023"
    assert p.text.startswith("**§ 512. Sample heading; second part**\n\nSample sentence one. continues here.")
    assert "(1) item one;" in p.text and "(2) item two. (Amended 1967, No. 32, § 2.)" in p.text
    assert "unofficial copy of the Vermont Statutes Annotated" in p.note and "2026 session" in p.note
    assert p.as_of == "" and "Chapter 023" in p.law_title


async def test_section_by_title_id_finds_chapter_from_ranges(monkeypatch):
    seen = serve(monkeypatch, lambda u: TITLE if u.endswith("/title/12") else SEC)
    p = await vt.get_legislation_provision("12", "§ 512")
    assert seen == ["https://legislature.vermont.gov/statutes/title/12",
                    "https://legislature.vermont.gov/statutes/section/12/023/00512"]
    assert p.provision == "512" and p.law_id == "12/023"


async def test_title_given_with_leading_zero_and_letter_section(monkeypatch):
    seen = serve(monkeypatch, section_page("12", "023", "555a", "Letter heading"))
    p = await vt.get_legislation_provision("12/023", "Section 555A")
    assert seen == ["https://legislature.vermont.gov/statutes/section/12/023/00555a"] and p.provision == "555a"


async def test_small_number_is_padded(monkeypatch):
    seen = serve(monkeypatch, section_page("01", "001", "5", "Tiny"))
    await vt.get_legislation_provision("1/001", "5")
    assert seen == ["https://legislature.vermont.gov/statutes/section/01/001/00005"]


async def test_section_outside_every_chapter_is_not_found_without_a_section_request(monkeypatch):
    seen = serve(monkeypatch, TITLE)
    with pytest.raises(NotFound):
        await vt.get_legislation_provision("12", "300")
    assert seen == ["https://legislature.vermont.gov/statutes/title/12"]


async def test_overlapping_chapters_need_a_chapter_id(monkeypatch):
    serve(monkeypatch, TITLE_OVERLAP)
    with pytest.raises(BadRequest, match="9A/001"):
        await vt.get_legislation_provision("9A", "201")


async def test_missing_section(monkeypatch):
    serve(monkeypatch, MISSING)
    with pytest.raises(NotFound):
        await vt.get_legislation_provision("12/023", "999")


async def test_http_404_is_not_found(monkeypatch):
    serve(monkeypatch, "nope", status=404)
    with pytest.raises(NotFound):
        await vt.get_legislation_provision("12/023", "512")


async def test_http_500_is_source_error(monkeypatch):
    serve(monkeypatch, "boom", status=500)
    with pytest.raises(SourceError):
        await vt.get_legislation_provision("12/023", "512")


async def test_repealed_section(monkeypatch):
    serve(monkeypatch, REPEALED)
    p = await vt.get_legislation_provision("12/023", "595")
    assert p.provision == "595" and p.text.startswith("**§ 595. Repealed.")
    assert "1971, No. 185" in p.text and "Repealed" in p.note


async def test_wrong_section_is_never_returned(monkeypatch):
    serve(monkeypatch, section_page("12", "023", "513", "Other"))
    with pytest.raises(SourceError, match="513"):
        await vt.get_legislation_provision("12/023", "512")


async def test_wrong_chapter_is_never_returned(monkeypatch):
    serve(monkeypatch, section_page("12", "025", "512", "Other chapter"))
    with pytest.raises(SourceError):
        await vt.get_legislation_provision("12/023", "512")


@pytest.mark.parametrize("body", ["", "   ", "<html><body><p>hello</p></body></html>", "\x00\x00"])
async def test_unexpected_shape_is_a_source_error(monkeypatch, body):
    serve(monkeypatch, body)
    with pytest.raises(SourceError):
        await vt.get_legislation_provision("12/023", "512")
    with pytest.raises(SourceError):
        await vt.get_legislation_toc("12")


@pytest.mark.parametrize("id_", ["", "abc", "12/", "12/23x4", "3APPENDIX", "123", "12/023/00512", "12-023"])
async def test_malformed_id(monkeypatch, id_):
    seen = serve(monkeypatch, SEC)
    with pytest.raises(BadRequest):
        await vt.get_legislation_provision(id_, "512")
    assert seen == []


@pytest.mark.parametrize("prov", ["", "abc", "2-201", "512.5", "../512", "12 V.S.A. 512 513", "00512x9"])
async def test_malformed_provision(monkeypatch, prov):
    seen = serve(monkeypatch, SEC)
    with pytest.raises(BadRequest):
        await vt.get_legislation_provision("12/023", prov)
    assert seen == []


async def test_title_in_citation_must_match_id(monkeypatch):
    seen = serve(monkeypatch, SEC)
    with pytest.raises(BadRequest):
        await vt.get_legislation_provision("12/023", "13 V.S.A. § 512")
    assert seen == []
    await vt.get_legislation_provision("12/023", "12 V.S.A. § 512")


async def test_toc_of_title_lists_chapters(monkeypatch):
    seen = serve(monkeypatch, TITLE)
    t = await vt.get_legislation_toc("12")
    assert seen == ["https://legislature.vermont.gov/statutes/title/12"] and t.id == "12"
    assert t.title.startswith("Vermont Statutes Annotated, Title 12") and "Sample Procedure" in t.title
    assert [e.title for e in t.entries][:2] == ["Chapter 001: Rules [12/001] (§§ 1 - 5)",
                                                "Chapter 023: Limits [12/023] (§§ 461 - 595)"]
    assert all(e.provision == "" for e in t.entries)
    assert "unofficial copy" in t.note


async def test_toc_of_chapter_lists_sections(monkeypatch):
    seen = serve(monkeypatch, CHAPTER)
    t = await vt.get_legislation_toc("12/023")
    assert seen == ["https://legislature.vermont.gov/statutes/chapter/12/023"] and t.id == "12/023"
    assert "Chapter 023" in t.title and "Limits" in t.title
    assert [(e.level, e.provision) for e in t.entries] == [(0, ""), (1, "461"), (1, "555a"), (1, "595")]
    assert t.entries[0].title == "Subchapter 001: Generally"
    assert t.entries[1].title == "§ 461. Actions by State"
    assert t.entries[3].title.startswith("§ 595. Repealed.")


async def test_toc_heading_mismatch_refused(monkeypatch):
    serve(monkeypatch, CHAPTER)
    with pytest.raises(SourceError):
        await vt.get_legislation_toc("12/025")
    serve(monkeypatch, TITLE)
    with pytest.raises(SourceError):
        await vt.get_legislation_toc("13")


async def test_response_size_is_capped(monkeypatch):
    got = {}

    async def fake(url, **kw):
        got.update(kw)
        return httpx.Response(200, text=SEC, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    await vt.get_legislation_provision("12/023", "512")
    assert got.get("max_bytes") == vt.MAX_BYTES and got.get("follow_redirects") is False
