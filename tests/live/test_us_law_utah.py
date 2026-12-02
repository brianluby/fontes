"""Live checks of us_law/utah.py against the Utah Legislature's code pages (at most 8 requests to le.utah.gov; run only this file).

Each lookup costs 2 requests (a shell page, then the versioned content file), spaced 10 s by robots.txt's Crawl-delay
(MIN_INTERVAL), so one run takes about 2.5 minutes. Requests: test_provision 2 (78B-6-201), test_missing_section 1
(78B-6-101: an empty versionArr), test_wrong_chapter_folder 1 (Chapter99: HTTP 404), test_toc_part 2 (78B-6-2),
test_toc_chapter 2 (78B-6). The tests after those make no request. Limit: 15 per host per file.
All phrases come from pages saved on 2026-12-02 (78B-6-S201, its content file, the part 78B-6-2 and the chapter 78B-6
content files, and the empty shell of 78B-6-S101). If the Legislature amends 78B-6-201 a phrase may need the runner to update
it. There is no search test: the module has no search (/solrsearch.jsp was not probed; see the module docstring).
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import utah as ut

_http.set_min_interval(ut.HOST, ut.MIN_INTERVAL[ut.HOST])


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
    p = await ut.get_legislation_provision("78B-6", "78B-6-201")
    assert p.provision == "78B-6-201" and p.law_id == "78B-6"
    assert p.url.startswith("https://le.utah.gov/xcode/Title78B/Chapter6/C78B-6-S201_")
    assert p.text.startswith("**78B-6-201. Title.**")
    assert 'This part is known as the "Alternative Dispute Resolution Act."' in p.text
    assert "Judicial Code" in p.law_title and "Particular Proceedings" in p.law_title
    assert "Utah Legislature" in p.note and "official electronic record" in p.note
    # asking for 201 never gives another section's words
    assert "78B-6-202" not in p.text and "Definitions" not in p.text


async def test_missing_section():
    with pytest.raises(NotFound):
        await ut.get_legislation_provision("78B-6", "78B-6-101")      # chapter 6 has no part 1: the shell lists no version


async def test_wrong_chapter_folder():
    with pytest.raises(NotFound):
        await ut.get_legislation_provision("78B-99", "78B-99-201")


async def test_toc_part():
    t = await ut.get_legislation_toc("78B-6-2")
    assert t.id == "78B-6-2" and "Alternative Dispute Resolution Act" in t.title
    provs = [e.provision for e in t.entries]
    assert provs[:2] == ["78B-6-201", "78B-6-202"] and "78B-6-209" in provs
    assert t.entries[0].title == "Section 201 Title."
    assert "Dispute Resolution Account -- Appropriation." in next(e for e in t.entries if e.provision == "78B-6-209").title


async def test_toc_chapter():
    t = await ut.get_legislation_toc("78B-6")
    titles = [e.title for e in t.entries]
    assert "Part 2 Alternative Dispute Resolution Act [78B-6-2]" in titles
    assert "Part 8a Expungement of Eviction Records [78B-6-8a]" in titles
    assert "Part 3 Contempt [78B-6-3]" in titles


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await ut.get_legislation_provision("78B-6", "78B-6")
    with pytest.raises(BadRequest, match="not inside"):
        await ut.get_legislation_provision("76", "78B-6-201")
