"""Virginia appellate opinions, offline: the two listings are tiny fixtures in the court's own markup, the PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp import us_courts
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import virginia as va

FIX = Path(__file__).parent / "fixtures" / "us_courts"
SC_HTML = (FIX / "va_scndex.html").read_bytes()
CA_HTML = (FIX / "va_wpcap.html").read_bytes()
P = "https://www.vacourts.gov/opinions/"


class _Calls(list):
    texts: dict


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


PDFS = {
    P + "opnscvwp/1250051.pdf": "PRESENT: Powell, C.J.\nDEREK WADE GINEVAN\nv.\nOPINION BY\nNOVEMBER 25, 2026\nRecord No. 250051\nFROM THE COURT OF APPEALS OF VIRGINIA\nbody",
    P + "opnscvwp/1250268.pdf": "VIRGINIA:\nIn the Supreme Court of Virginia held at Richmond on Wednesday, the 25th day of November, 2026.\nRecord No. 250268\nCourt of Appeals No. 0305-24-4\norder",
    P + "opnscvwp/1260169.pdf": "VIRGINIA:\non Wednesday, the 4th day of March, 2026.\nagainst Record No. 260169\nstay",
    P + "opnscvwp/1260169d.pdf": "VIRGINIA:\non Tuesday, the 17th day of March, 2026.\nagainst Record No. 260169\nclarify",
    P + "opnscvwp/1250174.pdf": "PRESENT: All the Justices\nANTLE\nv. Record No. 250174\nCOMMONWEALTH\nv. Record No. 250190\nANTLE\nOPINION BY JUNE 4, 2026",
    P + "opnscvwp/1250303.pdf": "PRESENT: All the Justices\nRecord No. 250999\nsomeone else's opinion",
    P + "opnscvwp/1260269.pdf": "Record No. 260269\nbody",
    P + "opnscvwp/1042716.pdf": "Record No. 042716\nbody",
    P + "opncavwp/2181254.pdf": "COURT OF APPEALS OF VIRGINIA\nRecord No. 2181-25-4\nPresent: Judges\nOpinion Issued November 24, 2026\nPUBLISHED OPINION",
    P + "opncavwp/0813253.pdf": "COURT OF APPEALS OF VIRGINIA\nRecord No. 0813-25-3\nOpinion Issued November 17, 2026",
    P + "opncavwp/0981254.pdf": "COURT OF APPEALS OF VIRGINIA\nRecord No. 0981-25-4\nbody",
    P + "opncavwp/0077254.pdf": "COURT OF APPEALS OF VIRGINIA\nRecord No. 0077-25-4\nOpinion Issued May 12, 2026\nbody",
}


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    va._lists.clear()
    calls = _Calls()
    texts = dict(PDFS)

    async def get(url, **kw):
        calls.append(url)
        if url == va.INDEX["supreme"]:
            return _R(SC_HTML)
        if url == va.INDEX["appeals"]:
            return _R(CA_HTML)
        if url in texts:
            return _R(b"%PDF-stub " + url.encode())
        return _R(b"", 404)

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: texts.get(b.decode().split(" ", 1)[1], ""))
    calls.texts = texts
    yield calls
    va._lists.clear()


def test_registered_and_disclosed():
    assert us_courts.COURTS["virginia"] is va
    assert va.SOURCE in us_courts.SOURCES and va.SOURCE.official and va.SOURCE.auth == "none"
    assert va.MIN_INTERVAL == {} and "www.vacourts.gov" in va.HOSTS and "webdev.vacourts.gov" in va.HOSTS
    assert va.SOURCE.commercial_use is None
    for s in (va.SOURCE.warning, va.NOTE):
        assert "no terms page was found on vacourts.gov" in s.lower()
        assert "court's own posted opinions" in s
    assert "names, record numbers and dates" in va.SOURCE.warning


async def test_supreme_by_record_reads_one_listing_once(_fake):
    d = await va.get_decision("250051")
    assert d.id == "250051" and d.title == "Ginevan v. Commonwealth" and d.court == "Supreme Court of Virginia"
    assert d.date == "2026-11-25" and d.case_number == "250051"
    assert d.url == P + "opnscvwp/1250051.pdf" and "Record No. 250051" in d.text
    assert "no terms page was found on vacourts.gov" in d.note.lower() and "court's own posted opinions" in d.note
    await va.get_decision("250051")
    assert _fake.count(va.INDEX["supreme"]) == 1 and va.INDEX["appeals"] not in _fake   # right list, kept
    assert [u for u in _fake if "opncavwp" in u] == []


async def test_appeals_forms_and_leading_zero():
    d = await va.get_decision("2181-25-4")
    assert d.id == "2181-25-4" and d.court == "Court of Appeals of Virginia" and d.date == "2026-11-24"
    assert d.title == "Matthew O'Donnell v. Loudoun County School Board" and d.url.endswith("/opncavwp/2181254.pdf")
    assert (await va.get_decision("2181254")).url == d.url
    z = await va.get_decision("0813253")
    assert z.id == "0813-25-3" and z.case_number == "0813-25-3" and z.date == "2026-11-17"
    assert (await va.get_decision("Record No. 0813-25-3")).url == z.url


async def test_ampersand_and_order_titles():
    assert (await va.get_decision("260269")).title == "A&N Electric Cooperative v. Dietzel Enterprises"
    assert (await va.get_decision("250268")).title == "DiLeonardo v. Fanous (ORDER)"


async def test_missing_and_bad_ids():
    for bad in ("250052", "9999-25-4", "042717"):
        with pytest.raises(NotFound):
            await va.get_decision(bad)
    for bad in ("Ginevan v. Commonwealth", "25005", "", "12-34-5", "250051@"):
        with pytest.raises(BadRequest):
            await va.get_decision(bad)


async def test_placeholder_entry_is_not_a_case():
    with pytest.raises(NotFound):
        await va.get_decision("8888-88-1")
    r = await va.search_caselaw("cases appealed", limit=10, page=1, filters={})
    assert r.items == []


async def test_same_record_two_pdfs_needs_a_pdf_name():
    with pytest.raises(BadRequest) as e:
        await va.get_decision("260169")
    assert "260169@1260169d" in str(e.value) and "260169@1260169" in str(e.value)
    d = await va.get_decision("260169@1260169d")
    assert d.id == "260169@1260169d" and d.url.endswith("/1260169d.pdf") and d.date == "2026-03-17"
    assert (await va.get_decision("260169@1260169.pdf")).date == "2026-03-04"
    with pytest.raises(NotFound):
        await va.get_decision("260169@9999999")
    with pytest.raises(NotFound):
        await va.get_decision("042716@1042716o")   # a link seen inside a row, not a listed opinion


async def test_combined_case_row_points_at_the_lead_pdf():
    d = await va.get_decision("250190")
    assert d.title == "Commonwealth v. Antle" and d.url.endswith("/1250174.pdf") and d.case_number == "250190"
    assert (await va.get_decision("250174")).title == "Antle v. Commonwealth"


async def test_header_must_show_the_record_number(_fake):
    with pytest.raises(SourceError) as e:
        await va.get_decision("250303")
    assert "nothing is returned" in str(e.value)
    _fake.texts[P + "opnscvwp/1260269.pdf"] = ""
    with pytest.raises(SourceError):
        await va.get_decision("260269")


async def test_dates_when_one_pdf_is_listed_twice():
    d = await va.get_decision("0077-25-4")
    assert d.date == "2026-05-12" and "2025-05-12" in d.metadata["Listing dates"]
    r = await va.search_caselaw("hinton", limit=5, page=1, filters={})
    assert len(r.items) == 1 and r.items[0].date == "" and r.items[0].id == "0077-25-4"


async def test_listing_dates_without_a_matching_pdf_date(_fake):
    _fake.texts[P + "opncavwp/0077254.pdf"] = "Record No. 0077-25-4\nOpinion Issued January 2, 2020"
    d = await va.get_decision("0077254")
    assert d.date == "" and "not shown" in d.note


async def test_search_names_records_dates_and_disclosure(_fake):
    r = await va.search_caselaw("ginevan", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["250051"] and r.total == 1 and r.incomplete
    assert r.items[0].court == "Supreme Court of Virginia" and r.items[0].date == "2026-11-25"
    for text in ("2181-25-4", "2181254", "o'donnell"):
        h = (await va.search_caselaw(text, limit=10, page=1, filters={})).items
        assert [x.id for x in h] == ["2181-25-4"]
    assert [h.id for h in (await va.search_caselaw("11/24/2026", limit=10, page=1, filters={})).items] == ["2181-25-4"]
    assert [h.id for h in (await va.search_caselaw("2026-11-25", limit=10, page=1, filters={})).items] == ["250051", "250268"]
    assert [h.id for h in (await va.search_caselaw("a&n electric", limit=10, page=1, filters={})).items] == ["260269"]
    assert "names, record numbers and dates" in r.note and "not the text" in r.note
    assert "no terms page was found on vacourts.gov" in r.note.lower() and "unpublished" in r.note
    assert "Nothing matched" not in r.note
    assert _fake.count(va.INDEX["supreme"]) == 1 and _fake.count(va.INDEX["appeals"]) == 1


async def test_search_ids_round_trip_and_duplicates():
    hits = (await va.search_caselaw("koski", limit=10, page=1, filters={})).items
    assert sorted(h.id for h in hits) == ["260169@1260169", "260169@1260169d"]
    for h in hits:
        assert (await va.get_decision(h.id)).id == h.id
    allr = await va.search_caselaw("", limit=3, page=2, filters={})
    assert allr.total == 13 and len(allr.items) == 3


async def test_zero_hit_is_not_a_finding():
    r = await va.search_caselaw("nosuchcase", limit=5, page=1, filters={})
    assert r.items == [] and r.total == 0
    assert ("Nothing matched in the listings. This is NOT a finding that no opinion deals with the subject: "
            "only case names, record numbers and dates were searched, not the text of opinions.") in r.note


async def test_source_failures_are_errors(monkeypatch):
    async def down(url, **kw):
        return _R(b"", 503)
    monkeypatch.setattr(_http, "get", down)
    with pytest.raises(SourceError):
        await va.get_decision("250051")
    async def empty(url, **kw):
        return _R(b"<html><body>maintenance</body></html>")
    va._lists.clear()
    monkeypatch.setattr(_http, "get", empty)
    with pytest.raises(SourceError):
        await va.search_caselaw("x", limit=1, page=1, filters={})
