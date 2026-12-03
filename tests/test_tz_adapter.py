import asyncio
import json
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.jurisdictions import tz

FIX = Path(__file__).parent / "fixtures"
ROWS = json.loads((FIX / "tz_acts_list.json").read_text(encoding="utf8"))["data"]
TEXT = (FIX / "tz_penal_text.txt").read_text(encoding="utf8")


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    tz._cache.clear()

    async def fake_rows():
        return tz._rows(ROWS)

    async def fake_pdf(row):
        return TEXT if row["id"] == "1830" else "NAKALA MTANDAO (ONLINE DOCUMENT)"
    monkeypatch.setattr(tz, "_all_rows", fake_rows)
    monkeypatch.setattr(tz, "_pdf_text", fake_pdf)


def run(c):
    return asyncio.run(c)


def test_rows_skip_missing_files_and_fix_years():
    rows = tz._rows(ROWS)
    assert "1840" not in {r["id"] for r in rows}      # no file_url
    by = {r["id"]: r for r in rows}
    assert by["1073"]["year"] == "1968"               # posted '-0001': year from the title
    assert by["1830"]["number"] == "Cap. 16"
    assert by["1679"]["number"] == "Act No. 13 of 1991"
    assert by["1948"]["number"] == "Act No. 6 of 2026"


def test_pdf_url_is_encoded():
    u = tz._pdf_url("/uploads/bills/acts/1-The Workmen’s Act, 1966.pdf")
    assert " " not in u and u.startswith("https://polis.bunge.go.tz/uploads/bills/acts/")


def test_search_matches_title_number_year():
    j = tz.Tanzania()
    r = run(j.search_legislation("penal code", limit=10, page=1, filters={}))
    assert [h.id for h in r.items][:1] == ["1830"] and r.total >= 1
    assert run(j.search_legislation("cap 16", limit=10, page=1, filters={})).items[0].id == "1830"
    assert [h.id for h in run(j.search_legislation("written laws 2026", limit=10, page=1, filters={})).items] == ["1948"]
    r = run(j.search_legislation("", limit=2, page=1, filters={"year": "1991"}))
    assert [h.id for h in r.items] == ["1679"]
    assert "1996" in r.note and "2014" in r.note       # coverage gap always stated
    with pytest.raises(BadRequest):
        run(j.search_legislation("x", limit=2, page=1, filters={"year": "abc"}))


def test_toc_and_provision():
    j = tz.Tanzania()
    toc = run(j.get_legislation_toc("1830"))
    labs = [e.provision for e in toc.entries]
    assert labs[:4] == ["1", "2", "3", "4"] and "14" in labs and "18A" in labs
    assert any("Immature age" in e.title for e in toc.entries if e.provision == "15")
    p = run(j.get_legislation_provision("1830", "Section 15"))
    assert p.provision == "15" and "under the age of ten years" in p.text
    assert "General immunity" not in p.text and p.text.rstrip().endswith("shall be dealt with under the Law of the Child Act.")
    assert p.text.startswith("**Immature age")
    assert p.url.startswith("https://polis.bunge.go.tz/")
    assert run(j.get_legislation_provision("1830", "s. 18a")).provision == "18A"
    assert toc.entries[0].title == "Section 1 – Short title"
    p14 = run(j.get_legislation_provision("1830", "14"))      # marginal note on the section's own line
    assert p14.text.startswith("**Intoxication**\n\n14.-(1) Save as provided")
    with pytest.raises(NotFound):
        run(j.get_legislation_provision("1830", "999"))
    with pytest.raises(BadRequest):
        run(j.get_legislation_provision("1830", "abc"))


def test_inline_marginal_notes_body_beats_arrangement_list(monkeypatch):
    # tests/fixtures/tz_latra_text.txt: Land Transport Regulatory Authority Act 2019 (id 701), "Interpretation 3. In this Act"
    latra = (FIX / "tz_latra_text.txt").read_text(encoding="utf8")
    rows = ROWS + [{"id": "701", "file_url": "/x/latra.pdf", "title_en": "The Land Transport Regulatory Authority Act, 2019",
                    "title_sw": "", "posted": "2019", "act_no": "3"}]

    async def fake_rows():
        return tz._rows(rows)

    async def fake_pdf(row):
        return latra
    monkeypatch.setattr(tz, "_all_rows", fake_rows)
    monkeypatch.setattr(tz, "_pdf_text", fake_pdf)
    j = tz.Tanzania()
    p = run(j.get_legislation_provision("701", "3"))
    assert p.text.startswith("**Interpretation**\n\n3. In this Act unless the context") and "Authority\" means" in p.text.replace("“", '"').replace("”", '"')
    assert "PART II" not in p.text
    assert run(j.get_legislation_provision("701", "1")).text.startswith("**Short title and commencement**")
    toc = run(j.get_legislation_toc("701"))
    assert [e.provision for e in toc.entries] == ["1", "2", "3"]
    assert toc.entries[2].title == "Section 3 – Interpretation"


def test_body_beats_later_schedule_run(monkeypatch):
    # tests/fixtures/tz_finance_text.txt: Finance Act 2021 (id 1808): body "Short title 1." then a stamp-duty schedule numbered 1., 2., 3.
    fin = (FIX / "tz_finance_text.txt").read_text(encoding="utf8")
    rows = ROWS + [{"id": "1808", "file_url": "/x/fin.pdf", "title_en": "The Finance Act, 2021",
                    "title_sw": "", "posted": "2021", "act_no": "3"}]

    async def fake_rows():
        return tz._rows(rows)

    async def fake_pdf(row):
        return fin
    monkeypatch.setattr(tz, "_all_rows", fake_rows)
    monkeypatch.setattr(tz, "_pdf_text", fake_pdf)
    j = tz.Tanzania()
    p = run(j.get_legislation_provision("1808", "3"))
    assert "This Part shall be read as one with the Companies Act" in p.text
    assert "ADOPTION DEED" not in p.text and "Nil" not in p.text
    toc = run(j.get_legislation_toc("1808"))
    assert toc.entries[0].title.startswith("Section 1")
    assert not p.text.startswith("**Cap. 212")      # "Cap. 212" is a reference in the margin, not a heading


def test_text_and_page_headers_removed():
    t = run(tz.Tanzania().get_legislation_text("1830"))
    assert "[CAP. 16 R.E. 2022]" not in t.text          # running page head dropped
    assert "\n\n(2) A person un der the age of twelve" in t.text
    assert t.metadata["number"] == "Cap. 16" and "Revised Edition" in t.note


def test_scanned_pdf_refused_with_link():
    with pytest.raises(SourceError) as e:
        run(tz.Tanzania().get_legislation_text("1596"))
    assert "polis.bunge.go.tz" in str(e.value)


def test_unknown_and_bad_ids():
    with pytest.raises(NotFound):
        run(tz.Tanzania().get_legislation_text("99999"))
    with pytest.raises(BadRequest):
        run(tz.Tanzania().get_legislation_text("penal code"))
    assert tz._norm_id("https://polis.bunge.go.tz/acts/1830") == "1830"


def test_source_terms_stated():
    s = tz.Tanzania.sources[0]
    assert s.commercial_use is None and s.ai_use is None and "all rights reserved" in s.licence.lower()
    assert any("1996" in g and "2014" in g for g in tz.Tanzania.gaps)


def test_source_warning_names_the_gaps():
    w = tz.Tanzania.sources[0].warning
    assert "1996-2014" in w and "13 Revised Edition" in w
