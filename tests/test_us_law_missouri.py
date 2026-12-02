"""Offline tests for us_law/missouri.py. The fixtures in tests/fixtures/us_law/mo_*.html are the saved revisor.mo.gov
pages of 2026-12-02 cut down to the heading block, the text block and a few contents rows (sections 1.010, 565.020 and
1.022, chapter 1, the nofish page). No network."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import missouri as mo

FIX = Path(__file__).parent / "fixtures" / "us_law"


def page(name):
    return (FIX / name).read_text(encoding="utf-8")


PAGES = {"section=1.010": "mo_sec_1_010.html", "section=565.020": "mo_sec_565_020.html",
         "section=1.022": "mo_sec_1_022.html", "chapter=1": "mo_chapter_1.html"}


def serve(monkeypatch, pages=None, override=None):
    seen = []
    pages = dict(PAGES, **(pages or {}))

    async def fake(url, **kw):
        seen.append(url)
        if override:
            return override(url)
        for key, name in pages.items():
            if url.endswith(key):
                return httpx.Response(200, text=page(name), request=httpx.Request("GET", url))
        # a missing id: the site redirects to nofish; the followed answer carries the final request
        return httpx.Response(200, text=page("mo_nofish.html"),
                              request=httpx.Request("GET", "https://revisor.mo.gov/Main/nofish.aspx"))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert mo.HOST == "revisor.mo.gov" and mo.MIN_INTERVAL == {mo.HOST: 2.0}
    s = mo.SOURCE
    assert s.covers == ("legislation",) and s.official is False and s.auth == "none"
    assert s.commercial_use is None and s.ai_use is None and s.licence.startswith("Not stated")
    assert "uncertified and unofficial posting of RSMo" in s.warning and "Terms of Use: TBD" in s.warning
    assert "all rights reserved" in s.warning and s.terms_url.endswith("/main/About.aspx")
    assert not hasattr(mo, "search_legislation")


async def test_provision_text_and_footnotes_cut(monkeypatch):
    seen = serve(monkeypatch)
    p = await mo.get_legislation_provision("565", "565.020")
    assert seen == ["https://revisor.mo.gov/main/OneSection.aspx?section=565.020"]
    assert p.provision == "565.020" and p.law_id == "565"
    assert p.text.startswith("**565.020 First degree murder, penalty — person under eighteen years of age, penalty.**\n\n1. A person")
    assert "knowingly causes the death of another person after deliberation upon the matter." in p.text
    assert "\n\n2. The offense of murder in the first degree is a class A felony" in p.text
    assert "as provided under section 565.033." in p.text
    for gone in ("S.B. 276", "Effective 7-13-16", "CROSS REFERENCE", "Execution, location", "—  "):
        assert gone not in p.text
    assert p.url == "https://revisor.mo.gov/main/OneSection.aspx?section=565.020"
    assert 'Effective - 13 Jul 2016' in p.note
    assert "uncertified and unofficial posting of RSMo" in p.note and "Terms of Use: TBD" in p.note
    assert "The headnote is not part of the law" in p.note


async def test_provision_annotations_cut(monkeypatch):
    serve(monkeypatch)
    p = await mo.get_legislation_provision("1", "1.010")
    assert p.text.startswith("**1.010 Common law in force")
    assert "The general assembly expressly excludes from this section" in p.text
    assert "Steggall" not in p.text and "Prior revisions" not in p.text and "RSMo 1939" not in p.text


async def test_label_variants_and_subsection(monkeypatch):
    serve(monkeypatch)
    for lab in ("RSMo 565.020", "Mo. Rev. Stat. § 565.020", "V.A.M.S. 565.020", "§565.020", "section 565.020"):
        assert (await mo.get_legislation_provision("565", lab)).provision == "565.020"
    p = await mo.get_legislation_provision("Chapter 565", "565.020.1")
    assert "was not isolated" in p.note and p.provision == "565.020"


async def test_repealed_section_shows_heading_only(monkeypatch):
    serve(monkeypatch)
    p = await mo.get_legislation_provision("1", "1.022")
    assert p.text == "**1.022 (Repealed L. 1975 H.B. 945 § 1)**"
    assert "repealed" in p.note


async def test_wrong_section_page_is_never_returned(monkeypatch):
    # the site (mocked) answers a request for 1.010 with the page of 565.020
    serve(monkeypatch, pages={"section=1.010": "mo_sec_565_020.html"})
    with pytest.raises(SourceError, match="not in a layout"):
        await mo.get_legislation_provision("1", "1.010")


async def test_heading_number_must_match_even_if_title_does(monkeypatch):
    html = page("mo_sec_1_010.html").replace("1.010.<span>", "1.011.<span>")
    assert "1.011." in html
    serve(monkeypatch, override=lambda u: httpx.Response(200, text=html, request=httpx.Request("GET", u)))
    with pytest.raises(SourceError, match="not in a layout"):
        await mo.get_legislation_provision("1", "1.010")


@pytest.mark.parametrize("edit", [
    lambda h: h.replace('<div class="foot"', '<table><tr><td>x</td></tr></table><div class="foot"'),   # unknown element
    lambda h: h.replace('id="effdt"', 'id="other"'),                                                    # no effective date
    lambda h: h.replace("RSMo Section 1.010", "RSMo Section 1.020"),                                    # title differs
    lambda h: h.replace('<div class="norm"', '<div class="odd"'),                                       # no text block
    lambda h: h.replace(" — </span>", " </span>"),                                                      # no headnote dash
])
async def test_unknown_layouts_fail_closed(monkeypatch, edit):
    html = edit(page("mo_sec_1_010.html"))
    serve(monkeypatch, override=lambda u: httpx.Response(200, text=html, request=httpx.Request("GET", u)))
    with pytest.raises(SourceError, match="not in a layout"):
        await mo.get_legislation_provision("1", "1.010")


async def test_missing_section_is_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="NO FISHING"):
        await mo.get_legislation_provision("1", "1.999")


async def test_nofish_with_speeding_is_a_source_error_not_not_found(monkeypatch):
    html = page("mo_nofish.html").replace("Speeding: 0", "Speeding: 3")
    serve(monkeypatch, override=lambda u: httpx.Response(
        200, text=html, request=httpx.Request("GET", "https://revisor.mo.gov/Main/nofish.aspx")))
    with pytest.raises(SourceError, match="too fast"):
        await mo.get_legislation_provision("1", "1.010")


@pytest.mark.parametrize("edit", [lambda h: h.replace("Speeding: 0", "Speeding: x"),
                                  lambda h: h.replace("Speeding: 0", "Counter gone")])
async def test_nofish_without_a_readable_speeding_counter_is_a_source_error(monkeypatch, edit):
    html = edit(page("mo_nofish.html"))
    assert "Speeding: 0" not in html
    serve(monkeypatch, override=lambda u: httpx.Response(
        200, text=html, request=httpx.Request("GET", "https://revisor.mo.gov/Main/nofish.aspx")))
    with pytest.raises(SourceError, match="Speeding"):
        await mo.get_legislation_provision("1", "1.999")


async def test_not_found_message_discloses_two_hits(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound) as e:
        await mo.get_legislation_provision("1", "1.999")
    assert "two requests" in str(e.value) and "not spaced" in str(e.value)


def test_terms_quote_is_the_page_wording():
    assert "\u00a9Missouri Legislature, all rights reserved." in mo.TERMS
    assert "(c)" not in mo.TERMS and "(c)" not in mo.SOURCE.licence


async def test_inline_markup_adds_no_spaces(monkeypatch):
    html = page("mo_sec_565_020.html").replace(
        "he or she knowingly causes", 'he or she "<i>knowingly</i>" causes', 1)
    assert '"<i>knowingly</i>"' in html
    serve(monkeypatch, override=lambda u: httpx.Response(200, text=html, request=httpx.Request("GET", u)))
    p = await mo.get_legislation_provision("565", "565.020")
    assert 'he or she "knowingly" causes' in p.text


async def test_http_errors(monkeypatch):
    serve(monkeypatch, override=lambda u: httpx.Response(404, text="x", request=httpx.Request("GET", u)))
    with pytest.raises(NotFound):
        await mo.get_legislation_provision("1", "1.010")
    serve(monkeypatch, override=lambda u: httpx.Response(500, text="x", request=httpx.Request("GET", u)))
    with pytest.raises(SourceError, match="HTTP 500"):
        await mo.get_legislation_toc("1")


async def test_redirect_to_another_host_is_refused(monkeypatch):
    serve(monkeypatch, override=lambda u: httpx.Response(
        200, text="x", request=httpx.Request("GET", "https://example.com/nofish.aspx")))
    with pytest.raises(SourceError, match="another host"):
        await mo.get_legislation_provision("1", "1.010")


async def test_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await mo.get_legislation_toc("1")
    assert seen == ["https://revisor.mo.gov/main/OneChapter.aspx?chapter=1"]
    assert t.id == "1" and t.url.endswith("OneChapter.aspx?chapter=1")
    assert t.title == "Revised Statutes of Missouri, Chapter 1 Laws in Force and Construction of Statutes (Title I LAWS AND STATUTES)"
    provs = [e.provision for e in t.entries]
    assert provs == ["1.010", "1.016", "1.020", "", "1.1001"]
    assert t.entries[0].title.startswith("1.010 Common law in force") and t.entries[0].title.endswith("(8/28/2015)")
    assert t.entries[3].title == "SEVERABILITY AND NONSEVERABILITY CLAUSES" and t.entries[4].level == 1
    assert "uncertified and unofficial posting of RSMo" in t.note and "repealed" in t.note


async def test_toc_wrong_chapter_page_fails_closed(monkeypatch):
    serve(monkeypatch, pages={"chapter=2": "mo_chapter_1.html"})
    with pytest.raises(SourceError, match="not in a layout"):
        await mo.get_legislation_toc("2")


async def test_toc_missing_chapter(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await mo.get_legislation_toc("999")


async def test_toc_row_from_another_chapter_fails_closed(monkeypatch):
    html = page("mo_chapter_1.html").replace("section=1.016&", "section=2.016&").replace(">1.016 ", ">2.016 ")
    serve(monkeypatch, override=lambda u: httpx.Response(200, text=html, request=httpx.Request("GET", u)))
    with pytest.raises(SourceError, match="not in a layout"):
        await mo.get_legislation_toc("1")


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await mo.get_legislation_provision("1", "1-1")
    with pytest.raises(BadRequest, match="chapter 565, not chapter 1"):
        await mo.get_legislation_provision("1", "565.020")
    with pytest.raises(BadRequest, match="chapter"):
        await mo.get_legislation_provision("565", "565")
    with pytest.raises(BadRequest):
        await mo.get_legislation_toc("abc")


def test_section_forms():
    assert mo._section("400.2A-103") == ("400.2A-103", "")
    assert mo._section("1.1001") == ("1.1001", "")
    assert mo._section("RSMo 565.020.2(a)") == ("565.020", ".2(A)")
    assert mo._chapter("007") == "7"


# --- a definitions table inside the text (seen live on 400.2A-103): wrapped in an unclassed div
async def test_definitions_table_is_rendered_as_text_lines(monkeypatch):
    serve(monkeypatch, pages={"section=400.2A-103": "mo_sec_400_2A_103.html"})
    p = await mo.get_legislation_provision("400", "400.2A-103")
    parts = p.text.split("\n\n")
    i = next(k for k, t in enumerate(parts) if t.startswith("(2)  Other") or t.startswith("(2) Other"))
    assert parts[i + 1].split("\n") == ['"Accessions". | Section 400.2A-310(1).',
                                        '"Construction mortgage". | Section 400.2A-309(1)(d).',
                                        '"Encumbrance". | Section 400.2A-309(1)(e).']
    assert parts[i + 2] == "(3) Text after the table."


@pytest.mark.parametrize("edit", [
    lambda h: h.replace("<table style=\" width: 4.8in;\">", "<table style=\" width: 4.8in;\"><caption>x</caption>", 1),
    lambda h: h.replace("<tr>\n          <td ", "<tr>\n          <td colspan=\"2\" ", 1),                                  # merged cell
    lambda h: h.replace("</table>\n    </div>", "</table><ul><li>x</li></ul>\n    </div>", 1),                      # unknown sibling in the wrapper
    lambda h: h.replace("<tr>\n          <td ", "<tr><td><table><tr><td>n</td></tr></table></td>\n          <td ", 1),     # nested table
    lambda h: h.replace('<p class="tiny" style="margin:0em 0em 0em 0em;">­</p>', '<p class="tiny">hidden text</p>', 1),
    lambda h: h.replace('<div align="center">', '<div class="odd">', 1),
])
async def test_unknown_table_layouts_fail_closed(monkeypatch, edit):
    html = edit(page("mo_sec_400_2A_103.html"))
    serve(monkeypatch, override=lambda u: httpx.Response(200, text=html, request=httpx.Request("GET", u)))
    with pytest.raises(SourceError, match="not in a layout"):
        await mo.get_legislation_provision("400", "400.2A-103")
