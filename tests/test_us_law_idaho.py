"""Offline tests for us_law/idaho.py. The fixtures in tests/fixtures/us_law/id_*.html are the saved
legislature.idaho.gov pages of 2026-12-03 cut down to the content block (sections 18-4001 and 18-4004A, chapter 18/40,
title 18 with a few chapter rows, title 64, a 404 page). No network."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import idaho as idl

FIX = Path(__file__).parent / "fixtures" / "us_law"
B = "https://legislature.idaho.gov/statutesrules/idstat"


def page(name):
    return (FIX / name).read_text(encoding="utf-8")


PAGES = {"/Title18/T18CH40/SECT18-4001/": "id_sec_18_4001.html", "/Title18/T18CH40/SECT18-4004A/": "id_sec_18_4004A.html",
         "/Title18/T18CH40/": "id_chapter_18_40.html", "/Title18/": "id_title_18.html", "/Title64/": "id_title_64.html"}


def resp(u, status=200, text="x", headers=None):
    return httpx.Response(status, text=text, headers=headers, request=httpx.Request("GET", u))


def serve(monkeypatch, override=None):
    seen = []

    async def fake(url, **kw):
        seen.append((url, kw.get("follow_redirects")))
        if override:
            return override(url)
        for key, name in PAGES.items():
            if url == B + key:
                return resp(url, text=page(name))
        return resp(url, 404, page("id_missing_404.html"))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert idl.HOST == "legislature.idaho.gov" and idl.MIN_INTERVAL == {idl.HOST: 3.0}
    s = idl.SOURCE
    assert s.covers == ("legislation",) and s.official is False and s.auth == "none"
    assert s.commercial_use is None and s.ai_use is None and s.licence.startswith("Not stated")
    assert "LEXIS Publishing" in s.warning and "current through the 2026 Legislative Session" in s.warning
    assert "US VPN" in s.warning and s.terms_url == "https://legislature.idaho.gov/site-disclaimer/"
    assert not hasattr(idl, "search_legislation")


async def test_provision(monkeypatch):
    seen = serve(monkeypatch)
    p = await idl.get_legislation_provision("18/40", "18-4001")
    assert seen == [(f"{B}/Title18/T18CH40/SECT18-4001/", False)]
    assert p.provision == "18-4001" and p.law_id == "18/40" and p.url == f"{B}/Title18/T18CH40/SECT18-4001/"
    assert p.law_title == "Idaho Code, Title 18 Crimes And Punishments, Chapter 40 Homicide"
    assert p.text.startswith("**18-4001 Murder defined.**\n\nMurder is the unlawful killing of a human being")
    assert p.text.endswith("shall be deemed the equivalent of intent to kill.")
    for gone in ("History", "added 1972", "ch. 336", "pecnv", "\xa0"):
        assert gone not in p.text
    assert "LEXIS Publishing" in p.note and "current through the 2026 Legislative Session" in p.note
    assert "pecnv.out" in p.note and "ignored" in p.note and "History line" in p.note


async def test_subsections_become_paragraphs_and_letter_suffix(monkeypatch):
    serve(monkeypatch)
    p = await idl.get_legislation_provision("18/40", "Idaho Code 18-4004a(1)")
    assert p.provision == "18-4004A" and "was not isolated" in p.note
    assert p.text.startswith("**18-4004A Notice of intent to seek death penalty.**\n\n(1) A sentence of death")
    assert "\n\n(2) In the event that the prosecuting attorney" in p.text
    assert "added 1998" not in p.text


@pytest.mark.parametrize("i", ["18/40", "Title 18, Chapter 40", "title 18 chapter 40", "18/040", "18 / 40"])
async def test_id_variants(monkeypatch, i):
    serve(monkeypatch)
    assert (await idl.get_legislation_provision(i, "§ 18-4001")).law_id == "18/40"


async def test_bare_title_is_refused_for_a_provision(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest, match="chapter cannot be worked out"):
        await idl.get_legislation_provision("18", "18-4001")
    with pytest.raises(BadRequest, match="Title 19"):
        await idl.get_legislation_provision("18/40", "19-4001")
    for bad in ("18-40", "x", "0/1", "18/0", "123/4"):
        with pytest.raises(BadRequest):
            await idl.get_legislation_provision(bad, "18-4001")
    with pytest.raises(BadRequest):
        await idl.get_legislation_provision("18/40", "murder")
    assert seen == []


async def test_wrong_page_is_never_returned(monkeypatch):
    # the site (mocked) answers a request for 18-4001 with the page of 18-4004A
    serve(monkeypatch, override=lambda u: resp(u, text=page("id_sec_18_4004A.html")))
    with pytest.raises(SourceError, match="not in a layout"):
        await idl.get_legislation_provision("18/40", "18-4001")


async def test_heading_number_must_match_even_if_page_title_does(monkeypatch):
    html = page("id_sec_18_4001.html").replace("18-4001.&nbsp;&nbsp;", "18-4002.&nbsp;&nbsp;")
    assert "18-4002.&nbsp;" in html
    serve(monkeypatch, override=lambda u: resp(u, text=html))
    with pytest.raises(SourceError, match="not in a layout"):
        await idl.get_legislation_provision("18/40", "18-4001")


@pytest.mark.parametrize("edit", [
    lambda h: h.replace("CHAPTER 40 ", "CHAPTER 41 "),                                   # chapter differs
    lambda h: h.replace("TITLE 18 ", "TITLE 19 "),                                       # title differs
    lambda h: h.replace("Section 18-4001 - Idaho", "Section 18-4002 - Idaho"),           # page title differs
    lambda h: h.replace("<title>pecnv.out</title>", "<title>other</title>"),             # a different stray title
    lambda h: h.replace("<title>pecnv.out</title>", "<title>pecnv.out</title><b>pecnv.out</b>"),   # stray text twice
    lambda h: h.replace('<div class="pgbrk"', '<div class="other"'),                    # no content block
    lambda h: h.replace("text-transform: uppercase", "text-transform: none"),            # no catchline marker
    lambda h: h.replace("</div>\n<p></p>\n<div", "</div>\n<table><tr><td>x</td></tr></table>\n<div", 1),   # a table
    lambda h: h.replace("[18-4001, added", "18-4001, added"),                            # history is not bracketed
    lambda h: h.replace("History:</span>", "History:</span><b>History:</b>", 1),         # history inside the text
])
async def test_unknown_layouts_fail_closed(monkeypatch, edit):
    html = edit(page("id_sec_18_4001.html"))
    assert html != page("id_sec_18_4001.html")
    serve(monkeypatch, override=lambda u: resp(u, text=html))
    with pytest.raises(SourceError, match="not in a layout"):
        await idl.get_legislation_provision("18/40", "18-4001")


async def test_page_without_the_stray_title_is_fine(monkeypatch):
    html = page("id_sec_18_4001.html").replace("<title>pecnv.out</title>", "")
    serve(monkeypatch, override=lambda u: resp(u, text=html))
    p = await idl.get_legislation_provision("18/40", "18-4001")
    assert "pecnv" not in p.note and p.text.startswith("**18-4001 Murder defined.**")


async def test_missing_section_and_chapter_are_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="HTTP 404"):
        await idl.get_legislation_provision("18/40", "18-4008")
    with pytest.raises(NotFound):
        await idl.get_legislation_toc("18/999")


async def test_same_page_redirect_is_followed_once_other_redirects_refused(monkeypatch):
    seen = []

    def over(u):
        seen.append(u)
        if not u.endswith("/"):
            return resp(u, 301, "", {"location": u + "/"})
        return resp(u, text=page("id_sec_18_4001.html"))
    serve(monkeypatch, override=over)
    # the module asks for the slash form, so a redirect never happens for it; test _get with the slashless form directly
    r = await idl._get(f"{B}/Title18/T18CH40/SECT18-4001", "x")
    assert r.status_code == 200 and len(seen) == 2
    for loc in ("https://example.com/x/", f"{B}/Title18/T18CH40/OTHER/", f"{B}/Title18/T18CH40/SECT18-4001/?a=1"):
        serve(monkeypatch, override=lambda u, loc=loc: resp(u, 302, "", {"location": loc}))
        with pytest.raises(SourceError, match="redirected"):
            await idl._get(f"{B}/Title18/T18CH40/SECT18-4001", "x")
    serve(monkeypatch, override=lambda u: resp(u, 301, "", {"location": u + "/"}))   # loops: only one hop
    with pytest.raises(SourceError, match="redirected"):
        await idl._get(f"{B}/Title18/T18CH40/SECT18-4001", "x")


async def test_http_errors_and_other_host(monkeypatch):
    serve(monkeypatch, override=lambda u: resp(u, 500))
    with pytest.raises(SourceError, match="HTTP 500"):
        await idl.get_legislation_toc("18/40")
    serve(monkeypatch, override=lambda u: httpx.Response(200, text="x", request=httpx.Request("GET", "https://example.com/")))
    with pytest.raises(SourceError, match="another host"):
        await idl.get_legislation_provision("18/40", "18-4001")

    async def boom(url, **kw):
        raise httpx.ConnectTimeout("t")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(SourceError, match="US VPN"):
        await idl.get_legislation_provision("18/40", "18-4001")


async def test_chapter_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await idl.get_legislation_toc("Title 18, Chapter 40")
    assert seen == [(f"{B}/Title18/T18CH40/", False)]
    assert t.id == "18/40" and t.url == f"{B}/Title18/T18CH40/"
    assert t.title == "Idaho Code, Title 18 Crimes And Punishments, Chapter 40 Homicide"
    provs = [e.provision for e in t.entries]
    assert provs[:6] == ["18-4001", "18-4002", "18-4003", "18-4004", "18-4004A", "18-4005"]
    assert "18-4008" not in provs and "18-4009" in provs
    assert t.entries[0].title == "18-4001 MURDER DEFINED." and all(e.level == 0 for e in t.entries)
    assert "LEXIS Publishing" in t.note and "repealed" in t.note


async def test_title_toc_lists_chapters_with_ids_and_repealed_ones(monkeypatch):
    seen = serve(monkeypatch)
    t = await idl.get_legislation_toc("18")
    assert seen == [(f"{B}/Title18/", False)] and t.id == "18"
    assert t.title == "Idaho Code, Title 18 Crimes And Punishments"
    titles = [e.title for e in t.entries]
    assert "Chapter 40 HOMICIDE (id 18/40)" in titles
    assert any(x.startswith("Chapter 37 FRAUDULENT CONVEYANCES OR REMOVALS") and x.endswith("[REPEALED]") and "(id" not in x
               for x in titles)
    assert all(e.provision == "" for e in t.entries)
    t64 = await idl.get_legislation_toc("64")
    assert len(t64.entries) == 1 and "[REPEALED]" in t64.entries[0].title and "(id" not in t64.entries[0].title


async def test_toc_wrong_page_and_layout_changes_fail_closed(monkeypatch):
    serve(monkeypatch, override=lambda u: resp(u, text=page("id_chapter_18_40.html")))
    with pytest.raises(SourceError, match="not in a layout"):
        await idl.get_legislation_toc("18/41")
    base = page("id_chapter_18_40.html")
    for edit in (lambda h: h.replace('/SECT18-4002"', '/SECT18-4003"'),            # link and number differ
                 lambda h: h.replace("18-4002", "17-4002", 1),                       # another title's number
                 lambda h: h.replace("CHAPTER 40 HOMICIDE", "CHAPTER 41 HOMICIDE"),
                 lambda h: h.replace('<h2 class="lso-toc">', "<h3>")):
        html = edit(base)
        assert html != base
        serve(monkeypatch, override=lambda u, html=html: resp(u, text=html))
        with pytest.raises(SourceError, match="not in a layout"):
            await idl.get_legislation_toc("18/40")
    tbase = page("id_title_18.html")
    for edit in (lambda h: h.replace("[REPEALED]", ""),                              # a chapter without link, not repealed
                 lambda h: h.replace('href="/statutesrules/idstat/Title18/T18CH40"', 'href="/statutesrules/idstat/Title18/T18CH41"')):
        html = edit(tbase)
        assert html != tbase
        serve(monkeypatch, override=lambda u, html=html: resp(u, text=html))
        with pytest.raises(SourceError, match="not in a layout"):
            await idl.get_legislation_toc("18")


# ---------------------------------------------------------------------------- wave 4 fixes
def _sec(edit):
    base = page("id_sec_18_4001.html")
    html = edit(base)
    assert html != base
    return html


@pytest.mark.parametrize("edit", [
    lambda h: h.replace("human being", "human be�ng", 1),                                    # damaged character in the law
    lambda h: h.replace("</title>", "�</title>", 1),                                         # or anywhere on the page
    lambda h: h.replace('<div class="pgbrk" style="padding-top: 22px">\n',
                        '<div class="pgbrk" style="padding-top: 22px">\nLOST LAW TEXT ', 1),      # text before the first child div
    lambda h: h.replace("</div>\n<div", "</div>\nLOST LAW TEXT\n<div", 1),                        # text between child divs
    lambda h: h.replace("Murder is", "Murder<sup>2</sup> is", 1),                                  # superscript
    lambda h: h.replace("Murder is", "Murder<sub>2</sub> is", 1),                                  # subscript
    lambda h: h.replace('<a name="a42"></a></span></div>',
                        '<a name="a42"></a></span></div>\n<div><span>(2) Extra law para.</span></div>', 1),   # div after history
    lambda h: h.replace('<a name="a42"></a></span></div>',
                        '<a name="a42"></a></span></div>\n<div><span>[18-4001 amended text here]</span></div>', 1),
    lambda h: h.replace("p. 935.] <a", "p. 935.] [18-4001 more text] <a", 1),                      # extra bracketed text in the line
    lambda h: h.replace("p. 935.] <a", "p. 935.] more law text <a", 1),                            # text after the bracket
])
async def test_wave4_section_fails_closed(monkeypatch, edit):
    html = _sec(edit)
    serve(monkeypatch, override=lambda u: resp(u, text=html))
    with pytest.raises(SourceError, match="not in a layout|damaged"):
        await idl.get_legislation_provision("18/40", "18-4001")


@pytest.mark.parametrize("name,id_,edit", [
    ("id_chapter_18_40.html", "18/40", lambda h: h.replace("HOMICIDE", "HOMI�IDE", 1)),
    ("id_title_18.html", "18", lambda h: h.replace("CRIMES", "CRI�ES", 1)),
])
async def test_wave4_toc_with_damaged_character_fails_closed(monkeypatch, name, id_, edit):
    html = edit(page(name))
    assert html != page(name)
    serve(monkeypatch, override=lambda u: resp(u, text=html))
    with pytest.raises(SourceError, match="damaged"):
        await idl.get_legislation_toc(id_)


def test_wave4_warning_states_unsupported_shapes():
    assert "28-2-314" in idl.SOURCE.warning and "lettered chapters" in idl.SOURCE.warning
    assert "not supported" in idl.SOURCE.warning


async def test_wave4_three_part_row_and_lettered_chapter_have_accurate_errors(monkeypatch):
    base = page("id_chapter_18_40.html")
    html = base.replace("18-4002", "28-2-314")
    assert html != base
    serve(monkeypatch, override=lambda u: resp(u, text=html))
    with pytest.raises(SourceError, match="three-part") as e:
        await idl.get_legislation_toc("18/40")
    assert "not in a layout" not in str(e.value)
    tbase = page("id_title_18.html")
    html = tbase.replace("CHAPTER 40", "CHAPTER 40A", 1)
    assert html != tbase
    serve(monkeypatch, override=lambda u: resp(u, text=html))
    with pytest.raises(SourceError, match="lettered") as e:
        await idl.get_legislation_toc("18")
    assert "not in a layout" not in str(e.value)


async def test_wave4_grammar_three_part_rejected_and_title_67_accepted(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest, match="three-part"):
        await idl.get_legislation_provision("28/2", "28-2-314")
    with pytest.raises(BadRequest):
        await idl.get_legislation_provision("28/2A", "28-2-314")
    assert seen == []
    # 67-5201 fits the grammar (title 67, up to 5 digits): it is asked for as a title 67 section, here a 404
    with pytest.raises(NotFound):
        await idl.get_legislation_provision("67/52", "67-5201")
    assert seen == [(f"{B}/Title67/T67CH52/SECT67-5201/", False)]
    with pytest.raises(BadRequest, match="chapter cannot be worked out"):
        await idl.get_legislation_provision("67", "67-5201")


async def test_wave4_404_message_says_only_what_the_site_answered(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound) as e:
        await idl.get_legislation_provision("18/40", "18-4008")
    msg = str(e.value)
    assert "HTTP 404" in msg and f"{B}/Title18/T18CH40/SECT18-4008/" in msg
    assert "repealed" not in msg and "could not be found" not in msg


async def test_wave4_503_is_a_source_error_not_not_found(monkeypatch):
    serve(monkeypatch, override=lambda u: resp(u, 503))
    with pytest.raises(SourceError, match="HTTP 503") as e:
        await idl.get_legislation_provision("18/40", "18-4001")
    assert not isinstance(e.value, NotFound)
    with pytest.raises(SourceError, match="HTTP 503"):
        await idl.get_legislation_toc("18")


NOT_TESTED = "Not yet tested live by Fontes; the site was checked by hand on 2026-12-03."


def test_not_tested_live_sentence_is_in_the_warning():
    assert NOT_TESTED in idl.SOURCE.warning and NOT_TESTED in idl._note()


async def test_page_without_history_div_never_returns_the_history_line_as_law(monkeypatch):
    text = page("id_sec_18_4001.html")
    start = text.index('<div style="line-height: 12pt; text-align: justify"><span style="font-size: 11pt; '
                       'font-family: Courier New;">History:')
    end = text.index("</div>", start) + len("</div>")
    assert "History:" not in text[:start] + text[end:] and "[18-4001, added 1972" in text[end:]
    serve(monkeypatch, override=lambda u: resp(u, text=text[:start] + text[end:]))
    try:
        p = await idl.get_legislation_provision("18/40", "18-4001")
    except SourceError:
        return                                   # failing closed is fine
    assert "[18-4001" not in p.text and "added 1972" not in p.text
