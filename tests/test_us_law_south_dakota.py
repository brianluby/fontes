"""Offline tests for us_law/south_dakota.py. The fixtures in tests/fixtures/us_law/south_dakota_*.json are the site's
own JSON answers (https://sdlegislature.gov/api/Statutes/Statute/<id>, saved 2026-12-02), trimmed: section 22-18-1,
the repealed 22-18-7 (a range) and 22-5-9, chapter 22-18 and title 22 cut to a few lines."""
import json
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import south_dakota as sd

FIX = Path(__file__).parent / "fixtures" / "us_law"


def load(name):
    return (FIX / f"south_dakota_{name}.json").read_text()


def serve(monkeypatch, pages, status=200):
    """pages: a str, or a dict url -> str, or a callable url -> str. Returns the list of URLs requested."""
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        body = pages(url) if callable(pages) else pages[url] if isinstance(pages, dict) else pages
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert sd.HOST == "sdlegislature.gov" and sd.MIN_INTERVAL == {sd.HOST: _http.DEFAULT_INTERVAL}
    s = sd.SOURCE
    assert s.auth == "none" and s.terms_url == "https://sdlegislature.gov/Disclaimer" and s.official is True
    assert s.commercial_use is None and s.ai_use is None
    assert "not the official printed version" in s.warning and "printed version of the Code will prevail" in s.warning
    assert "no word search" in s.warning
    assert not hasattr(sd, "search_legislation") and not hasattr(sd, "get_legislation_text")


async def test_section(monkeypatch):
    seen = serve(monkeypatch, load("section"))
    p = await sd.get_legislation_provision("22-18", "SDCL 22-18-1")
    assert seen == ["https://sdlegislature.gov/api/Statutes/Statute/22-18-1"]
    assert p.url == "https://sdlegislature.gov/Statutes/22-18-1" and p.provision == "22-18-1" and p.law_id == "22"
    assert p.text.startswith("**22-18-1. Simple assault--Violation as misdemeanor")
    assert "(1) Attempts to cause bodily injury to another and has the actual ability to cause the injury;" in p.text
    assert "Source: SDC 1939" in p.text and "SL 2021, ch 92, § 1." in p.text
    assert p.as_of == "" and "printed version of the Code will prevail" in p.note and "no edition or date" in p.note


async def test_section_accepts_title_id_and_section_sign(monkeypatch):
    serve(monkeypatch, load("section"))
    p = await sd.get_legislation_provision("22", "§ 22-18-1")
    assert p.provision == "22-18-1"


async def test_repealed_single(monkeypatch):
    serve(monkeypatch, load("repealed_single"))
    p = await sd.get_legislation_provision("22", "22-5-9")
    assert p.text.startswith("**22-5-9. Repealed.**") and "repealed or transferred" in p.note


async def test_repealed_range_held_under_first_number(monkeypatch):
    serve(monkeypatch, load("repealed_range"))
    p = await sd.get_legislation_provision("22-18", "22-18-7")
    assert p.text == "**22-18-7 to 22-18-25. Repealed by SL 1976, ch 158, § 18-5**"
    assert "repealed or transferred" in p.note


async def test_missing_section_is_not_found(monkeypatch):
    serve(monkeypatch, "", status=404)
    with pytest.raises(NotFound):
        await sd.get_legislation_provision("22-18", "22-18-9999")


async def test_wrong_section_is_never_returned(monkeypatch):
    serve(monkeypatch, load("section"))          # the site answers 22-18-1 whatever was asked
    with pytest.raises(SourceError, match="instead"):
        await sd.get_legislation_provision("22-18", "22-18-2")
    d = json.loads(load("section"))
    d["Statute"] = "22-18-2"                       # right number in the record, other text in the body
    serve(monkeypatch, json.dumps(d))
    with pytest.raises(SourceError, match="instead"):
        await sd.get_legislation_provision("22-18", "22-18-2")
    d = json.loads(load("section"))
    d["Type"] = "Chapter"
    serve(monkeypatch, json.dumps(d))
    with pytest.raises(SourceError, match="instead"):
        await sd.get_legislation_provision("22-18", "22-18-1")


async def test_decimal_section_not_taken_for_its_parent(monkeypatch):
    d = json.loads(load("section"))
    d["Html"] = d["Html"].replace('SENU">22-18-1</span>', 'SENU">22-18-1.1</span>', 1)
    d["Statute"] = "22-18-1.1"
    serve(monkeypatch, json.dumps(d))
    p = await sd.get_legislation_provision("22-18", "22-18-1.1")
    assert p.provision == "22-18-1.1"
    serve(monkeypatch, json.dumps(d).replace('"Statute": "22-18-1.1"', '"Statute": "22-18-1"'))
    with pytest.raises(SourceError):             # text says 22-18-1.1 but 22-18-1 was asked
        await sd.get_legislation_provision("22-18", "22-18-1")


@pytest.mark.parametrize("id_, prov", [
    ("", "22-18-1"), ("22-18-1", "22-18-1"), ("x", "22-18-1"), ("22", "22-18"), ("22", "22-18-"), ("22", "22-018-1"),
    ("22", "abc"), ("22", ""), ("22", "22-18-1/../x"), ("22-18", "22-18-1?x=1"), ("0", "0-1-1")])
async def test_malformed_is_bad_request(monkeypatch, id_, prov):
    seen = serve(monkeypatch, load("section"))
    with pytest.raises(BadRequest):
        await sd.get_legislation_provision(id_, prov)
    assert seen == []                             # nothing was requested


async def test_section_outside_id(monkeypatch):
    seen = serve(monkeypatch, load("section"))
    with pytest.raises(BadRequest, match="not inside"):
        await sd.get_legislation_provision("23", "22-18-1")
    with pytest.raises(BadRequest, match="not inside"):
        await sd.get_legislation_provision("22-19", "22-18-1")
    assert seen == []


async def test_chapter_toc(monkeypatch):
    seen = serve(monkeypatch, load("chapter"))
    t = await sd.get_legislation_toc("22-18")
    assert seen == ["https://sdlegislature.gov/api/Statutes/Statute/22-18"]
    assert t.id == "22-18" and t.url == "https://sdlegislature.gov/Statutes/22-18"
    assert t.title == "South Dakota Codified Laws, Chapter 22-18 ASSAULTS AND PERSONAL INJURIES"
    assert [e.provision for e in t.entries] == ["22-18-1", "22-18-1.1", "22-18-1.2", "22-18-7", "22-18-26", "22-18-27"]
    assert t.entries[0].title.startswith("Simple assault--Violation as misdemeanor")
    assert t.entries[3].title == "22-18-7 to 22-18-25. Repealed by SL 1976, ch 158, § 18-5"
    assert "printed version of the Code will prevail" in t.note


async def test_title_toc(monkeypatch):
    serve(monkeypatch, load("title"))
    t = await sd.get_legislation_toc("22")
    assert t.id == "22" and t.title == "South Dakota Codified Laws, Title 22 CRIMES"
    assert [e.title for e in t.entries][:3] == ["Definitions And General Provisions [22-1]",
                                                "Remedies Other Than Criminal Prosecution [22-2]",
                                                "Assaults And Personal Injuries [22-18]"]
    assert "Hypnotism [Repealed] [22-20]" in [e.title for e in t.entries] and len(t.entries) == 5


async def test_toc_missing_wrong_and_malformed(monkeypatch):
    serve(monkeypatch, "", status=404)
    with pytest.raises(NotFound):
        await sd.get_legislation_toc("99")
    serve(monkeypatch, load("chapter"))
    with pytest.raises(SourceError, match="instead"):
        await sd.get_legislation_toc("22-19")
    with pytest.raises(SourceError, match="instead"):
        await sd.get_legislation_toc("22")           # a chapter answer for a title
    for bad in ("", "22-18-1", "abc", "22-"):
        with pytest.raises(BadRequest):
            await sd.get_legislation_toc(bad)


@pytest.mark.parametrize("status", [403, 500])
async def test_blocked_or_failing_is_source_error(monkeypatch, status):
    serve(monkeypatch, "denied", status=status)
    with pytest.raises(SourceError):
        await sd.get_legislation_provision("22", "22-18-1")


async def test_page_of_unexpected_shape_is_source_error(monkeypatch):
    for body in ("<html>Loading...</html>", "[]", '{"Html": 3}', "null"):
        serve(monkeypatch, body)
        with pytest.raises(SourceError):
            await sd.get_legislation_provision("22", "22-18-1")
        with pytest.raises(SourceError):
            await sd.get_legislation_toc("22-18")
