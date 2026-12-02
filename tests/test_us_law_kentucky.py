"""Offline tests for us_law/kentucky.py. Fixtures in tests/fixtures/us_law/ky_*: the saved apps.legislature.ky.gov
pages of 2026-12-02 cut down to the banner and a few rows (title list, chapter 507, chapter 304, subtitle 12 of 304),
and the three real section PDFs (507.020, 304.12-015 repealed, 304.12-230). No network."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import kentucky as ky

FIX = Path(__file__).parent / "fixtures" / "us_law"
B = "https://apps.legislature.ky.gov/law/statutes"


def raw(name):
    return (FIX / name).read_bytes()


# statute ids are the real internal ids seen in the research (19717 = 507.020, 17011 = .12-015, 17037 = .12-230)
ROUTES = {f"{B}/": ("ky_titles.html", "text/html"),
          f"{B}/chapter.aspx?id=39372": ("ky_chapter_507.html", "text/html"),
          f"{B}/chapter.aspx?id=38684": ("ky_chapter_304.html", "text/html"),
          f"{B}/chapter.aspx?id=38701": ("ky_subtitle_304_12.html", "text/html"),
          f"{B}/statute.aspx?id=19717": ("ky_507_020.pdf", "application/pdf"),
          f"{B}/statute.aspx?id=17011": ("ky_304_12_015.pdf", "application/pdf"),
          f"{B}/statute.aspx?id=17037": ("ky_304_12_230.pdf", "application/pdf")}


@pytest.fixture(autouse=True)
def _fresh_cache():
    ky._TITLES.clear()
    yield
    ky._TITLES.clear()


def serve(monkeypatch, override=None):
    seen = []

    async def fake(url, **kw):
        seen.append((url, kw))
        assert kw.get("follow_redirects") is False
        if override:
            r = override(url)
            if r is not None:
                return r
        name, ctype = ROUTES[url]
        return httpx.Response(200, content=raw(name), headers={"content-type": ctype},
                              request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def resp(url, status=200, content=b"", ctype="text/html", headers=None):
    return httpx.Response(status, content=content, headers={"content-type": ctype, **(headers or {})},
                          request=httpx.Request("GET", url))


def test_interface():
    assert ky.HOST == "apps.legislature.ky.gov" and ky.MIN_INTERVAL == {ky.HOST: 3.0}
    s = ky.SOURCE
    assert s.covers == ("legislation",) and s.official is False and s.auth == "none"
    assert s.commercial_use is None and s.ai_use is None and s.licence.startswith("Not stated")
    assert "Copyright [year] Kentucky Legislative Research Commission / All rights Reserved" in s.warning
    assert "terms could not be read" in s.warning and "not requested" in s.warning
    assert "robots.txt answered HTTP 403" in s.warning and "Disclaimers page answered 403" in s.warning
    assert "could not be read (HTTP 403)" not in s.warning       # no 403 claimed for pages never requested
    assert "answered HTTP 403" not in s.licence and "403" not in s.licence
    assert "unverified" in s.warning and "do not constitute any part of the law" in s.warning
    assert "stray space" in s.warning
    assert not hasattr(ky, "search_legislation")


async def test_provision_text_and_history_cut(monkeypatch):
    seen = serve(monkeypatch)
    p = await ky.get_legislation_provision("507", "507.020")
    assert [u for u, _ in seen] == [f"{B}/", f"{B}/chapter.aspx?id=39372", f"{B}/statute.aspx?id=19717"]
    assert p.provision == "507.020" and p.law_id == "507" and p.law_title.endswith("Chapter 507 CRIMINAL HOMICIDE")
    assert p.text.startswith("**507.020 Murder.**\n\n(1) A person is guilty of murder when:")
    assert "\n\n(b) Including, but not limited to" in p.text and "\n\n(2) Murder is a capital offense." in p.text
    assert "th is section" in p.text                       # the PDF's stray space is kept, not repaired
    for gone in ("History:", "Ky. Acts", "Effective:"):
        assert gone not in p.text
    assert p.url == f"{B}/statute.aspx?id=19717" and p.as_of == "2026-12-01"
    assert 'The PDF says "Effective: July 13, 1984"' in p.note
    assert "Includes enactments through the 2026 Regular Session" in p.note
    for phrase in ("unverified", "All rights Reserved", "robots.txt answered HTTP 403", "stray space", "not byte-exact",
                   "do not constitute any part of the law"):
        assert phrase in p.note


async def test_subtitle_section_resolved_by_label(monkeypatch):
    seen = serve(monkeypatch)
    p = await ky.get_legislation_provision("304", "KRS 304.12-230")
    assert [u for u, _ in seen] == [f"{B}/", f"{B}/chapter.aspx?id=38701", f"{B}/statute.aspx?id=17037"]
    assert p.provision == "304.12-230" and p.text.startswith("**304.12-230 Unfair claims settlement practices.**")
    assert "(17) Knowingly and willfully failing" in p.text and "rea sonably" in p.text
    assert "History:" not in p.text


async def test_subtitle_in_id(monkeypatch):
    serve(monkeypatch)
    p = await ky.get_legislation_provision("304/12", "304.12-230")
    assert p.provision == "304.12-230"


async def test_repealed_stub_answers_as_stub(monkeypatch):
    serve(monkeypatch)
    p = await ky.get_legislation_provision("304", "304.12-015")
    assert p.text.startswith("**304.12-015 Repealed, effective July 15, 1986.**\n\nCatchline at repeal:")
    assert "Repealed 1986" not in p.text and "repealed" in p.note


async def test_label_variants_and_subsection(monkeypatch):
    serve(monkeypatch)
    for lab in ("KRS 507.020", "Ky. Rev. Stat. § 507.020", "§507.020", "section 507.020", "k.r.s. 507.020"):
        assert (await ky.get_legislation_provision("Chapter 507", lab)).provision == "507.020"
    p = await ky.get_legislation_provision("507", "507.020(1)(a)")
    assert p.provision == "507.020" and "was not isolated" in p.note


async def test_missing_section_not_found_before_any_pdf(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound, match="507.999"):
        await ky.get_legislation_provision("507", "507.999")
    assert not any("statute.aspx" in u for u, _ in seen)


async def test_missing_chapter_not_found(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound, match="not in the Kentucky site's list"):
        await ky.get_legislation_provision("999", "999.010")
    assert [u for u, _ in seen] == [f"{B}/"]


async def test_unused_chapter_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="no page"):
        await ky.get_legislation_provision("4", "4.010")


async def test_unplaceable_section_in_chapter_with_subtitles_fails_closed(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(SourceError, match="cannot be told whether it exists"):
        await ky.get_legislation_provision("304", "304.999")       # chapter 304 has subtitles
    with pytest.raises(NotFound, match="Subtitle 99"):              # list read fine, just no such subtitle
        await ky.get_legislation_provision("304", "304.99-010")


async def test_missing_section_in_subtitle_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="subtitle 12"):
        await ky.get_legislation_provision("304", "304.12-999")


async def test_chapter_level_section_asked_with_subtitle_says_not_in_that_subtitle(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound, match="not in subtitle 12") as e:
        await ky.get_legislation_provision("304/12", "304.001")     # listed on the chapter-level page
    assert "does not say the section does not exist" in str(e.value)
    assert not any("statute.aspx" in u for u, _ in seen)


async def test_subtitle_id_on_chapter_without_parts_is_not_found(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound, match="no subtitles"):
        await ky.get_legislation_provision("507/12", "507.020")
    assert [u for u, _ in seen] == [f"{B}/"]


async def test_subtitle_page_layout_failure_fails_closed(monkeypatch):
    html = raw("ky_subtitle_304_12.html").decode().replace("Banner1_runDate", "x")
    serve(monkeypatch, override=lambda u: resp(u, content=html.encode()) if u.endswith("id=38701") else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await ky.get_legislation_provision("304", "304.12-230")
    html = raw("ky_subtitle_304_12.html").decode().replace('<span id="Banner1_lblPageTitle"></span>',
                                                          '<span id="Banner1_lblPageTitle">KRS Chapter 304</span>')
    serve(monkeypatch, override=lambda u: resp(u, content=html.encode()) if u.endswith("id=38701") else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await ky.get_legislation_toc("304/12")


async def test_label_collision_020_vs_0201(monkeypatch):
    html = raw("ky_chapter_507.html").decode().replace(
        '<a class="statute" href="statute.aspx?id=57476">',
        '<a class="statute" href="statute.aspx?id=99999">.0201  Other. </a></p>\n</li><li><p>'
        '<a class="statute" href="statute.aspx?id=57476">')
    monkeypatch.setattr(_http, "pdf_text", lambda b: "507.0201 Other.\n(1) Text.\nEffective: July 13, 1984")
    pages = {f"{B}/chapter.aspx?id=39372": html.encode(), f"{B}/statute.aspx?id=99999": b"%PDF-x"}
    seen = serve(monkeypatch, override=lambda u: resp(u, content=pages[u]) if u in pages else None)
    q = await ky.get_legislation_provision("507", "507.0201")
    assert q.provision == "507.0201" and q.url.endswith("id=99999")
    monkeypatch.undo()
    serve(monkeypatch, override=lambda u: resp(u, content=html.encode()) if u.endswith("id=39372") else None)
    p = await ky.get_legislation_provision("507", "507.020")
    assert p.provision == "507.020" and p.url.endswith("id=19717") and "**507.020 Murder.**" in p.text


async def test_redirect_location_is_not_echoed(monkeypatch):
    serve(monkeypatch, override=lambda u: resp(u, 302, headers={"location": "https://x.example/SECRET?a=b"})
          if "statute.aspx" in u else None)
    with pytest.raises(SourceError, match="redirected") as e:
        await ky.get_legislation_provision("507", "507.020")
    assert "SECRET" not in str(e.value) and "x.example" not in str(e.value)


def pdf(monkeypatch, text):
    monkeypatch.setattr(_http, "pdf_text", lambda b: text)
    serve(monkeypatch)


async def test_mid_text_effective_line_does_not_truncate(monkeypatch):
    pdf(monkeypatch, "507.020 Murder.\n(1) First part.\nEffective: January 1, 2030, this rule applies.\n"
                     "(2) Second part.\nEffective: July 13, 1984\nHistory: Created 1974 Ky. Acts ch. 406, sec. 61,\n"
                     "effective January 1, 1975.")
    p = await ky.get_legislation_provision("507", "507.020")
    assert "(2) Second part." in p.text and "Effective: January 1, 2030" in p.text
    assert 'The PDF says "Effective: July 13, 1984"' in p.note and "History:" not in p.text


async def test_effective_followed_by_text_and_no_history_fails_closed(monkeypatch):
    pdf(monkeypatch, "507.020 Murder.\n(1) First part.\nEffective: July 13, 1984\n(2) More law text.")
    with pytest.raises(SourceError, match="not in a layout"):
        await ky.get_legislation_provision("507", "507.020")


async def test_effective_only_at_end_is_accepted(monkeypatch):
    pdf(monkeypatch, "507.020 Murder.\n(1) First part.\nEffective: July 13, 1984")
    assert "(1) First part." in (await ky.get_legislation_provision("507", "507.020")).text


@pytest.mark.parametrize("tail", [
    "Legislative Research Commission Note (7/1/2020). Section 4 of this Act reads as follows.",
    "Legislative Research Commission Note (7/1/2020).\nSee 2020 Ky. Acts ch. 5, sec. 1.",
    "507.030 Manslaughter.\n(1) A second block of law text.",
    "Effective: July 13, 1984",
    "Some unrelated trailing paragraph.",
])
async def test_trailing_content_after_history_fails_closed(monkeypatch, tail):
    pdf(monkeypatch, "507.020 Murder.\n(1) First part.\nEffective: July 13, 1984\nHistory: Created 1974 Ky. Acts ch. 406,\n"
                     "sec. 61, effective January 1, 1975.\n" + tail)
    with pytest.raises(SourceError, match="not in a layout"):
        await ky.get_legislation_provision("507", "507.020")


async def test_second_history_block_in_body_fails_closed(monkeypatch):
    pdf(monkeypatch, "507.020 Murder.\n(1) First part.\nEffective: July 13, 1984\nHistory: Created 1974 Ky. Acts ch. 406.\n"
                     "(2) Second part.\nEffective: July 13, 1985\nHistory: Created 1975 Ky. Acts ch. 4.")
    with pytest.raises(SourceError, match="not in a layout"):
        await ky.get_legislation_provision("507", "507.020")


async def test_hyphen_line_end_joins_without_a_space(monkeypatch):
    pdf(monkeypatch, "507.020 Murder.\n(1) Comply with KRS 304.17A-\n708 within twenty-\none days of the notice;\n"
                     "(2) A dash - \nthen words and a  tail-\nEnd of it.\nEffective: July 13, 1984\n"
                     "History: Created 1974 Ky. Acts ch. 406.")
    t = (await ky.get_legislation_provision("507", "507.020")).text
    assert "KRS 304.17A-708 within twenty-one days" in t
    assert "tail- End of it." in t                                   # next line starts uppercase: keeps the space
    assert "\n\n(2) A dash -" in t


def test_pdf_note_is_accurate():
    assert "stray space" in ky.PDF_NOTE and "numbers and citations" in ky.PDF_NOTE
    assert "hyphen" in ky.PDF_NOTE


async def test_title_list_is_cached(monkeypatch):
    seen = serve(monkeypatch)
    await ky.get_legislation_provision("507", "507.020")
    await ky.get_legislation_provision("507", "507.020")
    assert [u for u, _ in seen].count(f"{B}/") == 1


async def test_chapter_mismatch_and_bad_input():
    with pytest.raises(BadRequest, match="chapter 304, not chapter 507"):
        await ky.get_legislation_provision("507", "304.12-230")
    with pytest.raises(BadRequest, match="is a chapter"):
        await ky.get_legislation_provision("507", "507")
    with pytest.raises(BadRequest):
        await ky.get_legislation_provision("507", "murder")
    with pytest.raises(BadRequest):
        await ky.get_legislation_provision("x/y/z", "507.020")


async def test_non_pdf_answer_is_never_returned_as_text(monkeypatch):
    serve(monkeypatch, override=lambda u: resp(u, content=raw("ky_titles.html")) if "statute.aspx" in u else None)
    with pytest.raises(SourceError, match="not a PDF|not in a layout"):
        await ky.get_legislation_provision("507", "507.020")


async def test_redirect_to_index_is_a_source_error(monkeypatch):
    serve(monkeypatch, override=lambda u: resp(u, 302, headers={"location": f"{B}/index.aspx"})
          if "statute.aspx" in u else None)
    with pytest.raises(SourceError, match="redirected"):
        await ky.get_legislation_provision("507", "507.020")


async def test_redirect_to_other_host_is_a_source_error(monkeypatch):
    serve(monkeypatch, override=lambda u: httpx.Response(200, content=b"x", request=httpx.Request(
        "GET", "https://evil.example/x")) if "statute.aspx" in u else None)
    with pytest.raises(SourceError, match="another host"):
        await ky.get_legislation_provision("507", "507.020")


async def test_wrong_section_pdf_is_never_returned(monkeypatch):
    # the site (mocked) answers the request for 507.020 with the PDF of 304.12-230
    serve(monkeypatch, override=lambda u: resp(u, content=raw("ky_304_12_230.pdf"), ctype="application/pdf")
          if u.endswith("id=19717") else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await ky.get_legislation_provision("507", "507.020")


async def test_pdf_without_effective_or_history_fails_closed(monkeypatch):
    monkeypatch.setattr(_http, "pdf_text", lambda b: "507.020 Murder.\n(1) A person is guilty")
    serve(monkeypatch)
    with pytest.raises(SourceError, match="not in a layout"):
        await ky.get_legislation_provision("507", "507.020")


async def test_pdf_text_error_fails_closed(monkeypatch):
    def boom(b):
        raise ValueError("bad pdf")
    monkeypatch.setattr(_http, "pdf_text", boom)
    serve(monkeypatch)
    with pytest.raises(SourceError, match="not in a layout"):
        await ky.get_legislation_provision("507", "507.020")


@pytest.mark.parametrize("edit", [
    lambda h: h.replace("KRS Chapter 507", "KRS Chapter 508"),                       # another chapter's page
    lambda h: h.replace("Banner1_runDate", "x"),                                     # no database date
    lambda h: h.replace("informational purposes only", "info"),                      # banner notice gone
    lambda h: h.replace('class="statute"', 'class="other"'),                         # no rows
    lambda h: h.replace('statute.aspx?id=19717', 'other.aspx?id=19717'),             # odd row link
])
async def test_unknown_chapter_layout_fails_closed(monkeypatch, edit):
    html = edit(raw("ky_chapter_507.html").decode())
    serve(monkeypatch, override=lambda u: resp(u, content=html.encode()) if u.endswith("id=39372") else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await ky.get_legislation_provision("507", "507.020")


async def test_unknown_title_list_fails_closed(monkeypatch):
    serve(monkeypatch, override=lambda u: resp(u, content=b"<html><body>hello</body></html>") if u == f"{B}/" else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await ky.get_legislation_provision("507", "507.020")


async def test_http_errors(monkeypatch):
    serve(monkeypatch, override=lambda u: resp(u, 500) if u.endswith("id=39372") else None)
    with pytest.raises(SourceError, match="HTTP 500"):
        await ky.get_legislation_provision("507", "507.020")
    serve(monkeypatch, override=lambda u: resp(u, 404) if u.endswith("id=39372") else None)
    with pytest.raises(NotFound):
        await ky.get_legislation_provision("507", "507.020")


async def test_toc_chapter(monkeypatch):
    serve(monkeypatch)
    t = await ky.get_legislation_toc("507")
    assert t.id == "507" and t.title == "Kentucky Revised Statutes, Chapter 507 CRIMINAL HOMICIDE"
    assert [(e.title, e.provision) for e in t.entries] == [
        ("507.010 Definitions for chapter.", "507.010"), ("507.020 Murder.", "507.020"),
        ("507.030 Manslaughter in the first degree.", "507.030")]
    assert "unverified" in t.note and "Includes enactments" in t.note


async def test_toc_chapter_with_subtitles_and_subtitle(monkeypatch):
    serve(monkeypatch)
    t = await ky.get_legislation_toc("304")
    heads = [e.title for e in t.entries if not e.provision]
    assert heads == ["Subtitle 1. Scope -- General Definitions and Provisions", "Subtitle 2. Insurance Commissioner",
                     "Subtitle 12. Trade Practices and Frauds"]
    assert any(e.provision == "304.001" for e in t.entries)
    assert "304/1" in t.note
    s = await ky.get_legislation_toc("304/12")
    assert s.id == "304/12" and "Subtitle 12 Trade Practices and Frauds" in s.title
    assert [e.provision for e in s.entries] == ["304.12-010", "304.12-015", "304.12-230"]
    assert s.entries[1].title == "304.12-015 Repealed, 1986."


async def test_toc_errors(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await ky.get_legislation_toc("999")
    with pytest.raises(NotFound, match="Subtitle 7"):
        await ky.get_legislation_toc("304/7")
    with pytest.raises(NotFound, match="no subtitles"):
        await ky.get_legislation_toc("507/12")
    with pytest.raises(BadRequest):
        await ky.get_legislation_toc("not a chapter")


def test_terms_quote_is_the_page_wording():
    assert "Copyright [year] Kentucky Legislative Research Commission / All rights Reserved" in ky.TERMS
    assert ky.HEADINGS.count("do not constitute any part of the law") == 1
