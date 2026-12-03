"""Offline tests for us_law/nebraska.py. Fixtures in tests/fixtures/us_law/ne_*: the saved nebraskalegislature.gov pages
of 2026-12-03 cut down (section 28-303 with its Source list and 5 of its case notes, repealed 28-311.09, the missing-section
page, chapter 28 cut to 8 rows incl. a repealed one, a transferred one, a decimal and a comma number, and the 60-byte
missing-chapter body). No network."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import nebraska as ne

FIX = Path(__file__).parent / "fixtures" / "us_law"
B = "https://nebraskalegislature.gov/laws"


def raw(name):
    return (FIX / name).read_bytes()


ROUTES = {f"{B}/statutes.php?statute=28-303": "ne_sec_28_303.html",
          f"{B}/statutes.php?statute=28-311.09": "ne_sec_28_311_09.html",
          f"{B}/statutes.php?statute=28-9999": "ne_missing_statute.html",
          f"{B}/browse-chapters.php?chapter=28": "ne_chapter_28.html",
          f"{B}/browse-chapters.php?chapter=9999": "ne_missing_chapter.txt"}


def resp(url, status=200, content=b"", ctype="text/html; charset=UTF-8", headers=None):
    return httpx.Response(status, content=content, headers={"content-type": ctype, **(headers or {})},
                          request=httpx.Request("GET", url))


def serve(monkeypatch, override=None):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        assert kw.get("follow_redirects") is False
        if override:
            r = override(url)
            if r is not None:
                return r
        return resp(url, content=raw(ROUTES[url]))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def page(monkeypatch, html: str):
    serve(monkeypatch, lambda u: resp(u, content=html.encode()))


def fixture_text(name):
    return raw(name).decode()


def test_interface():
    assert ne.HOST == "nebraskalegislature.gov" and ne.MIN_INTERVAL == {ne.HOST: 3.0}
    s = ne.SOURCE
    assert s.covers == ("legislation",) and s.official is False and s.auth == "none"
    assert s.commercial_use is None and s.ai_use is None and s.licence.startswith("Not stated")
    assert "Copyright © Nebraska Legislature, all rights reserved." in s.warning
    assert "please refer to the printed version of the appropriate official publication" in s.warning
    assert "The official site of the Nebraska Unicameral Legislature" in s.warning
    assert "updated as of May 27, 2026" in s.warning and "US VPN" in s.warning
    assert "Crawl-delay of 3 seconds" in s.warning and "No sentence granting or forbidding reuse" in s.warning
    assert not hasattr(ne, "search_legislation")
    assert ne._SECTION.fullmatch("28-303") and ne._SECTION.fullmatch("28-3,100") and ne._SECTION.fullmatch("28-105.01")
    assert not ne._SECTION.fullmatch("28-303a") and not ne._SECTION.fullmatch("28")


async def test_provision_text_and_tail_cut(monkeypatch):
    seen = serve(monkeypatch)
    p = await ne.get_legislation_provision("28", "28-303")
    assert seen == [f"{B}/statutes.php?statute=28-303"]
    assert p.provision == "28-303" and p.law_id == "28" and p.law_title == "Nebraska Revised Statutes, Chapter 28"
    assert p.text.startswith("**28-303. Murder in the first degree; penalty.**\n\nA person commits murder in the first "
                             "degree if he or she kills another person (1) purposely")
    assert "pursuant to sections 29-2519 to 29-2524." in p.text
    for gone in ("Laws 1977", "Annotations", "Felony murder", "State v. White", "Referendum"):
        assert gone not in p.text
    assert p.url == f"{B}/statutes.php?statute=28-303" and p.as_of == ""
    assert "Laws 1977, LB 38, § 18;" in p.note and "omitted because of the vote on the referendum" in p.note
    assert "Annotations (case notes, not law) are left out" in p.note
    for phrase in ("please refer to the printed version of the appropriate official publication",
                   "Copyright © Nebraska Legislature, all rights reserved.", "updated as of May 27, 2026", "US VPN",
                   "No sentence granting or forbidding reuse"):
        assert phrase in p.note


async def test_repealed_stub(monkeypatch):
    serve(monkeypatch)
    p = await ne.get_legislation_provision("28", "28-311.09")
    assert p.text == "**28-311.09. Repealed. Laws 2025, LB80, § 52.**"
    assert "\n" not in p.text and p.text.count("Repealed") == 1          # the stub only, no paragraph text
    assert "shows this section as repealed; only the stub it prints is shown" in p.note
    assert "repealed" in p.note and "Annotations" not in p.note


async def test_label_variants_and_subsection(monkeypatch):
    serve(monkeypatch)
    for lab in ("Neb. Rev. Stat. § 28-303", "R.R.S. Neb. 28-303", "§28-303", "section 28-303", "NEB REV STAT 28-303"):
        assert (await ne.get_legislation_provision("Chapter 28", lab)).provision == "28-303"
    p = await ne.get_legislation_provision("28", "28-303(1)(a)")
    assert p.provision == "28-303" and "was not isolated" in p.note


async def test_missing_section_not_found_on_exact_message(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="28-9999"):
        await ne.get_legislation_provision("28", "28-9999")


async def test_missing_section_message_changed_fails_closed(monkeypatch):
    page(monkeypatch, fixture_text("ne_missing_statute.html").replace("Unable to find the statute", "Gone"))
    with pytest.raises(SourceError, match="not in a layout"):
        await ne.get_legislation_provision("28", "28-303")


async def test_heading_number_guard(monkeypatch):
    page(monkeypatch, fixture_text("ne_sec_28_303.html").replace("<h2>28-303.", "<h2>28-304."))
    with pytest.raises(SourceError, match="not in a layout"):
        await ne.get_legislation_provision("28", "28-303")
    page(monkeypatch, fixture_text("ne_sec_28_303.html").replace("Nebraska Revised Statute 28-303", "Nebraska Revised Statute 28-304"))
    with pytest.raises(SourceError, match="not in a layout"):
        await ne.get_legislation_provision("28", "28-303")


@pytest.mark.parametrize("old,new", [
    ('<p class="text-justify">A person', '<table><tr><td>x</td></tr></table><p class="text-justify">A person'),
    ('<h3>Murder in the first degree; penalty.</h3>', '<h4>Murder</h4>'),
    ('<h2>Source</h2>', '<h2>History</h2>'),
    ('<h2>Annotations</h2>', '<h2>Notes</h2>'),
    ('sections <a href="/laws/statutes.php?statute=29-2519">', 'sections <div>x</div><a href="/laws/statutes.php?statute=29-2519">'),
    ('<div class="card-header leg-header">\n\t\t\t\t\tChapter 28', '<div class="card-header leg-header">\n\t\t\t\t\tChapter 29'),
])
async def test_unknown_layout_fails_closed(monkeypatch, old, new):
    html = fixture_text("ne_sec_28_303.html")
    assert old in html
    page(monkeypatch, html.replace(old, new))
    with pytest.raises(SourceError, match="not in a layout"):
        await ne.get_legislation_provision("28", "28-303")


async def test_no_text_and_not_a_stub_fails_closed(monkeypatch):
    html = fixture_text("ne_sec_28_311_09.html").replace("Repealed. Laws 2025, LB80, § 52.", "Something else.")
    page(monkeypatch, html)
    with pytest.raises(SourceError, match="not in a layout"):
        await ne.get_legislation_provision("28", "28-311.09")


async def test_bad_inputs_make_no_request(monkeypatch):
    seen = serve(monkeypatch)
    for ident, prov in (("28", "29-101"), ("28", "28"), ("28", "28-303a"), ("28", "28-101; drop"), ("x", "28-303"),
                        ("028", "28-303"), ("28", "")):
        with pytest.raises(BadRequest):
            await ne.get_legislation_provision(ident, prov)
    assert seen == []


async def test_http_failures(monkeypatch):
    serve(monkeypatch, lambda u: resp(u, status=403))
    with pytest.raises(SourceError, match="HTTP 403"):
        await ne.get_legislation_provision("28", "28-303")
    serve(monkeypatch, lambda u: resp(u, status=404))
    with pytest.raises(SourceError, match="HTTP 404"):               # not treated as "missing": only the known message is
        await ne.get_legislation_provision("28", "28-303")
    serve(monkeypatch, lambda u: resp(u, status=302, headers={"location": "https://nebraskalegislature.gov/"}))
    with pytest.raises(SourceError, match="redirected"):
        await ne.get_legislation_provision("28", "28-303")
    serve(monkeypatch, lambda u: resp(u, status=301, headers={"location": "https://example.org/x"}))
    with pytest.raises(SourceError, match="redirected"):             # redirects are never followed, so no host check
        await ne.get_legislation_provision("28", "28-303")

    async def boom(url, **kw):
        raise httpx.ConnectTimeout("t")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(SourceError, match="US VPN"):
        await ne.get_legislation_provision("28", "28-303")


async def test_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await ne.get_legislation_toc("28")
    assert seen == [f"{B}/browse-chapters.php?chapter=28"]
    assert t.id == "28" and t.title == "Nebraska Revised Statutes, Chapter 28 CRIMES AND PUNISHMENTS"
    assert [e.provision for e in t.entries] == ["28-101", "28-102", "28-105", "28-105.01", "28-303", "28-311.09",
                                                "28-311.12", "28-3,100"]
    by = {e.provision: e.title for e in t.entries}
    assert by["28-303"] == "28-303 Murder in the first degree; penalty."
    assert by["28-311.09"] == "28-311.09 Repealed. Laws 2025, LB80, § 52."
    assert by["28-311.12"] == "28-311.12 Transferred to section 26-124."
    assert "View Statute" not in "".join(by.values())
    assert "one page" in t.note and "8 sections" in t.note and "repealed sections stay" in t.note
    assert "Copyright © Nebraska Legislature" in t.note


async def test_toc_missing_chapter(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="Chapter 9999"):
        await ne.get_legislation_toc("9999")


async def test_toc_missing_chapter_other_text_fails_closed(monkeypatch):
    serve(monkeypatch, lambda u: resp(u, content=b"Something else happened."))
    with pytest.raises(SourceError, match="not in a layout"):
        await ne.get_legislation_toc("28")


@pytest.mark.parametrize("old,new", [
    ("Revised Statutes Chapter 28 -", "Revised Statutes Chapter 29 -"),
    ("<h1>Nebraska Revised Statutes Chapters</h1>", "<h1>Other</h1>"),
    ('statute=28-102"><span class="sr-only">View Statute </span>28-102', 'statute=28-102"><span class="sr-only">View Statute </span>28-103'),
    ('statute=28-102"', 'statute=29-102"'),
    ('statute=28-102"', 'statute=28-102a"'),
])
async def test_toc_unknown_layout_fails_closed(monkeypatch, old, new):
    html = fixture_text("ne_chapter_28.html")
    assert old in html
    page(monkeypatch, html.replace(old, new, 1))
    with pytest.raises(SourceError, match="not in a layout"):
        await ne.get_legislation_toc("28")


async def test_toc_duplicate_row_and_empty_fail_closed(monkeypatch):
    html = fixture_text("ne_chapter_28.html")
    page(monkeypatch, html.replace('statute=28-102"', 'statute=28-101"', 1).replace(
        "28-102</a>", "28-101</a>", 1))
    with pytest.raises(SourceError, match="not in a layout"):
        await ne.get_legislation_toc("28")
    start, end = html.find("<table"), html.find("</table>") + 8
    page(monkeypatch, html[:start] + html[end:])
    with pytest.raises(SourceError, match="not in a layout"):
        await ne.get_legislation_toc("28")


# --------------------------------------------------------------------------- fail-closed additions
SEC = "ne_sec_28_303.html"


async def _fails(monkeypatch, content, what="provision", match="not in a layout"):
    page(monkeypatch, content) if isinstance(content, str) else serve(monkeypatch, lambda u: resp(u, content=content))
    with pytest.raises(SourceError, match=match):
        if what == "provision":
            await ne.get_legislation_provision("28", "28-303")
        else:
            await ne.get_legislation_toc("28")


@pytest.mark.parametrize("old,new", [
    ('<div class="statute">', '<div class="statute">LOOSE'),                       # text before the first element
    ('</h3>', '</h3>STRAY'),                                                        # tail of the catchline
    ('</h2>\n<h3>', '</h2>Z<h3>'),                                                  # tail of the number
    ('<div class="statute_source">', 'late text<div class="statute_source">'),     # tail of the Source block
    ('</p>', '</p>EXTRA LAW', ),                                                    # tail of a paragraph
])
async def test_loose_text_in_statute_div_fails_closed(monkeypatch, old, new):
    html = fixture_text(SEC)
    assert old in html
    await _fails(monkeypatch, html.replace(old, new, 1))


async def test_loose_text_after_last_child_fails_closed(monkeypatch):
    html = fixture_text(SEC)
    i = html.index('<div class="statute_source">')
    j = html.index("</div>", html.index("Annotations", i))
    await _fails(monkeypatch, html[:j + 6] + "TRAILING LAW" + html[j + 6:])


async def test_replacement_char_in_section_fails_closed(monkeypatch):
    html = fixture_text(SEC)
    await _fails(monkeypatch, html.replace("he or she kills", "he or \ufffd she kills"))      # literal U+FFFD
    await _fails(monkeypatch, html.encode().replace(b"he or she kills", b"he or \xff she kills"))   # undecodable byte
    await _fails(monkeypatch, html.replace("Murder in the first degree; penalty.</h3>", "Murder \ufffd</h3>"))


async def test_replacement_char_in_toc_caption_fails_closed(monkeypatch):
    html = fixture_text("ne_chapter_28.html")
    await _fails(monkeypatch, html.replace("Murder in the first degree; penalty.", "Murder \ufffd", 1), "toc")
    await _fails(monkeypatch, html.encode().replace(b"Murder in the first degree; penalty.", b"Murder \xff", 1), "toc")


async def test_truncated_toc_page_fails_closed(monkeypatch):
    html = fixture_text("ne_chapter_28.html")
    cut = html[:html.index("28-303")]                      # connection dropped mid-page
    await _fails(monkeypatch, cut, "toc")
    await _fails(monkeypatch, html.replace("</html>", ""), "toc")
    await _fails(monkeypatch, html.replace("Copyright \u00a9 Nebraska Legislature", "x"), "toc")


async def test_toc_note_says_rows_missing_from_whole_page_are_undetectable(monkeypatch):
    serve(monkeypatch)
    t = await ne.get_legislation_toc("28")
    assert "no section count" in t.note and "cannot be detected" in t.note


@pytest.mark.parametrize("old,new", [
    ('<ul class="fa-ul">', '<ol>'),                                                 # Source block not a list
    ('<h2>Source</h2>\n<ul class="fa-ul">', '<h2>Source</h2>\n<p>Laws 1977</p><ul class="fa-ul">'),
    ('<h2>Source</h2>', '<h2>Source</h2><ul><li>x</li></ul>'),                      # two lists
])
async def test_source_block_not_a_single_ul_fails_closed(monkeypatch, old, new):
    html = fixture_text(SEC)
    assert old in html
    html = html.replace(old, new, 1)
    if old == '<ul class="fa-ul">':
        html = html.replace("</ul>", "</ol>", 1)
    await _fails(monkeypatch, html)


@pytest.mark.parametrize("tag", ["sup", "sub"])
async def test_sup_sub_in_text_fails_closed(monkeypatch, tag):
    await _fails(monkeypatch, fixture_text(SEC).replace("(1) purposely", f"(1) <{tag}>x</{tag}>purposely", 1))
