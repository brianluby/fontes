"""Offline tests for us_law/wyoming.py. The PDF text is a small invented stand-in in the shape of the Legislative Service
Office's title PDFs as pypdf reads them (TITLE / CHAPTER / ARTICLE lines, "T-C-S. Catchline." section lines, hard-wrapped
text, a wrapped catchline, a repealed section, a body line that starts like a heading, a heading repeated several times);
none of the text is statute text. The PDF reader is replaced, so no PDF is parsed here."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import wyoming as wy

TEXT = """TITLE 9 - SAMPLE TITLE
CHAPTER 1 - SAMPLE CHAPTER
ARTICLE 1 - SAMPLE ARTICLE
9-1-101. Sample first heading.
Alpha sample words on the first
line and a second line with a cite to W.S.
9-1-103. Not the real third heading, only a cite at a line start
that goes on over a second line.
9-1-102. Sample second heading, wrapped over
two lines.
(a) Beta sample words.
(b) Gamma sample words.
9-1-103. Sample third heading.
Delta sample words.
9-1-104. Repealed by Laws 1986, ch. 24, § 2.
9-1-105. Sample fifth heading.
Epsilon sample words.
ARTICLE 2 - SECOND ARTICLE
9-1-106. Sample sixth heading.
Zeta sample words.
9-1-107. Sample repeated heading.
Eta sample words.
9-1-107. Sample repeated heading.
9-1-107. Sample repeated heading.
9-1-108. Sample eighth heading.
Theta sample words.
CHAPTER 2 - OTHER CHAPTER
9-2-101. Sample chapter two heading.
Iota sample words.
1-1-101. A heading of another title inside the text.
Kappa sample words."""


@pytest.fixture
def serve(monkeypatch):
    seen = []

    async def fake(url, **kw):
        seen.append((url, kw))
        return httpx.Response(200, content=b"%PDF-1.7 fake", request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    monkeypatch.setattr(_http, "pdf_text", lambda data: TEXT)
    return seen


def test_interface():
    assert wy.HOST == "wyoleg.gov" and wy.MIN_INTERVAL == {wy.HOST: _http.DEFAULT_INTERVAL}
    s = wy.SOURCE
    assert s.auth == "none" and s.terms_url == "https://wyoleg.gov/Legislature/disclaimer"
    assert s.commercial_use is None and s.ai_use is None
    assert s.official is False
    assert "not the official record" in s.warning and "no word search" in s.warning
    assert not hasattr(wy, "search_legislation") and not hasattr(wy, "get_legislation_text")


async def test_section_read_from_one_pdf_request(serve):
    p = await wy.get_legislation_provision("9", "9-1-101")
    assert [u for u, _ in serve] == ["https://wyoleg.gov/statutes/compress/title09.pdf"]
    assert serve[0][1]["max_bytes"] == 5 * 2**20
    assert p.provision == "9-1-101" and p.law_id == "9" and p.url == serve[0][0] and p.as_of == ""
    assert p.law_title == "Wyoming Statutes, TITLE 9 - SAMPLE TITLE"
    assert p.text == ("**9-1-101. Sample first heading.**\n\nAlpha sample words on the first\n"
                      "line and a second line with a cite to W.S.\n"
                      "9-1-103. Not the real third heading, only a cite at a line start\nthat goes on over a second line.")
    assert "not the official record" in p.note and "no edition or date" in p.note


async def test_wrapped_heading_and_paragraphs(serve):
    p = await wy.get_legislation_provision("9-1", "W.S. § 9-1-102")
    assert p.text.startswith("**9-1-102. Sample second heading, wrapped over two lines.**\n\n(a) Beta sample words.\n(b) Gamma")
    assert "Delta" not in p.text and "9-1-103" not in p.text


async def test_cite_at_line_start_does_not_cut_a_section(serve):
    # 9-1-103 appears twice; only the one in order (after 9-1-102) is the heading
    p = await wy.get_legislation_provision("9", "9-1-103")
    assert p.text == "**9-1-103. Sample third heading.**\n\nDelta sample words."
    first = await wy.get_legislation_provision("9", "9-1-101")
    assert "Delta" not in first.text


async def test_repealed_section(serve):
    p = await wy.get_legislation_provision("9", "9-1-104")
    assert p.text == "**9-1-104. Repealed by Laws 1986, ch. 24, § 2.**"
    assert "repealed, renumbered or transferred" in p.note


async def test_section_ends_at_article_and_chapter_lines(serve):
    assert (await wy.get_legislation_provision("9", "9-1-105")).text.endswith("Epsilon sample words.")
    assert (await wy.get_legislation_provision("9", "9-1-108")).text.endswith("Theta sample words.")
    last = await wy.get_legislation_provision("9", "9-2-101")
    assert "Kappa sample words" in last.text and last.text.startswith("**9-2-101.")      # the last section runs to the end


async def test_missing_section_is_not_found(serve):
    with pytest.raises(NotFound, match="9-1-999"):
        await wy.get_legislation_provision("9", "9-1-999")
    with pytest.raises(NotFound):
        await wy.get_legislation_provision("9", "9-5-101")


async def test_other_title_or_chapter_is_not_a_section(serve):
    with pytest.raises(BadRequest):
        await wy.get_legislation_provision("1", "9-1-101")
    with pytest.raises(NotFound):       # the "1-1-101." line in the text belongs to another title, it is no heading here
        await wy.get_legislation_provision("9", "9-3-101")


async def test_repeated_heading_is_refused_not_guessed(serve):
    with pytest.raises(SourceError, match="appears 3 times"):
        await wy.get_legislation_provision("9", "9-1-107")
    # 9-1-106's end is the unsettled 9-1-107 line: refused, not cut off or merged
    with pytest.raises(SourceError, match="cannot be placed"):
        await wy.get_legislation_provision("9", "9-1-106")


@pytest.mark.parametrize("id_, prov", [("9", "9-1"), ("9", "91-101"), ("9", "9-1-101a"), ("9", ""), ("x", "9-1-101"),
                                       ("43", "43-1-101"), ("34.1", "34.1-1-101"), ("9", "9-1-101 through 9-1-103"), ("9-2", "9-1-101")])
async def test_bad_shapes_make_no_request(monkeypatch, id_, prov):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await wy.get_legislation_provision(id_, prov)


async def test_toc_of_title_and_chapter(serve):
    t = await wy.get_legislation_toc("09")
    assert t.id == "9" and t.title == "Wyoming Statutes, TITLE 9 - SAMPLE TITLE"
    got = [(e.level, e.provision) for e in t.entries]
    assert got[:3] == [(0, ""), (1, ""), (2, "9-1-101")]
    provs = [e.provision for e in t.entries if e.provision]
    assert provs == ["9-1-101", "9-1-102", "9-1-103", "9-1-104", "9-1-105", "9-1-106", "9-1-108", "9-2-101"]
    assert next(e for e in t.entries if e.provision == "9-1-102").title == "9-1-102. Sample second heading, wrapped over two lines."
    assert "9-1-107" in t.note and "left out" in t.note
    c = await wy.get_legislation_toc("9-2")
    assert c.id == "9-2" and [e.provision for e in c.entries if e.provision] == ["9-2-101"]
    assert c.title.endswith("Chapter 2") and "9-1-107" not in c.note


async def test_toc_missing_chapter_and_bad_id(serve):
    with pytest.raises(NotFound):
        await wy.get_legislation_toc("9-7")
    with pytest.raises(BadRequest):
        await wy.get_legislation_toc("50")


@pytest.mark.parametrize("content", [b"<!doctype html><html></html>", b"", b"PK\x03\x04"])
async def test_not_a_pdf_is_never_parsed(monkeypatch, content):
    async def fake(url, **kw):
        return httpx.Response(200, content=content, headers={"content-type": "text/html"}, request=httpx.Request("GET", url))

    def boom(data):
        raise AssertionError("parsed")
    monkeypatch.setattr(_http, "get", fake)
    monkeypatch.setattr(_http, "pdf_text", boom)
    with pytest.raises(SourceError, match="blocked automated access"):
        await wy.get_legislation_provision("9", "9-1-101")


async def test_other_failures_are_source_errors(monkeypatch):
    for status in (403, 500, 404):
        async def fake(url, _s=status, **kw):
            return httpx.Response(_s, content=b"", request=httpx.Request("GET", url))
        monkeypatch.setattr(_http, "get", fake)
        with pytest.raises(SourceError):
            await wy.get_legislation_provision("9", "9-1-101")


async def test_over_the_size_cap_is_a_source_error(monkeypatch):
    async def fake(url, **kw):
        raise SourceError("the file is too large to read here (over the 5 MB limit)", 413)
    monkeypatch.setattr(_http, "get", fake)
    with pytest.raises(SourceError, match="too large"):
        await wy.get_legislation_provision("9", "9-1-101")


@pytest.mark.parametrize("text", ["", "   ", "TITLE 8 - OTHER\n8-1-101. X."])
async def test_wrong_or_empty_pdf_text_is_refused(monkeypatch, text):
    async def fake(url, **kw):
        return httpx.Response(200, content=b"%PDF-", request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    monkeypatch.setattr(_http, "pdf_text", lambda d: text)
    with pytest.raises(SourceError):
        await wy.get_legislation_provision("9", "9-1-101")


async def test_nothing_is_kept_between_calls(serve):
    await wy.get_legislation_provision("9", "9-1-101")
    await wy.get_legislation_provision("9", "9-1-102")
    assert len(serve) == 2


XREF = """TITLE 9 - SAMPLE TITLE
CHAPTER 1 - SAMPLE CHAPTER
9-1-101. Sample first heading.
Alpha sample words that go on and cite
W.S.
9-1-102. Sample sentence text that is only a cite at a line start
and runs on to a second line.
9-1-103. Sample third heading.
Gamma sample words.
9-1-104. Sample fourth heading.
Delta sample words, see sections
9-1-105. another cite, again at a line start.
More delta words."""


async def test_cross_reference_to_an_unlisted_number_is_not_a_heading(monkeypatch, serve):
    monkeypatch.setattr(_http, "pdf_text", lambda data: XREF)
    # 9-1-102 has no heading of its own, only a wrapped cite after a line that ends "W.S.": the section above is refused
    # (its end cannot be told), and the cited number is refused too, never returned as a section made of the cited sentence
    with pytest.raises(SourceError, match="cannot be read reliably"):
        await wy.get_legislation_provision("9", "9-1-101")
    with pytest.raises(SourceError, match="cannot be read reliably"):
        await wy.get_legislation_provision("9", "9-1-102")
    # a heading after a line that ends a sentence is still read, and ends at the next real heading
    assert (await wy.get_legislation_provision("9", "9-1-103")).text.endswith("Gamma sample words.")
    # a cite after a mid-sentence line ("sections") is not taken as the end of 9-1-104: it is refused
    with pytest.raises(SourceError, match="cannot be read reliably"):
        await wy.get_legislation_provision("9", "9-1-104")
