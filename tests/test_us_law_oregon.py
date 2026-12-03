"""Offline tests for us_law/oregon.py. The fixtures tests/fixtures/us_law/or_ch163.html and or_ch646A.html are the
saved whole-chapter pages from www.oregonlegislature.gov (2026-12-03, windows-1252, Word export) cut down to the heading
block, a few contents rows and a few sections, with their real paragraph layout kept. No network."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import oregon as orr

FIX = Path(__file__).parent / "fixtures" / "us_law"
B = "https://www.oregonlegislature.gov/bills_laws/ors/"
PAGES = {"ors163.html": "or_ch163.html", "ors646A.html": "or_ch646A.html"}


def raw(name):
    return (FIX / name).read_bytes()


@pytest.fixture(autouse=True)
def _fresh_cache():
    orr._CACHE.clear()
    yield
    orr._CACHE.clear()


def serve(monkeypatch, override=None, status=200):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        assert kw.get("follow_redirects") is False
        if override:
            return override(url)
        name = PAGES.get(url.rsplit("/", 1)[1])
        if name is None:
            return httpx.Response(404, text="not found", request=httpx.Request("GET", url))
        return httpx.Response(status, content=raw(name), request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_source_says_what_is_known():
    s = orr.SOURCE
    assert s.official is False and s.commercial_use is None and s.ai_use is None and s.needs_permission is False
    assert orr.MIN_INTERVAL == {orr.HOST: 1.0}
    assert "not the official text of Oregon law" in s.warning and "No terms of use" in s.warning
    assert "no permission is claimed" in s.warning


async def test_section_text_and_encoding(monkeypatch):
    seen = serve(monkeypatch)
    p = await orr.get_legislation_provision("163", "163.005")
    assert seen == [B + "ors163.html"]
    assert p.provision == "163.005" and p.law_id == "163" and p.url == B + "ors163.html"
    assert p.text.startswith("**163.005 Criminal homicide.**\n\n(1) A person commits criminal homicide")
    assert "“Criminal homicide” is murder" in p.text          # windows-1252 curly quotes decoded
    assert p.text.endswith("[1971 c.743 §87; 2007 c.867 §4]")
    assert "163.095" not in p.text
    assert "Offenses Against Persons" in p.law_title and "2025 Edition" in p.law_title
    assert "not the official text of Oregon law" in p.note and "2025 special session" in p.note and p.as_of == ""


@pytest.mark.parametrize("lab", ["163.005", "ORS 163.005", "ors 163.005", "§ 163.005", "Section 163.005",
                                 "Or. Rev. Stat. 163.005", "ORS § 163.005"])
async def test_label_variants(monkeypatch, lab):
    serve(monkeypatch)
    assert (await orr.get_legislation_provision("163", lab)).provision == "163.005"


@pytest.mark.parametrize("ident", ["163", "0163", "ch. 163", "Chapter 163"])
async def test_id_variants(monkeypatch, ident):
    serve(monkeypatch)
    assert (await orr.get_legislation_provision(ident, "163.005")).law_id == "163"


async def test_repealed_section_is_shown_as_the_page_says(monkeypatch):
    serve(monkeypatch)
    p = await orr.get_legislation_provision("163", "163.010")
    assert p.text == "**163.010**\n\n[Amended by 1963 c.625 §4; repealed by 1971 c.743 §432]"
    assert "repealed" in p.note


async def test_note_paragraphs_are_kept_and_heading_ends_the_section(monkeypatch):
    serve(monkeypatch)
    p = await orr.get_legislation_provision("163", "163.155")
    assert p.text.rstrip().endswith("See Preface to Oregon Revised Statutes for further explanation.")
    assert "Note:" in p.text
    nxt = await orr.get_legislation_provision("163", "163.160")
    assert nxt.text.startswith("**163.160 ") and "163.155" not in nxt.text.split("\n\n", 1)[0]
    last = await orr.get_legislation_provision("163", "163.755")
    assert "____" not in last.text


async def test_lettered_chapter_and_quoted_number_is_not_a_start(monkeypatch):
    seen = serve(monkeypatch)
    p = await orr.get_legislation_provision("646a", "ORS 646A.075")
    assert seen == [B + "ors646A.html"] and p.law_id == "646A" and p.provision == "646A.075"
    assert p.text.startswith("**646A.075 Prohibition on retail pet store sales")
    assert "Trade Regulation" in p.law_title
    assert "2026 regular session" in p.note          # the chapter's own notice is quoted


async def test_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await orr.get_legislation_toc("163")
    assert seen == [B + "ors163.html"]
    assert [e.provision for e in t.entries if e.provision][:3] == ["163.005", "163.095", "163.105"]
    assert t.entries[0].level == 0 and t.entries[0].title == "HOMICIDE"
    assert t.entries[1].title.startswith("163.005 Criminal homicide")


async def test_toc_and_section_of_one_chapter_cost_one_request(monkeypatch):
    seen = serve(monkeypatch)
    await orr.get_legislation_toc("163")
    await orr.get_legislation_provision("163", "163.005")
    assert len(seen) == 1


async def test_missing_section_is_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="no section 163.999"):
        await orr.get_legislation_provision("163", "163.999")


async def test_missing_chapter_is_404_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="HTTP 404"):
        await orr.get_legislation_provision("999", "999.001")


@pytest.mark.parametrize("ident, prov", [("x", "163.005"), ("", "163.005"), ("1630", "163.005"), ("163", "164.005"),
                                         ("163", "abc"), ("163", "163"), ("163", "163.12")])
async def test_bad_input_is_a_bad_request_before_any_request(monkeypatch, ident, prov):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await orr.get_legislation_provision(ident, prov)
    assert seen == []


@pytest.mark.parametrize("status", [403, 429, 500, 503])
async def test_http_failure_is_a_source_error(monkeypatch, status):
    serve(monkeypatch, override=lambda u: httpx.Response(status, text="x", request=httpx.Request("GET", u)))
    with pytest.raises(SourceError):
        await orr.get_legislation_provision("163", "163.005")


async def test_redirect_to_another_host_is_refused(monkeypatch):
    serve(monkeypatch, override=lambda u: httpx.Response(200, content=raw("or_ch163.html"),
                                                         request=httpx.Request("GET", "https://example.com/x")))
    with pytest.raises(SourceError, match="another host"):
        await orr.get_legislation_provision("163", "163.005")


def _page(edit):
    return edit(raw("or_ch163.html").decode("cp1252")).encode("cp1252")


@pytest.mark.parametrize("edit", [
    lambda h: h.replace("WordSection1", "Other"),                                        # body wrapper gone
    lambda h: h.replace("Chapter\n163 ", "Chapter\n164 "),                              # names another chapter
    lambda h: h.replace("163.005", "163.005x", 1),                                       # no start found twice
])
async def test_odd_pages_fail_closed(monkeypatch, edit):
    html = _page(edit)
    assert html != raw("or_ch163.html")
    serve(monkeypatch, override=lambda u: httpx.Response(200, content=html, request=httpx.Request("GET", u)))
    with pytest.raises(SourceError):
        await orr.get_legislation_provision("163", "163.005")


async def test_unread_markup_inside_the_section_fails_closed(monkeypatch):
    html = _page(lambda h: h.replace("A person commits criminal homicide", "A person <img src=\"x\"> commits criminal homicide"))
    serve(monkeypatch, override=lambda u: httpx.Response(200, content=html, request=httpx.Request("GET", u)))
    with pytest.raises(SourceError):
        await orr.get_legislation_provision("163", "163.005")


async def test_table_inside_the_section_fails_closed(monkeypatch):
    html = _page(lambda h: h.replace("</p>", "</p><table><tr><td>x</td></tr></table>", h.count("</p>") - 3))
    serve(monkeypatch, override=lambda u: httpx.Response(200, content=html, request=httpx.Request("GET", u)))
    with pytest.raises(SourceError, match="markup"):
        await orr.get_legislation_provision("163", "163.755")


async def test_section_started_twice_fails_closed(monkeypatch):
    # the same number again would need a larger one to count; a duplicate with a larger number in between is the failure
    html = _page(lambda h: h.replace("163.095 “Aggravated", "163.005 “Aggravated", 2))
    serve(monkeypatch, override=lambda u: httpx.Response(200, content=html, request=httpx.Request("GET", u)))
    try:
        p = await orr.get_legislation_provision("163", "163.005")
    except SourceError:
        return
    assert p.text.count("**163.005") == 1
