"""Live checks of us_law/rhode_island.py against the Rhode Island General Assembly's statutes server (6 requests to
webserver.rilegislature.gov; run only this file).

Requests: test_provision 1 (11-23-1), test_repealed_section 1 (11-23-5), test_missing_section 1 (11-23-99),
test_chapter_toc 1 (11-23), test_title_toc_with_letter 1 (6A), test_wrong_section_is_never_returned 1 (11-23-1).
The tests after those make no request. Spacing is the module's MIN_INTERVAL (the project default; no robots file and
no Crawl-delay). Limit: 15 per host per file. All phrases come from the pages saved on 2026-12-03 (11-23-1, 11-23-5,
chapter 11-23, title 6A); none is a guess. If the Assembly amends 11-23-1 the phrase may need the runner to update it.
There is no search test: the module has no search (none found on the site).
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import rhode_island as ri

_http.set_min_interval(ri.HOST, ri.MIN_INTERVAL[ri.HOST])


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
    p = await ri.get_legislation_provision("11-23", "R.I. Gen. Laws § 11-23-1")
    assert p.provision == "11-23-1" and p.law_id == "11-23"
    assert p.url == "https://webserver.rilegislature.gov/Statutes/TITLE11/11-23/11-23-1.htm"
    assert p.text.startswith("**§ 11-23-1. Murder.**")
    assert "The unlawful killing of a human being with malice aforethought is murder." in p.text
    assert "History of Section" not in p.text
    assert "no edition date" in p.note and "not stated to be the official version" in p.note


async def test_repealed_section():
    p = await ri.get_legislation_provision("11-23", "11-23-5")
    assert p.text.startswith("**§ 11-23-5. [Repealed.]**") and "Repealed by P.L. 2019, ch. 27, § 4" in p.text
    assert "repealed" in p.note.lower()


async def test_missing_section():
    with pytest.raises(NotFound):
        await ri.get_legislation_provision("11-23", "11-23-99")


async def test_chapter_toc():
    t = await ri.get_legislation_toc("11-23")
    assert t.id == "11-23" and t.title == "Rhode Island General Laws, Chapter 23 Homicide"
    provs = [e.provision for e in t.entries]
    assert provs[:3] == ["11-23-1", "11-23-2", "11-23-2.1"] and "11-23-5" in provs
    assert t.entries[0].title == "§ 11-23-1. Murder."
    assert next(e for e in t.entries if e.provision == "11-23-5").title == "§ 11-23-5. [Repealed.]"


async def test_title_toc_with_letter():
    t = await ri.get_legislation_toc("6A")
    provs = [e.provision for e in t.entries]
    assert provs[:3] == ["6A-1", "6A-2", "6A-2.1"] and "6A-6" in provs
    assert next(e for e in t.entries if e.provision == "6A-6").title == "Chapter 6A-6 Bulk Transfers [Repealed.]"


async def test_wrong_section_is_never_returned():
    p = await ri.get_legislation_provision("11-23", "11-23-1")
    assert p.provision == "11-23-1" and p.url.endswith("/11-23/11-23-1.htm") and p.text.startswith("**§ 11-23-1. Murder.**")
    assert "Manslaughter" not in p.text and "Penalties for murder" not in p.text


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await ri.get_legislation_provision("11-23", "11-23")
    with pytest.raises(BadRequest, match="chapter 11-24, not chapter 11-23"):
        await ri.get_legislation_provision("11-23", "11-24-1")


def test_no_search():
    assert not hasattr(ri, "search_legislation")
