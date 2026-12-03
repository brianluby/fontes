"""Ohio courts against supremecourt.ohio.gov (the Reporter of Decisions search form and its PDFs).

Request budget for the whole file: 22 requests. Each lookup is a form GET plus a POST, plus the PDF for
a hit: Cleavenger twice (6), the search (2), the search's first hit (3), a missing WebCite (2), the
mismatch/bad-id tests (0 to 2), the appeals filter search (2), a Court of Appeals opinion (3).
"""
import re

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_courts import ohio

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    _http.set_min_interval(ohio.HOST, ohio.MIN_INTERVAL[ohio.HOST])


async def test_known_opinion_passage_and_header():
    d = await ohio.get_decision("2026-Ohio-4747")
    assert d.id == "2026-Ohio-4747" and d.court == ohio.COURT and d.date == "2026-12-02"
    assert "Cleavenger" in d.title and "2025-0382" in d.case_number
    assert re.search(r"2026[\s-]*Ohio[\s-]*4747", d.text[:3000], re.I)
    assert "motion to declare Cleavenger to be a vexatious litigator" in " ".join(d.text.split())
    assert d.url == "https://www.supremecourt.ohio.gov/rod/docs/pdf/0/2026/2026-Ohio-4747.pdf"


async def test_search_finds_it_and_round_trips():
    r = await ohio.search_caselaw("Cleavenger public records", limit=10, page=1, filters={"year_from": 2026})
    hit = next(h for h in r.items if h.id == "2026-Ohio-4747")
    assert "Cleavenger" in hit.title and hit.court == ohio.COURT
    assert all("case announcements" not in h.title.lower() for h in r.items)
    d = await ohio.get_decision(hit.id)
    assert d.id == hit.id and d.url == hit.url


async def test_missing_webcite_is_not_found():
    with pytest.raises(NotFound):
        await ohio.get_decision("2026-Ohio-99999")


async def test_other_id_forms_never_return_another_opinion():
    with pytest.raises(BadRequest):
        await ohio.get_decision("State ex rel. Cleavenger v. Mason")
    d = await ohio.get_decision("2026 Ohio 4747")
    assert d.id == "2026-Ohio-4747" and "Cleavenger" in d.title


async def test_court_of_appeals_opinion_reads():
    # Unverified when written: whether district PDFs show their WebCite on the first page.
    r = await ohio.search_caselaw("eviction", limit=5, page=1, filters={"court": "8", "year_from": 2026})
    assert r.items and all("Eighth District" in h.court for h in r.items)
    d = await ohio.get_decision(r.items[0].id)
    assert d.id == r.items[0].id and d.court == "Eighth District Court of Appeals" and len(d.text) > 1000
