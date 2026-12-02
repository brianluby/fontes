"""New Mexico (NMOneSource) adapter, offline: tiny trimmed fixtures, no network."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import new_mexico as nm

FX = Path(__file__).parent / "fixtures"
LIST = (FX / "us_nm_list_nmsc_2025.html").read_text()
UNREP = (FX / "us_nm_op_unreported.html").read_text()
REP = (FX / "us_nm_op_reported.html").read_text()


class _R:
    def __init__(self, text="", status=200):
        self.text, self.status_code = text, status


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    calls = []

    async def get(url, **kw):
        calls.append(url)
        if "/nmsc/en/item/538815/" in url:
            return _R(UNREP)
        if "/nmsc/en/item/537901/" in url:
            return _R(REP)
        if "/nmca/en/item/537901/" in url:     # same number, other court: the page says Supreme Court
            return _R(REP)
        if "nav_date.do" in url and "/nmsc/" in url:
            return _R(LIST if "page=" not in url else "<html><body><h2>85&nbsp;result(s)</h2></body></html>")
        if "nav_date.do" in url:
            return _R("<html><body><h2>0&nbsp;result(s)</h2></body></html>")
        return _R("{}", 404)

    monkeypatch.setattr(_http, "get", get)
    return calls


def test_source():
    assert nm.MIN_INTERVAL["nmonesource.com"] >= 1 and nm.SOURCE.official and nm.SOURCE.auth == "none"
    assert "No terms-of-use page was found" in nm.SOURCE.warning


async def test_get_decision_unreported():
    d = await nm.get_decision("nmsc-538815")
    assert d.id == "nmsc-538815" and d.title == "State v. Arias" and d.date == "2026-11-13"
    assert d.case_number == "S-1-SC-40904" and d.court == "Supreme Court of New Mexico"
    assert d.url == "https://nmonesource.com/nmos/nmsc/en/item/538815/index.do"
    assert "RAFAEL ARIAS" in d.text and "computer-generated errors" in d.note


async def test_get_decision_reported_has_citation():
    d = await nm.get_decision("NMSC/537901")
    assert d.id == "nmsc-537901" and d.metadata["Official Citation"] == "2026-NMSC-001" and d.date == "2025-07-15"


async def test_missing_item_not_found():
    with pytest.raises(NotFound):
        await nm.get_decision("nmsc-99999999")


@pytest.mark.parametrize("bad", ["2026-NMSC-001", "State v. Arias", "", "nmxx-1"])
async def test_bad_id(bad):
    with pytest.raises(BadRequest):
        await nm.get_decision(bad)


async def test_wrong_collection_is_refused():
    with pytest.raises(SourceError) as e:
        await nm.get_decision("nmca-537901")
    assert "not in the Court of Appeals" in str(e.value)


async def test_header_mismatch_is_refused(monkeypatch):
    async def get(url, **kw):
        return _R(UNREP.replace("S-1-SC-40904", "S-1-SC-11111", 1).replace("No. S-1-SC-40904", "No. S-1-SC-22222"))
    monkeypatch.setattr(_http, "get", get)
    with pytest.raises(SourceError) as e:
        await nm.get_decision("nmsc-538815")
    assert "does not show the docket" in str(e.value)


def test_parse_listing():
    items, total, pages = nm._parse_listing(LIST, "nmsc")
    assert total == 85 and pages == 4 and [i["id"] for i in items] == ["nmsc-537657", "nmsc-537659", "nmsc-537901"]
    assert items[2]["cite"] == "2026-NMSC-001" and items[2]["date"] == "2025-07-15" and items[2]["title"].startswith("Garcia v.")
    assert nm._parse_listing(LIST, "nmca")[0] == []     # items of another court are never listed


async def test_search_by_name_and_citation(_fake):
    r = await nm.search_caselaw("garcia", limit=5, page=1, filters={"court": "nmsc", "year": 2025})
    assert [h.id for h in r.items] == ["nmsc-537901"] and r.incomplete and "not on the text" in r.note
    assert r.items[0].case_number == "2026-NMSC-001"
    assert (await nm.search_caselaw("2026-NMSC-001", limit=5, page=1, filters={"court": "nmsc", "year": 2025})).total == 1
    assert len([u for u in _fake if "nav_date" in u]) == 2 * 4    # 4 listing pages read per query (the fixture says 4)


async def test_search_no_match_says_not_a_finding():
    r = await nm.search_caselaw("zzzz", limit=5, page=1, filters={"court": "nmsc", "year": 2025})
    assert r.total == 0 and "NOT a finding" in r.note


async def test_search_bad_filters():
    with pytest.raises(BadRequest):
        await nm.search_caselaw("x", limit=5, page=1, filters={"year": "abc"})
    with pytest.raises(BadRequest):
        await nm.search_caselaw("x", limit=5, page=1, filters={"court": "federal"})
