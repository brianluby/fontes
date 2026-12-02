"""Live checks of us_law/wyoming.py against the Legislative Service Office's title PDFs (7 requests to wyoleg.gov; run only this file).

Requests: test_section_text 1 (title 1, 1-1-101), test_repealed_section 1 (title 1, 1-1-110), test_missing_section 1 (title 1,
1-1-9999), test_toc_of_a_chapter 1 (title 1, chapter 1-1), test_wrong_section_is_never_returned 1 (title 1, 1-1-102),
test_cite_at_a_line_start_does_not_cut_the_section 1 (title 1, 1-6-107), test_repeated_heading_is_refused 1 (title 35, 2.9 MB,
about 4 s of PDF parsing, 35-11-320). The tests after those make no request. Spacing is the module's MIN_INTERVAL (the
project default; robots.txt is absent, 404). Limit: 15 per host per file.
Every phrase comes from the PDFs saved on 2026-12-02 (title 1 and title 35); no expectation here is a guess. If the Legislative
Service Office reissues a title the phrases may need updating. There is no search test: the module has no search (the site has
none that works without a browser).
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import wyoming as wy

_http.set_min_interval(wy.HOST, wy.MIN_INTERVAL[wy.HOST])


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


async def test_section_text():
    p = await wy.get_legislation_provision("1", "1-1-101")
    assert p.provision == "1-1-101" and p.law_id == "1" and p.url == "https://wyoleg.gov/statutes/compress/title01.pdf"
    assert p.law_title == "Wyoming Statutes, TITLE 1 - CODE OF CIVIL PROCEDURE"
    assert p.text.startswith("**1-1-101. Provisions to be liberally construed.**")
    assert "The Code of Civil Procedure and all proceedings under it shall" in p.text
    assert "be liberally construed to promote its object and assist the" in p.text
    assert "1-1-102" not in p.text and "Every person over fourteen" not in p.text
    assert "not the official record" in p.note


async def test_repealed_section():
    p = await wy.get_legislation_provision("1", "1-1-110")
    assert p.text == "**1-1-110. Repealed by Laws 1986, ch. 24, § 2.**"
    assert "repealed, renumbered or transferred" in p.note


async def test_missing_section():
    with pytest.raises(NotFound):
        await wy.get_legislation_provision("1", "1-1-9999")


async def test_toc_of_a_chapter():
    t = await wy.get_legislation_toc("1-1")
    assert t.id == "1-1" and t.title == "Wyoming Statutes, TITLE 1 - CODE OF CIVIL PROCEDURE, Chapter 1"
    assert t.entries[0].title == "CHAPTER 1 - GENERAL PROVISIONS AS TO CIVIL ACTIONS"
    provs = [e.provision for e in t.entries if e.provision]
    assert provs[:3] == ["1-1-101", "1-1-102", "1-1-103"] and "1-1-123.3" in provs
    assert next(e for e in t.entries if e.provision == "1-1-101").title == "1-1-101. Provisions to be liberally construed."
    assert next(e for e in t.entries if e.provision == "1-1-123.3").title == (
        "1-1-123.3. Duties of ski area operators; signs for trails; notices to skiers; duties of skiers.")
    assert all(e.provision.startswith("1-1-") for e in t.entries if e.provision)


async def test_wrong_section_is_never_returned():
    p = await wy.get_legislation_provision("1", "1-1-102")
    assert p.provision == "1-1-102" and p.text.startswith("**1-1-102. Minors as parties to actions.**")
    assert "Every person over fourteen (14) years of age and under the" in p.text
    assert "liberally construed" not in p.text and "Power of deputies" not in p.text


async def test_cite_at_a_line_start_does_not_cut_the_section():
    # the text of 1-6-108 wraps a line that starts "1-6-107. From the time of filing the notice"; it is not a heading
    p = await wy.get_legislation_provision("1", "1-6-107")
    assert p.text.startswith("**1-6-107. Lis pendens; recordation when real property situate in other counties; constructive notice.**")
    assert p.text.endswith("clerk's office of that county.")
    assert "From the time of filing the notice" not in p.text and "1-6-108" not in p.text


async def test_repeated_heading_is_refused():
    # title 35 repeats "35-11-320. Geologic sequestration special revenue account." several times
    with pytest.raises(SourceError, match="cannot be read reliably"):
        await wy.get_legislation_provision("35", "35-11-320")


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await wy.get_legislation_provision("1", "1-1")
    with pytest.raises(BadRequest, match="not inside id 1"):
        await wy.get_legislation_provision("1", "35-1-101")


def test_no_search():
    assert not hasattr(wy, "search_legislation")
