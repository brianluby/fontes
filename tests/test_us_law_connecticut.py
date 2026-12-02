"""Offline tests for us_law/connecticut.py. The pages are small trimmed copies of the saved pages from
https://www.cga.ct.gov/current/pub/ (titles.htm, title_52.htm, chap_925.htm; 2026-12-02): tests/fixtures/us_law/ct_*.html."""
import re
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http, us_cite
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import connecticut as ct

FIX = Path(__file__).parent / "fixtures" / "us_law"
TITLES = (FIX / "ct_titles.html").read_text()
TITLE52 = (FIX / "ct_title_52.html").read_text()
CHAP925 = (FIX / "ct_chap_925.html").read_text()
B = "https://www.cga.ct.gov/current/pub/"


def serve(monkeypatch, pages=None, status=None):
    seen = []
    ct._CACHE.clear()
    ct._CHAPTERS.clear()
    pages = {"titles.htm": TITLES, "title_52.htm": TITLE52, "chap_925.htm": CHAP925, **(pages or {})}

    async def fake(url, **kw):
        seen.append(url)
        req = httpx.Request("GET", url)
        name = url.rsplit("/", 1)[1]
        if status and name in status:
            return httpx.Response(status[name], text="<html><body>x</body></html>", request=req)
        if name in pages:
            return httpx.Response(200, text=pages[name], request=req)
        return httpx.Response(404, text="<html><body>Not found</body></html>", request=req)
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert ct.HOST == "www.cga.ct.gov" and ct.MIN_INTERVAL == {ct.HOST: _http.DEFAULT_INTERVAL}
    s = ct.SOURCE
    assert s.covers == ("legislation",) and s.commercial_use is None and s.ai_use is None and s.auth == "none"
    assert s.licence.startswith("Not stated") and s.official is True
    assert "could not be read" in s.warning and "/asp/menu/" in s.warning and "robots.txt" in s.warning
    assert not hasattr(ct, "search_legislation")


def test_section_order():
    k = ct._key
    order = ["52-1", "52-45", "52-45a", "52-45b", "52-45z", "52-45aa", "52-46", "52-278n", "52-571z", "52-571aa"]
    assert sorted(order, key=k, reverse=True)[::-1] == order
    assert k("53a-54a") > k("53a-54") and k("52-9") < k("52-10") and k("4a-1") > k("4-999")


async def test_provision_by_title(monkeypatch):
    seen = serve(monkeypatch)
    p = await ct.get_legislation_provision("52", "52-555a")
    assert seen == [B + "titles.htm", B + "title_52.htm", B + "chap_925.htm"]
    assert p.provision == "52-555a" and p.law_id == "52"
    assert p.url == B + "chap_925.htm#sec_52-555a"
    assert p.law_title == ("Connecticut General Statutes, Title 52 - Civil Actions, Chapter 925 - "
                           "STATUTORY RIGHTS OF ACTION AND DEFENSES")
    assert p.text.startswith("**Sec. 52-555a. Actions for loss of consortium re death of spouse independent for "
                             "determination of damages.**\n\nAny claim or cause of action for loss of consortium")
    for gone in ("P.A. 89-148", "History", "Cited. 226", "Return to"):
        assert gone not in p.text
    assert "Revised to January 1, 2025" in p.note and "2026 Supplement, revised to January 1, 2026" in p.note
    assert "could not" not in p.note and "not read" in p.note and "robots.txt disallows" in p.note
    assert "does not say whether this text is official" in p.note


async def test_second_lookup_uses_the_kept_pages(monkeypatch):
    seen = serve(monkeypatch)
    await ct.get_legislation_provision("52", "52-555a")
    n = len(seen)
    p = await ct.get_legislation_provision("52", "52-557d")
    assert len(seen) == n and p.text.startswith("**Sec. 52-557d. Defense of charitable immunity abolished.**")
    assert "The common law defense of charitable immunity is abolished" in p.text and "52-557a" not in p.text


async def test_wrong_section_is_never_returned(monkeypatch):
    serve(monkeypatch)
    p = await ct.get_legislation_provision("52", "52-557a")
    assert p.provision == "52-557a" and "social invitee" in p.text and "charitable" not in p.text
    for missing in ("52-557", "52-557b"):             # a prefix of a real number, and a gap, are not 52-557a
        with pytest.raises(NotFound):
            await ct.get_legislation_provision("52", missing)


async def test_italic_letter_and_paragraphs(monkeypatch):
    serve(monkeypatch)
    p = await ct.get_legislation_provision("52", "52-557L")
    assert p.provision == "52-557l" and p.text.startswith("**Sec. 52-557l. Immunity from liability")
    assert "\n\n(b) Notwithstanding" in p.text and "\n\n(c) Notwithstanding" in p.text and "52-557 l" not in p.text


async def test_repealed_transferred_reserved(monkeypatch):
    serve(monkeypatch)
    p = await ct.get_legislation_provision("52", "52-561")
    assert p.text == "**Sec. 52-561. Trespass to lands without color of right.**\n\nSection 52-561 is repealed."
    p = await ct.get_legislation_provision("52", "52-563a")
    assert p.text == "**Sec. 52-563a.**\n\nTransferred to Chapter 827, Sec. 47-121."
    p = await ct.get_legislation_provision("52", "52-571")
    assert p.text.endswith("Transferred to Sec. 52-571aa.")
    with pytest.raises(NotFound, match="Secs. 52-571o to 52-571z. Reserved for future use."):
        await ct.get_legislation_provision("52", "52-571p")


async def test_missing_section(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound, match="not in chapter 925"):
        await ct.get_legislation_provision("52", "52-556")
    n = len(seen)
    with pytest.raises(NotFound, match="no chapter of title 52"):    # between 52-72 and 52-278a: no chapter holds it
        await ct.get_legislation_provision("52", "52-100")
    assert len(seen) == n


async def test_title_without_sections_and_unknown_title(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound, match="Reserved for future use|Chapters 24 to 25"):
        await ct.get_legislation_provision("2a", "2a-1")
    with pytest.raises(NotFound, match="Repealed"):
        await ct.get_legislation_provision("4c", "4c-1")
    with pytest.raises(NotFound, match="not in the list of titles"):
        await ct.get_legislation_provision("99", "99-1")
    assert seen == [B + "titles.htm"]


async def test_chapter_id(monkeypatch):
    seen = serve(monkeypatch)
    p = await ct.get_legislation_provision("chapter 925", "Conn. Gen. Stat. Ann. § 52-557d(a)")
    assert seen == [B + "chap_925.htm"] and p.law_id == "chapter 925" and p.provision == "52-557d"
    assert p.law_title == "Connecticut General Statutes, Chapter 925 - STATUTORY RIGHTS OF ACTION AND DEFENSES"
    assert "(a), was not isolated" in p.note and "Revised to" not in p.note
    with pytest.raises(NotFound, match="not in chapter 925"):
        await ct.get_legislation_provision("chapter 925", "52-999")


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    for args in (("52", "52"), ("52", "42a-2-201"), ("52", "53a-54a"), ("title 52", "abc"), ("", "52-555a"),
                 ("chapter x1!", "52-555a"), ("42a-2", "52-555a")):
        with pytest.raises(BadRequest):
            await ct.get_legislation_provision(*args)
    with pytest.raises(BadRequest, match="title 53a, not title 52"):
        await ct.get_legislation_provision("52", "53a-54a")


async def test_toc_chapter(monkeypatch):
    serve(monkeypatch)
    t = await ct.get_legislation_toc("chapter 925")
    assert t.id == "chapter 925" and t.url == B + "chap_925.htm"
    assert t.title == "Connecticut General Statutes, Chapter 925 - STATUTORY RIGHTS OF ACTION AND DEFENSES"
    assert [e.provision for e in t.entries] == ["52-555a", "52-557a", "52-557d", "52-557l", "52-561", "52-563a",
                                                "52-571", ""]
    assert t.entries[0].title.startswith("Sec. 52-555a. Actions for loss of consortium")
    assert t.entries[3].title.startswith("Sec. 52-557l. Immunity")
    assert t.entries[5].title == "Sec. 52-563a. Transferred to Chapter 827, Sec. 47-121."
    assert t.entries[7].title == "Secs. 52-571o to 52-571z. Reserved for future use."
    assert "2026 Supplement" in t.note


async def test_toc_title(monkeypatch):
    serve(monkeypatch)
    t = await ct.get_legislation_toc("Title 52")
    assert t.id == "52" and t.title == "Connecticut General Statutes, Title 52 - Civil Actions"
    names = [e.title for e in t.entries]
    assert names[0] == "Chapter 895 Civil Jurisdiction (Secs. 52-1 to 52-45)"
    assert "Chapter 925 Statutory Rights of Action and Defenses (Secs. 52-555 to 52-572x)" in names
    assert all(e.provision == "" for e in t.entries) and "chapter 952" in t.note


# ----------------------------------------------------------------------------- fail closed
def edit(old, new, count=1):
    assert old in CHAP925
    return CHAP925.replace(old, new, count)


@pytest.mark.parametrize("name,page", [
    ("other chapter number", CHAP925.replace("CHAPTER 925*", "CHAPTER 926*")),
    ("no chapter heading", CHAP925.replace('class="chap-no"', 'class="x"')),
    ("contents list lacks a section", edit('<p class="toc_catchln"><a href="#sec_52-557a">', '<p class="x"><a href="#sec_52-557a">')),
    ("heading number is not the anchor", edit('id="sec_52-557d"', 'id="sec_52-557e"')),
    ("unknown paragraph class in a section", edit('<p class="source-first">(1963, P.A. 575.)', '<p class="weird">(1963, P.A. 575.)')),
    ("source line that is not one", edit('(1963, P.A. 575.)', 'Some text of the law.')),
    ("history line that is not one", edit('<p class="history-first">History:', '<p class="history-first">Text:')),
    ("body text after the history", edit('<p class="source-first">(1963, P.A. 575.)</p>',
                                         '<p class="source-first">(1963, P.A. 575.)</p>\n<p>More text of the law.</p>')),
    ("text between two sections", edit('<p><span class="catchln" id="sec_52-557d">',
                                       '<p>Loose paragraph.</p>\n<p><span class="catchln" id="sec_52-557d">')),
    ("two classes on a tail paragraph", edit('<p class="source-first">(1963, P.A. 575.)', '<p class="source-first Text-left">(1963, P.A. 575.)')),
    ("no sections", re.sub(r'<p><span class="catchln".*', "", CHAP925, flags=re.S)),
])
async def test_unknown_layout_fails_closed(monkeypatch, name, page):
    serve(monkeypatch, {"chap_925.htm": page})
    with pytest.raises(SourceError, match="layout this adapter knows"):
        await ct.get_legislation_provision("52", "52-557a")
        await ct.get_legislation_provision("52", "52-557d")


async def test_section_shown_twice_is_not_guessed(monkeypatch):
    page = edit('<p class="toc_catchln"><a href="#sec_52-557d">',
                '<p class="toc_catchln"><a href="#sec_52-557a">Sec. 52-557a.</a></p>\n<p class="toc_catchln"><a href="#sec_52-557d">')
    page = page.replace('<p><span class="catchln" id="sec_52-557d">',
                        '<p><span class="catchln" id="sec_52-557a">Sec. 52-557a. Again.</span> Other text.</p>\n'
                        '<p><span class="catchln" id="sec_52-557d">')
    serve(monkeypatch, {"chap_925.htm": page})
    with pytest.raises(SourceError, match="more than once"):
        await ct.get_legislation_provision("52", "52-557a")
    assert (await ct.get_legislation_provision("52", "52-557d")).provision == "52-557d"


async def test_page_that_is_not_the_asked_title(monkeypatch):
    serve(monkeypatch, {"title_52.htm": TITLE52.replace("TITLE 52*", "TITLE 53*")})
    with pytest.raises(SourceError, match="layout this adapter knows"):
        await ct.get_legislation_provision("52", "52-555a")
    serve(monkeypatch, {"title_52.htm": TITLE52.replace("Secs. 52-555 to 52-572x", "Secs. 53-1 to 52-572x")})
    with pytest.raises(SourceError, match="layout this adapter knows"):
        await ct.get_legislation_provision("52", "52-555a")
    serve(monkeypatch, {"title_52.htm": TITLE52.replace("Secs. 52-555 to 52-572x", "Repealed")})
    with pytest.raises(SourceError, match="no section range"):
        await ct.get_legislation_provision("52", "52-300")
    serve(monkeypatch, {"title_52.htm": TITLE52.replace("Secs. 52-1 to 52-45", "Secs. 52-1 to 52-600")})
    with pytest.raises(SourceError, match="more than one chapter"):
        await ct.get_legislation_provision("52", "52-555a")


async def test_titles_page_unknown(monkeypatch):
    serve(monkeypatch, {"titles.htm": "<html><body><p>nothing</p></body></html>"})
    with pytest.raises(SourceError, match="layout this adapter knows"):
        await ct.get_legislation_toc("52")
    serve(monkeypatch, {"titles.htm": TITLES.replace('href="title_52.htm"', 'href="title_052.htm"')})
    with pytest.raises(SourceError, match="layout this adapter knows"):
        await ct.get_legislation_toc("52")


async def test_http_errors(monkeypatch):
    serve(monkeypatch, status={"chap_925.htm": 500})
    with pytest.raises(SourceError, match="HTTP 500"):
        await ct.get_legislation_provision("52", "52-555a")
    serve(monkeypatch)
    with pytest.raises(NotFound, match="HTTP 404"):
        await ct.get_legislation_toc("chapter 999")
    serve(monkeypatch, {"chap_925.htm": "<html><body><h1>Error</h1></body></html>"})
    with pytest.raises(SourceError):                  # a 200 page that is no chapter
        await ct.get_legislation_toc("chapter 925")


async def test_form_table_in_a_section_is_kept(monkeypatch):
    page = edit('<p class="source-first">(1963, P.A. 575.)</p>',
                '<table class="center"><tr><td>STATE OF</td><td rowspan="2">}</td><td>AFFIDAVIT OF SERVICE<br/>BY MAIL</td></tr>'
                '<tr><td>COUNTY OF</td></tr></table>\n<p class="Text-left">....</p>\n'
                '<p class="source-first">(1963, P.A. 575.)</p>')
    serve(monkeypatch, {"chap_925.htm": page})
    p = await ct.get_legislation_provision("52", "52-557a")
    assert p.text.endswith("\n\nSTATE OF AFFIDAVIT OF SERVICE BY MAIL\n\nCOUNTY OF\n\n....")


# ----------------------------------------------------------------------------- citations (offline)
@pytest.mark.parametrize("cite", ["Conn. Gen. Stat. § 53a-54a", "Conn. Gen. Stat. Ann. § 53a-54a"])
def test_cite_parse(cite):
    assert us_cite.parse(cite) == ("connecticut", [], [], "53a-54a")


def _padded_chapter(n: str):
    """CHAP925 re-headed as chapter n, served only under the name the site uses (three digits)."""
    return CHAP925.replace("CHAPTER 925*", f"CHAPTER {n}*")


@pytest.mark.parametrize("n, name", [("54", "chap_054.htm"), ("14", "chap_014.htm"), ("5", "chap_005.htm"),
                                     ("925", "chap_925.htm")])
async def test_bare_chapter_reads_the_padded_file_name(monkeypatch, n, name):
    page = CHAP925 if n == "925" else _padded_chapter(n)
    seen = serve(monkeypatch, {name: page})
    p = await ct.get_legislation_provision(f"chapter {n}", "52-555a")
    assert seen == [B + name] and p.url == B + name + "#sec_52-555a" and p.law_id == f"chapter {n}"
    seen.clear(); ct._CHAPTERS.clear()
    t = await ct.get_legislation_toc(f"chapter {n}")
    assert seen == [B + name] and t.url == B + name and t.id == f"chapter {n}"


async def test_unpadded_name_is_not_requested_and_a_real_404_stays_not_found(monkeypatch):
    seen = serve(monkeypatch, {"chap_054.htm": _padded_chapter("54")})
    with pytest.raises(NotFound, match="HTTP 404"):
        await ct.get_legislation_provision("chapter 53", "52-555a")
    assert seen == [B + "chap_053.htm"]
    serve(monkeypatch, status={"chap_054.htm": 500})
    with pytest.raises(SourceError) as ei:
        await ct.get_legislation_toc("chapter 54")
    assert not isinstance(ei.value, NotFound)


async def test_chapter_file_name_comes_from_a_cached_title_page(monkeypatch):
    # the title page links the chapter under a name the padding rule would not give: the link wins
    page = TITLE52.replace("chap_925.htm", "chap_0925.htm")
    seen = serve(monkeypatch, {"title_52.htm": page, "chap_0925.htm": CHAP925})
    await ct.get_legislation_provision("52", "52-555a")
    seen.clear(); ct._CHAPTERS.clear()
    t = await ct.get_legislation_toc("chapter 925")
    assert seen == [B + "chap_0925.htm"] and t.url == B + "chap_0925.htm"


# ----------------------------------------------------------------------------- "Secs. X and Y" entries (saved ch. 952 / 54)
CHAP952 = (FIX / "ct_chap_952_and.html").read_text()


async def test_and_entries_are_listed_and_never_a_single_section(monkeypatch):
    serve(monkeypatch, {"chap_952.htm": CHAP952})
    t = await ct.get_legislation_toc("chapter 952")
    assert [e.provision for e in t.entries] == ["53a-52", "", "53a-54a", "", ""]
    assert t.entries[1].title.startswith("Secs. 53a-53 and 53a-54. Homicide defined.")
    assert t.entries[1].title.endswith("are repealed.")
    assert t.entries[3].title == "Secs. 53a-110b and 53a-110c. Transferred to Part XXI, Secs. 53a-223 and 53a-223a."
    assert t.entries[4].title == "Secs. 53a-181g and 53a-181h. Reserved for future use."
    p = await ct.get_legislation_provision("chapter 952", "53a-54a")      # the neighbour is still its own section
    assert p.provision == "53a-54a" and p.text.startswith("**Sec. 53a-54a. Murder.**") and "repealed" not in p.text


@pytest.mark.parametrize("num,stated", [("53a-53", "Secs. 53a-53 and 53a-54."), ("53a-54", "Secs. 53a-53 and 53a-54."),
                                        ("53a-110c", "Secs. 53a-110b and 53a-110c."),
                                        ("53a-181g", "Secs. 53a-181g and 53a-181h.")])
async def test_section_stated_by_an_and_entry_is_not_a_section(monkeypatch, num, stated):
    serve(monkeypatch, {"chap_952.htm": CHAP952})
    with pytest.raises(NotFound, match="is not a section") as e:
        await ct.get_legislation_provision("chapter 952", num)
    assert stated in str(e.value)


async def test_and_entry_does_not_cover_the_numbers_between(monkeypatch):
    serve(monkeypatch, {"chap_952.htm": CHAP952})
    with pytest.raises(NotFound, match="not in chapter 952"):             # 53a-53a sorts between the two, not stated
        await ct.get_legislation_provision("chapter 952", "53a-53a")


@pytest.mark.parametrize("ident", ["secs_53a-53_or_53a-54", "secs_53a-53_and_53a-54_and_53a-55", "secs_53a-53_and_",
                                   "secs_53a-54_and_53a-53"])
async def test_other_note_ids_fail_closed(monkeypatch, ident):
    page = CHAP952.replace("secs_53a-53_and_53a-54", ident)
    serve(monkeypatch, {"chap_952.htm": page})
    with pytest.raises(SourceError, match="layout this adapter knows"):
        await ct.get_legislation_toc("chapter 952")


async def test_and_heading_must_name_the_id_numbers(monkeypatch):
    page = CHAP952.replace('id="secs_53a-53_and_53a-54">Secs. 53a-53 and 53a-54.', 'id="secs_53a-53_and_53a-54">Secs. 53a-53 and 53a-55.')
    serve(monkeypatch, {"chap_952.htm": page})
    with pytest.raises(SourceError, match="layout this adapter knows"):
        await ct.get_legislation_toc("chapter 952")


async def test_part_heading_and_its_notes_between_sections(monkeypatch):
    serve(monkeypatch, {"chap_952.htm": CHAP952})
    t = await ct.get_legislation_toc("chapter 952")
    assert len(t.entries) == 5 and "207 C. 152" not in " ".join(e.title for e in t.entries)
    with pytest.raises(NotFound, match="is not a section"):
        await ct.get_legislation_provision("chapter 952", "53a-110b")


@pytest.mark.parametrize("old,new", [
    ('<h3 class="part-no">PART II*</h3>', '<h3 class="other">PART II*</h3>'),
    ('<h3 class="part-no">PART II*</h3>\n<h3 class="part-name">SENTENCES AND SENTENCING PROCEDURE</h3>\n', ""),
    ('<p class="front-note">Cited. 34 CA 1; 39 CA 722.</p>', '<p class="weird">Cited. 34 CA 1.</p>'),
])
async def test_part_notes_only_after_a_part_heading(monkeypatch, old, new):
    assert old in CHAP952
    serve(monkeypatch, {"chap_952.htm": CHAP952.replace(old, new, 1)})
    with pytest.raises(SourceError, match="layout this adapter knows"):
        await ct.get_legislation_toc("chapter 952")
