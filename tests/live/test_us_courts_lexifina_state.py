"""Lexifina's record of older state court decisions against the hosted server (not the official publisher).

Request budget for the whole file: 22 calls to Lexifina (limit set for this file: at most 25), one
every second (lock board/host-lexifina while it runs). The known-decision test is 4 (search, corpus
listing, read, corpus listing), the missing and wrong id test is 2 (a read each; a missing id fails
before any listing), the empty-answer test is 2 (search, corpus listing), the Illinois search and read
is 4 (search, listing, read, listing), and the five-state multi-word test is 10 (search and listing
for each state). The known decision is Palsgraf v. Long Island
Railroad, whose id, date and sentences were checked against the record on 2026-12-01.
"""
import re

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_courts import lexifina_state as lx

import pytest

PALSGRAF = "lexifina-court/new-york/new-york-court-of-appeals/1928/248-N-Y-339"


def _pace():
    for host, s in lx.MIN_INTERVAL.items():
        _http.set_min_interval(host, s)


async def test_known_decision_search_then_read_with_header():
    _pace()
    r = await lx.search_caselaw("risk reasonably to be perceived defines the duty to be obeyed",
                                limit=10, filters={"state": "new-york"})
    assert r.items and r.total and all(h.id.startswith("lexifina-court/new-york/") for h in r.items)
    hit = next(h for h in r.items if h.id == PALSGRAF)
    assert hit.title == "Palsgraf v. Long Island Railroad" and hit.court == "New York Court of Appeals"
    # A hit whose case name is unknown carries the tag saying its title is only the file name.
    for h in r.items:
        stem = h.id.rsplit("/", 1)[1]
        assert h.title and (h.title.startswith(stem) is False or "file name; get_decision gives the case name" in h.title)
    end = re.search(r"dated (\d{4}-\d{2}-\d{2})", r.note)
    assert end and "Lexifina" in r.note and "not the official publisher" in r.note
    assert "ONE exact phrase" in r.note and "was searched" in r.note   # multi-word and corpus scope
    d = await lx.get_decision(PALSGRAF)
    assert d.id == PALSGRAF and d.title == "Palsgraf v. Long Island Railroad"      # never another decision
    assert d.court == "New York Court of Appeals" and d.date == "1928-05-29" and d.date <= end[1]
    assert d.metadata["Citations"] == "248 N.Y. 339" and d.url == "https://static.case.law/ny/248/cases/0339-01.json"
    assert "Cardozo, Ch. J." in d.text and "The risk reasonably to be perceived defines the duty to be obeyed" in d.text
    assert "MacPherson" not in d.title and "Lexifina" in d.note and end[1] in d.note
    assert "not the official publisher" in d.note


async def test_missing_and_wrong_ids_are_not_found():
    _pace()
    # Right corpus, court and year, a file name that does not exist (checked 2026-12-01).
    with pytest.raises(NotFound):
        await lx.get_decision("lexifina-court/massachusetts/massachusetts-supreme-judicial-court/2003/999-Mass-9999")
    # Palsgraf's own file name under the wrong year: a different path, so no decision comes back.
    with pytest.raises(NotFound):
        await lx.get_decision("lexifina-court/new-york/new-york-court-of-appeals/1927/248-N-Y-339")


async def test_empty_multi_word_search_says_it_is_not_a_finding():
    _pace()
    r = await lx.search_caselaw("zzqxv plugh wibble", limit=3, filters={"state": "illinois"})
    assert r.items == []
    assert "Lexifina" in r.note and "not the official publisher" in r.note
    assert "ONE exact phrase" in r.note and re.search(r"dated \d{4}-\d{2}-\d{2}", r.note)
    assert "NOT a finding that no decision" in r.note and "shorter phrase" in r.note


async def test_illinois_search_then_read():
    _pace()
    r = await lx.search_caselaw("res ipsa loquitur", limit=10, filters={"state": "illinois"})
    assert r.items and r.total and all(h.id.startswith("lexifina-court/illinois/") for h in r.items)
    end = re.search(r"dated (\d{4}-\d{2}-\d{2})", r.note)
    assert end and "not the official publisher" in r.note
    d = await lx.get_decision(r.items[0].id)
    assert d.id == r.items[0].id and len(d.text) > 500 and d.date and d.date <= end[1]
    assert end[1] in d.note


# Ordinary multi-word queries, one per state (2 calls each: search and corpus listing). Lexifina
# searches the words as one exact phrase, so some come back empty: the answer must then say so plainly.
MULTI = [("texas", "negligence duty of care landlord"), ("california", "adverse possession boundary fence"),
         ("ohio", "workers compensation injury employer"), ("new-york", "breach of contract damages"),
         ("illinois", "statute of limitations discovery rule")]


async def test_multi_word_queries_in_five_states():
    _pace()
    for state, q in MULTI:
        r = await lx.search_caselaw(q, limit=3, filters={"state": state})
        print(f"LIVE {state!r} {q!r}: {len(r.items)} hits, total={r.total}\n  NOTE: {r.note[:420]}")
        assert "Lexifina" in r.note and "not the official publisher" in r.note
        assert "ONE exact phrase" in r.note and re.search(r"dated \d{4}-\d{2}-\d{2}", r.note)
        if r.items:
            assert all(h.id.startswith(f"lexifina-court/{state}") for h in r.items)
        else:
            assert "NOT a finding that no decision" in r.note and "shorter phrase" in r.note
