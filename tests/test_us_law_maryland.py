"""Offline tests for us_law/maryland.py. The pages are small invented stand-ins in the shape of the General Assembly's
pages (div#StatuteText with the article line, the section line, <br><br> paragraphs, Previous/Next buttons, and the
File Not Found label; the GetSections JSON); none of the text is statute text."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import maryland as md

NB = "&nbsp;&nbsp;&nbsp;&nbsp;"
BUTTONS = ('<div class="row"><div class="btn-group" role="group"><button class="btn sub-navbar-button Previous">'
           'Previous</button><button class="btn sub-navbar-button Next">Next</button></div></div>')


def page(article, section, *paras):
    body = "<br><br>".join(f"{NB}{p}" for p in paras)
    return ('<html><body><div id="mainBody"><h2>Statutes Text</h2><div id="StatuteText">\n<html>'
            f'<div style="text-align: center;"><span style="font-weight: bold;">Article - {article}</span></div><br><br>'
            f'{BUTTONS}<br><br>&sect;{section}.<br><br>{body}<br><br>{BUTTONS}<br></html>\n</div></div></body></html>')


SECTION = page("Criminal Law", "3&ndash;202", "(a)&nbsp;&nbsp;&nbsp;&nbsp;Sample sentence one.",
               "(b)&nbsp;&nbsp;&nbsp;&nbsp;(1)&nbsp;&nbsp;&nbsp;&nbsp;Sample &ldquo;quoted&rdquo; two.",
               "&nbsp;&nbsp;&nbsp;&nbsp;(2)&nbsp;&nbsp;&nbsp;&nbsp;Sample three; see &sect; 4&ndash;201 of this article.")
DECIMAL = page("Health - General", "7.5&ndash;5A&ndash;03.2", "Sample sentence.")
CONST = page("Declaration of Rights", "1", "Sample sentence.")
CONST_ROMAN = page("I - Elective Franchise", "1", "Sample sentence.")
MISSING = ('<html><body><div id="mainBody"><div id="StatuteText">\n                <Label>File Not Found</Label>\n'
           '        </div></div></body></html>')
LIST = ('[{"DisplayText":"1-101","Value":"100"},{"DisplayText":"1-201","Value":"200"},'
        '{"DisplayText":"3-101.1","Value":"300"},{"DisplayText":"7-12A-01","Value":"400"}]')


def serve(monkeypatch, pages, status=200):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        body = pages(url) if callable(pages) else pages
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert md.HOST == "mgaleg.maryland.gov" and md.MIN_INTERVAL == {md.HOST: _http.DEFAULT_INTERVAL}
    s = md.SOURCE
    assert s.auth == "none" and s.terms_url.startswith("https://") and s.commercial_use is None and s.ai_use is None
    assert "not the official law" in s.warning and "Session Laws" in s.warning and "not found" in s.warning
    assert "robots.txt does not exist" in s.licence and "No terms-of-use" in s.licence
    assert md.ARTICLES["gcr"] == "Criminal Law" and md.ARTICLES["c0"] == "Declaration of Rights"


def test_no_search_and_no_whole_text():
    assert not hasattr(md, "search_legislation") and not hasattr(md, "get_legislation_text")


async def test_section_is_parsed(monkeypatch):
    seen = serve(monkeypatch, SECTION)
    p = await md.get_legislation_provision("gcr", "3-202")
    assert seen == ["https://mgaleg.maryland.gov/mgawebsite/Laws/StatuteText?article=gcr&section=3-202"]
    assert p.url == seen[0] and p.provision == "3-202" and p.law_id == "gcr"
    assert p.law_title == "Maryland Code, Criminal Law Article"
    assert p.text.splitlines()[0] == "**§3-202.**"
    assert "(a) Sample sentence one." in p.text and "(b) (1) Sample “quoted” two." in p.text
    assert "(2) Sample three; see § 4–2" in p.text
    assert "Previous" not in p.text and "Next" not in p.text and "Article - " not in p.text
    assert p.as_of == "" and "not the official law" in p.note and "Session Laws prevail" in p.note
    assert "no edition date" in p.note and "no section title" in p.note


@pytest.mark.parametrize("label", ["3-202", "3–202", "§ 3-202", "Md. Code, Crim. Law § 3-202",
                                   "section 3-202", "Md. Code Ann., Crim. Law 3–202"])
async def test_label_forms(monkeypatch, label):
    seen = serve(monkeypatch, SECTION)
    p = await md.get_legislation_provision("GCR", label)
    assert seen[0].endswith("article=gcr&section=3-202") and p.provision == "3-202"


async def test_subsection_asked_returns_whole_section_with_note(monkeypatch):
    serve(monkeypatch, SECTION)
    p = await md.get_legislation_provision("gcr", "3-202(b)(1)")
    assert p.provision == "3-202" and "You asked for (b)(1) of section 3-202" in p.note
    assert "(a) Sample sentence one." in p.text


async def test_decimal_and_lettered_section(monkeypatch):
    seen = serve(monkeypatch, DECIMAL)
    p = await md.get_legislation_provision("ghg", "7.5-5A-03.2")
    assert seen[0].endswith("article=ghg&section=7.5-5A-03.2") and p.provision == "7.5-5A-03.2"
    assert p.text.startswith("**§7.5-5A-03.2.**")


async def test_constitution_article(monkeypatch):
    seen = serve(monkeypatch, CONST)
    p = await md.get_legislation_provision("c0", "1")
    assert seen[0].endswith("article=c0&section=1") and p.text.startswith("**§1.**")
    serve(monkeypatch, CONST_ROMAN)
    p = await md.get_legislation_provision("c1", "1")
    assert p.law_title == "Maryland Code, I - Elective Franchise Article"


async def test_missing_section_is_not_found(monkeypatch):
    serve(monkeypatch, MISSING)
    with pytest.raises(NotFound, match="repealed sections are not on the site"):
        await md.get_legislation_provision("gcr", "99-999")


async def test_reserved_or_repealed_reads_as_not_found(monkeypatch):
    # the site has no page for a repealed section: same File Not Found answer as a missing one
    serve(monkeypatch, MISSING)
    with pytest.raises(NotFound):
        await md.get_legislation_provision("gcr", "2-202")


@pytest.mark.parametrize("html, label", [(SECTION, "3-203"), (DECIMAL, "7.5-5A-03.1")])
async def test_wrong_section_page_is_never_returned(monkeypatch, html, label):
    serve(monkeypatch, html)
    art = "gcr" if html is SECTION else "ghg"
    with pytest.raises(SourceError, match="nothing is returned"):
        await md.get_legislation_provision(art, label)


async def test_wrong_article_page_is_never_returned(monkeypatch):
    serve(monkeypatch, SECTION)          # the page says Criminal Law
    with pytest.raises(SourceError, match="nothing is returned"):
        await md.get_legislation_provision("gcl", "3-202")


@pytest.mark.parametrize("body", ["", "   \n\t ", "<html><body>no box</body></html>"])
async def test_unexpected_page_is_a_source_error(monkeypatch, body):
    serve(monkeypatch, body)
    with pytest.raises(SourceError):
        await md.get_legislation_provision("gcr", "3-202")


async def test_server_error_is_a_source_error(monkeypatch):
    serve(monkeypatch, "boom", status=503)
    with pytest.raises(SourceError):
        await md.get_legislation_provision("gcr", "3-202")


@pytest.mark.parametrize("ident", ["", "criminal law", "gcr/../x", "zz", "3-202", "gcr?x=1"])
async def test_bad_article_ids_make_no_request(monkeypatch, ident):
    seen = serve(monkeypatch, SECTION)
    with pytest.raises(BadRequest):
        await md.get_legislation_provision(ident, "3-202")
    with pytest.raises(BadRequest):
        await md.get_legislation_toc(ident)
    assert seen == []


@pytest.mark.parametrize("label", ["", "3", "3-", "3-202-", "3.202", "abc", "../3-202", "3-202?x=1", "3-202&article=gcl",
                                   "https://example.com/3-202", "3-20222222"])
async def test_bad_section_shapes_make_no_request(monkeypatch, label):
    seen = serve(monkeypatch, SECTION)
    with pytest.raises(BadRequest):
        await md.get_legislation_provision("gcr", label)
    assert seen == []


async def test_constitution_rejects_code_shape(monkeypatch):
    seen = serve(monkeypatch, CONST)
    with pytest.raises(BadRequest):
        await md.get_legislation_provision("c0", "1-101")
    assert seen == []


async def test_toc(monkeypatch):
    seen = serve(monkeypatch, LIST)
    t = await md.get_legislation_toc("gcr")
    assert seen == ["https://mgaleg.maryland.gov/mgawebsite/api/Laws/GetSections?articleCode=gcr&enactments=false"]
    assert t.id == "gcr" and t.title == "Maryland Code, Criminal Law Article"
    assert [e.provision for e in t.entries] == ["1-101", "1-201", "3-101.1", "7-12A-01"]
    assert t.entries[0].title == "§1-101"
    assert "no section titles" in t.note and "Repealed sections are not listed" in t.note


@pytest.mark.parametrize("body", ["", "[]", "not json", '{"a": 1}', '[{"DisplayText":"x-y"}]', '[{"Value":"1"}]'])
async def test_toc_unexpected_payload_is_a_source_error(monkeypatch, body):
    serve(monkeypatch, body)
    with pytest.raises(SourceError, match="nothing is returned"):
        await md.get_legislation_toc("gcr")


async def test_toc_server_error(monkeypatch):
    serve(monkeypatch, "boom", status=500)
    with pytest.raises(SourceError):
        await md.get_legislation_toc("gcr")
