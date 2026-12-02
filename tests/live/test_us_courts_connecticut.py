"""Connecticut Supreme and Appellate Court opinions against www.jud.ct.gov (2026 lists).

The site's terms say it was not designed for high volume automated searches; this file reads one
opinion at a time and keeps its budget small. Request budget for the whole file: about 12 (the module
keeps nothing between calls): search_caselaw reads 2 list pages, each get_decision reads 1 list page
and 1 PDF (the missing-id and wrong-docket tests read the list only).
"""
import re

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_courts import connecticut as ct

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    _http.set_min_interval(ct.HOST, ct.MIN_INTERVAL[ct.HOST])


async def test_search_then_get_decision():
    r = await ct.search_caselaw("sharpley", limit=5, page=1, filters={"year": 2026, "court": "supreme"})
    hit = next(h for h in r.items if h.case_number == "SC21169")
    d = await ct.get_decision(hit.id)
    assert d.id == hit.id == "2026-SC21169" and "Sharpley" in d.title
    assert d.text.startswith("PER CURIAM.") and "certification was improvidently granted" in d.text
    assert "Procedural History" not in d.text and "nolo contendere to the charge" in re.sub(r"\s+", " ", d.text)
    assert "geographical area" not in d.text and "Mullins, C. J." not in d.text            # syllabus/caption left out
    assert d.date == "2026-11-24" and d.court == "Supreme Court of Connecticut"
    assert d.url.startswith("https://www.jud.ct.gov/external/supapp/Cases/") and d.url.endswith(".pdf")


async def test_appellate_opinion_header_matches_docket():
    d = await ct.get_decision("2026-AC48345")
    assert d.text.startswith("WESTBROOK, J.") and "for purposes of invoking the appellate jurisdiction" not in re.sub(r"\s+", " ", d.text)
    assert "We disagree with the plaintiff and affirm the judgment of the court." in re.sub(r"\s+", " ", d.text)
    assert "Syllabus" not in d.text[:200] and "Held:" not in d.text   # headnote left out
    assert "MCKENNA" in d.title.upper()
    assert d.court == "Appellate Court of Connecticut"


async def test_bare_docket_finds_this_years_opinion():
    d = await ct.get_decision("SC21169")
    assert d.id == "2026-SC21169"


async def test_missing_docket_is_not_found():
    with pytest.raises(NotFound):
        await ct.get_decision("2026-SC29999")


async def test_wrong_year_never_answers_with_another_opinion():
    # SC21169 is on the 2026 list only; the 2025 list has no such docket.
    with pytest.raises(NotFound):
        await ct.get_decision("2025-SC21169")


async def test_bad_id():
    with pytest.raises(BadRequest):
        await ct.get_decision("State v. Sharpley")
