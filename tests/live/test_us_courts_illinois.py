"""Illinois courts against the official site (illinoiscourts.gov and its blob host for PDFs).

Request budget for the whole file: 8 requests, at most 10. Both RSS feeds are read once (2) and
cached for the rest of the file; each opinion read is 2 more (the PDF address redirects to the blob
host): the first Supreme item, the first appellate item, and the known item People v. Finney.
Search, the missing ids and the empty-answer disclosure use the cached feeds and make no request.
"""
import re

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_courts import illinois


async def test_illinois_listing_and_opinion():
    for host, s in illinois.MIN_INTERVAL.items():
        _http.set_min_interval(host, s)
    illinois._feeds.clear()
    r = await illinois.search_caselaw("", limit=100, page=1, filters={})
    assert r.total and r.total > 100 and r.incomplete
    first_supreme = next(h for h in r.items if h.court == "Supreme Court")
    d = await illinois.get_decision(first_supreme.id)    # feeds are cached: PDF requests only
    assert d.id == first_supreme.id and d.text and first_supreme.id.lower() in " ".join(d.text.lower().split())
    with pytest.raises(NotFound):
        await illinois.get_decision("2001 IL 000001")    # cached feed: no request


async def test_illinois_appellate_opinion():
    """First Rule 23 or Opinion item of the live appellate feed (no hardcoded citation): feed is cached, PDF requests only."""
    for host, s in illinois.MIN_INTERVAL.items():
        _http.set_min_interval(host, s)
    items = await illinois._feed("appellate")
    item = next(i for i in items if re.search(r"rule 23|opinion", i["type"], re.I))
    d = await illinois.get_decision(item["cite"])
    assert d.id == item["cite"] and "Appellate" in d.court
    assert len(d.text) > 1000
    assert " ".join(item["cite"].lower().split()) in " ".join(d.text.lower().split())
    assert " " not in d.url and "(" not in d.url


# Known item, checked by hand against the court's own PDF (read 2026-12-01): People v. Finney,
# Supreme Court, filed 2026-11-19, docket 132703. The feeds hold only the newest 100 opinions of each
# court, so once it has aged out of its feed this test skips and says why (the not-found message is
# checked first); replace it then with a current item verified against the court's page.
KNOWN = "2026 IL 132703"


async def test_illinois_known_opinion_header_and_text():
    for host, s in illinois.MIN_INTERVAL.items():
        _http.set_min_interval(host, s)
    try:
        d = await illinois.get_decision(KNOWN)
    except NotFound as e:
        assert "newest 100" in str(e) and "does not show the opinion does not exist" in str(e)
        pytest.skip(f"{KNOWN} is no longer in the court's feed; pick a current verified item")
    assert d.id == KNOWN == d.case_number
    assert d.title == "People v. Finney" and d.court == "Supreme Court" and d.date == "2026-11-19"
    assert d.metadata["Docket"] == "132703" and d.metadata["Status"] == "Slip opinion"
    flat = " ".join(d.text.split())
    assert flat.startswith(KNOWN) and "(Docket No. 132703)" in flat
    assert "JOHN W. FINNEY, Appellant" in flat and "Opinion filed November 19, 2026" in flat
    assert d.url.startswith("https://www.illinoiscourts.gov/resources/") and d.url.endswith(".pdf")


async def test_illinois_search_finds_known_item_and_nothing_else_for_it():
    for host, s in illinois.MIN_INTERVAL.items():
        _http.set_min_interval(host, s)
    r = await illinois.search_caselaw("finney", limit=10, page=1, filters={})
    if not r.items:
        pytest.skip("Finney is no longer in the feeds (see KNOWN)")
    assert any(h.id == KNOWN and h.title == "People v. Finney" for h in r.items)
    for h in r.items:     # every hit really contains the word in its name, citation or court
        assert "finney" in f"{h.title} {h.case_number} {h.court}".lower()
    assert r.incomplete and "No full-text search" in r.note


async def test_illinois_empty_search_says_it_is_not_a_finding():
    for host, s in illinois.MIN_INTERVAL.items():
        _http.set_min_interval(host, s)
    r = await illinois.search_caselaw("zzqxv plugh wibble", limit=10, page=1, filters={})
    assert r.items == [] and r.total == 0 and r.incomplete
    assert "NOT a finding that no opinion deals with the subject" in r.note


async def test_illinois_missing_ids_not_found_never_a_neighbour():
    for host, s in illinois.MIN_INTERVAL.items():
        _http.set_min_interval(host, s)
    for cite in ("2001 IL 000001", "2001 IL App (1st) 000001-U"):     # cached feeds: no request
        with pytest.raises(NotFound) as e:
            await illinois.get_decision(cite)
        assert "newest 100" in str(e.value) and "does not show the opinion does not exist" in str(e.value)
    # The right court in the wrong form is refused, not guessed.
    with pytest.raises(BadRequest):
        await illinois.get_decision("2026 IL")
