"""Vermont citations against Lexifina's record (no key; Lexifina allows 1 call per second, which lexifina.py sets for
the host on import). At most 14 requests in all (3 + 1 + 4 + up to 5 + 1). Verified by the builder from saved output: 9 V.S.A. 2453 (file
title-9/sec-2453.md, heading "Practices prohibited; antitrust and consumer protection", official text
https://legislature.vermont.gov/statutes/title/09). NOT verified until the runner reads it: 12 V.S.A. 1 and the
hyphenated 9A case; the runner must record which outcome each gave."""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http, lexifina, us_cite as C
from world_legal_mcp.base import NotFound
from world_legal_mcp.jurisdictions import us_states as U

pytestmark = pytest.mark.skipif(not lexifina.enabled(), reason="needs Lexifina (WLM_LEXIFINA is 0)")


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


async def _rows(cite):
    return await C.rows(*C.parse(cite))


async def test_9_vsa_2453_is_read_and_its_text_checked():
    p = await U.UnitedStatesStates().get_legislation_provision("united-states/vermont/acts/title-9", "2453")
    assert "Practices prohibited; antitrust and consumer protection" in p.text
    assert p.provision == "sec-2453"
    # the answer opens with a path header; the number is on the "Cite as:" line and on the section heading line
    cite = next(l for l in p.text.split("\n") if l.startswith("Cite as:"))
    assert cite.startswith("Cite as: \u00a7 2453. Practices prohibited")
    head = next(l for l in p.text.split("\n") if l.startswith("# "))
    assert C.has_number(head.lstrip("# "), "2453")
    # the record's cite.official_url (us_states.py: official_url or lexifina.REPO) is the legislature's page for the title
    assert p.url.startswith("https://legislature.vermont.gov/statutes/") and p.url.endswith("title/09"), p.url


async def test_12_vsa_1_found_with_heading_1_or_notfound_never_another_section():
    # Unverified prediction (title-12/sec-0001.md, "§ 1. Rules of pleading..."): the runner records which happened.
    got = await _rows("12 V.S.A. § 1")
    print("LIVE 12 V.S.A. 1 ->", got)
    assert got == [] or (len(got) == 1 and C.has_number(got[0]["heading"], "1") and got[0]["path"].endswith("title-12/sec-0001.md"))
    # Second check, what the 2026-12-02 live run found (built by us_cite._vermont_path: a regular title-12/sec-0001.md guess read directly).
    assert got == [{"path": "united-states/vermont/acts/title-12/sec-0001.md",
                    "heading": "\u00a7 1. Rules of pleading, practice, and procedure; forms"}]


async def test_absent_section_and_title_without_folder_give_nothing_or_notfound():
    assert await _rows("9 V.S.A. § 99999") == []
    assert await _rows("34 V.S.A. § 1") == []      # the record lists no title-34 folder (toc read 2026-12-01)
    with pytest.raises(NotFound):
        await U.UnitedStatesStates().get_legislation_provision("united-states/vermont/acts/title-9", "99999")


async def test_hyphenated_number_maps_or_gives_nothing():
    # The file name for a hyphenated Title 9A number was never seen; whatever comes back must carry that number.
    got = await _rows("9A V.S.A. § 1-101")
    print("LIVE 9A V.S.A. 1-101 ->", got)
    assert all(C.has_number(r["heading"], "1-101") for r in got)
    # Second check, what the live run found. _vermont_path returns "" for "1-101" (its pattern is digits and one letter),
    # so this file was found by the generic find_provision search, not by a built path.
    assert got == [{"path": "united-states/vermont/acts/title-9a/sec-0001-0101.md",
                    "heading": "\u00a7 1-101. Short titles"}]


async def test_a_neighbouring_section_is_never_returned():
    for cite, number in (("9 V.S.A. § 245", "245"),):
        got = await _rows(cite)
        assert all(C.has_number(r["heading"], number) for r in got), (cite, got)
