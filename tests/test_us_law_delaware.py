"""Offline tests for us_law/delaware.py. The pages are small invented stand-ins in the shape of the Delaware Code
site's pages (title page and chapter page with div.title-links, section pages with ul.chaptersections, div#TitleHead,
div.Section with div.SectionHead and <p>, the bare history text after the last <p>, the IIS 404 page); none of the
text is statute text."""
import re

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import LAW, delaware as de

B = "https://delcode.delaware.gov/"
HEAD = "<html><body><div id=\"content\">{}</div></body></html>"
MISSING = "<html><head><title>404 - File or directory not found.</title></head><body><h2>404 - File or directory not found.</h2></body></html>"


@pytest.fixture(autouse=True)
def _fresh_cache():
    de._CACHE.clear()
    yield
    de._CACHE.clear()


def links(rows):
    return "".join(f'<div class="title-links"><a href="{h}">\n   {t}</a></div>' for h, t in rows)


TITLE8 = HEAD.format('<span class="breadcrumb delcrumb">\n Title 8</span><h2>Sample Corporations</h2>' + "<div>" + links([
    ("../title8/c001/index.html", "Chapter 1. SAMPLE GENERAL LAW"),
    ("../title8/c005/index.html", "Chapter 5. SAMPLE TAX"),
    ("../title8/c006/index.html", "Chapter 6. SAMPLE SERVICES")]) + "</div>")

CH1 = HEAD.format('<span class="breadcrumb delcrumb"><a href="../index.html">\n Title 8</a> &gt; \n Chapter 1</span>'
                  '<h2>SAMPLE GENERAL LAW</h2><div>' + links([
                      ("../../title8/c001/sc01/index.html", "Subchapter I. Formation"),
                      ("../../title8/c001/sc02/index.html", "Subchapter II. Powers"),
                      ("../../title8/c001/sc03/index.html", "Subchapter III. Agents")]) + "</div>")


def section_page(title, chapter, sub, sections):
    """sections: list of (id, heading text after the section sign, [paragraphs])."""
    lis = "".join(f'<li><a href="#{i}">\n § {i}</a></li>' for i, _, _ in sections)
    body = ""
    for i, head, paras in sections:
        ps = "".join(f'<p class="subsection">{p}</p>' for p in paras)
        body += (f'<div class="Section"><div class="SectionHead" id="{i}">\n §\n {i}. {head}</div>{ps}'
                 f'HISTORYMARK 8 Del. C. 1953, § {i}; <a href="https://legis.delaware.gov/SessionLaws?volume=56&amp;chapter=50">'
                 f'56 Del. Laws, c. 50</a>; \n</div><br>')
    return HEAD.format(f'<ul class="chaptersections">{lis}</ul><div id="TitleHead"><h1>\n TITLE {title}</h1>'
                       f'<h4>Sample Corporations</h4><h2>\n </h2><h3>\n CHAPTER {chapter}. Sample Law</h3>'
                       f'<h4>\n {sub}</h4></div><div id="CodeBody">{body}</div>')


SC01 = section_page(8, 1, "Subchapter I. Formation", [
    ("101", "Sample formation.", ["(a) Alpha sentence.", "(b) Beta sentence."]),
    ("102", "Sample contents.", ["(a) Gamma sentence.", "(1) Delta sentence."]),
    ("110", "Sample emergency. [For application of this section, see 82 Del. Laws, c. 256, § 23].", ["Epsilon sentence."])])
SC02 = section_page(8, 1, "Subchapter II. Powers", [("121", "Sample power.", ["Zeta."]), ("123", "Sample other.", ["Eta."])])
SC03 = section_page(8, 1, "Subchapter III. Agents", [("141", "Sample agent.", ["Theta."]), ("142", "Sample office.", ["Iota."])])
C005 = section_page(8, 5, "", [("501", "Sample subject to tax.", ["Kappa."]), ("502", "Sample report.", ["Lambda."])])
C006 = section_page(8, 6, "", [("601", "Sample service.", ["Mu."])])
UCC = section_page(6, 2, "", [("2-301", "Sample general obligation.", ["Nu."]), ("2-725", "Sample limitation.", ["Pi."])])
UCC2A = section_page(6, "2A", "", [("2A-101", "Sample short title.", ["Xi."]), ("2A-532", "Sample remedy.", ["Omicron."])])
UCC4A = section_page(6, "4A", "", [("4A-101", "Sample transfers.", ["Rho."])])

TITLE6 = HEAD.format('<span class="breadcrumb delcrumb">\n Title 6</span><h2>Sample Commerce</h2><div>' + links([
    ("../title6/c001/index.html", "Chapter 1. SAMPLE ONE"), ("../title6/c002/index.html", "Chapter 2. SAMPLE SALES"),
    ("../title6/c002A/index.html", "Chapter 2A. SAMPLE LEASES"), ("../title6/c004A/index.html", "Chapter 4A. SAMPLE FUNDS"),
    ("../title6/c025/index.html", "Chapter 25. SAMPLE OTHER")]) + "</div>")

SITE = {B + "title6/index.html": TITLE6, B + "title6/c002/index.html": UCC, B + "title6/c002A/index.html": UCC2A,
        B + "title6/c004A/index.html": UCC4A, B + "title8/index.html": TITLE8, B + "title8/c001/index.html": CH1,
        B + "title8/c001/sc01/index.html": SC01, B + "title8/c001/sc02/index.html": SC02,
        B + "title8/c001/sc03/index.html": SC03, B + "title8/c005/index.html": C005, B + "title8/c006/index.html": C006}


def serve(monkeypatch, pages=None, status=200):
    seen = []
    pages = SITE if pages is None else pages

    async def fake(url, **kw):
        seen.append(url)
        body = pages(url) if callable(pages) else pages.get(url) if isinstance(pages, dict) else pages
        if body is None:
            return httpx.Response(404, text=MISSING, request=httpx.Request("GET", url))
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert de.HOST == "delcode.delaware.gov" and de.MIN_INTERVAL == {de.HOST: _http.DEFAULT_INTERVAL}
    s = de.SOURCE
    assert s.auth == "none" and s.official and s.commercial_use is None and s.ai_use is None
    assert "considered an official version" in s.warning and "All Rights Reserved" in s.licence
    assert "no terms, copyright or reuse page" in s.licence and "LexisNexis" in s.licence
    assert not hasattr(de, "search_legislation") and not hasattr(de, "get_legislation_text")
    assert "delaware" in LAW            # wired in us_law/__init__.py


async def test_section_heading_text_and_history_left_out(monkeypatch):
    seen = serve(monkeypatch)
    p = await de.get_legislation_provision("8", "102")
    assert seen == [B + "title8/index.html", B + "title8/c001/index.html", B + "title8/c001/sc02/index.html",
                    B + "title8/c001/sc01/index.html"]
    assert p.provision == "102" and p.law_id == "8" and p.url == B + "title8/c001/sc01/index.html#102"
    assert p.text == "**§ 102. Sample contents.**\n\n(a) Gamma sentence.\n\n(1) Delta sentence."
    assert "HISTORYMARK" not in p.text and "Del. Laws" not in p.text and "1953" not in p.text
    assert p.law_title == "Delaware Code, TITLE 8, Sample Corporations, CHAPTER 1. Sample Law, Subchapter I. Formation"
    assert "considered an official version of the State of Delaware statutory code" in p.note
    assert "Delaware Code Revisors and the editorial staff of LexisNexis" in p.note
    assert "see the home page https://delcode.delaware.gov/" in p.note and "All Rights Reserved" in p.note
    assert p.as_of == ""


@pytest.mark.parametrize("label", ["§ 102", "section 102", "8 Del. C. § 102", "8 Del. C. 102", "8 Del. Code 102", " 102. "])
async def test_citation_prefixes_are_taken_off(monkeypatch, label):
    serve(monkeypatch)
    assert (await de.get_legislation_provision("8", label)).provision == "102"


async def test_citation_for_another_title_is_refused(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest, match="title 9"):
        await de.get_legislation_provision("8", "9 Del. C. 102")
    assert seen == []


async def test_subsection_asked_returns_whole_section_with_note(monkeypatch):
    serve(monkeypatch)
    p = await de.get_legislation_provision("8", "102(a)(1)")
    assert p.provision == "102" and "You asked for (a)(1) of section 102" in p.note and "Delta sentence." in p.text


async def test_bracketed_note_in_heading_is_kept(monkeypatch):
    serve(monkeypatch)
    p = await de.get_legislation_provision("8", "110")
    assert p.text.startswith("**§ 110. Sample emergency. [For application of this section, see 82 Del. Laws, c. 256, § 23].**")
    assert "Epsilon sentence." in p.text


async def test_chapter_without_subchapters_holds_the_sections(monkeypatch):
    seen = serve(monkeypatch)
    p = await de.get_legislation_provision("8", "502")
    assert seen == [B + "title8/index.html", B + "title8/c005/index.html"]
    assert p.url == B + "title8/c005/index.html#502" and p.text == "**§ 502. Sample report.**\n\nLambda."


async def test_ucc_style_numbers(monkeypatch):
    serve(monkeypatch)
    p = await de.get_legislation_provision("6", "2a-101")
    assert p.provision == "2A-101" and p.text.startswith("**§ 2A-101. Sample short title.**")
    assert p.url == B + "title6/c002A/index.html#2A-101"
    p = await de.get_legislation_provision("6", "2-301")
    assert p.provision == "2-301" and p.url == B + "title6/c002/index.html#2-301"


@pytest.mark.parametrize("num,chapter", [("2A-532", "c002A"), ("4A-101", "c004A"), ("2-725", "c002")])
async def test_lettered_ucc_article_is_its_own_chapter(monkeypatch, num, chapter):
    seen = serve(monkeypatch)
    p = await de.get_legislation_provision("6", num)
    assert p.provision == num and p.url == f"{B}title6/{chapter}/index.html#{num}"
    assert seen == [B + "title6/index.html", f"{B}title6/{chapter}/index.html"]


async def test_hyphenated_number_of_an_absent_chapter_falls_back_to_the_numeric_guess(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await de.get_legislation_provision("6", "9A-101")     # no chapter 9A: numeric guess lands on 4A or 25, no section


async def test_page_with_utf16_meta_is_read_from_text(monkeypatch):
    meta = '<html><head><meta http-equiv="Content-Type" content="text/html; charset=utf-16"></head>'
    pages = {k: v.replace("<html>", meta, 1) for k, v in SITE.items()}
    serve(monkeypatch, pages)
    p = await de.get_legislation_provision("8", "502")
    assert p.text == "**§ 502. Sample report.**\n\nLambda."


async def test_missing_section_id_on_an_existing_page_is_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="not found|was not found"):
        await de.get_legislation_provision("8", "105")       # inside sc01's range, not on the page
    with pytest.raises(NotFound):
        await de.get_legislation_provision("8", "122")       # between two sections of sc02


async def test_number_before_first_and_after_last_is_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await de.get_legislation_provision("8", "100")
    de._CACHE.clear()
    with pytest.raises(NotFound):
        await de.get_legislation_provision("8", "999")


async def test_neighbour_chapter_is_read_when_the_guess_is_wrong(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound):
        await de.get_legislation_provision("8", "150")       # guessed chapter 1, after sc03, before chapter 5
    assert B + "title8/c005/index.html" in seen and B + "title8/c006/index.html" not in seen


async def test_listed_but_text_missing_is_not_found(monkeypatch):
    page = SC01.replace('<div class="Section"><div class="SectionHead" id="101"', '<div class="Section"><div class="Xhead" id="101"')
    serve(monkeypatch, {**SITE, B + "title8/c001/sc01/index.html": page})
    with pytest.raises(NotFound, match="text is not on the page"):
        await de.get_legislation_provision("8/1/1", "101")


async def test_missing_chapter_page_404(monkeypatch):
    pages = {k: v for k, v in SITE.items() if "c001" not in k}
    serve(monkeypatch, pages)
    with pytest.raises(NotFound, match="HTTP 404"):
        await de.get_legislation_provision("8", "102")


async def test_missing_title_404_and_missing_subchapter_404(monkeypatch):
    serve(monkeypatch, {})
    with pytest.raises(NotFound):
        await de.get_legislation_provision("99", "102")
    with pytest.raises(NotFound):
        await de.get_legislation_toc("99")
    serve(monkeypatch, {k: v for k, v in SITE.items() if "sc02" not in k})
    with pytest.raises(NotFound):
        await de.get_legislation_provision("8", "102")


async def test_chapter_and_subchapter_ids_skip_the_search(monkeypatch):
    seen = serve(monkeypatch)
    p = await de.get_legislation_provision("8/1/1", "101")
    assert seen == [B + "title8/index.html", B + "title8/c001/index.html", B + "title8/c001/sc01/index.html"]
    assert p.provision == "101"
    with pytest.raises(NotFound, match="not in subchapter 8/1/2"):
        await de.get_legislation_provision("8/1/2", "101")
    with pytest.raises(NotFound, match="not in chapter 8/5"):
        await de.get_legislation_provision("8/5", "601")
    with pytest.raises(NotFound, match="no chapter 4"):
        await de.get_legislation_provision("8/4", "401")
    with pytest.raises(NotFound, match="no subchapters"):
        await de.get_legislation_provision("8/5/1", "501")


async def test_wrong_number_in_heading_is_never_returned(monkeypatch):
    bad = SC01.replace("102. Sample contents.", "103. Sample contents.")
    serve(monkeypatch, {**SITE, B + "title8/c001/sc01/index.html": bad})
    with pytest.raises(SourceError, match="nothing is returned"):
        await de.get_legislation_provision("8/1/1", "102")


async def test_page_of_another_chapter_is_never_returned(monkeypatch):
    serve(monkeypatch, {**SITE, B + "title8/c005/index.html": C006})
    with pytest.raises(SourceError, match="another title or chapter"):
        await de.get_legislation_provision("8", "502")


@pytest.mark.parametrize("body", ["", "   \n\t ", "\x00\x00", "<html><body><p>nothing</p></body></html>"])
async def test_unparsable_page_is_a_source_error(monkeypatch, body):
    serve(monkeypatch, lambda url: body)
    with pytest.raises(SourceError, match="Delaware Code page"):
        await de.get_legislation_provision("8", "102")
    with pytest.raises(SourceError, match="Delaware Code page"):
        await de.get_legislation_toc("8")


async def test_server_error_is_a_source_error(monkeypatch):
    serve(monkeypatch, "boom", status=503)
    with pytest.raises(SourceError, match="HTTP 503"):
        await de.get_legislation_provision("8", "102")


async def test_request_bound(monkeypatch):
    seen = serve(monkeypatch)
    monkeypatch.setattr(de, "MAX_FETCHES", 3)
    with pytest.raises(SourceError, match="within 3 requests"):
        await de.get_legislation_provision("8", "102")
    assert len(seen) == 3


async def test_pages_are_cached_for_the_next_lookup(monkeypatch):
    seen = serve(monkeypatch)
    await de.get_legislation_provision("8", "102")
    n = len(seen)
    p = await de.get_legislation_provision("8", "101")
    assert len(seen) == n and p.provision == "101"


async def test_toc_title_chapter_and_subchapter(monkeypatch):
    serve(monkeypatch)
    t = await de.get_legislation_toc("8")
    assert t.id == "8" and t.title == "Delaware Code, Title 8. Sample Corporations" and t.url == B + "title8/index.html"
    assert [e.title for e in t.entries] == ["Chapter 1. SAMPLE GENERAL LAW [8/1]", "Chapter 5. SAMPLE TAX [8/5]",
                                            "Chapter 6. SAMPLE SERVICES [8/6]"]
    t = await de.get_legislation_toc("8/1")
    assert [e.title for e in t.entries][0] == "Subchapter I. Formation [8/1/1]" and len(t.entries) == 3
    t = await de.get_legislation_toc("8/1/1")
    assert [e.provision for e in t.entries] == ["101", "102", "110"] and t.entries[0].title == "§ 101. Sample formation."
    assert t.title.endswith("Subchapter I. Formation") and "considered an official version" in t.note


async def test_toc_of_a_chapter_without_subchapters_lists_sections(monkeypatch):
    serve(monkeypatch)
    t = await de.get_legislation_toc("8/5")
    assert t.url == B + "title8/c005/index.html" and [e.provision for e in t.entries] == ["501", "502"]
    with pytest.raises(NotFound):
        await de.get_legislation_toc("8/5/1")
    with pytest.raises(NotFound):
        await de.get_legislation_toc("8/4")


@pytest.mark.parametrize("ident", ["", "abc", "0", "100", "8/", "8/1/1/1", "8//1", "../8", "8/c001", "8.1"])
async def test_bad_ids_make_no_request(monkeypatch, ident):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await de.get_legislation_toc(ident)
    with pytest.raises(BadRequest):
        await de.get_legislation_provision(ident, "102")
    assert seen == []


@pytest.mark.parametrize("label", ["", "102/1", "../102", "1 0 2", "102?x=1", "https://example.com/102", "abc", "12345678"])
async def test_bad_sections_make_no_request(monkeypatch, label):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await de.get_legislation_provision("8", label)
    assert seen == []


# ---- real title 6 shapes, seen 2026-12-02 on title6/index.html and title6/c002a/index.html
# (the section-page head of an article part was seen 2026-12-02 on title6/c002a/sc01 and sc03)
T6REAL = HEAD.format('<span class="breadcrumb delcrumb">\n Title 6</span><h2>Sample Commerce</h2><div>' + links([
    ("../title6/c001/index.html", "Article 1. General Provisions"), ("../title6/c002a/index.html", "Article 2A. Leases"),
    ("../title6/c002/index.html", "Article 2. Sales"), ("../title6/c012/index.html", "Article 12. Controllable Records"),
    ("../title6/c000a/index.html", "Article A. Transitional Provisions"),
    ("../title6/c012_1/index.html", "Chapter 12. DELAWARE FALSE CLAIMS"),
    ("../title6/c012a/index.html", "Chapter 12A. UNIFORM ELECTRONIC TRANSACTIONS ACT")]) + "</div>")
C2A = HEAD.format('<span class="breadcrumb delcrumb"><a href="../index.html">\n Title 6</a> &gt; \n Article 2A</span>'
                  '<h2>Leases</h2><div>' + links([("../../title6/c002a/sc01/index.html", "Part 1. General Provisions"),
                                                  ("../../title6/c002a/sc02/index.html", "Part 2. Formation")]) + "</div>")


def art_page(chapter, sections, part="Part 1"):
    """The TitleHead of an article part as seen 2026-12-02 (title6/c002a/sc01 and sc03): the first h3 is the title's
    name, the article is a later h3, the part is h4 + h4, and an h2 SUBTITLE sits in between."""
    page = section_page(6, chapter, "", sections)
    head = ('<div id="TitleHead"><h1>\n TITLE 6</h1><h3>Commerce and Trade</h3><h2>SUBTITLE I</h2>'
            f'<h3>Uniform Commercial Code</h3><h3>ARTICLE {chapter}. Sample Leases</h3><h4>{part}</h4>'
            '<h4>General Provisions</h4></div>')
    return re.sub(r'<div id="TitleHead">.*?</div>', head, page, flags=re.S)


REAL = {B + "title6/index.html": T6REAL, B + "title6/c002a/index.html": C2A,
        B + "title6/c002a/sc01/index.html": art_page("2A", [("2A-101", "Short title.", ["Xi."])]),
        B + "title6/c002a/sc02/index.html": art_page("2A", [("2A-201", "Statute of frauds.", ["Pi."])]),
        B + "title6/c012_1/index.html": section_page(6, "12", "", [("1201", "Sample claims.", ["Chi."])]),
        B + "title6/c012/index.html": art_page("12", [("12-101", "Sample record.", ["Psi."])])}


async def test_real_title6_folder_forms_resolve(monkeypatch):
    serve(monkeypatch, REAL)
    t = await de.get_legislation_toc("6")
    assert [e.title.rsplit("[", 1)[1] for e in t.entries] == ["6/1]", "6/2A]", "6/2]", "6/12]", "6/A]", "6/12_1]", "6/12A]"]


async def test_lettered_article_with_parts_lowercase_folder(monkeypatch):
    seen = serve(monkeypatch, REAL)
    p = await de.get_legislation_provision("6", "2A-201")
    assert p.url == B + "title6/c002a/sc02/index.html#2A-201" and p.provision == "2A-201"
    assert seen[:2] == [B + "title6/index.html", B + "title6/c002a/index.html"]
    t = await de.get_legislation_toc("6/2A")
    assert t.entries[0].title == "Part 1. General Provisions [6/2A/1]"


async def test_real_article_part_head_names_the_article_in_a_later_h3(monkeypatch):
    serve(monkeypatch, REAL)
    p = await de.get_legislation_provision("6", "2A-101")
    assert p.provision == "2A-101" and p.text.startswith("**§ 2A-101. Short title.**")
    assert "ARTICLE 2A. Sample Leases" in p.law_title


async def test_real_article_part_of_another_article_is_refused(monkeypatch):
    other = art_page("3", [("2A-101", "Short title.", ["Xi."])])     # page served at the 2A part says ARTICLE 3
    serve(monkeypatch, {**REAL, B + "title6/c002a/sc01/index.html": other})
    with pytest.raises(SourceError, match="another title or chapter"):
        await de.get_legislation_provision("6", "2A-101")


async def test_real_article_part_of_another_title_is_refused(monkeypatch):
    other = art_page("2A", [("2A-101", "Short title.", ["Xi."])]).replace("TITLE 6", "TITLE 7")
    serve(monkeypatch, {**REAL, B + "title6/c002a/sc01/index.html": other})
    with pytest.raises(SourceError, match="another title or chapter"):
        await de.get_legislation_provision("6", "2A-101")


async def test_underscore_chapter_and_article_twelve_stay_apart(monkeypatch):
    serve(monkeypatch, REAL)
    p = await de.get_legislation_provision("6", "1201")           # a chapter number, never the article of the same number
    assert p.url == B + "title6/c012_1/index.html#1201"
    p = await de.get_legislation_provision("6", "12-101")
    assert p.url == B + "title6/c012/index.html#12-101"
    p = await de.get_legislation_provision("6/12_1", "1201")
    assert p.provision == "1201"


@pytest.mark.parametrize("href", ["https://example.com/title6/c002/index.html", "../title8/c001/index.html",
                                  "../title6/c002/../../x/c001/index.html", "../title6/c0%2F2/index.html",
                                  "../title6/c002_/index.html"])
async def test_link_to_another_host_or_title_still_refused(monkeypatch, href):
    page = T6REAL.replace("../title6/c001/index.html", href)
    serve(monkeypatch, {B + "title6/index.html": page})
    with pytest.raises(SourceError, match="somewhere unexpected"):
        await de.get_legislation_toc("6")
