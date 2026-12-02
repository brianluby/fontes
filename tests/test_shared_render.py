"""Shared server/render behaviour reported by lawyers: headers, TOC keyword, flags, bad arguments."""
import asyncio

import pytest

from world_legal_mcp import render, server
from world_legal_mcp.base import Jurisdiction, Source
from world_legal_mcp.models import DecisionHit, LawHit, Results, Toc, TocEntry


class _J(Jurisdiction):
    code, name = "xx", "Xland"
    sources = (Source("S", "https://s.example", covers=("caselaw", "legislation")),)

    async def get_legislation_toc(self, id):
        ...

    async def get_legislation_text(self, id):
        ...


def _toc(*titles_provs):
    return Toc("i", "Code", "https://u", [TocEntry(t, 0, p) for t, p in titles_provs])


def test_keyword_word_start_not_substring():
    t = _toc(("Part I", ""), ("Article 1", "Article 1"), ("Art. 2", "Art. 2"))
    out = render.toc(_J(), t, keyword="art")
    assert "Article 1" in out and "Art. 2" in out and "Part I" not in out


def test_keyword_ignores_spaces_and_dots():
    t = _toc(("Art. L. 124-11", "L. 124-11"), ("Art. L. 5", "L. 5"))
    out = render.toc(_J(), t, keyword="L.124-11")
    assert "L. 124-11" in out and "1 of 2" in out


def test_toc_zero_match_explains_title_only_and_note_survives():
    t = _toc(("Dictamen", ""))
    t.note = "no article split"
    out = render.toc(_J(), t, keyword="52")
    assert "no article split" in out and "numbers and titles only" in out


def test_headers():
    j = _J()
    h = lambda r: render.caselaw_results(j, "q", r, limit=5, page_no=1).splitlines()[0]
    assert "count not reported" in h(Results([], total=None))
    assert "found for" not in h(Results([], total=7, query_ignored=True))
    assert "not a finding" in h(Results([], total=0, note="n"))
    assert "0 decisions found" in h(Results([], total=0))


def test_per_hit_flags():
    j = _J()
    r = render.caselaw_results(j, "q", Results([DecisionHit("a", "T", has_text=False)], total=1), limit=5, page_no=1)
    assert "get_decision" not in r
    r = render.legislation_results(j, "q", Results([LawHit("a", "T", has_toc=False)], total=1), limit=5, page_no=1)
    assert "Contents:" not in r and 'get_legislation_text("' in r   # the id must still be shown
    r = render.legislation_results(j, "q", Results([LawHit("a", "T")], total=1), limit=5, page_no=1)
    assert "Contents:" in r


def test_no_contents_line_when_toc_unsupported():
    class N(Jurisdiction):
        code, name = "nn", "N"
    r = render.legislation_results(N(), "q", Results([LawHit("a", "T")], total=1), limit=5, page_no=1)
    assert "Contents:" not in r


def test_sources_line_narrowed_to_kind():
    class M(Jurisdiction):
        code, name = "mm2", "M"
        sources = (Source("Court", "https://c", covers=("caselaw",)),
                   Source("Laws", "https://l", covers=("legislation",)))
    assert server._sources_line(M(), "search_legislation") == "Laws (https://l)"


def test_unknown_top_level_args_rejected_and_query_optional():
    async def go():
        with pytest.raises(Exception, match="Unknown argument|extra_forbidden|Extra inputs"):
            await server.mcp.call_tool("search_caselaw", {"jurisdiction": "al", "query": "x", "date_from": "2022"})
    asyncio.run(go())
    assert server.mcp._tool_manager.get_tool("search_caselaw").parameters["required"] == ["jurisdiction"]


def test_no_filters_message():
    class F(Jurisdiction):
        code, name = "ff", "F"
    msg = server._check_filters(F(), {"year": 1}, "caselaw")
    assert "no caselaw filters at all" in msg


def test_failure_line_says_official_only_when_a_source_is_official():
    class U(Jurisdiction):
        code, name = "uu9", "U"
        sources = (Source("Record", "https://r", covers=("legislation",), official=False),)

    class O(Jurisdiction):
        code, name = "oo9", "O"
        sources = (Source("Record", "https://r", covers=("legislation",), official=False),
                   Source("Laws", "https://l", covers=("legislation",)))
    assert server._sources_prefixed(U(), "search_legislation") == "Source: Record (https://r)"
    assert server._sources_prefixed(O(), "search_legislation").startswith("Official source: ")


def test_nz_listing_does_not_say_needs_twice(monkeypatch):
    from world_legal_mcp.jurisdictions import nz
    monkeypatch.setenv(nz.ENV, "k")
    out = asyncio.run(server.list_jurisdictions("nz"))
    assert "needs needs" not in out and "needs free key: ask contact@pco.govt.nz" in out


def _rows(monkeypatch, **env):
    from world_legal_mcp import registry
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(server, "_FULL_MAX", 0)
    out = asyncio.run(server.list_jurisdictions())
    return {ln.split(":")[0][2:]: ln for ln in out.splitlines() if ln.startswith("- ")}


def test_compact_row_marks_legislation_from_lexifina_when_court_is_live(monkeypatch):
    rows = _rows(monkeypatch)
    assert rows["in"].endswith(" [legislation from Lexifina's record, not the official publisher]")
    # a state-by-state mix of official and Lexifina sources is not one Lexifina record
    assert "legislation from Lexifina" not in rows["us-states"]
    assert rows["us"].count("Lexifina") == 0


def test_compact_row_lexifina_off_wording(monkeypatch):
    rows = _rows(monkeypatch, WLM_LEXIFINA="0")
    assert rows["in"].endswith(" [legislation from Lexifina's record: turned off, WLM_LEXIFINA=0]")


def test_failure_line_never_lists_a_record_or_unofficial_source_as_official():
    class M(Jurisdiction):
        code, name = "mm9", "M"
        sources = (Source("Laws", "https://l", covers=("legislation",)),
                   Source("Lexifina global law record", "https://github.com/lexifina/global-law",
                          covers=("legislation",), official=False),
                   Source("Aggregator", "https://a", covers=("legislation",), official=False))
    line = server._sources_prefixed(M(), "search_legislation")
    official = line.split(". Not official:")[0]
    assert official == "Official source: Laws (https://l)"
    assert "Lexifina" not in official and "Aggregator" not in official
    assert "Lexifina global law record (https://github.com/lexifina/global-law) [not the official publisher]" in line
    assert "Aggregator (https://a) [unofficial]" in line


def test_toc_truncation_says_how_many_entries_are_shown_of_how_many():
    t = Toc("i", "Code", "https://u", [TocEntry(f"Section {n}", 0, str(n)) for n in range(1, 1001)])
    out = render.toc(_J(), t, keyword=None, max_chars=2000)
    shown = sum(1 for line in out.splitlines() if line.startswith("- Section "))
    assert 0 < shown < 1000
    assert out.endswith(f"[contents truncated: showing {shown} of 1000 entries; pass `keyword` to narrow the list]")
    assert render.toc(_J(), t, keyword=None).count("- Section ") == 1000      # under the cap: no note


def test_toc_truncation_counts_matches_when_filtered():
    t = Toc("i", "Code", "https://u", [TocEntry(f"Section {n}", 0, str(n)) for n in range(1, 301)])
    out = render.toc(_J(), t, keyword="section", max_chars=1500)
    shown = sum(1 for line in out.splitlines() if line.startswith("- Section "))
    assert out.endswith(f"[contents truncated: showing {shown} of 300 entries; pass `keyword` to narrow the list]")


def _entry_count_and_total(out):
    import re
    m = re.search(r"showing (\d+) of (\d+) entries", out)
    return int(m.group(1)), int(m.group(2))


def test_toc_truncation_count_ignores_multiline_note():
    t = Toc("i", "Code", "https://u", [TocEntry(f"Section {n}", 0, str(n)) for n in range(1, 301)],
            note="line one\nline two\nline three")
    out = render.toc(_J(), t, keyword=None, max_chars=1500)
    shown, total = _entry_count_and_total(out)
    assert total == 300 and shown == sum(1 for l in out.splitlines() if l.startswith("- Section "))
    assert 0 < shown < 300


def test_toc_truncation_count_with_newline_in_entry_title():
    t = Toc("i", "Code", "https://u", [TocEntry(f"Section {n}\n  (continued)", 0, str(n)) for n in range(1, 301)])
    out = render.toc(_J(), t, keyword=None, max_chars=1500)
    shown, total = _entry_count_and_total(out)
    assert total == 300 and shown == out.count("(continued)") == sum(1 for l in out.splitlines() if l.startswith("- Section "))
    assert 0 < shown < 300


def test_toc_truncation_no_match_keyword_counts_listed_fallback():
    t = Toc("i", "Code", "https://u", [TocEntry(f"Section {n}", 0, str(n)) for n in range(1, 301)])
    out = render.toc(_J(), t, keyword="zzzz", max_chars=1200)
    assert "of 0 entries" not in out
    shown, total = _entry_count_and_total(out)
    assert total == 30 and shown == sum(1 for l in out.splitlines() if l.startswith("- Section "))
    assert shown <= 30
