"""Live checks of us_law/delaware.py against the Delaware Code site (about 12 requests to delcode.delaware.gov; run only this file).

Requests, in order (pages are cached in memory for an hour, so later tests reuse them):
  test_provision_by_subchapter_id    title 8 page, chapter 1 page, subchapter 1 page (3)
  test_provision_found_from_the_title  halving over the 18 subchapters of chapter 1: up to 3 more (sc09, sc04, sc02)
  test_wrong_section_is_never_returned, test_bracketed_note_in_heading, test_toc: 0 (cached)
  test_chapter_without_subchapters   chapter 5 page (1)
  test_missing_section_is_not_found  chapter 6 page (1); the other two missing checks use cached pages
  test_repealed_section              8 Del. C. 506: title 8 page and chapter 5 page, both cached (0)
  test_missing_title                 title 99 page (1, UNVERIFIED that the site answers 404 for a title that does not exist)
  test_ucc_lettered_article          title 6 page, chapter 2A page (2); folder c002a, parts sc01..; head seen 2026-12-02
Spacing is the module's MIN_INTERVAL (the project default; robots.txt is a 404, no Crawl-delay). Limit: 15 per host per file.
All text phrases come from the pages saved on 2026-12-02 (8 Del. C. 101, 102, 110 and 501); the Code is amended, so a phrase
may need the runner to update it. There is no search test: the module has no search (none was verified without a key).
"""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import delaware as de

_http.set_min_interval(de.HOST, de.MIN_INTERVAL[de.HOST])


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


async def test_provision_by_subchapter_id():
    p = await de.get_legislation_provision("8/1/1", "102")
    assert p.provision == "102" and p.law_id == "8"
    assert p.url == "https://delcode.delaware.gov/title8/c001/sc01/index.html#102"
    assert p.text.startswith("**§ 102. Contents of certificate of incorporation.**")
    assert "The certificate of incorporation shall set forth:" in p.text
    assert "Del. Laws" not in p.text and "Del. C. 1953" not in p.text        # the history is left out
    assert "TITLE 8" in p.law_title and "Subchapter I. Formation" in p.law_title
    assert "considered an official version" in p.note and "home page" in p.note


async def test_provision_found_from_the_title():
    p = await de.get_legislation_provision("8", "8 Del. C. § 102")
    assert p.provision == "102" and p.url.endswith("/title8/c001/sc01/index.html#102")
    assert "The certificate of incorporation shall set forth:" in p.text


async def test_wrong_section_is_never_returned():
    p = await de.get_legislation_provision("8/1/1", "101")
    assert p.provision == "101" and p.text.startswith("**§ 101. Incorporators; how corporation formed; purposes.**")
    assert "Any person, partnership, association or corporation, singly or jointly with others" in p.text
    assert "The certificate of incorporation shall set forth" not in p.text


async def test_bracketed_note_in_heading():
    p = await de.get_legislation_provision("8/1/1", "110")
    assert p.text.startswith("**§ 110. Emergency bylaws and other powers in emergency")
    assert "[For application of this section, see 82 Del. Laws, c. 256, § 23]" in p.text.split("\n\n")[0]


async def test_chapter_without_subchapters():
    p = await de.get_legislation_provision("8", "501")
    assert p.url == "https://delcode.delaware.gov/title8/c005/index.html#501"
    assert p.text.startswith("**§ 501. Corporations subject to and exempt from franchise tax.**")
    assert "Del. Laws" not in p.text and "Code 19" not in p.text        # the history of this shape is left out too


async def test_repealed_section():
    p = await de.get_legislation_provision("8", "506")       # chapter 5 page is cached by the test above
    assert p.text.startswith("**§ 506. Fund for payment of refunds.**") and "Repealed by 77 Del. Laws" in p.text


async def test_ucc_lettered_article():
    # The folder of article 2A is c002a (parts sc01...). A NotFound here means the title 6 list has no article 2A
    # or the section moved.
    p = await de.get_legislation_provision("6", "2A-101")
    assert p.provision == "2A-101" and p.text.startswith("**§ 2A-101.")


async def test_missing_section_is_not_found():
    with pytest.raises(NotFound, match="not in subchapter 8/1/1"):
        await de.get_legislation_provision("8/1/1", "117")       # after the last section of subchapter I (116)
    with pytest.raises(NotFound, match="no chapter 4"):
        await de.get_legislation_provision("8/4", "401")         # chapter 4 is not in title 8's list
    with pytest.raises(NotFound, match="do not include it"):
        await de.get_legislation_provision("8", "99999")         # after the last chapter's sections


async def test_missing_title():
    # UNVERIFIED: the site's answer for a title that does not exist was never seen (the 404 for a missing chapter
    # and subchapter page was). NotFound is expected for a 404; a redirect or odd 200 page would be a SourceError.
    # Both are accepted: what matters is that nothing is returned. The runner can tighten this once it is seen.
    with pytest.raises((NotFound, SourceError)):
        await de.get_legislation_toc("99")


async def test_toc():
    t = await de.get_legislation_toc("8")
    assert t.title == "Delaware Code, Title 8. Corporations"
    assert [e.title for e in t.entries][0].startswith("Chapter 1. GENERAL CORPORATION LAW [8/1]")
    assert any("[8/5]" in e.title for e in t.entries) and not any("[8/4]" in e.title for e in t.entries)
    t = await de.get_legislation_toc("8/1")
    assert t.entries[0].title == "Subchapter I. Formation [8/1/1]" and len(t.entries) >= 17
    t = await de.get_legislation_toc("8/1/1")
    provs = [e.provision for e in t.entries]
    assert provs[:3] == ["101", "102", "103"] and "116" in provs and "117" not in provs


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await de.get_legislation_provision("8", "102/1")
    with pytest.raises(BadRequest):
        await de.get_legislation_toc("8/c001")


def test_no_search():
    assert not hasattr(de, "search_legislation")
