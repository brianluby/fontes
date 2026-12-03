import asyncio

from world_legal_mcp.jurisdictions import mm


def test_empty_search_says_major_statutes_not_collected(monkeypatch):
    async def fake_list(kind):
        return []
    monkeypatch.setattr(mm, "_list", fake_list)
    r = asyncio.run(mm.Myanmar().search_legislation("Penal Code", limit=10, page=1, filters={}))
    assert r.total == 0
    assert "Penal Code" in r.note and "NOT in it" in r.note


def test_type_word_matches_amending_laws(monkeypatch):
    async def fake_list(kind):
        return [{"id": "x-ဥပဒေ.pdf", "title": "ပြင်ဆင်ဥပဒေ", "type": kind, "posted": ""}] if kind == "amendment" else []
    monkeypatch.setattr(mm, "_list", fake_list)
    r = asyncio.run(mm.Myanmar().search_legislation("amendment", limit=10, page=1, filters={}))
    assert r.total == 1


def test_english_zero_hit_note_mentions_burmese(monkeypatch):
    async def fake_rcms(path, body):
        return {"total": 0, "results": [], "total_pages": 0}
    monkeypatch.setattr(mm, "_rcms", fake_rcms)
    r = asyncio.run(mm.Myanmar().search_caselaw("bail", limit=5, page=1, filters={"date_from": "2020-01-01"}))
    assert "Burmese" in r.note and "အာမခံ" in r.note
    r = asyncio.run(mm.Myanmar().search_caselaw("အာမခံ", limit=5, page=1, filters={}))
    assert "No match for this English query" not in r.note


def test_label_variants():
    assert [mm._label(x) for x in ("9", "Section 9", "s. 35a", "ပုဒ်မ ၉", "၉။")] == ["9", "9", "35A", "9", "9"]


def test_law_list_parses_current_site(monkeypatch):
    # tests/fixtures/mm_laws_list.html: /publications/legislatives/?category=1 (2026-12-03)
    from pathlib import Path
    html = (Path(__file__).parent / "fixtures" / "mm_laws_list.html").read_text(encoding="utf8")
    urls = []

    class R:
        status_code = 200
        text = html

    async def fake_get(url, **kw):
        urls.append(url)
        r = R()
        if "page=2" in url:
            r.text = "<html><body><div class='ll-grid'></div></body></html>"
        return r
    monkeypatch.setattr(mm._http, "get", fake_get)
    mm._lists.clear()
    rows = asyncio.run(mm._list("law"))
    assert urls[0] == "https://www.unionsupremecourt.gov.mm/publications/legislatives/?category=1"
    assert urls[1].endswith("?category=1&page=2")
    assert len(rows) == 10
    assert {"id": "126", "title": "မြန်မာနိုင်ငံကုမ္ပဏီများဥပဒေ", "type": "law", "posted": "2026-07-13"} in rows
    assert mm._pdf_url("126") == "https://www.unionsupremecourt.gov.mm/publications/legislatives/126/pdf/"
    assert mm._norm_id("https://www.unionsupremecourt.gov.mm/publications/legislatives/126/pdf/") == "126"
    assert mm._norm_id("126") == "126"


def test_source_fields_carry_no_old_site_facts():
    for s in mm.Myanmar.sources:
        blob = " ".join(str(v) for v in vars(s).values()) if hasattr(s, "__dict__") else repr(s)
        assert "2020" not in blob and "429" not in blob


def test_sample_law_id_is_numeric_site_id():
    assert mm.Myanmar.samples["law_id"].isdigit()
    assert mm._norm_id(mm.Myanmar.samples["law_id"]) == mm.Myanmar.samples["law_id"]
