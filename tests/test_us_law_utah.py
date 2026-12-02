"""Offline tests for us_law/utah.py. The fixtures in tests/fixtures/us_law/utah_*.html are small invented stand-ins in
the shape of le.utah.gov's pages (a shell whose versionArr names a versioned content file; the content file with
div#secdiv, the parent table and the childtbl); none of the text is statute text."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import utah as ut

FX = Path(__file__).parent / "fixtures" / "us_law"
B = "https://le.utah.gov/xcode/"


@pytest.fixture(autouse=True)
def _fresh_cache():
    ut._CACHE.clear()
    yield
    ut._CACHE.clear()


def fx(name):
    return (FX / f"utah_{name}.html").read_text()


def serve(monkeypatch, pages, status_for=None):
    """pages: {url: body or (status, body)}; any other URL is a 404 like the site's."""
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        v = pages.get(url, (404, "<html><title>404 - File or directory not found.</title></html>"))
        code, body = v if isinstance(v, tuple) else (200, v)
        return httpx.Response(code, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


SEC = {f"{B}Title78B/Chapter6/78B-6-S201.html": fx("section_shell"),
       f"{B}Title78B/Chapter6/C78B-6-S201_1800010118000101.html": fx("section_content")}


def test_interface():
    assert ut.HOST == "le.utah.gov" and ut.MIN_INTERVAL == {"le.utah.gov": 10.0}
    s = ut.SOURCE
    assert s.official and s.auth == "none" and s.terms_url == "https://le.utah.gov/documents/disclaimer.htm"
    assert "without proper attribution of source" in s.licence and "free from copyright claims" in s.licence
    assert "elect to charge a fee" in s.licence
    assert "Utah Legislature" in s.warning and "official electronic record" in s.warning


def test_no_search_and_no_whole_text():
    assert not hasattr(ut, "search_legislation") and not hasattr(ut, "get_legislation_text")


async def test_section_read_from_shell_then_content_file(monkeypatch):
    seen = serve(monkeypatch, SEC)
    p = await ut.get_legislation_provision("78B-6", "78B-6-201")
    assert seen == [f"{B}Title78B/Chapter6/78B-6-S201.html", f"{B}Title78B/Chapter6/C78B-6-S201_1800010118000101.html"]
    assert p.url == seen[1] and p.provision == "78B-6-201" and p.law_id == "78B-6" and p.as_of == ""
    assert p.text.startswith("**78B-6-201. Sample heading.**\n\n(1) First sample sentence.\n\n(2) Second sample sentence.")
    assert "Renumbered and Amended by Chapter 3, SAMPLE History Session" in p.text
    assert p.law_title == "Utah Code, Title 78B Sample Judicial Code, Chapter 6 Sample Proceedings, Part 2 Sample Part"
    assert "Utah Legislature" in p.note and "Office of Legislative Research and General Counsel" in p.note
    assert "official electronic record" in p.note
    assert "Affected by 63I-1-278 on 7/1/2036" in p.note


@pytest.mark.parametrize("label", ["§ 78B-6-201", "Section 78B-6-201", "Utah Code 78B-6-201", "78b-6-201"])
async def test_section_label_forms(monkeypatch, label):
    serve(monkeypatch, SEC)
    assert (await ut.get_legislation_provision("78B", label)).provision == "78B-6-201"


async def test_repealed_section_shows_the_pages_own_words(monkeypatch):
    serve(monkeypatch, {**SEC, f"{B}Title78B/Chapter6/C78B-6-S201_1800010118000101.html": fx("section_repealed_content")})
    p = await ut.get_legislation_provision("78B-6", "78B-6-201")
    assert p.text.startswith("**78B-6-201. Repealed.**") and "Repealed by Chapter 9, SAMPLE Session" in p.text
    assert "says \"Repealed.\"" in p.note


async def test_missing_section_is_empty_versionarr_is_not_found(monkeypatch):
    seen = serve(monkeypatch, {f"{B}Title78B/Chapter6/78B-6-S101.html": fx("empty_shell")})
    with pytest.raises(NotFound):
        await ut.get_legislation_provision("78B-6", "78B-6-101")
    assert len(seen) == 1       # no content file is asked for


async def test_missing_chapter_folder_is_404_not_found(monkeypatch):
    serve(monkeypatch, {})
    with pytest.raises(NotFound):
        await ut.get_legislation_provision("78B-99", "78B-99-201")


@pytest.mark.parametrize("label", ["", "78B-6", "78B-6-", "78B-6-20x", "Title 78B", "78B/6/201", "78B-6-201; rm"])
async def test_malformed_section_makes_no_request(monkeypatch, label):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await ut.get_legislation_provision("78B-6", label)


@pytest.mark.parametrize("bad", ["", "78B-6-2-1", "../78B", "78B 6"])
async def test_malformed_id_makes_no_request(monkeypatch, bad):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await ut.get_legislation_toc(bad)


async def test_section_outside_id_is_refused_without_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest, match="not inside"):
        await ut.get_legislation_provision("78B-5", "78B-6-201")
    with pytest.raises(BadRequest, match="not inside"):
        await ut.get_legislation_provision("76", "78B-6-201")


async def test_wrong_section_on_the_page_is_never_returned(monkeypatch):
    other = fx("section_content").replace("78B-6-201.", "78B-6-202.")
    serve(monkeypatch, {**SEC, f"{B}Title78B/Chapter6/C78B-6-S201_1800010118000101.html": other})
    with pytest.raises(SourceError, match="showed 78B-6-202."):
        await ut.get_legislation_provision("78B-6", "78B-6-201")


async def test_content_file_that_is_not_this_pages_own_is_refused(monkeypatch):
    shell = fx("section_shell").replace("['C78B-6-S201_", "['C78B-6-S202_")
    serve(monkeypatch, {**SEC, f"{B}Title78B/Chapter6/78B-6-S201.html": shell})
    with pytest.raises(SourceError, match="not this page's own"):
        await ut.get_legislation_provision("78B-6", "78B-6-201")


@pytest.mark.parametrize("shell", ["<html>nothing here</html>", "<script>var versionArr = [ 'x' ];</script>"])
async def test_shell_shape_not_recognised_is_source_error(monkeypatch, shell):
    serve(monkeypatch, {**SEC, f"{B}Title78B/Chapter6/78B-6-S201.html": shell})
    with pytest.raises(SourceError):
        await ut.get_legislation_provision("78B-6", "78B-6-201")


async def test_content_without_secdiv_is_source_error(monkeypatch):
    serve(monkeypatch, {**SEC, f"{B}Title78B/Chapter6/C78B-6-S201_1800010118000101.html": "<html><body><div id='content'>x</div></body></html>"})
    with pytest.raises(SourceError, match="no section text block"):
        await ut.get_legislation_provision("78B-6", "78B-6-201")


async def test_http_error_is_source_error(monkeypatch):
    serve(monkeypatch, {f"{B}Title78B/Chapter6/78B-6-S201.html": (503, "busy")})
    with pytest.raises(SourceError, match="HTTP 503"):
        await ut.get_legislation_provision("78B-6", "78B-6-201")


async def test_default_version_is_chosen_and_others_named(monkeypatch):
    shell = fx("section_shell").replace(
        "['C78B-6-S201_1800010118000101.html','Current Version','C78B-6-S201_1800010118000101']",
        "['C78B-6-S201_1800010118000101.html','Current Version','C78B-6-S201_1800010118000101'],\n"
        "['C78B-6-S201_2030010120300101.html','Effective 1/1/2030','C78B-6-S201_2030010120300101']")
    seen = serve(monkeypatch, {**SEC, f"{B}Title78B/Chapter6/78B-6-S201.html": shell})
    p = await ut.get_legislation_provision("78B-6", "78B-6-201")
    assert seen[1].endswith("C78B-6-S201_1800010118000101.html")
    assert "Effective 1/1/2030" in p.note


async def test_toc_chapter_lists_parts_with_ids(monkeypatch):
    serve(monkeypatch, {f"{B}Title78B/Chapter6/78B-6.html": fx("chapter_shell"),
                        f"{B}Title78B/Chapter6/C78B-6_1800010118000101.html": fx("chapter_content")})
    t = await ut.get_legislation_toc("78b-6")
    assert t.id == "78B-6" and t.title == "Utah Code, Title 78B Sample Judicial Code, Chapter 6 Sample Proceedings"
    assert [e.title for e in t.entries] == ["Part 2 Sample Part Two [78B-6-2]", "Part 8a Sample Part Eight-a [78B-6-8a]"]
    assert "Utah Legislature" in t.note


async def test_toc_part_lists_sections(monkeypatch):
    serve(monkeypatch, {f"{B}Title78B/Chapter6/78B-6-P2.html": fx("part_shell"),
                        f"{B}Title78B/Chapter6/C78B-6-P2_1800010118000101.html": fx("part_content")})
    t = await ut.get_legislation_toc("78B-6-2")
    assert [(e.title, e.provision) for e in t.entries] == [("Section 201 Sample heading.", "78B-6-201"),
                                                           ("Section 202 Other sample heading.", "78B-6-202")]


async def test_toc_title_lists_chapters(monkeypatch):
    serve(monkeypatch, {f"{B}Title78B/78B.html": fx("title_shell"), f"{B}Title78B/C78B_1800010118000101.html": fx("title_content")})
    t = await ut.get_legislation_toc("78B")
    assert [e.title for e in t.entries] == ["Chapter 6 Sample Proceedings [78B-6]", "Chapter 3a Sample Venue [78B-3a]"]


async def test_toc_page_for_another_unit_is_refused(monkeypatch):
    serve(monkeypatch, {f"{B}Title78B/Chapter6/78B-6.html": fx("chapter_shell"),
                        f"{B}Title78B/Chapter6/C78B-6_1800010118000101.html": fx("title_content")})
    with pytest.raises(SourceError, match="instead of Title 78B Chapter 6"):
        await ut.get_legislation_toc("78B-6")


def test_lettered_chapter_folder_is_upper_case_file_lower_case():
    assert ut._shell_url(("78B", "3a"), "101")[0] == f"{B}Title78B/Chapter3A/78B-3a-S101.html"
    assert ut._shell_url(("78B", "6", "8a"))[0] == f"{B}Title78B/Chapter6/78B-6-P8a.html"
