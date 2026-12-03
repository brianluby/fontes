"""Mexico (diputados.gob.mx Leyes Federales Vigentes): index parse, search, PDF-text structure.

Fixtures (real excerpts, 2026-12-03): tests/fixtures/mx_index.html is five rows of
/LeyesBiblio/index.htm (ISO-8859-1); tests/fixtures/mx_cpeum_text.txt is trimmed _http.pdf_text
output of /LeyesBiblio/pdf/CPEUM.pdf (page headers included).
"""
import asyncio
from pathlib import Path

import pytest

from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.jurisdictions import mx

FX = Path(__file__).parent / "fixtures"


def _rows():
    return mx._parse_index((FX / "mx_index.html").read_bytes())


def _run(coro):
    return asyncio.run(coro)


@pytest.fixture
def fake_site(monkeypatch):
    class R:
        status_code = 200

        def __init__(self, content):
            self.content = content
            self.headers = {}

    async def fake_get(url, **kw):
        if url.endswith("/LeyesBiblio/index.htm"):
            return R((FX / "mx_index.html").read_bytes())
        if url.endswith("/pdf/CPEUM.pdf"):
            return R(b"%PDF-fake")
        raise AssertionError(url)

    monkeypatch.setattr(mx._http, "get", fake_get)
    monkeypatch.setattr(mx._http, "pdf_text", lambda b: (FX / "mx_cpeum_text.txt").read_text(encoding="utf8").strip())
    mx._cache.clear()
    mx._index_cache.clear()


def test_index_rows():
    rows = {r["id"]: r for r in _rows()}
    assert set(rows) == {"cpeum", "ccf", "cfpc", "lamni", "lfda"}
    c = rows["cpeum"]
    assert c["title"] == "Constitución Política de los Estados Unidos Mexicanos"
    assert c["date"] == "1917-02-05" and c["last"] == "2026-10-07"
    assert c["pdf"] == "https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf"
    assert c["url"] == "https://www.diputados.gob.mx/LeyesBiblio/ref/cpeum.htm"
    assert rows["lamni"]["last"] == "" and rows["lamni"]["status"] == "in force"
    assert "Abrogado" in rows["cfpc"]["status"]


def test_search_folds_accents_and_matches_slug(monkeypatch):
    async def idx():
        return _rows()
    monkeypatch.setattr(mx, "_index", idx)
    j = mx.Mexico()
    r = _run(j.search_legislation("constitucion politica", limit=10, page=1, filters={}))
    assert [h.id for h in r.items] == ["cpeum"] and r.total == 1
    assert r.items[0].date == "1917-02-05" and r.items[0].status == "in force"
    assert _run(j.search_legislation("CCF", limit=10, page=1, filters={})).items[0].id == "ccf"
    r = _run(j.search_legislation("código", limit=1, page=2, filters={}))
    assert r.total == 2 and len(r.items) == 1
    assert "Abrogado" in _run(j.search_legislation("procedimientos civiles", limit=5, page=1, filters={})).items[0].status
    none = _run(j.search_legislation("zzz", limit=5, page=1, filters={}))
    assert none.total == 0 and "title" in none.note.lower()
    assert _run(j.search_legislation("", limit=3, page=1, filters={})).total == 5


def test_ids():
    assert mx._norm_id("CPEUM") == "cpeum"
    assert mx._norm_id("https://www.diputados.gob.mx/LeyesBiblio/ref/cpeum.htm") == "cpeum"
    assert mx._norm_id("https://www.diputados.gob.mx/LeyesBiblio/pdf/CPEUM.pdf") == "cpeum"
    assert mx._norm_id("ref/lrart3_mmce.htm") == "lrart3_mmce"
    with pytest.raises(BadRequest):
        mx._norm_id("../etc")


@pytest.mark.parametrize("line,label", [
    ("Artículo 1o. En los Estados Unidos", "1"),
    ("Artículo 4o. - La mujer y el hombre", "4"),
    ("Artículo 102.", "102"),
    ("ARTÍCULO 10.- Los habitantes", "10"),
    ("Artículo 7 Bis.- Texto", "7 Bis"),
    ("Artículo 27-A.- Texto", "27-A"),
    ("Artículo 2o.-A.- Para los efectos", "2-A"),
    ("Artículo 5 Bis 1.- Texto", "5 Bis 1"),
    ("Artículo 5. A ninguna persona podrá", "5"),
    ("Artículo 4o.-A la mujer", "4"),
])
def test_heading_labels(line, label):
    assert mx._heading(line)[0] == label


@pytest.mark.parametrize("line", [
    "Artículo 73 de esta Constitución",
    "Artículo 105 fracción II de la misma y este Decreto",
    "Artículo reformado DOF 14-08-2001",
    "Artículo Primero. Esta Constitución",
    "Artículo 14",
])
def test_not_headings(line):
    assert mx._heading(line) is None


@pytest.mark.parametrize("raw,label", [
    ("Artículo 1o.", "1"), ("art. 1", "1"), ("1o", "1"), (" 14 ", "14"), ("27-A", "27-A"),
    ("27 a", "27-A"), ("Artículo 5 BIS", "5 Bis"), ("5 bis 1", "5 Bis 1"), ("2o.-A", "2-A"),
])
def test_label_variants(raw, label):
    assert mx._label(raw) == label


def test_label_rejects_junk():
    with pytest.raises(BadRequest):
        mx._label("fracción II")


def test_build_structure():
    text = (FX / "mx_cpeum_text.txt").read_text(encoding="utf8").strip()
    law = mx._build(text)
    labels = [a[1] for a in law["arts"]]
    assert labels == ["1", "2", "14", "15", "16", "136"]
    flat = "\n".join(law["paras"])
    # page headers (every page repeats them) are gone, the title stays once
    assert "Secretaría de Servicios Parlamentarios" not in flat
    assert "2 de 416" not in flat and "Última Reforma DOF" not in flat
    assert flat.count("CONSTITUCIÓN POLÍTICA DE LOS ESTADOS UNIDOS MEXICANOS") == 1
    # wrapped lines are rejoined, a paragraph never carries a bare line break
    assert all("\n" not in p for p in law["paras"])
    toc = law["toc"]
    assert toc[0] == (0, "Título Primero – Capítulo I – De los Derechos Humanos y sus Garantías", "")
    assert (1, "Artículo 1", "1") in toc


def test_provision_bounds():
    law = mx._build((FX / "mx_cpeum_text.txt").read_text(encoding="utf8").strip())
    p14 = mx._slice(law, "14")
    assert p14.startswith("Artículo 14. A ninguna ley") and "Párrafo reformado DOF 09-12-2005" in p14
    assert "Artículo 15" not in p14
    p136 = mx._slice(law, "136")
    assert p136.endswith("Artículo original DOF 05-02-1917")
    assert "Transitorios" not in p136 and "Título Noveno" not in p136
    p15 = mx._slice(law, "15")
    assert "Título" not in p15 and p15.endswith("Artículo reformado DOF 10-06-2011")
    with pytest.raises(NotFound):
        mx._slice(law, "999")


def test_end_to_end(fake_site):
    j = mx.Mexico()
    p = _run(j.get_legislation_provision("CPEUM", "Artículo 14"))
    assert p.provision == "14" and p.law_id == "cpeum" and p.as_of == "2026-10-07"
    assert p.url.endswith("/LeyesBiblio/ref/cpeum.htm")
    assert "efecto retroactivo" in p.text and "stray space" in p.note
    t = _run(j.get_legislation_text("cpeum"))
    assert t.title.startswith("Constitución Política") and t.as_of == "2026-10-07"
    assert "Artículo 136." in t.text and "Artículos Transitorios" in t.text
    toc = _run(j.get_legislation_toc("cpeum"))
    assert [e.provision for e in toc.entries if e.provision] == ["1", "2", "14", "15", "16", "136"]
    with pytest.raises(NotFound):
        _run(j.get_legislation_text("nope"))


def test_pdf_without_text_layer(fake_site, monkeypatch):
    from world_legal_mcp.base import SourceError
    monkeypatch.setattr(mx._http, "pdf_text", lambda b: "")
    with pytest.raises(SourceError) as e:
        _run(mx.Mexico().get_legislation_text("cpeum"))
    assert "CPEUM.pdf" in str(e.value)


def test_wrapped_line_ending_in_ordinal_stays_joined():
    law = mx._build("Artículo 1916 Bis. - No estará obligado en los términos de los artículos 6o. y 7o.\n"
                    "de la Constitución General de la República.\nArtículo 1917. Otro.")
    assert law["paras"][0].endswith("7o. de la Constitución General de la República.")
    assert [a[1] for a in law["arts"]] == ["1916 Bis", "1917"]
