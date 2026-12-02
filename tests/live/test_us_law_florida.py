"""Live checks of us_law/florida.py against Online Sunshine (6 requests to www.leg.state.fl.us; run only this file).

Requests: test_provision 1 (768.81), test_missing_section 1 (768.9999), test_toc_of_a_short_chapter 1 (chapter 1),
test_search 1, test_second_section_is_its_own_text 1 (768.0755), test_soft_404_page_is_not_found 1 (768.0426).
The tests after those make no request. Spacing is the module's MIN_INTERVAL (1 s). Limit: 15 per host per file.
Text phrases come from the saved pages of 2026-12-01 (768.81 and 768.0755 section pages, the 768.0426 soft-404 page).
No Florida section is known to be repealed or reserved: the saved chapter 768 and 316 tables of contents list
none, so the soft-404 page of a number that holds no section stands in for it.
"""
import pytest

from world_legal_mcp import _http
from world_legal_mcp import lexifina
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.us_law import florida as fl

_http.set_min_interval(fl.HOST, fl.MIN_INTERVAL[fl.HOST])


async def test_provision():
    p = await fl.get_legislation_provision("768", "768.81")
    assert p.provision == "768.81" and p.text.startswith("**768.81 Comparative fault.")
    assert "contributory fault" in p.text and "History." in p.text
    assert "Florida Statutes" in p.note and p.url.endswith("/0768/Sections/0768.81.html")


async def test_missing_section():
    with pytest.raises(NotFound):
        await fl.get_legislation_provision("768", "768.9999")


async def test_toc_of_a_short_chapter():
    t = await fl.get_legislation_toc("1")
    assert [e.provision for e in t.entries][:2] == ["1.01", "1.015"]
    assert t.entries[0].title.startswith("1.01 Definitions")


async def test_search():
    r = await fl.search_legislation("comparative fault")
    assert r.total and r.total >= 10 and len(r.items) == 10
    assert "768.81" in [h.number for h in r.items]
    h = next(h for h in r.items if h.number == "768.81")
    assert h.id == "768" and "Comparative fault" in h.title


async def test_second_section_is_its_own_text():
    # a different section of the same chapter than test_provision: its own heading and words, and none of 768.81's
    p = await fl.get_legislation_provision("768", "768.0755")
    assert p.provision == "768.0755" and p.url.endswith("/0768/Sections/0768.0755.html")
    assert p.text.startswith("**768.0755 Premises liability for transitory foreign substances in a business establishment.")
    assert "actual or constructive knowledge of the dangerous condition" in p.text
    assert "Comparative fault" not in p.text and "contributory fault chargeable" not in p.text


async def test_soft_404_page_is_not_found():
    # 768.0426 answers HTTP 200 with "The statute you have selected cannot be found." (saved page, 2026-12-01)
    with pytest.raises(NotFound, match="cannot be found"):
        await fl.get_legislation_provision("768", "768.0426")


async def test_section_in_another_chapter_is_refused_without_a_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest, match="chapter 95, not chapter 768"):
        await fl.get_legislation_provision("768", "95.11")


async def test_provision_in_the_id_is_a_bad_request_without_a_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest, match="chapter number such as 768"):
        await U.UnitedStatesStates().get_legislation_provision("us-live/florida/768/768.81", "768.81")


async def test_other_code_name_is_not_answered_from_the_florida_statutes(monkeypatch):
    # "Fla. Penal Code 782.04" names a code this source does not hold: no request to Online Sunshine, and with the
    # record switched off the answer says so (same wiring as tests/test_us_wiring.py)
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    with pytest.raises(BadRequest) as e:
        await U.UnitedStatesStates().search_legislation("Fla. Penal Code 782.04", limit=10, page=1,
                                                         filters={"state": "FL"})
    assert "names a code" in str(e.value) and "does not hold" in str(e.value)
