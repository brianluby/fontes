"""Live checks of us_law/south_dakota.py against the South Dakota Legislature (6 requests to sdlegislature.gov; run only this file).

Requests: test_provision 1 (22-18-1), test_repealed_section 1 (22-5-9), test_missing_section 1 (22-18-9999),
test_chapter_toc 1 (chapter 22-18), test_title_toc 1 (title 22), test_wrong_section_is_never_returned 1 (22-18-1.1).
The tests after those make no request. Spacing is the module's MIN_INTERVAL (the project default: robots.txt names no
Crawl-delay). Limit: 15 per host per file.
All text phrases come from the pages saved on 2026-12-02 under research/w3-south-dakota/ (sec.html and the
/api/Statutes/Statute/ answers for 22-18-1, 22-5-9, 22-18 and 22): none is a guess. If the Legislature amends one of
those sections the phrase may need the runner to update it.
There is no search test: the module has no search (the site's statute search is a Google custom search box, not an API).
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import south_dakota as sd

_http.set_min_interval(sd.HOST, sd.MIN_INTERVAL[sd.HOST])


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
    p = await sd.get_legislation_provision("22-18", "22-18-1")
    assert p.provision == "22-18-1" and p.law_id == "22" and p.url == "https://sdlegislature.gov/Statutes/22-18-1"
    assert p.text.startswith("**22-18-1. Simple assault--Violation as misdemeanor--Third or subsequent offense a felony")
    assert "A person is guilty of simple assault, a Class 1 misdemeanor, if the person:" in p.text
    assert "(2) Recklessly causes bodily injury to another;" in p.text
    assert "Source: SDC 1939" in p.text
    assert "printed version of the Code will prevail" in p.note and "not the official printed version" in p.note


async def test_repealed_section():
    p = await sd.get_legislation_provision("22", "22-5-9")
    assert p.provision == "22-5-9" and p.text.startswith("**22-5-9. Repealed.**")
    assert "repealed or transferred" in p.note


async def test_missing_section():
    with pytest.raises(NotFound):
        await sd.get_legislation_provision("22-18", "22-18-9999")


async def test_chapter_toc():
    t = await sd.get_legislation_toc("22-18")
    assert t.id == "22-18" and t.title == "South Dakota Codified Laws, Chapter 22-18 ASSAULTS AND PERSONAL INJURIES"
    provs = [e.provision for e in t.entries]
    assert provs[:3] == ["22-18-1", "22-18-1.1", "22-18-1.2"] and "22-18-7" in provs and "22-18-27" in provs
    assert t.entries[1].title == "Aggravated assault--Penalty."
    assert any(e.title.startswith("22-18-7 to 22-18-25. Repealed by SL 1976, ch 158") for e in t.entries)


async def test_title_toc():
    t = await sd.get_legislation_toc("22")
    assert t.id == "22" and t.title.startswith("South Dakota Codified Laws, Title 22 CRIMES")
    titles = [e.title for e in t.entries]
    assert titles[0] == "Definitions And General Provisions [22-1]"
    assert "Assaults And Personal Injuries [22-18]" in titles and "Hypnotism [Repealed] [22-20]" in titles


async def test_wrong_section_is_never_returned():
    p = await sd.get_legislation_provision("22-18", "22-18-1.1")     # 22-18-1 is the page a loose match would give
    assert p.provision == "22-18-1.1" and p.text.startswith("**22-18-1.1. Aggravated assault--Penalty.")
    assert "Simple assault" not in p.text.split("\n\n")[0]


async def test_malformed_ids_make_no_request():
    with pytest.raises(BadRequest):
        await sd.get_legislation_provision("22-18", "22-018-1")
    with pytest.raises(BadRequest):
        await sd.get_legislation_toc("22-18-1")
