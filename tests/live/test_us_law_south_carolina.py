"""Live checks of us_law/south_carolina.py against the General Assembly's site (8 requests to www.scstatehouse.gov; run only
this file).

Requests: test_provision 1 (15-3-90, chapter page of title 15 chapter 3), test_toc 1 (same chapter), test_missing_section 1
(15-3-9999 in that chapter), test_wrong_section_is_never_returned 1 (15-3-20), test_repealed_section 1 (chapter 38-47),
test_section_inside_repealed_chapter 1 (chapter 36-6), test_letter_chapter 1 (chapter 36-2A), test_missing_chapter 1
(15-999). The tests after those make no request. Spacing is the module's MIN_INTERVAL (the project default, no Crawl-delay
stated by robots.txt). Limit: 15 per host per file.
All phrases come from the pages saved on 2026-12-02 (t15c003, t38c047, t36c006, t36c002A, the 404 for t15c999). No
expectation is a guess; if the Legislature amends one of these sections the phrase may need the runner to update it.
There is no search test: the module has no search (the site's search is under /query, disallowed by robots.txt).
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import south_carolina as sc

_http.set_min_interval(sc.HOST, sc.MIN_INTERVAL[sc.HOST])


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
    p = await sc.get_legislation_provision("15-3", "15-3-90")
    assert p.provision == "15-3-90" and p.law_id == "15-3" and p.url == "https://www.scstatehouse.gov/code/t15c003.php"
    assert p.text.startswith("**SECTION 15-3-90. Effect of reversal of judgment.**")
    assert "If an action shall be commenced within the time prescribed therefor and a judgment therein be reversed on appeal" in p.text
    assert "HISTORY: 1962 Code SECTION 10-109" in p.text
    assert "Suits by and against enemy aliens" not in p.text and "Effect of stay of action" not in p.text
    assert "not the official version" in p.note and "current through the 2026 Session" in p.note


async def test_toc():
    t = await sc.get_legislation_toc("15-3")
    assert t.id == "15-3" and t.title.startswith("South Carolina Code of Laws, Title 15, Chapter 3: Limitation of Civil Actions")
    provs = [e.provision for e in t.entries]
    assert "15-3-20" in provs and "15-3-90" in provs and "15-3-700" in provs
    assert next(e for e in t.entries if e.provision == "15-3-90").title == "15-3-90 Effect of reversal of judgment."


async def test_missing_section():
    with pytest.raises(NotFound):
        await sc.get_legislation_provision("15-3", "15-3-9999")


async def test_wrong_section_is_never_returned():
    p = await sc.get_legislation_provision("15-3", "15-3-20")
    assert p.provision == "15-3-20" and p.text.startswith("**SECTION 15-3-20. General rule as to time for commencement.**")
    assert "Civil actions may only be commenced within the periods prescribed in this title" in p.text
    assert "Effect of reversal of judgment" not in p.text and "enemy aliens" not in p.text


async def test_repealed_section():
    p = await sc.get_legislation_provision("38-47", "38-47-10")
    assert p.provision == "38-47-10" and p.text.startswith("**SECTION 38-47-10. Repealed.**")
    assert "Repealed" in p.note


async def test_section_inside_repealed_chapter():
    p = await sc.get_legislation_provision("36-6", "36-6-105")
    assert p.provision == "36-6-105" and "SECTIONS 36-6-101 to 36-6-111. Repealed by 2001 Act No. 67" in p.text


async def test_letter_chapter():
    p = await sc.get_legislation_provision("36-2A", "36-2A-101")
    assert p.url == "https://www.scstatehouse.gov/code/t36c002A.php" and p.provision == "36-2A-101"
    assert p.text.startswith("**SECTION 36-2A-101. Short title.**")
    assert "This chapter may be cited as the Uniform Commercial Code" in p.text
    assert "Reporters" not in p.text and "Editor's Note" not in p.text


async def test_missing_chapter():
    with pytest.raises(NotFound):
        await sc.get_legislation_provision("15-999", "15-999-10")


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await sc.get_legislation_provision("15-3", "15.3.30")
    with pytest.raises(BadRequest, match="not chapter 15-3"):
        await sc.get_legislation_provision("15-3", "16-5-10")


def test_no_search():
    assert not hasattr(sc, "search_legislation")
