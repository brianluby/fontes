"""Live checks of us_law/vermont.py against the Vermont Statutes Online (at most 8 requests to legislature.vermont.gov;
run only this file).

Requests: test_provision_by_chapter_id 1 (section 12/023/00512), test_provision_by_title_id 2 (title 12 page, then
00555a), test_repealed_section 1 (00595), test_missing_section 1 (00999), test_wrong_section_is_never_returned 1 (00513),
test_toc_of_chapter 1 (chapter 12/023), test_toc_of_title 1 (title 12; none if the 1 h cache still holds the page).
The other tests make no request. Spacing is the module's MIN_INTERVAL, 30 s (robots.txt Crawl-delay: 30), so the file
takes about 4 minutes. Limit: 15 per host per file.
All text phrases come from the pages saved on 2026-12-03 (12 V.S.A. 512, 555a, 595, 999, chapter 023, title 12). No
expectation here is a guess; if the legislature amends 512 the phrase may need the runner to update it. There is no
search test: the module has no search (the site's search form needs a session token and was not used).
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import vermont as vt

_http.set_min_interval(vt.HOST, vt.MIN_INTERVAL[vt.HOST])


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


async def test_provision_by_chapter_id():
    p = await vt.get_legislation_provision("12/023", "512")
    assert p.provision == "512" and p.law_id == "12/023"
    assert p.url == "https://legislature.vermont.gov/statutes/section/12/023/00512"
    assert p.text.startswith("**§ 512. Assault and battery; false imprisonment; slander and libel; injuries to person or property**")
    assert "Actions for the following causes shall be commenced within three years after the cause of action accrues, and not after:" in p.text
    assert "(3) slander and libel;" in p.text
    assert "unofficial copy of the Vermont Statutes Annotated" in p.note and "2026 session" in p.note
    assert "Court Procedure" in p.law_title and "Limitation of Time for Commencement of Actions" in p.law_title


async def test_provision_by_title_id():
    p = await vt.get_legislation_provision("12", "12 V.S.A. § 555a")
    assert p.provision == "555a" and p.law_id == "12/023"
    assert p.text.startswith("**§ 555a. Fraudulent transfers**")
    assert "Limitations of actions with respect to fraudulent transfers or obligations under 9 V.S.A. chapter 57" in p.text


async def test_repealed_section():
    p = await vt.get_legislation_provision("12/023", "595")
    assert p.provision == "595" and p.text.startswith("**§ 595. Repealed.")
    assert "1971, No. 185 (Adj. Sess.), § 237, eff. March 29, 1972." in p.text
    assert "Repealed" in p.note


async def test_missing_section():
    with pytest.raises(NotFound):
        await vt.get_legislation_provision("12/023", "999")


async def test_section_outside_every_chapter_is_not_found():
    with pytest.raises(NotFound):       # 12 V.S.A. has no chapter holding section 300 (title page: 251, then 401)
        await vt.get_legislation_provision("12", "300")


async def test_wrong_section_is_never_returned():
    p = await vt.get_legislation_provision("12/023", "513")
    assert p.provision == "513" and p.text.startswith("**§ 513.") and "§ 512." not in p.text.split("\n")[0]
    assert p.url.endswith("/00513")


async def test_toc_of_chapter():
    t = await vt.get_legislation_toc("12/023")
    assert t.id == "12/023" and "Limitation of Time for Commencement of Actions" in t.title
    provs = [e.provision for e in t.entries if e.provision]
    assert provs[0] == "461" and "512" in provs and "555a" in provs and provs[-1] == "595"
    assert any(e.title == "Subchapter 001: Generally" for e in t.entries)
    assert any(e.title.startswith("§ 595. Repealed.") for e in t.entries)


async def test_toc_of_title():
    t = await vt.get_legislation_toc("12")
    assert t.id == "12" and t.title == "Vermont Statutes Annotated, Title 12: Court Procedure"
    titles = [e.title for e in t.entries]
    assert titles[0] == "Chapter 001: Rules of Court [12/001] (§§ 1 - 5)"
    assert "Chapter 023: Limitation of Time for Commencement of Actions [12/023] (§§ 461 - 595)" in titles


async def test_bad_ids_make_no_request():
    with pytest.raises(BadRequest):
        await vt.get_legislation_provision("12-023", "512")
    with pytest.raises(BadRequest):
        await vt.get_legislation_provision("12/023", "2-201")
