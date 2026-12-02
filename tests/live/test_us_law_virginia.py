"""Live checks of us_law/virginia.py against law.lis.virginia.gov (6 requests to law.lis.virginia.gov, at the site's 10 s
crawl delay; run only this file).

Requests: test_provision 1 (1-200), test_toc 1 (1/2.1), test_missing_section 1 (1-9999),
test_second_section_is_its_own_text 1 (8.01-243), test_repealed_section 1 (18.2-344),
test_title_toc_marks_repealed_chapters 1 (title 1). The tests after those make no request. Limit: 15 per host per file.
Text phrases come from the saved answers of 2026-12-01 (validation-VA.txt, va-check.txt). Known repealed items:
section 18.2-344 ("Repealed by Acts 2020, c. 122, cl. 2.") and chapters 2 and 3 of title 1 ("[Repealed]").
"""
import pytest

from world_legal_mcp import _http
from world_legal_mcp import lexifina
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.us_law import virginia as va

_http.set_min_interval(va.HOST, va.MIN_INTERVAL[va.HOST])


async def test_provision():
    p = await va.get_legislation_provision("1/2.1", "1-200")
    assert p.provision == "1-200" and p.text.startswith("**§ 1-200. The common law**")
    assert "common law of England" in p.text and p.law_id == "1/2.1"


async def test_toc():
    t = await va.get_legislation_toc("1/2.1")
    assert any(e.provision == "1-200" for e in t.entries)


async def test_missing_section():
    with pytest.raises(NotFound):
        await va.get_legislation_provision("1/2.1", "1-9999")


async def test_second_section_is_its_own_text():
    # a different section (title 8.01) than test_provision: its own heading and words, and none of 1-200's
    p = await va.get_legislation_provision("8.01/4", "8.01-243")
    assert p.provision == "8.01-243" and p.law_id == "8.01/4" and "section8.01-243" in p.url
    assert p.text.startswith("**§ 8.01-243. Personal action for injury to person or property generally")
    assert "shall be brought within two years after the cause of action accrues" in p.text
    assert "common law of England" not in p.text and "§ 1-200." not in p.text


async def test_repealed_section():
    p = await va.get_legislation_provision("18.2/8", "18.2-344")
    assert p.text.startswith("**§ 18.2-344. Repealed**") and "Repealed by Acts 2020" in p.text
    assert p.law_id == "18.2/8"


async def test_title_toc_marks_repealed_chapters():
    t = await va.get_legislation_toc("1")
    titles = [e.title for e in t.entries]
    assert "Chapter 2. COMMON LAW, STATUTES AND RULES OF CONSTRUCTION [Repealed] [1/2]" in titles
    assert "Chapter 2.1. COMMON LAW AND RULES OF CONSTRUCTION [1/2.1]" in titles


async def test_section_of_another_chapter_or_title_is_refused_without_a_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest, match="Title 8.01, not Title 1"):
        await va.get_legislation_provision("1/2.1", "8.01-243")


async def test_provision_in_the_id_is_a_bad_request_without_a_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest, match="title and chapter such as 1/2.1"):
        await U.UnitedStatesStates().get_legislation_provision("us-live/virginia/1/2.1/1-200", "1-200")


async def test_other_code_name_is_not_answered_from_the_code_of_virginia(monkeypatch):
    # "Virginia Penal Code 18.2-31" names a code this source does not hold: no request to the Virginia site, and with
    # the record switched off the answer says so
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    with pytest.raises(BadRequest) as e:
        await U.UnitedStatesStates().search_legislation("Virginia Penal Code 18.2-31", limit=10, page=1,
                                                         filters={"state": "VA"})
    assert "names a code" in str(e.value) and "does not hold" in str(e.value)
