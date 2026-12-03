"""Live checks of us_law/new_jersey.py against the Legislature's statute database (10 requests to lis.njleg.state.nj.us;
run only this file).

Requests: test_provision 3 (2C:11-3: title list, Title 2C list, the section), test_wrong_section_is_never_returned 3
(1:1-1), test_missing_section 2 (2C:11-999: title list, Title 2C list), test_toc 2 (Title 2C). The tests after those make
no request. Spacing is the module's MIN_INTERVAL (the project default; robots.txt allows everything and has no
Crawl-delay). Limit: 15 per host per file.
All text phrases come from the pages saved on 2026-12-03 (the Title 2C list, 2C:11-3, 1:1-1). If the Legislature amends
those sections the phrases may need the runner to update them. There is no search test: the module has no search (the
site's search is a JavaScript form and no results URL was seen).
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import new_jersey as nj

_http.set_min_interval(nj.HOST, nj.MIN_INTERVAL[nj.HOST])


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
    p = await nj.get_legislation_provision("2C", "N.J.S.A. 2C:11-3")
    assert p.provision == "2C:11-3" and p.law_id == "2C" and p.as_of == ""
    assert p.law_title == "New Jersey Statutes, Title 2C: THE NEW JERSEY CODE OF CRIMINAL JUSTICE"
    assert p.url.startswith("https://lis.njleg.state.nj.us/nxt/gateway.dll/statutes/1/") and "document-frame.htm" in p.url
    assert p.text.startswith("**2C:11-3 Murder.**")
    assert "criminal homicide constitutes murder when:" in p.text
    assert "The actor purposely causes death or serious bodily injury resulting in death; or" in p.text
    assert "In a sentencing proceeding conducted pursuant to this section, the display of a photograph of the victim" in p.text
    assert "unannotated" in p.note and "does not say it is the official version" in p.note


async def test_wrong_section_is_never_returned():
    # asking for 1:1-1 gives 1:1-1's own words, and none of 2C:11-3's
    p = await nj.get_legislation_provision("1", "1:1-1")
    assert p.provision == "1:1-1" and p.text.startswith("**1:1-1. General rules of construction**")
    assert "In the construction of the laws and statutes of this state" in p.text
    assert "murder" not in p.text.lower()


async def test_missing_section():
    with pytest.raises(NotFound):
        await nj.get_legislation_provision("2C", "2C:11-999")


async def test_toc():
    t = await nj.get_legislation_toc("2C")
    assert t.id == "2C" and t.title == "New Jersey Statutes, Title 2C: THE NEW JERSEY CODE OF CRIMINAL JUSTICE"
    provs = [e.provision for e in t.entries]
    assert provs[:2] == ["2C:1-1", "2C:1-2"] and "2C:11-3" in provs and "2C:11-3a" in provs
    assert t.entries[0].title == "2C:1-1 Short title; rules of construction"
    assert next(e for e in t.entries if e.provision == "2C:11-3").title == "2C:11-3 Murder."


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await nj.get_legislation_provision("2C", "11-3")
    with pytest.raises(BadRequest, match="Title 39, not Title 2C"):
        await nj.get_legislation_provision("2C", "39:4-50")


def test_no_search():
    assert not hasattr(nj, "search_legislation")
