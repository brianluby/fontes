"""Live checks of us_law/connecticut.py against www.cga.ct.gov (run only this file).

Requests, in file order (the module keeps titles.htm, each title page and the last four chapter pages for an hour, so
a later test that needs a page already read makes no request; run alone, a test makes the requests it needs):
test_murder 3 (titles.htm, title_53a.htm, chap_952.htm), test_wrong_section_is_never_returned 0, test_missing_section 0,
test_repealed_transferred_reserved 2 (title_52.htm, chap_925.htm), test_title_toc 0, test_chapter_toc 0,
test_chapter_below_100 1 (chap_054.htm, read by "chapter 54"), test_missing_title 0,
test_missing_chapter 1 (chap_999.htm), test_title_one 2 (title_01.htm and its first chapter
page). 9 in all, limit 14 per host per file. Spacing is the module's MIN_INTERVAL (the project default; robots.txt has no
Crawl-delay). Each request is printed with its UTC time taken at the send.
Terms: the site's Disclaimer page is disallowed by robots.txt and is not read here either; no test checks terms.
Seen on the site on 2026-12-02 (saved pages): the structure and the words of title 52, chapter 925 (sections 52-561,
52-571, 52-571o to 52-571z) and the title 53a row "Chapters 950 to 952 (Secs. 53a-1 to 53a-323)", and that chapter 925
links section 53a-54a as chap_952.htm#sec_53a-54a.
Also seen: chapter 925 links chap_054.htm#sec_4-182 and chap_014.htm#sec_1-206, so chapters below 100 are named with
three digits and chapter 54 holds section 4-182 (the chapter 54 page itself was never saved: its heading, the text of
4-182 and that chap_054.htm answers 200 are unverified; the padded route is unverified live until this file is run).
MEMORY-SOURCED assertions (not from any saved page, flagged): the text of 53a-54a ("Murder", "A person is guilty of
murder when, with intent to cause the death of another person"), 53a-54b "Capital felony", 53a-54z absent, section 1-1
"Words and phrases".
UNVERIFIED guesses for the runner (the chapter 952 page and title 1 pages were never saved): that the heading of 53a-54a
begins "Murder", that its text begins "A person is guilty of murder when, with intent to cause the death of another
person" (from memory of the statute), that 53a-54b is headed "Capital felony" and 53a-54z does not exist, that the
chapter 952 page is under 5 MB, that title 1 holds section 1-1 headed "Words and phrases", that chapter 999 answers HTTP
404 (a SourceError is also accepted), and that the file of the first chapter of title 1 has a name the adapter accepts
(chap_1.htm or chap_001.htm). There is no search test (the module has no search), and no test of the supplement.
"""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound, SourceError
from world_legal_mcp.us_law import connecticut as ct

_http.set_min_interval(ct.HOST, ct.MIN_INTERVAL[ct.HOST])
B = f"https://{ct.HOST}/current/pub/"


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time taken just before the request is sent, after any throttle sleep, URL,
    status) to show the spacing. Never prints a header, a body or a key."""
    real = httpx.AsyncClient.send

    async def send(self, request, *a, **k):
        t = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        try:
            r = await real(self, request, *a, **k)
        except Exception as e:
            print(f"REQ {t} {request.url} -> {type(e).__name__}")
            raise
        print(f"REQ {t} {request.url} -> {r.status_code}")
        return r
    monkeypatch.setattr(httpx.AsyncClient, "send", send)


async def test_murder():
    p = await ct.get_legislation_provision("53a", "Conn. Gen. Stat. § 53a-54a")
    assert p.provision == "53a-54a" and p.law_id == "53a" and p.url == B + "chap_952.htm#sec_53a-54a"
    assert p.text.startswith("**Sec. 53a-54a. Murder")
    assert "A person is guilty of murder when, with intent to cause the death of another person" in p.text
    assert "Sec. 53a-54b." not in p.text and "Return to" not in p.text and "History:" not in p.text
    assert "Revised to" in p.note and "Supplement" in p.note and "not read" in p.note


async def test_wrong_section_is_never_returned():
    p = await ct.get_legislation_provision("53a", "53a-54b")
    assert p.provision == "53a-54b" and p.text.startswith("**Sec. 53a-54b. Murder with special circumstances.**")
    assert "Sec. 53a-54a." not in p.text and "A person is guilty of murder when, with intent" not in p.text
    assert "A person is guilty of murder with special circumstances who is convicted of any of the following and was eighteen years of age or older at the" in p.text
    p = await ct.get_legislation_provision("53a", "53A-54A")
    assert p.provision == "53a-54a" and p.text.startswith("**Sec. 53a-54a.")


async def test_missing_section():
    with pytest.raises(NotFound):
        await ct.get_legislation_provision("53a", "53a-54z")


async def test_repealed_transferred_reserved():
    p = await ct.get_legislation_provision("52", "52-561")
    assert p.text == "**Sec. 52-561. Trespass to lands without color of right.**\n\nSection 52-561 is repealed."
    p = await ct.get_legislation_provision("52", "52-571")
    assert p.text == "**Sec. 52-571.**\n\nTransferred to Sec. 52-571aa."
    with pytest.raises(NotFound, match="Reserved for future use"):
        await ct.get_legislation_provision("52", "52-571p")


async def test_title_toc():
    t = await ct.get_legislation_toc("53a")
    assert t.id == "53a" and t.title.endswith("Penal Code")
    assert any(e.title.startswith("Chapter 952 ") for e in t.entries)


async def test_chapter_toc():
    t = await ct.get_legislation_toc("chapter 952")
    ids = [e.provision for e in t.entries if e.provision]
    assert "53a-54a" in ids and "53a-54b" in ids and ids.index("53a-54a") < ids.index("53a-54b")
    assert len(ids) == len(set(ids))


async def test_chapter_below_100():
    # Chapters below 100 are three-digit files (chap_054.htm); only the saved link chap_054.htm#sec_4-182 is known.
    t = await ct.get_legislation_toc("chapter 54")
    assert t.id == "chapter 54" and t.url == B + "chap_054.htm"
    assert "4-182" in [e.provision for e in t.entries]
    p = await ct.get_legislation_provision("chapter 54", "4-182")
    assert p.provision == "4-182" and p.url == B + "chap_054.htm#sec_4-182"


async def test_missing_title():
    with pytest.raises(NotFound):
        await ct.get_legislation_toc("99")


async def test_missing_chapter():
    # UNVERIFIED: that a missing chapter file answers HTTP 404 (a SourceError for any other answer is also right);
    # the tolerance is for chapter 999 only, a chapter below 100 must be read, not missing
    with pytest.raises((NotFound, SourceError)):
        await ct.get_legislation_toc("chapter 999")


async def test_title_one():
    # UNVERIFIED: the heading of 1-1 and the chapter file name of title 1
    p = await ct.get_legislation_provision("1", "1-1")
    assert p.provision == "1-1" and p.text.startswith("**Sec. 1-1. Words and phrases")


def test_no_search():
    assert not hasattr(ct, "search_legislation")
