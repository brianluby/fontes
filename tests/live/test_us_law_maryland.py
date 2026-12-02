"""Live checks of us_law/maryland.py against the Maryland General Assembly site (6 requests to mgaleg.maryland.gov; run only this file).

Requests: test_section 1 (gcr 3-202), test_constitution_section 1 (c0 1), test_missing_section 1 (gcr 99-999),
test_repealed_section_reads_as_not_found 1 (gcr 2-202), test_toc 1 (GetSections for gcr),
test_wrong_section_is_never_returned 1 (gcr 1-101). The tests after those make no request.
Spacing is the module's MIN_INTERVAL (the project default; the site has no robots.txt, so no Crawl-delay). Limit: 15 per host per file.
All text phrases come from the pages saved on 2026-12-02 (Criminal Law 3-202 and 1-101, Declaration of Rights 1, the
Criminal Law section list). No expectation here is a guess; if the legislature amends 3-202 or 1-101 the phrase may need the
runner to update it. There is no search test: the module has no search (no search was used; the site's full-text search
was not read against robots or terms and is left out).
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import maryland as md

_http.set_min_interval(md.HOST, md.MIN_INTERVAL[md.HOST])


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


async def test_section():
    p = await md.get_legislation_provision("gcr", "3-202")
    assert p.provision == "3-202" and p.law_id == "gcr"
    assert p.url == "https://mgaleg.maryland.gov/mgawebsite/Laws/StatuteText?article=gcr&section=3-202"
    assert p.text.startswith("**§3-202.**")
    assert "A person may not commit an assault by intentionally strangling another." in p.text
    assert ("A person who violates this section is guilty of the felony of assault in the first degree and on "
            "conviction is subject to imprisonment not exceeding 25 years.") in p.text
    assert "Previous" not in p.text and "Next" not in p.text
    assert "not the official law" in p.note and "Session Laws prevail" in p.note


async def test_constitution_section():
    p = await md.get_legislation_provision("c0", "1")
    assert p.provision == "1" and p.text.startswith("**§1.**")
    assert "That all Government of right originates from the People" in p.text
    assert p.law_title == "Maryland Code, Declaration of Rights Article"


async def test_missing_section():
    with pytest.raises(NotFound):
        await md.get_legislation_provision("gcr", "99-999")


async def test_repealed_section_reads_as_not_found():
    # 2-202 is skipped by the site's own section list for Criminal Law (2-201 is followed by 2-203)
    with pytest.raises(NotFound):
        await md.get_legislation_provision("gcr", "2-202")


async def test_toc():
    t = await md.get_legislation_toc("gcr")
    assert t.id == "gcr" and t.title == "Maryland Code, Criminal Law Article"
    provs = [e.provision for e in t.entries]
    assert provs[:3] == ["1-101", "1-201", "1-202"] and "3-202" in provs and "3-101.1" in provs
    assert "2-202" not in provs and len(provs) > 500
    assert t.entries[0].title == "§1-101"


async def test_wrong_section_is_never_returned():
    # asking for 1-101 gives 1-101's own words, and none of 3-202's
    p = await md.get_legislation_provision("gcr", "1-101")
    assert p.provision == "1-101" and p.url.endswith("article=gcr&section=1-101") and p.text.startswith("**§1-101.**")
    assert "“County” means a county of the State or Baltimore City." in p.text
    assert "strangling" not in p.text


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await md.get_legislation_provision("gcr", "3.202")
    with pytest.raises(BadRequest):
        await md.get_legislation_provision("criminal law", "3-202")
    with pytest.raises(BadRequest):
        await md.get_legislation_toc("zz")


def test_no_search():
    assert not hasattr(md, "search_legislation")
