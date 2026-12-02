"""Offline tests for us_law/south_carolina.py. The pages are small invented stand-ins in the shape of the General
Assembly's chapter pages (a "Title N - NAME" line, a "CHAPTER n" line, "SECTION n-n-n. Heading" lines, a "HISTORY:"
line after each section, a range line for a wholly repealed chapter, the 404 stub); none of the text is statute text."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import south_carolina as sc

HEAD = ('<html><body><div>South Carolina Law &gt; Code of Laws &gt; Title 15</div><div>Unannotated</div>'
        '{}<div>South Carolina Legislative Services Agency * 1 Street</div><div>Disclaimer * Policies</div></body></html>')


def page(inner, title="15 - SAMPLE TITLE", chapter="3", name="Sample Chapter"):
    return HEAD.format(f'<p>Title {title}<br />CHAPTER {chapter}<br />{name}<br />{inner}</p>')


CH = page('ARTICLE 1<br />General Provisions<br />'
          '<span style="font-weight: bold;"> SECTION 15-3-20.</span> Alpha heading.<br /><br />\n\tAlpha text one.<br /><br />\n'
          'HISTORY: 1962 Code SECTION 10-101; 2001 Act No. 1, SECTION 1.<br /><br />\n'
          '<span style="font-weight: bold;"> SECTION 15-3-30.</span> Beta heading.<br /><br />\n\t(A) Beta text.<br /><br />\n'
          '\t(B) Beta &quot;quoted&quot; text.<br /><br />\nHISTORY: 1962 Code SECTION 10-102.<br /><br />\n'
          'ARTICLE 2<br />Other<br />\n'
          '\tSECTION 15-3-700. Gamma heading.<br /><br />\n\tGamma text.<br /><br />\nHISTORY: 2016 Act No. 2.<br />')
REPEALED = page(' SECTION 38-47-10. Repealed.<br />\nHISTORY: Former Section, titled Sample, had the following history: '
                '1993 Act No. 181. Repealed by 2026 Act No. 209, SECTION 4, eff May 19, 2026.<br />\n'
                ' SECTION 38-47-15. Repealed.<br />\nHISTORY: Former Section, titled Other. Repealed by 2026 Act No. 209.<br />',
                title="38 - INSURANCE", chapter="47", name="Sample Adjusters [Repealed]")
RANGE = page('\tSECTIONS 36-6-101 to 36-6-111. Repealed by 2001 Act No. 67, SECTION 14, eff July 1, 2001.<br />',
             title="36 - COMMERCIAL CODE", chapter="6", name="Sample Bulk [Repealed]")
LETTER = page('Editor\'s Note<br />\tCopyright 2026 SOMEBODY. Reporters\' Comments NOTETEXT.<br />\tPart 1<br />\tGeneral<br />\n'
              '\tSECTION 36-2A-101. Short title.<br /><br />\n\tThis chapter may be cited as Sample.<br /><br />\n'
              'HISTORY: 2001 Act No. 67, SECTION 2.<br /><br />\nEditor\'s Note<br />\tMore NOTETEXT.<br />\tPart 2<br />\n'
              '\tSECTION 36-2A-102. Scope.<br />\n\tScope text.<br />\nHISTORY: 2001 Act No. 67, SECTION 2.<br />',
              title="36 - COMMERCIAL CODE", chapter="2A", name="Commercial Code Leases")
STUB404 = ('<!DOCTYPE html><html><head><meta http-equiv="refresh" content="0;url=/code/statmast.php?title=15&amp;'
           'chapter=999"><title>South Carolina Code of Laws</title></head><body><p>This page has moved.</p></body></html>')


def serve(monkeypatch, pages, status=200):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        body = pages(url) if callable(pages) else pages
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface_and_terms_words():
    assert sc.HOST == "www.scstatehouse.gov" and sc.MIN_INTERVAL == {sc.HOST: _http.DEFAULT_INTERVAL}
    s = sc.SOURCE
    assert s.auth == "none" and s.commercial_use is None and s.ai_use is None and s.terms_url.startswith("https://")
    assert "This information is intended for personal, not commercial, uses." in s.licence
    assert ("may be copied from this website at the reader's expense and effort without need for permission"
            in s.licence)
    assert "https://www.scstatehouse.gov/disclaimer.php" in s.licence and "statmast.php" in s.licence
    assert "not the official version" in s.warning and "this version of the South Carolina Code is not official" in s.warning
    assert "personal, not commercial" in s.warning and "/query" in s.warning


def test_no_search():
    assert not hasattr(sc, "search_legislation") and not hasattr(sc, "get_legislation_text")


async def test_section_parsed_history_kept_neighbours_left_out(monkeypatch):
    seen = serve(monkeypatch, CH)
    p = await sc.get_legislation_provision("15-3", "15-3-30")
    assert seen == ["https://www.scstatehouse.gov/code/t15c003.php"] and p.url == seen[0]
    assert p.provision == "15-3-30" and p.law_id == "15-3"
    assert p.text.startswith("**SECTION 15-3-30. Beta heading.**")
    assert '(A) Beta text.' in p.text and '(B) Beta "quoted" text.' in p.text
    assert "HISTORY: 1962 Code SECTION 10-102." in p.text
    assert "Alpha" not in p.text and "Gamma" not in p.text and "ARTICLE" not in p.text
    assert "not the official version" in p.note and "now current through the 2026 Session" in p.note
    assert p.as_of == ""


@pytest.mark.parametrize("label", ["15-3-30", "S.C. Code Ann. § 15-3-30", "Section 15-3-30(A)", "§ 15-3-030", "15‑3‑30"])
async def test_citation_shapes(monkeypatch, label):
    serve(monkeypatch, CH)
    p = await sc.get_legislation_provision("15-3", label)
    assert p.provision == "15-3-30"


async def test_indented_heading_without_bold_span(monkeypatch):
    serve(monkeypatch, CH)
    p = await sc.get_legislation_provision("15-3", "15-3-700")
    assert p.text.startswith("**SECTION 15-3-700. Gamma heading.**") and "Gamma text." in p.text


async def test_letter_chapter_maps_to_page_and_notes_are_left_out(monkeypatch):
    seen = serve(monkeypatch, LETTER)
    p = await sc.get_legislation_provision("36-2A", "36-2A-102")
    assert seen == ["https://www.scstatehouse.gov/code/t36c002A.php"]
    assert p.text.startswith("**SECTION 36-2A-102. Scope.**") and "Scope text." in p.text
    assert "NOTETEXT" not in p.text and "Reporters" not in p.text and "Part 2" not in p.text
    p1 = await sc.get_legislation_provision("36-2a", "36-2A-101")
    assert "Sample." in p1.text and "NOTETEXT" not in p1.text and "Scope" not in p1.text


async def test_title_one_pads_to_two_digits(monkeypatch):
    seen = serve(monkeypatch, page("x", title="1 - SAMPLE", chapter="1"))
    with pytest.raises(NotFound):
        await sc.get_legislation_provision("1-1", "1-1-10")
    assert seen == ["https://www.scstatehouse.gov/code/t01c001.php"]


async def test_missing_section_in_existing_chapter(monkeypatch):
    serve(monkeypatch, CH)
    with pytest.raises(NotFound):
        await sc.get_legislation_provision("15-3", "15-3-999")


async def test_missing_chapter_404(monkeypatch):
    serve(monkeypatch, STUB404, status=404)
    with pytest.raises(NotFound):
        await sc.get_legislation_provision("15-999", "15-999-10")
    with pytest.raises(NotFound):
        await sc.get_legislation_toc("15-999")


async def test_repealed_section(monkeypatch):
    serve(monkeypatch, REPEALED)
    p = await sc.get_legislation_provision("38-47", "38-47-15")
    assert p.provision == "38-47-15" and p.text.startswith("**SECTION 38-47-15. Repealed.**")
    assert "Repealed by 2026 Act No. 209." in p.text and "Sample" not in p.text
    assert "Repealed" in p.note


async def test_section_inside_repealed_range(monkeypatch):
    serve(monkeypatch, RANGE)
    p = await sc.get_legislation_provision("36-6", "36-6-105")
    assert p.provision == "36-6-105" and "SECTIONS 36-6-101 to 36-6-111. Repealed by 2001 Act No. 67" in p.text
    assert "together as one line" in p.note
    with pytest.raises(NotFound):
        await sc.get_legislation_provision("36-6", "36-6-112")
    with pytest.raises(NotFound):
        await sc.get_legislation_provision("36-6", "36-6-100")


async def test_wrong_page_is_never_returned(monkeypatch):
    serve(monkeypatch, CH)       # a title 15 chapter 3 page answering for chapter 4
    with pytest.raises(SourceError, match="nothing is returned"):
        await sc.get_legislation_provision("15-4", "15-4-20")
    with pytest.raises(SourceError, match="nothing is returned"):
        await sc.get_legislation_toc("16-3")


async def test_section_of_another_chapter_is_refused_without_request(monkeypatch):
    seen = serve(monkeypatch, CH)
    with pytest.raises(BadRequest, match="chapter 15-3|not chapter 16-5"):
        await sc.get_legislation_provision("16-5", "15-3-30")
    assert seen == []


@pytest.mark.parametrize("body", ["", "   \n\t ", "<html><body>The master index</body></html>"])
async def test_unknown_layout_is_a_source_error(monkeypatch, body):
    serve(monkeypatch, body)
    with pytest.raises(SourceError, match="General Assembly"):
        await sc.get_legislation_provision("15-3", "15-3-30")
    with pytest.raises(SourceError, match="General Assembly"):
        await sc.get_legislation_toc("15-3")


async def test_server_error_is_a_source_error(monkeypatch):
    serve(monkeypatch, "boom", status=503)
    with pytest.raises(SourceError):
        await sc.get_legislation_provision("15-3", "15-3-30")


async def test_toc(monkeypatch):
    seen = serve(monkeypatch, CH)
    t = await sc.get_legislation_toc("15-3")
    assert seen == ["https://www.scstatehouse.gov/code/t15c003.php"] and t.id == "15-3"
    assert t.title == "South Carolina Code of Laws, Title 15, Chapter 3: Sample Chapter"
    assert [e.provision for e in t.entries] == ["15-3-20", "15-3-30", "15-3-700"]
    assert t.entries[0].title == "15-3-20 Alpha heading."
    assert "not the official version" in t.note


async def test_toc_with_repealed_sections_and_range(monkeypatch):
    serve(monkeypatch, REPEALED)
    t = await sc.get_legislation_toc("38-47")
    assert [e.title for e in t.entries] == ["38-47-10 Repealed.", "38-47-15 Repealed."]
    serve(monkeypatch, RANGE)
    t = await sc.get_legislation_toc("36-6")
    assert [e.provision for e in t.entries] == [""] and t.entries[0].title.startswith("SECTIONS 36-6-101 to 36-6-111.")


@pytest.mark.parametrize("ident", ["", "abc", "15", "15-3-30", "1234-3", "15-3A1", "../15-3", "15-"])
async def test_bad_ids_make_no_request(monkeypatch, ident):
    seen = serve(monkeypatch, CH)
    with pytest.raises(BadRequest):
        await sc.get_legislation_toc(ident)
    assert seen == []


@pytest.mark.parametrize("label", ["", "15-3", "15-3-", "15-3-30-1", "15.3.30", "../15-3-30", "15-3-30?x=1",
                                   "https://example.com/15-3-30"])
async def test_bad_sections_make_no_request(monkeypatch, label):
    seen = serve(monkeypatch, CH)
    with pytest.raises(BadRequest):
        await sc.get_legislation_provision("15-3", label)
    assert seen == []


async def test_chapter_given_as_provision_says_use_the_toc(monkeypatch):
    serve(monkeypatch, CH)
    with pytest.raises(BadRequest, match="get_legislation_toc"):
        await sc.get_legislation_provision("15-3", "15-3")


NOTED = page('\tSECTION 36-2A-206. Before.<br />\n\tBefore text.<br />\nHISTORY: 2001 Act No. 67, SECTION 2.<br />\n'
             '\tSECTION 36-2A-207. Repealed by 2014 Act No. 213, SECTION 46, eff October 1, 2014.<br />\nEditor\'s Note<br />\n'
             '\tFormer SECTION 36-2A-207 was titled Sample and was derived from 2001 Act No. 67.<br />\n'
             '\tSECTION 36-2A-208. After.<br />\n\tAfter text.<br />\n\tCopyright 2026 SOMEBODY. Official Comment NOTETEXT.<br />\n'
             'HISTORY: 2001 Act No. 67, SECTION 2.<br />\n'
             '\tSECTION 36-2A-209. Open.<br />\n\tOpen text with no history and no note.<br />',
             title="36 - COMMERCIAL CODE", chapter="2A", name="Commercial Code Leases")


async def test_repealed_section_with_note_and_no_history_does_not_poison_neighbours(monkeypatch):
    serve(monkeypatch, NOTED)
    a = await sc.get_legislation_provision("36-2A", "36-2A-206")
    assert a.text.endswith("HISTORY: 2001 Act No. 67, SECTION 2.") and "207" not in a.text
    g = await sc.get_legislation_provision("36-2A", "36-2A-207")
    assert g.text == "**SECTION 36-2A-207. Repealed by 2014 Act No. 213, SECTION 46, eff October 1, 2014.**"
    assert "Former" not in g.text and "Editor" not in g.text and "Repealed" in g.note
    c = await sc.get_legislation_provision("36-2A", "36-2A-208")
    assert "After text." in c.text and "NOTETEXT" not in c.text and "Copyright" not in c.text
    assert c.text.endswith("After text.\n\nHISTORY: 2001 Act No. 67, SECTION 2.") and "Open" not in c.text


async def test_toc_works_with_that_chapter(monkeypatch):
    serve(monkeypatch, NOTED)
    t = await sc.get_legislation_toc("36-2A")
    assert [e.provision for e in t.entries] == ["36-2A-206", "36-2A-207", "36-2A-208", "36-2A-209"]


async def test_only_the_unbounded_section_fails(monkeypatch):
    serve(monkeypatch, NOTED)
    with pytest.raises(SourceError, match="where the section ends is not known"):
        await sc.get_legislation_provision("36-2A", "36-2A-209")


def _one(inner):
    return page(f'\tSECTION 36-2A-301. Sample.<br />\n\tSample text.<br />\n{inner}'
                '\tSECTION 36-2A-302. Next.<br />\n\tNext text.<br />\nHISTORY: Next history.<br />',
                title="36 - COMMERCIAL CODE", chapter="2A", name="Commercial Code Leases")


async def test_history_after_a_note_is_kept_and_the_note_left_out(monkeypatch):
    serve(monkeypatch, _one('\tCopyright 2026 SOMEBODY. Official Comment NOTETEXT.<br />\nHISTORY: Sample history.<br />\n'))
    p = await sc.get_legislation_provision("36-2A", "36-2A-301")
    assert p.text.endswith("Sample text.\n\nHISTORY: Sample history.") and "NOTETEXT" not in p.text
    assert "Next" not in p.text


@pytest.mark.parametrize("line", ["Reporter's Comment NOTETEXT.", "Reporters' Comments NOTETEXT.", "ALI Comment NOTETEXT.",
                                  "Uniform Law Comment NOTETEXT.", "Comment NOTETEXT.", "Official comment NOTETEXT."])
async def test_other_comment_lines_are_cut(monkeypatch, line):
    serve(monkeypatch, _one(f'\t{line}<br />\nHISTORY: Sample history.<br />\n'))
    p = await sc.get_legislation_provision("36-2A", "36-2A-301")
    assert "NOTETEXT" not in p.text and p.text.endswith("HISTORY: Sample history.")
