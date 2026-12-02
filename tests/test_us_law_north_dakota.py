"""Offline tests for us_law/north_dakota.py. The PDF text is an excerpt of what _http.pdf_text gave for the saved chapter
12.1-16 PDF (2026-12-02; patched in, no PDF is read here); the title page is a small stand-in in the shape of
https://ndlegis.gov/cencode/t12-1.html."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import north_dakota as nd

C16 = """CHAPTER 12.1-16
HOMICIDE
12.1-16-01. Murder.
1. A person is guilty of murder, a class AA felony, if the person:
a. Intentionally or knowingly causes the death of another human being;
c. Acting either alone or with one or more other persons, commits or attempts to
commit treason, or a felony offense against a child under section 12.1-20-03,
12.1-27.2-02, 12.1-27.2-03, 12.1-27.2-04, or 14-09-22, or escape and, in the
course of and in furtherance of such crime or of immediate flight therefrom.
2. A person is guilty of murder, a class A felony.
12.1-16-02. Manslaughter.
A person is guilty of manslaughter, a class B felony, if he recklessly causes the death of
another human being.
12.1-16-04. Assisting the commission of suicide - Causing death by suicide -
Penalties.
1. Any person who intentionally or knowingly aids is guilty of a
class C felony.
Page No. 1
12.1-16-05. Injunctive relief.
1. A claim may be maintained against any person who has violate subsection 1 of section 12.1 -16-04.
12.1-16-06. Repealed.
12.1-16-07. Civil damages.
Any person may maintain a claim.
Page No. 2"""

TITLE = """<html><body><h1>Title 12.1</h1><table>
<tr><td><a href="t12-1c16.pdf">12.1-16</a></td><td><a href="t12-1c16.html">12.1-16 Sections</a></td><td> Homicide</td></tr>
<tr><td><a href="t12-1c19.pdf">12.1-19</a></td><td>NA</td><td> Abortion [Repealed]</td></tr>
<tr><td><a href="t12-1c19-1.pdf">12.1-19.1</a></td><td><a href="t12-1c19-1.html">12.1-19.1 Sections</a></td><td> Abortion</td></tr>
</table></body></html>"""


def serve(monkeypatch, pdfs=None, title=TITLE, headers=None):
    seen = []
    nd._CACHE.clear()
    pdfs = pdfs if pdfs is not None else {"t12-1c16.pdf": C16}

    async def fake(url, **kw):
        seen.append(url)
        req = httpx.Request("GET", url)
        if url.endswith("/cencode/t12-1.html"):
            return httpx.Response(200, text=title, request=req)
        name = url.rsplit("/", 1)[1]
        if name in pdfs:
            return httpx.Response(200, content=b"%PDF-1.7 " + name.encode(), request=req, headers=headers or {})
        return httpx.Response(404, text="<html><body>Not found</body></html>", request=req)

    def fake_pdf(data: bytes) -> str:
        return pdfs[data.decode().split(" ", 1)[1]]
    monkeypatch.setattr(_http, "get", fake)
    monkeypatch.setattr(_http, "pdf_text", fake_pdf)
    return seen


def test_interface():
    assert nd.HOST == "ndlegis.gov" and nd.MIN_INTERVAL == {nd.HOST: _http.DEFAULT_INTERVAL}
    s = nd.SOURCE
    assert s.covers == ("legislation",) and s.commercial_use is None and s.ai_use is None and s.auth == "none"
    assert "Not stated" in s.licence and "Copyright (c) <year> North Dakota Legislative Council" in s.licence
    assert "printed" not in s.warning and "does not say whether" in s.warning and s.terms_url.endswith("/disclaimer")
    assert not hasattr(nd, "search_legislation")


async def test_first_section_and_note(monkeypatch):
    seen = serve(monkeypatch, headers={"last-modified": "Thu, 09 Apr 2026 10:00:00 GMT"})
    p = await nd.get_legislation_provision("12.1-16", "12.1-16-01")
    assert p.provision == "12.1-16-01" and p.law_id == "12.1-16" and p.url == "https://ndlegis.gov/cencode/t12-1c16.pdf"
    assert p.law_title == "North Dakota Century Code chapter 12.1-16 - HOMICIDE"
    assert p.text.startswith("**12.1-16-01 Murder.**\n\n1. A person is guilty of murder")
    assert "12.1-27.2-02, 12.1-27.2-03" in p.text
    assert "2. A person is guilty of murder, a class A felony." in p.text and "Manslaughter" not in p.text
    assert "We do not warrant the accuracy, reliability, or timeliness of any information available from this site" in p.note
    assert "states no edition date" in p.note and "Thu, 09 Apr 2026" in p.note and "no reuse terms" in p.note
    assert "Copyright (c) <year> North Dakota Legislative Council" in p.note
    assert "does not say whether this text is official" in p.note and "printed Century Code" not in p.note
    assert seen == ["https://ndlegis.gov/cencode/t12-1.html", p.url]


async def test_wrapped_heading_and_page_footer_dropped(monkeypatch):
    serve(monkeypatch)
    p = await nd.get_legislation_provision("12.1-16", "N.D.C.C. § 12.1-16-04(1)")
    assert p.text.startswith("**12.1-16-04 Assisting the commission of suicide - Causing death by suicide - Penalties.**")
    assert "class C felony." in p.text and "Page No" not in p.text and "Injunctive" not in p.text
    assert "asked for, (1), was not isolated" in p.note


def _chapter_with(extra_after_01: str) -> str:
    return C16.replace("2. A person is guilty of murder, a class A felony.",
                       extra_after_01 + "\n2. A person is guilty of murder, a class A felony.")


@pytest.mark.parametrize("body_line", [
    "12.1-16-04. Is also guilty.",             # a body line that starts like a later section
    "12.1-16-01. Not a heading: the same number again.",
])
async def test_ambiguous_numbered_body_line_fails_the_chapter(monkeypatch, body_line):
    # no marker tells these from headings: the whole chapter lookup fails, nothing is guessed
    serve(monkeypatch, {"t12-1c16.pdf": _chapter_with(body_line)})
    with pytest.raises(SourceError, match="not in a layout"):
        await nd.get_legislation_provision("12.1-16", "12.1-16-01")
    with pytest.raises(SourceError):
        await nd.get_legislation_toc("12.1-16")


async def test_heading_after_unfinished_sentence_fails(monkeypatch):
    text = C16.replace("12.1-16-02. Manslaughter.", "see section\n12.1-16-02. Manslaughter.")
    serve(monkeypatch, {"t12-1c16.pdf": text})
    with pytest.raises(SourceError, match="not in a layout"):
        await nd.get_legislation_provision("12.1-16", "12.1-16-02")


async def test_dual_version_sections_fail(monkeypatch):
    text = C16.replace("12.1-16-02. Manslaughter.", "12.1-16-01. Murder - Effective after July 31, 2027.\nnew.\n"
                       "12.1-16-02. Manslaughter.")
    serve(monkeypatch, {"t12-1c16.pdf": text})
    with pytest.raises(SourceError, match="not in a layout"):
        await nd.get_legislation_provision("12.1-16", "12.1-16-02")


async def test_out_of_order_sections_fail(monkeypatch):
    text = C16 + "\n12.1-16-03. Cross-reference line out of order.\nAny person may maintain a claim."
    serve(monkeypatch, {"t12-1c16.pdf": text})
    with pytest.raises(SourceError, match="not in a layout"):
        await nd.get_legislation_toc("12.1-16")


async def test_caption_without_full_stop_never_swallows_the_body(monkeypatch):
    # caption "Murder" has no full stop: it would absorb body lines; the section would then have no body
    text = "CHAPTER 12.1-16\nHOMICIDE\n12.1-16-01. Murder\nA person is guilty.\n12.1-16-02. Man.\nb."
    serve(monkeypatch, {"t12-1c16.pdf": text})
    with pytest.raises(SourceError, match="not in a layout"):
        await nd.get_legislation_provision("12.1-16", "12.1-16-01")
    long = "CHAPTER 12.1-16\nHOMICIDE\n12.1-16-01. Murder\na\nb\nc\nd\ne.\n12.1-16-02. Man.\nb."
    serve(monkeypatch, {"t12-1c16.pdf": long})
    with pytest.raises(SourceError):
        await nd.get_legislation_provision("12.1-16", "12.1-16-02")


async def test_cross_reference_in_other_chapter_is_body(monkeypatch):
    text = C16.replace("12.1-16-02. Manslaughter.", "12.1-17-01. Other chapter reference.\n12.1-16-02. Manslaughter.")
    serve(monkeypatch, {"t12-1c16.pdf": text})
    p = await nd.get_legislation_provision("12.1-16", "12.1-16-01")
    assert "12.1-17-01. Other chapter reference." in p.text


async def test_repealed_body_is_returned_as_read(monkeypatch):
    serve(monkeypatch)
    p = await nd.get_legislation_provision("12.1-16", "12.1-16-06")
    assert p.text == "**12.1-16-06 Repealed.**"


async def test_missing_section_in_existing_chapter_is_notfound(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await nd.get_legislation_provision("12.1-16", "12.1-16-99")


async def test_missing_chapter_is_notfound(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound):
        await nd.get_legislation_provision("12.1-99", "12.1-99-01")      # not on the title page
    assert seen == ["https://ndlegis.gov/cencode/t12-1.html"]
    serve(monkeypatch, {})                                               # listed, but the PDF answers 404
    with pytest.raises(NotFound):
        await nd.get_legislation_provision("12.1-16", "12.1-16-01")


async def test_missing_title_is_notfound(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await nd.get_legislation_toc("99")


async def test_decimal_chapter_uses_the_title_page_href(monkeypatch):
    pdf = C16.replace("12.1-16", "12.1-19.1")
    seen = serve(monkeypatch, {"t12-1c19-1.pdf": pdf})
    p = await nd.get_legislation_provision("12.1-19.1", "12.1-19.1-02")
    assert p.url == "https://ndlegis.gov/cencode/t12-1c19-1.pdf" and p.provision == "12.1-19.1-02"
    assert p.text.startswith("**12.1-19.1-02 Manslaughter.**") and seen[-1] == p.url


async def test_wrong_section_never_returned(monkeypatch):
    serve(monkeypatch)
    p = await nd.get_legislation_provision("12.1-16", "12.1-16-02")
    assert p.text.startswith("**12.1-16-02 Manslaughter.**") and "murder" not in p.text.lower()


async def test_chapter_header_guard(monkeypatch):
    serve(monkeypatch, {"t12-1c16.pdf": C16.replace("CHAPTER 12.1-16", "CHAPTER 12.1-17", 1)})
    with pytest.raises(SourceError, match="not in a layout"):
        await nd.get_legislation_provision("12.1-16", "12.1-16-01")
    for bad in ("", "just words", "CHAPTER 12.1-16\nHOMICIDE\nno sections here", "CHAPTER 12.1-16\n12.1-16-01. no stop"):
        serve(monkeypatch, {"t12-1c16.pdf": bad})
        with pytest.raises(SourceError):
            await nd.get_legislation_provision("12.1-16", "12.1-16-01")


async def test_not_a_pdf(monkeypatch):
    nd._CACHE.clear()

    async def fake(url, **kw):
        req = httpx.Request("GET", url)
        if url.endswith(".html"):
            return httpx.Response(200, text=TITLE, request=req)
        return httpx.Response(200, text="<html>hello</html>", request=req)
    monkeypatch.setattr(_http, "get", fake)
    with pytest.raises(SourceError):
        await nd.get_legislation_provision("12.1-16", "12.1-16-01")


async def test_chapter_toc(monkeypatch):
    serve(monkeypatch)
    t = await nd.get_legislation_toc("12.1-16")
    assert t.id == "12.1-16" and t.title == "North Dakota Century Code, Chapter 12.1-16 - HOMICIDE"
    assert t.entries[0].title == "12.1-16-01 Murder." and t.entries[0].provision == "12.1-16-01"
    assert t.entries[2].title.endswith("Penalties.")


async def test_title_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await nd.get_legislation_toc("Title 12.1")
    assert t.id == "12.1" and t.title == "North Dakota Century Code, Title 12.1"
    assert [e.title for e in t.entries] == ["12.1-16 Homicide", "12.1-19 Abortion [Repealed]", "12.1-19.1 Abortion"]
    assert seen == ["https://ndlegis.gov/cencode/t12-1.html"] and "[Repealed]" in t.note


async def test_title_page_read_once(monkeypatch):
    seen = serve(monkeypatch)
    await nd.get_legislation_provision("12.1-16", "12.1-16-01")
    await nd.get_legislation_provision("12.1-16", "12.1-16-02")
    assert sum(u.endswith("t12-1.html") for u in seen) == 1


@pytest.mark.parametrize("cite", ["12.1-16-01", "§ 12.1-16-01", "N.D.C.C. 12.1-16-01", "NDCC § 12.1-16-01",
                                  "N.D. Cent. Code § 12.1-16-01", "North Dakota Century Code 12.1-16-01",
                                  "Section 12.1-16-01(1)(a)"])
def test_section_shapes(cite):
    assert nd._section(cite) == "12.1-16-01"


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    for bad in ("12.1-16-", "x", "12.1/16/01", ""):
        with pytest.raises(BadRequest):
            await nd.get_legislation_provision("12.1-16", bad)
    with pytest.raises(BadRequest, match="chapter, not a section"):
        await nd.get_legislation_provision("12.1-16", "12.1-16")
    with pytest.raises(BadRequest, match="chapter 12.1-17, not chapter 12.1-16"):
        await nd.get_legislation_provision("12.1-16", "12.1-17-01")
    with pytest.raises(BadRequest):
        await nd.get_legislation_provision("12", "12-01-01")
    with pytest.raises(BadRequest):
        await nd.get_legislation_toc("abc")
