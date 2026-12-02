"""Offline tests for us_law/iowa.py. The PDF text is the one-word-per-line text _http.pdf_text gave for the saved
sections 1.1 and 2.4 and chapter 6 (2026-12-02; patched in, no PDF is read here); the index and section-list pages are
small stand-ins in the shape of the Iowa Legislature's pages."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import iowa

HEAD11 = "1 S O VEREIGNTY AND JURISDICTION OF THE ST A TE, §1.1"
FOOT11 = "W ed Dec 10 21:39:07 2025 Iowa Code 2026, Section 1.1 (17, 0)"
P11 = (f"{HEAD11} 1.1 State boundaries. The boundaries of the state are as defined in the preamble of the Constitution "
       "of the State of Iowa. [C51, §1; R60, §1; C73, §1; C97, §1; C24, 27, 31, 35, 39, § 1; C46, 50, 54, 58, 62, 66, "
       f"71, 73, 75, 77, 79, 81, §1.1 ] 2009 Acts, ch 41, §1 Referred to in §1.2 {FOOT11}")
P24 = ("1 GENERAL A SSEMBL Y , §2.4 2.4 Certificates of election. The selected secretary and clerk shall receive and "
       "file the certificates. [C51, §6; R60, §15; C46, 50, 54, §2.3; C71, 73, §2.4 ] "
       "W ed Dec 10 21:39:55 2025 Iowa Code 2026, Section 2.4 (22, 0)")
# a two-page section with a bracket inside the body and no abbreviation trouble in the caption
LONG1 = ("1 SAMPLE CHAPTER , §9.5 9.5 Dept. of sample duties. First page words [sic] continue here. "
         "W ed Dec 10 21:40:00 2025 Iowa Code 2026, Section 9.5 (1, 0)")
LONG2 = ("2 SAMPLE CHAPTER , §9.5 Second page words. [C2001, §9.5; 2020 Acts, ch 5, §1 ] "
         "W ed Dec 10 21:40:00 2025 Iowa Code 2026, Section 9.5 (2, 0)")

INDEX = '<html><body><section><h2>Iowa Code - 2026</h2><p>Titles</p></section></body></html>'


def sections(ch, name, rows, year="2026"):
    trs = "".join(f'<tr><td>&#167;{n}{" - " + c if c is not None else ""}</td><td><a href="/docs/code/{year}/{n}.pdf">PDF</a></td>'
                  f'<td><a href="/docs/code/{year}/{n}.rtf">RTF</a></td></tr>' for n, c in rows)
    return (f'<html><body><section><h2>Iowa Code - 2026</h2><div class="divideVert">Title I - SAMPLE | <a href="/x">Back</a></div>'
            f'<div>Chapter {ch} - {name} <a href="/docs/code/{year}/{ch}.pdf">pdf</a> | <a href="/y">Back</a></div>'
            f'<table id="iacList"><thead><tr><th>Code Section</th></tr></thead><tbody>{trs}</tbody></table></section></body></html>')


def serve(monkeypatch, pdfs=None, pages=None, texts=None):
    """pdfs: section -> text (served as a PDF whose pdf_text is that text, words one per line); pages: url tail -> html."""
    seen = []
    iowa._CACHE.clear()
    pdfs, pages = pdfs or {}, pages or {}

    async def fake(url, **kw):
        seen.append(url)
        req = httpx.Request("GET", url)
        if url.endswith("/law/iowaCode"):
            return httpx.Response(200, text=INDEX, request=req)
        if "/docs/code/2026/" in url:
            key = url.rsplit("/", 1)[1][:-4]
            if key in pdfs:
                return httpx.Response(200, content=b"%PDF-1.7 " + key.encode(), request=req,
                                      headers={"content-type": "application/pdf"})
            return httpx.Response(404, text="<html><body>We're sorry but the document you requested could not be found</body></html>",
                                  request=req, headers={"content-type": "text/html"})
        for tail, body in pages.items():
            if url.endswith(tail):
                return httpx.Response(200, text=body, request=req)
        return httpx.Response(404, text="nope", request=req)

    def fake_pdf(data: bytes) -> str:
        return pdfs[data.decode().split(" ", 1)[1]]
    monkeypatch.setattr(_http, "get", fake)
    monkeypatch.setattr(_http, "pdf_text", fake_pdf)
    return seen


def words(*pages):
    return "\n\n".join("\n".join(p.split()) for p in pages)


def test_interface():
    assert iowa.HOST == "www.legis.iowa.gov" and iowa.MIN_INTERVAL == {iowa.HOST: _http.DEFAULT_INTERVAL}
    s = iowa.SOURCE
    assert s.covers == ("legislation",) and s.commercial_use is None and s.ai_use is None and s.auth == "none"
    assert "Not stated" in s.licence and s.terms_url.endswith("/law/disclaimer")
    assert not hasattr(iowa, "search_legislation")


async def test_provision_heading_text_history_cut(monkeypatch):
    seen = serve(monkeypatch, {"1.1": words(P11)})
    p = await iowa.get_legislation_provision("1", "1.1")
    assert p.provision == "1.1" and p.law_id == "1" and p.url == "https://www.legis.iowa.gov/docs/code/2026/1.1.pdf"
    assert p.text == ("**1.1 State boundaries.**\n\nThe boundaries of the state are as defined in the preamble of the "
                      "Constitution of the State of Iowa.")
    for gone in ("C51", "Acts", "Referred", "Iowa Code 2026", "VEREIGNTY", "Dec 10"):
        assert gone not in p.text
    assert "Iowa Code, 2026 edition, from the Iowa Legislature website" in p.note
    assert "official editions" in p.note and "unofficial editions" in p.note
    assert "/law/officialAndUnofficialEditions" in p.note and "designated as official by the Legislative Services Agency" in p.note
    assert "stray space after a capital letter" in p.note and "W hen" in p.note
    assert "no reuse terms" in p.note and "history bracket" in p.note
    assert seen == ["https://www.legis.iowa.gov/law/iowaCode", p.url]


async def test_year_is_read_once(monkeypatch):
    seen = serve(monkeypatch, {"1.1": words(P11), "2.4": words(P24)})
    await iowa.get_legislation_provision("1", "1.1")
    p = await iowa.get_legislation_provision("2", "Iowa Code § 2.4(1)")
    assert p.text.startswith("**2.4 Certificates of election.**") and p.provision == "2.4"
    assert sum(u.endswith("/law/iowaCode") for u in seen) == 1


async def test_two_pages_and_inner_bracket_and_abbreviation(monkeypatch):
    serve(monkeypatch, {"9.5": words(LONG1, LONG2)})
    p = await iowa.get_legislation_provision("9", "9.5")
    assert p.text == "**9.5 Dept. of sample duties.**\n\nFirst page words [sic] continue here. Second page words."


async def test_letter_ids(monkeypatch):
    seen = serve(monkeypatch, {"2.12B": words(P11.replace("1.1", "2.12B"))})
    p = await iowa.get_legislation_provision("2", "§2.12b")
    assert p.provision == "2.12B" and seen[-1].endswith("/2026/2.12B.pdf")


async def test_missing_section_404_is_notfound(monkeypatch):
    serve(monkeypatch, {})
    with pytest.raises(NotFound):
        await iowa.get_legislation_provision("1", "1.99999")


async def test_wrong_number_heading_guard(monkeypatch):
    # the PDF served for 1.2 is the one of 1.1: nothing is returned
    serve(monkeypatch, {"1.2": words(P11)})
    with pytest.raises(SourceError, match="not in a layout"):
        await iowa.get_legislation_provision("1", "1.2")
    # footer right, header wrong
    serve(monkeypatch, {"1.1": words(P11.replace("§1.1 1.1 State", "§1.2 1.2 State"))})
    with pytest.raises(SourceError):
        await iowa.get_legislation_provision("1", "1.1")
    # footer and header right, number in the text wrong
    serve(monkeypatch, {"1.1": words(P11.replace("§1.1 1.1 State", "§1.1 1.7 State"))})
    with pytest.raises(SourceError):
        await iowa.get_legislation_provision("1", "1.1")


async def test_unparsable_bodies(monkeypatch):
    for bad in ("", "just some words with no footer", HEAD11 + " 1.1 State boundaries. " + FOOT11,
                HEAD11 + " 1.1 no full stop anywhere " + FOOT11):
        serve(monkeypatch, {"1.1": bad})
        with pytest.raises(SourceError):
            await iowa.get_legislation_provision("1", "1.1")


async def test_not_a_pdf_and_server_errors(monkeypatch):
    serve(monkeypatch, {"1.1": words(P11)})

    async def html(url, **kw):
        req = httpx.Request("GET", url)
        return httpx.Response(200, text=INDEX if url.endswith("iowaCode") else "<html>maintenance</html>", request=req)
    monkeypatch.setattr(_http, "get", html)
    with pytest.raises(SourceError, match="not in a layout"):
        await iowa.get_legislation_provision("1", "1.1")

    async def err(url, **kw):
        return httpx.Response(503, text="x", request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", err)
    iowa._CACHE.clear()
    with pytest.raises(SourceError):
        await iowa.get_legislation_provision("1", "1.1")


async def test_repealed_heading_only_is_returned_as_such(monkeypatch):
    repealed = ("1 SAMPLE , §1.5 1.5 Repealed by 2020 Acts, ch 5, §1. W ed Dec 10 21:39:07 2025 Iowa Code 2026, "
                "Section 1.5 (1, 0)")
    serve(monkeypatch, {"1.5": words(repealed)})
    p = await iowa.get_legislation_provision("1", "1.5")
    assert p.text == "**1.5 Repealed by 2020 Acts, ch 5, §1.**" and "no longer in force" in p.note


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    for ident, prov in (("1", "1-1"), ("1", "x.1"), ("abc", "1.1")):
        with pytest.raises(BadRequest):
            await iowa.get_legislation_provision(ident, prov)
    with pytest.raises(BadRequest, match="chapter 2, not chapter 1"):
        await iowa.get_legislation_provision("1", "2.4")
    with pytest.raises(BadRequest, match="is a chapter"):
        await iowa.get_legislation_provision("1", "1")
    with pytest.raises(BadRequest):
        await iowa.get_legislation_toc("1.1")


async def test_toc(monkeypatch):
    page = sections("1", "SOVEREIGNTY AND JURISDICTION OF THE STATE",
                    [("1.1", "State boundaries."), ("1.15A", "Criminal jurisdiction — Sac and Fox."), ("1.18", "English.")])
    seen = serve(monkeypatch, pages={"codeChapter=1&year=2026": page})
    t = await iowa.get_legislation_toc("1")
    assert t.id == "1" and t.title == "Iowa Code, Chapter 1 - SOVEREIGNTY AND JURISDICTION OF THE STATE"
    assert [e.provision for e in t.entries] == ["1.1", "1.15A", "1.18"]
    assert t.entries[1].title == "1.15A Criminal jurisdiction — Sac and Fox."
    assert t.url == "https://www.legis.iowa.gov/law/iowaCode/sections?codeChapter=1&year=2026" == seen[-1]
    assert "2026 edition" in t.note


async def test_toc_rows_without_a_caption(monkeypatch):
    # the real chapter 2 page has rows such as "§2.34" with no " - caption" (2.34 to 2.39, 2.55A and others)
    page = sections("2", "GENERAL ASSEMBLY", [("2.12B", "State capitol maintenance fund — appropriation."), ("2.34", None),
                                              ("2.55A", None), ("2.100", None)])
    serve(monkeypatch, pages={"codeChapter=2&year=2026": page})
    t = await iowa.get_legislation_toc("2")
    assert [e.provision for e in t.entries] == ["2.12B", "2.34", "2.55A", "2.100"]
    assert t.entries[0].title == "2.12B State capitol maintenance fund — appropriation."
    assert t.entries[1].title == "2.34" and "repealed" not in t.entries[1].title
    assert "no caption" in t.note
    # the number-and-link match guard still holds for a caption-less row
    serve(monkeypatch, pages={"codeChapter=2&year=2026": sections("2", "X", [("3.1", None)])})
    with pytest.raises(SourceError, match="does not match"):
        await iowa.get_legislation_toc("2")


async def test_toc_reserved_chapter(monkeypatch):
    serve(monkeypatch, pages={"codeChapter=6&year=2026": sections("6", "RESERVED", [])})
    t = await iowa.get_legislation_toc("6")
    assert t.title == "Iowa Code, Chapter 6 - RESERVED" and t.entries[0].provision == "" and "RESERVED" in t.entries[0].title


async def test_toc_guards(monkeypatch):
    serve(monkeypatch, pages={"codeChapter=1&year=2026": sections("2", "OTHER", [("2.1", "Sessions.")])})
    with pytest.raises(SourceError, match="instead"):
        await iowa.get_legislation_toc("1")
    serve(monkeypatch, pages={"codeChapter=1&year=2026": sections("1", "SAMPLE", [("2.1", "Sessions.")])})
    with pytest.raises(SourceError, match="does not match"):
        await iowa.get_legislation_toc("1")
    serve(monkeypatch, pages={"codeChapter=1&year=2026": sections("1", "SAMPLE", [])})
    with pytest.raises(SourceError, match="no table"):
        await iowa.get_legislation_toc("1")
    serve(monkeypatch, pages={"codeChapter=1&year=2026": "<html><body><p>hello</p></body></html>"})
    with pytest.raises(SourceError, match="no chapter heading"):
        await iowa.get_legislation_toc("1")
    serve(monkeypatch, pages={})
    with pytest.raises(NotFound):
        await iowa.get_legislation_toc("1")


async def test_history_cut_by_pattern(monkeypatch):
    foot = "W ed Dec 10 21:40:00 2025 Iowa Code 2026, Section 9.5 (1, 0)"
    head = "1 SAMPLE , §9.5 9.5 Sample duties. Words of the section. "
    cases = {
        "[S13, §9.5 ] 2009 Acts, ch 41, §1 Referred to in §1.2 [see note] More notes": "bracket and the notes",
        "[HF 123, §1 ] Referred to in §1.2": "bracket and the notes",
        "[2009 Acts, ch 41, §1 ] Note [Editor: see 5.1]": "bracket and the notes",
        "[C 51, §1 ] Note [x]": "bracket and the notes",
    }
    for tail, expect in cases.items():
        serve(monkeypatch, {"9.5": words(head + tail + " " + foot)})
        p = await iowa.get_legislation_provision("9", "9.5")
        assert p.text == "**9.5 Sample duties.**\n\nWords of the section.", tail
        assert expect in p.note and "history was not found" not in p.note
    # nothing that looks like a history bracket: text is kept and the note says so
    serve(monkeypatch, {"9.5": words(head + "More words [sic] here. " + foot)})
    p = await iowa.get_legislation_provision("9", "9.5")
    assert p.text.endswith("More words [sic] here.") and "The history was not found" in p.note


async def test_subsection_input_note(monkeypatch):
    serve(monkeypatch, {"2.4": words(P24)})
    p = await iowa.get_legislation_provision("2", "2.4(1)")
    assert p.provision == "2.4" and "whole section" in p.note and "(1)" in p.note and "not isolated" in p.note
    serve(monkeypatch, {"2.4": words(P24)})
    p = await iowa.get_legislation_provision("2", "2.4")
    assert "not isolated" not in p.note


def test_pdf_text_is_the_repo_helper():
    # the module uses the repo's own _http.pdf_text (pypdf is already a dependency); no new import
    import inspect
    src = inspect.getsource(iowa)
    assert "_http.pdf_text" in src and "import pypdf" not in src and "fitz" not in src
