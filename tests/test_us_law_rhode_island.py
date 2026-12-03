"""Offline tests for us_law/rhode_island.py. The pages are small invented stand-ins in the shape of the legislature's
pages (centered h1/h2/h3 headings, a div holding a bold section line, text paragraphs and a "History of Section" div;
index pages with one link per row); none of the text is statute text."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import rhode_island as ri


def sec(title_no, title, chap_no, chap, cite, heading, paras, history="P.L. 1900, ch. 1, § 1."):
    ps = "".join(f'<p style="margin-left:0px">{p}</p>' for p in paras)
    hist = f"<div><p>History of Section.<br>{history}</p></div>" if history else ""
    return (f"<html><body><div><h1><center>Title {title_no}<br>{title}</center></h1></div>"
            f"<div><h2><center>Chapter {chap_no}<br>{chap}</center></h2></div>"
            f"<p><center><h3>R.I. Gen. Laws § {cite}</h3></center></p>"
            f'<div><p style="margin-left:0px"><b>§&nbsp;{cite}.&nbsp;{heading}</b></p>{ps}{hist}</div></body></html>')


PLAIN = sec(11, "Sample Offenses", 23, "Sample Chapter", "11-23-1", "Sample heading.",
            ["Sample sentence one.", "Sample sentence two."], "HISTORYMARK 1990")
DOTTED = sec(11, "Sample Offenses", 23, "Sample Chapter", "11-23-2.1", "Dotted heading.", ["Dotted text."])
REPEALED = sec(11, "Sample Offenses", 23, "Sample Chapter", "11-23-5", "[Repealed.]", [],
               "P.L. 1975, ch. 231, § 1; Repealed by P.L. 2019, ch. 27, § 4, effective June 19, 2019.")
CHAPTER = ('<html><body><div><h2><center>Chapter 23<br>Sample Chapter</center></h2></div><center><h3>Index of Sections</h3></center>'
           '<p><a href="11-23-1.htm">§&nbsp;11-23-1.&nbsp;Sample heading.</a></p>'
           '<p><a href="11-23-2.1.htm">§&nbsp;11-23-2.1.&nbsp;Dotted heading.</a></p>'
           '<p><a href="11-23-5.htm">§&nbsp;11-23-5.&nbsp;[Repealed.]</a></p></body></html>')
TITLE = ('<html><body><div><h1><center>Title 11<br>Sample Offenses</center></h1></div><center><h3>Index of Chapters</h3></center>'
         '<p><a href="11-1/INDEX.htm">Chapter 11-1&nbsp;General Provisions</a></p>'
         '<p><a href="11-9.1/INDEX.htm">Chapter 11-9.1&nbsp;Commercial Transactions</a></p></body></html>')
TITLE6A = ('<html><body><div><h1><center>Title 6A<br>Sample Code</center></h1></div><center><h3>Index of Chapters</h3></center>'
           '<p><a href="6A-2.1/INDEX.htm">Chapter 6A-2.1&nbsp;Leases</a></p></body></html>')


def serve(monkeypatch, pages, status=200):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        body = pages(url) if callable(pages) else pages
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert ri.HOST == "webserver.rilegislature.gov" and ri.MIN_INTERVAL == {ri.HOST: _http.DEFAULT_INTERVAL}
    s = ri.SOURCE
    assert s.official is False   # the site does not state its text is official
    assert s.auth == "none" and s.terms_url.startswith("https://") and s.commercial_use is None and s.ai_use is None
    assert "no terms" in s.warning.lower() and "not stated to be the official version" in s.warning
    assert "edition" in s.warning and "robots.txt" in s.licence and "404" in s.licence


def test_no_search_and_no_whole_text():
    assert not hasattr(ri, "search_legislation") and not hasattr(ri, "get_legislation_text")


async def test_section_parsed_history_left_out(monkeypatch):
    seen = serve(monkeypatch, PLAIN)
    p = await ri.get_legislation_provision("11-23", "11-23-1")
    assert seen == ["https://webserver.rilegislature.gov/Statutes/TITLE11/11-23/11-23-1.htm"] and p.url == seen[0]
    assert p.provision == "11-23-1" and p.law_id == "11-23"
    assert p.text == "**§ 11-23-1. Sample heading.**\n\nSample sentence one.\n\nSample sentence two."
    assert "HISTORYMARK" not in p.text and "History" not in p.text
    assert "history" in p.note.lower() and "no edition date" in p.note and "not stated to be the official" in p.note
    assert p.as_of == ""


@pytest.mark.parametrize("label", ["R.I. Gen. Laws § 11-23-1", "RIGL 11-23-1", "§ 11-23-1", "11-23-1"])
async def test_citation_prefixes_accepted(monkeypatch, label):
    serve(monkeypatch, PLAIN)
    assert (await ri.get_legislation_provision("11-23", label)).provision == "11-23-1"


async def test_dotted_section(monkeypatch):
    seen = serve(monkeypatch, DOTTED)
    p = await ri.get_legislation_provision("11-23", "11-23-2.1")
    assert seen[0].endswith("/TITLE11/11-23/11-23-2.1.htm") and p.provision == "11-23-2.1"
    assert p.text.startswith("**§ 11-23-2.1. Dotted heading.**")


async def test_repealed_section(monkeypatch):
    serve(monkeypatch, REPEALED)
    p = await ri.get_legislation_provision("11-23", "11-23-5")
    assert p.text.startswith("**§ 11-23-5. [Repealed.]**") and "Repealed by P.L. 2019" in p.text
    assert "says this section is repealed" in p.note.lower()


async def test_missing_section_404(monkeypatch):
    serve(monkeypatch, "", status=404)
    with pytest.raises(NotFound):
        await ri.get_legislation_provision("11-23", "11-23-99")


@pytest.mark.parametrize("html, asked", [(PLAIN, "11-23-3"), (REPEALED, "11-23-1"), (DOTTED, "11-23-2")])
async def test_wrong_section_page_is_never_returned(monkeypatch, html, asked):
    serve(monkeypatch, html)
    with pytest.raises(SourceError, match="nothing is returned"):
        await ri.get_legislation_provision("11-23", asked)


@pytest.mark.parametrize("body", ["", "   ", "\x00\x00", "<html><body><p>hello</p></body></html>"])
async def test_unexpected_page_is_a_source_error(monkeypatch, body):
    serve(monkeypatch, body)
    with pytest.raises(SourceError):
        await ri.get_legislation_provision("11-23", "11-23-1")
    with pytest.raises(SourceError):
        await ri.get_legislation_toc("11-23")


async def test_server_error(monkeypatch):
    serve(monkeypatch, "boom", status=503)
    with pytest.raises(SourceError):
        await ri.get_legislation_provision("11-23", "11-23-1")


async def test_chapter_toc(monkeypatch):
    seen = serve(monkeypatch, CHAPTER)
    t = await ri.get_legislation_toc("11-23")
    assert seen == ["https://webserver.rilegislature.gov/Statutes/TITLE11/11-23/INDEX.HTM"] and t.id == "11-23"
    assert [e.provision for e in t.entries] == ["11-23-1", "11-23-2.1", "11-23-5"]
    assert t.entries[0].title == "§ 11-23-1. Sample heading." and t.entries[2].title == "§ 11-23-5. [Repealed.]"
    assert "no edition date" in t.note


async def test_title_toc(monkeypatch):
    seen = serve(monkeypatch, TITLE)
    t = await ri.get_legislation_toc("11")
    assert seen == ["https://webserver.rilegislature.gov/Statutes/TITLE11/INDEX.HTM"]
    assert [e.provision for e in t.entries] == ["11-1", "11-9.1"] and t.entries[1].title == "Chapter 11-9.1 Commercial Transactions"


async def test_letter_title(monkeypatch):
    seen = serve(monkeypatch, TITLE6A)
    t = await ri.get_legislation_toc("6A")
    assert seen == ["https://webserver.rilegislature.gov/Statutes/TITLE6A/INDEX.HTM"] and t.entries[0].provision == "6A-2.1"


async def test_toc_of_another_chapter_is_never_returned(monkeypatch):
    serve(monkeypatch, CHAPTER)
    with pytest.raises(SourceError, match="nothing is returned"):
        await ri.get_legislation_toc("11-24")
    serve(monkeypatch, TITLE)
    with pytest.raises(SourceError, match="nothing is returned"):
        await ri.get_legislation_toc("12")


async def test_toc_missing_404(monkeypatch):
    serve(monkeypatch, "", status=404)
    with pytest.raises(NotFound):
        await ri.get_legislation_toc("11-999")


@pytest.mark.parametrize("ident", ["", "abc", "11-23-1", "../11", "11-", "-23", "11-23/1", "11.", "11-23?x=1"])
async def test_bad_ids_make_no_request(monkeypatch, ident):
    seen = serve(monkeypatch, PLAIN)
    with pytest.raises(BadRequest):
        await ri.get_legislation_toc(ident)
    assert seen == []


@pytest.mark.parametrize("label", ["", "11-23", "11", "11-23-", "11-23-1-1", "../11-23-1", "11-23-1?x=1", "11 23 1",
                                   "https://example.com/11-23-1"])
async def test_bad_provisions_make_no_request(monkeypatch, label):
    seen = serve(monkeypatch, PLAIN)
    with pytest.raises(BadRequest):
        await ri.get_legislation_provision("11-23", label)
    assert seen == []


async def test_section_in_other_chapter_is_refused(monkeypatch):
    seen = serve(monkeypatch, PLAIN)
    with pytest.raises(BadRequest, match="chapter 11-24, not chapter 11-23"):
        await ri.get_legislation_provision("11-23", "11-24-1")
    assert seen == []


async def test_oversized_page_is_capped(monkeypatch):
    seen = []

    async def fake(url, **kw):
        seen.append(kw.get("max_bytes"))
        return httpx.Response(200, text=PLAIN, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    await ri.get_legislation_provision("11-23", "11-23-1")
    assert seen == [ri.MAX_BYTES]
