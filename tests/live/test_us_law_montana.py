"""Live checks of us_law/montana.py against the Montana Legislature's MCA site (13 requests to mca.legmt.gov when the
whole file runs in one process, in file order; run only this file, and stop at the first 403 or challenge page).

Requests, counted from the code paths (index pages are kept in memory for an hour inside the process):
  test_provision                          4  title 1 chapter list, chapter 1 parts, part 1-1-1 sections, section 1-1-101
  test_repealed_section                   3  chapter 13 parts, part 1-13-1 sections, section 1-13-101 (title 1 list cached)
  test_reserved_range_comes_from_the_index 0  all three index pages cached
  test_number_not_in_the_index            0  cached
  test_wrong_section_never_returned       1  section 1-1-102 (index pages cached)
  test_missing_title                      1  title 999 chapter list (HTTP 404 expected)
  test_toc_levels                         0  title, chapter and part pages cached
  test_part_two_or_higher                 4  title 2 chapter list, chapter 2-15 parts, part 2-15-10 sections, section 2-15-1001
                                             (title 2 is not cached by the earlier tests, so 4 cold in every case)
The tests after those make no request. Total 9 + 4 = 13 cold (under 15), placed after test_toc_levels. Run alone, a test costs at most 4 (toc: 1+2+3 = 6 in total if it runs first).
Spacing is the module's MIN_INTERVAL (1 s), set below. Limit: 15 per host per file.

Text phrases come from the saved pages of 2026-12-01: sections 1-1-101 and 1-13-101, the contents page of part
1-13-1 (it lists 1-13-104 reserved and "1-13-106 through 1-13-110 reserved"), the chapter list of title 1 and the
chapter list of chapter 13. UNVERIFIED (never seen live): the page of 1-1-102 (only its index line "How expressed"
and the next-section link are saved), and title 999 giving HTTP 404 (a nonexistent chapter did; a nonexistent title
was not tried). The runner confirms or corrects those two.
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import montana as mt

_http.set_min_interval(mt.HOST, mt.MIN_INTERVAL[mt.HOST])


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time just before sending, URL, status) to show the spacing.
    Never prints a header, a body or a key."""
    for name in ("get", "post"):
        real = getattr(_http, name)

        def wrap(url, *a, _real=real, **k):
            async def run():
                t = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
                try:
                    r = await _real(url, *a, **k)
                except Exception as e:
                    print(f"REQ {t} {url} -> {type(e).__name__}")
                    raise
                print(f"REQ {t} {url} -> {r.status_code}")
                return r
            return run()
        monkeypatch.setattr(_http, name, wrap)


async def test_provision():
    p = await mt.get_legislation_provision("1", "1-1-101")
    assert p.provision == "1-1-101" and p.law_id == "1"
    assert p.text.startswith("**1-1-101. Definition of law.**")
    assert "solemn expression of the will of the supreme power of the state" in p.text
    assert "History" not in p.text and "R.C.M. 1947" not in p.text
    assert p.url.endswith("/title_0010/chapter_0010/part_0010/section_0010/0010-0010-0010-0010.html")
    assert "2025" in p.note and "printed version" in p.note


async def test_repealed_section():
    p = await mt.get_legislation_provision("1-13", "1-13-101")
    assert p.text == "**1-13-101. Repealed.** Sec. 82, Ch. 545, L. 1995."
    assert "repealed" in p.note and "(Repealed)" in p.law_title


async def test_reserved_range_comes_from_the_index():
    p = await mt.get_legislation_provision("1", "1-13-108")
    assert p.text == "1-13-106 through 1-13-110 reserved" and "no section page was fetched" in p.note
    assert p.url.endswith("/part_0010/sections_index.html")


async def test_number_not_in_the_index():
    with pytest.raises(NotFound):
        await mt.get_legislation_provision("1", "1-13-112")      # the part lists 101 to 111 only


async def test_wrong_section_never_returned():
    # UNVERIFIED text: only the index line "1-1-102 How expressed" is saved; the runner confirms the page.
    p = await mt.get_legislation_provision("1", "1-1-102")
    assert p.provision == "1-1-102" and p.text.startswith("**1-1-102.")
    assert "1-1-101" not in p.text and "solemn expression" not in p.text
    assert p.url.endswith("0010-0010-0010-0020.html")


async def test_missing_title():
    with pytest.raises(NotFound):       # UNVERIFIED: HTTP 404 for title_9990 (a missing chapter gave 404)
        await mt.get_legislation_provision("999", "999-1-101")


async def test_toc_levels():
    t = await mt.get_legislation_toc("1")
    assert t.entries[0].title == "CHAPTER 1. GENERAL PROVISIONS [1-1]"
    assert any(e.title == "CHAPTER 13. INTERNATIONAL RELATIONS (Repealed) [1-13]" for e in t.entries)
    assert any(e.title.startswith("CHAPTERS 7 THROUGH 10 RESERVED") for e in t.entries)
    c = await mt.get_legislation_toc("1-13")
    assert [e.title for e in c.entries] == ["Part 1. Canadian Boundary Advisory Committee (Repealed) [1-13-1]"]
    s = await mt.get_legislation_toc("1-13-1")
    assert [e.provision for e in s.entries] == ["1-13-101", "1-13-102", "1-13-103", "1-13-104", "1-13-105",
                                                 "1-13-106", "1-13-111"]
    assert s.entries[5].title == "1-13-106 through 1-13-110 reserved"
    assert "printed version" in s.note


async def test_part_two_or_higher():
    # UNVERIFIED id: 2-15-1001 is a guess (a four-digit section in a part above 1); the runner confirms it exists.
    # If it does not exist this test fails and the runner reports it. Structural facts only.
    p = await mt.get_legislation_provision("2", "2-15-1001")
    assert p.provision == "2-15-1001" and p.law_id == "2"
    assert p.text.startswith("**2-15-1001.")
    assert "printed version" in p.note and "prevail" in p.note
    assert "1-1-101" not in p.text and "solemn expression" not in p.text


def test_no_search():
    assert not hasattr(mt, "search_legislation")


@pytest.mark.parametrize("label", ["1-13", "101", "1-13-101-1", "1-13-1x"])
async def test_bad_labels_are_refused_without_a_request(monkeypatch, label):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await mt.get_legislation_provision("1", label)
