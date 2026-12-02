"""Live checks of us_law/pennsylvania.py against the General Assembly's site (7 requests; run only this file).

Expectations marked UNVERIFIED were never seen on the live site; the runner confirms or corrects them.
"""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import pennsylvania as pa

_http.set_min_interval(pa.HOST, pa.MIN_INTERVAL[pa.HOST])


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time taken just before the request is sent, after any throttle sleep, URL,
    status) to show the crawl-delay spacing. Never prints a header, a body or a key."""
    real = httpx.AsyncClient.send

    async def send(self, request, *a, **k):
        t = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        try:
            r = await real(self, request, *a, **k)
        except Exception as e:
            print(f"REQ {t} {request.url} -> {type(e).__name__}")
            raise
        print(f"REQ {t} {request.url} -> {r.status_code}")
        return r
    monkeypatch.setattr(httpx.AsyncClient, "send", send)


async def test_provision():
    # Words from the saved page of 18 Pa.C.S. 2502 (checked 2026-12-01).
    p = await pa.get_legislation_provision("18", "2502")
    assert p.provision == "2502" and p.law_id == "18"
    assert p.text.startswith("§ 2502. Murder.")
    assert "Murder of the first degree" in p.text and "an intentional killing" in p.text
    assert "chpt=25&sctn=2&subsctn=0" in p.url
    assert "not an in-force date" in p.note or "gives no date" in p.note


async def test_wrong_section_never_returned():
    # UNVERIFIED: 18 Pa.C.S. 2503 was never fetched live (only 2502 is saved); the runner confirms it exists.
    # Asking for the neighbour must give that section's own page, not 2502's.
    p = await pa.get_legislation_provision("18", "2503")
    assert p.provision == "2503" and p.text.startswith("§ 2503.")
    assert "§ 2502." not in p.text
    assert "chpt=25&sctn=3&subsctn=0" in p.url


async def test_decimal_section():
    p = await pa.get_legislation_provision("18", "2702.1")
    assert p.provision == "2702.1" and p.text.startswith("§ 2702.1.")
    assert "Assault of law enforcement officer" in p.text


async def test_repealed_section():
    p = await pa.get_legislation_provision("75", "3731")
    assert p.text.startswith("§ 3731.") and "(Repealed)" in p.text
    assert "section 3802 of this title" in p.text
    assert "says Repealed" in p.note


async def test_missing_section_is_not_found():
    with pytest.raises(NotFound):  # the site's HTTP 200 "Error VS-8" page
        await pa.get_legislation_provision("18", "2599")


async def test_missing_decimal_is_not_found():
    with pytest.raises(NotFound):  # the site answers 2502.7 with the page of 2502
        await pa.get_legislation_provision("18", "2502.7")


async def test_title_one_section():
    # UNVERIFIED: 1 Pa.C.S. 101 was never fetched live; only the shape of the answer is asserted.
    p = await pa.get_legislation_provision("1", "101")
    assert p.law_id == "1" and p.provision == "101" and p.text.startswith("§ 101.")


async def test_toc_lists_titles_without_a_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    t = await pa.get_legislation_toc("titles")
    assert len(t.entries) == 74
    assert any(e.title.startswith("Title 18. CRIMES AND OFFENSES") for e in t.entries)


@pytest.mark.parametrize("label", ["10000", "62A01", "99"])
async def test_unverified_numbers_are_refused_without_a_request(monkeypatch, label):
    # Chapters of 100 or more, lettered chapters and sections below 100 were never verified against the live
    # site; the module refuses them before any request.
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await pa.get_legislation_provision("18", label)
