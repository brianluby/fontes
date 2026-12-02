"""Live checks of us_law/minnesota.py against the Revisor of Statutes (5 requests to www.revisor.mn.gov; run only this file).

Requests: test_provision_with_subdivisions 1 (609.02), test_repealed_section 1 (5.31), test_missing_section 1 (1.9999),
test_toc 1 (chapter 1), test_wrong_section_is_never_returned 1 (1.01). The tests after those make no request.
Spacing is the module's MIN_INTERVAL (the project default, no Crawl-delay stated by the site). Limit: 15 per host per file.
All text phrases come from the pages saved on 2026-12-01 (609.02, 5.31, 1.9999 and chapter 1). No expectation here is a
guess; if the Revisor amends 609.02 or 1.01 the phrase may need the runner to update it. There is no search test: the
module has no search (the site's results page is disallowed by robots.txt).
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import minnesota as mn

_http.set_min_interval(mn.HOST, mn.MIN_INTERVAL[mn.HOST])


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


async def test_provision_with_subdivisions():
    p = await mn.get_legislation_provision("609", "609.02")
    assert p.provision == "609.02" and p.law_id == "609" and p.url == "https://www.revisor.mn.gov/statutes/cite/609.02"
    assert p.text.startswith("**609.02 DEFINITIONS.**")
    assert "**Subd. 2. Felony.**" in p.text
    assert '"Felony" means a crime for which a sentence of imprisonment for one year or more may be imposed.' in p.text
    assert "MS 1998 [Repealed, 1999 c 194 s 11]" in p.text      # repealed subdivision 2a stays as the page shows it
    assert "History" not in p.text                             # the history block is left out
    assert "2026 Minnesota Statutes" in p.note and "not the official version" in p.note
    assert "authenticated PDFs" in p.note


async def test_repealed_section():
    p = await mn.get_legislation_provision("5", "5.31")
    assert p.provision == "5.31" and p.text.startswith("**5.31 Repealed.**")
    assert "MS 2024 [Repealed, 2026 c 102 s 18]" in p.text
    assert "is Repealed" in p.note


async def test_missing_section():
    with pytest.raises(NotFound):
        await mn.get_legislation_provision("1", "1.9999")


async def test_toc():
    t = await mn.get_legislation_toc("1")
    assert t.id == "1" and t.title.startswith("Minnesota Statutes, CHAPTER 1. SOVEREIGNTY")
    provs = [e.provision for e in t.entries]
    assert provs[:2] == ["1.01", "1.02"] and "1.0431" in provs and "1.14" in provs
    assert t.entries[0].title == "1.01 EXTENT."
    assert next(e for e in t.entries if e.provision == "1.14").title.startswith("1.14 [Repealed")


async def test_wrong_section_is_never_returned():
    # asking for 1.01 gives 1.01's own words, and none of 609.02's
    p = await mn.get_legislation_provision("1", "1.01")
    assert p.provision == "1.01" and p.url.endswith("/statutes/cite/1.01") and p.text.startswith("**1.01 EXTENT.**")
    assert "The sovereignty and jurisdiction of this state extend to all places within its boundaries" in p.text
    assert "DEFINITIONS" not in p.text and "Felony" not in p.text


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await mn.get_legislation_provision("609", "609-02")
    with pytest.raises(BadRequest, match="chapter 1, not chapter 609"):
        await mn.get_legislation_provision("609", "1.01")


def test_no_search():
    assert not hasattr(mn, "search_legislation")
