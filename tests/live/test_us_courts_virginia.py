"""Virginia Supreme Court and Court of Appeals opinions against vacourts.gov.

About 7 GETs, each PDF redirecting once (so about 12 on the wire to www.vacourts.gov, 2 to webdev.vacourts.gov): the
two listings (2.7 MB and 1.8 MB, read once and kept) and five PDFs. Lock www.vacourts.gov and webdev.vacourts.gov before running; never request /search/.
"""
import pytest

from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_courts import virginia as va

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _fresh():
    va._lists.clear()


async def test_supreme_record_read_and_header_checked_against_the_pdf():
    d = await va.get_decision("250051")
    head = " ".join(d.text[:3000].split())
    assert d.id == "250051" and d.court == va.COURTS["supreme"] and d.date == "2026-11-25"
    assert "Record No. 250051" in head and "GINEVAN" in head.upper() and "NOVEMBER 25, 2026" in head.upper()
    assert "Ginevan" in d.title and d.url == "https://www.vacourts.gov/opinions/opnscvwp/1250051.pdf"
    assert len(d.text) > 5000
    assert "no terms page was found on vacourts.gov" in d.note.lower() and "court's own posted opinions" in d.note


async def test_appeals_record_read_and_header_checked_against_the_pdf():
    d = await va.get_decision("2181-25-4")
    head = " ".join(d.text[:3000].split())
    assert d.id == "2181-25-4" and d.court == va.COURTS["appeals"] and d.date == "2026-11-24"
    assert "COURT OF APPEALS OF VIRGINIA" in head.upper() and "Record No. 2181-25-4" in head
    assert "O'DONNELL" in head.upper().replace("’", "'") and "O'Donnell" in d.title


async def test_search_by_name_and_record_number_finds_the_same_items():
    for query, rid in (("ginevan", "250051"), ("250051", "250051"), ("o'donnell loudoun", "2181-25-4"),
                       ("2181254", "2181-25-4")):
        r = await va.search_caselaw(query, limit=10, page=1, filters={})
        assert rid in [h.id for h in r.items], (query, [h.id for h in r.items])
        assert r.incomplete and "names, record numbers and dates" in r.note
        assert "no terms page was found on vacourts.gov" in r.note.lower()
    hit = next(h for h in (await va.search_caselaw("ginevan", limit=10, page=1, filters={})).items
               if h.id == "250051")
    assert hit.court == va.COURTS["supreme"] and hit.case_number == "250051"


async def test_missing_record_is_not_found_and_bad_id_is_refused():
    for rid in ("999999", "9999-99-9"):
        with pytest.raises(NotFound):
            await va.get_decision(rid)
    with pytest.raises(BadRequest):
        await va.get_decision("Ginevan v. Commonwealth")


async def test_wrong_item_is_never_returned():
    hits = (await va.search_caselaw("koski republican national committee", limit=10, page=1, filters={})).items
    assert len(hits) >= 2 and all("@" in h.id for h in hits)   # one record, several PDFs: the plain record is refused
    with pytest.raises(BadRequest):
        await va.get_decision(hits[0].id.split("@")[0])
    for h in hits[:2]:
        d = await va.get_decision(h.id)
        assert d.id == h.id and "Record No. 260169" in " ".join(d.text[:3000].split()) and d.url == h.url


async def test_zero_hits_say_it_is_not_a_finding():
    r = await va.search_caselaw("zzqxjkv nosuchcase", limit=5, page=1, filters={})
    assert r.items == [] and r.total == 0
    assert "NOT a finding that no opinion deals with the subject" in r.note
