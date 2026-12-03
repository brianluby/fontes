import asyncio
from pathlib import Path

import pytest

from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.jurisdictions import zm

FX = Path(__file__).parent / "fixtures"
PAGE0 = (FX / "zm_index_p0.html").read_text(encoding="utf8")
PAGE51 = (FX / "zm_index_p51.html").read_text(encoding="utf8")
NODE = (FX / "zm_node_13367.html").read_text(encoding="utf8")
PDF_TEXT = (FX / "zm_act75_2026.txt").read_text(encoding="utf8")
J = zm.Zambia()


def run(c):
    return asyncio.run(c)


def test_index_page_parses_rows_numbers_and_years():
    rows = zm._parse_index(PAGE0)
    assert len(rows) == 20
    assert rows[4] == {"id": "13367", "title": "The Penal Code (Amendment) Act, 2026",
                       "number": "75 of 2026", "year": 2026}
    assert zm._parse_index(PAGE0)[0]["title"] == "The Supplementary Appropriation (2026) (No.2) Act, 2026"


def test_tail_page_rows_without_act_number_use_heading_year():
    rows = zm._parse_index(PAGE51)
    by = {r["id"]: r for r in rows}
    assert by["1499"] == {"id": "1499", "title": "Postal Services Act", "number": "", "year": 1994}
    assert by["3383"]["year"] == 1930


def test_detail_finds_act_pdf_not_site_publications():
    title, pdf = zm._parse_node(NODE)
    assert title == "The Penal Code (Amendment) Act, 2026"
    assert pdf == ("https://www.parliament.gov.zm/sites/default/files/documents/acts/"
                   "Act%20No.%2075%20of%202026%2C%20Penal%20Code%20Act%20pdf.pdf")
    with pytest.raises(NotFound):
        zm._parse_node("<html><h1 id='page-title'>Use Policy</h1><a href='/sites/default/files/publications/pfm_2023.pdf'>x</a></html>")


def test_id_forms():
    assert zm._node_id("13367") == "13367" == zm._node_id("/node/13367") == zm._node_id("https://www.parliament.gov.zm/node/13367")
    with pytest.raises(BadRequest):
        zm._node_id("Penal Code")


def test_sections_split_sequentially_ignoring_margin_notes():
    text = ("An Act to x.\nENACTED by the Parliament of Zambia.\n1. This Act may be cited as the Foo Act.\n"
            "Short title\n2. In this Act—\n(a) one;\n179 and 180 of the Code.\n2A. Extra section\n"
            "Cap. 87\n3. Last one.\n9. not next\n")
    secs = zm._sections(text.splitlines())
    assert [s["label"] for s in secs] == ["1", "2", "2A", "3"]
    assert secs[1]["lines"][-1] == "179 and 180 of the Code."


def test_fixture_act_two_sections():
    secs = zm._sections(PDF_TEXT.splitlines())
    assert [s["label"] for s in secs] == ["1", "2"]


def _patch_pages(monkeypatch, pages):
    zm._pages.clear()
    calls = []

    async def fake_page(n, budget):
        calls.append(n)
        if n not in zm._pages:
            budget[0] -= 1
            zm._pages[n] = pages[n]
        return zm._pages[n]
    monkeypatch.setattr(zm, "_fetch_page", fake_page)
    return calls


def _rows(n, year, per=2):
    return [{"id": f"{n}{i}", "title": f"Thing {n}-{i} Act", "number": f"{i} of {year}", "year": year} for i in range(per)]


def test_search_stops_when_enough_and_is_incomplete(monkeypatch):
    pages = {n: _rows(n, 2026 - n) for n in range(52)}
    calls = _patch_pages(monkeypatch, pages)
    r = run(J.search_legislation("thing", limit=3, page=1, filters={}))
    assert len(r.items) == 3 and r.incomplete and r.total is None
    assert calls == [0, 1]
    assert r.items[0].id == "00" and r.items[0].number == "0 of 2026"


def test_search_budget_limits_fetches_and_says_so(monkeypatch):
    pages = {n: _rows(n, 2000) for n in range(52)}
    calls = _patch_pages(monkeypatch, pages)
    r = run(J.search_legislation("nomatch", limit=5, page=1, filters={}))
    assert r.items == [] and r.incomplete
    assert len(calls) == zm.FETCH_BUDGET
    assert "repeat" in r.note.lower() and "pages" in r.note


def test_year_filter_jumps_by_bisection(monkeypatch):
    pages = {n: _rows(n, 2026 - n // 2) for n in range(52)}   # two pages per year, 2026 .. 2001
    calls = _patch_pages(monkeypatch, pages)
    r = run(J.search_legislation("", limit=50, page=1, filters={"year": "2010"}))
    assert {h.number.split(" of ")[1] for h in r.items} == {"2010"}
    assert len(r.items) == 4
    assert len(calls) <= 12
    assert not r.incomplete


def test_year_filter_validates():
    with pytest.raises(BadRequest):
        run(J.search_legislation("x", limit=5, page=1, filters={"year": "ten"}))


def test_text_and_provision_from_pdf(monkeypatch):
    zm._laws.clear()
    zm._pages.clear()

    async def fake_get(url, **kw):
        class R:
            status_code = 200
            text = NODE
            content = b"%PDF"
        return R()
    monkeypatch.setattr(zm._http, "get", fake_get)
    monkeypatch.setattr(zm._http, "pdf_text", lambda b: PDF_TEXT)
    t = run(J.get_legislation_text("13367"))
    assert t.title == "The Penal Code (Amendment) Act, 2026"
    assert "ENACTED by the Parliament of Zambia." in t.text
    assert t.url == "https://www.parliament.gov.zm/node/13367"
    assert t.metadata["Date of assent"] == "2026-06-04"
    toc = run(J.get_legislation_toc("13367"))
    assert [e.provision for e in toc.entries] == ["1", "2"]
    p = run(J.get_legislation_provision("13367", "Section 2"))
    assert "Section 282B" in p.text and p.provision == "2"
    with pytest.raises(NotFound):
        run(J.get_legislation_provision("13367", "99"))


def test_source_metadata():
    s = J.sources[0]
    assert s.official and zm.HOST in J.min_interval and J.min_interval[zm.HOST] >= 10
    assert "Crawl-delay" in s.rate_limit


def test_source_warning_says_as_enacted_and_partial():
    from world_legal_mcp.jurisdictions import zm
    w = zm.Zambia.sources[0].warning
    assert "as enacted" in w and "not consolidated" in w and "partial" in w
