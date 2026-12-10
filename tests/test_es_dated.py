"""Dated official text for Spain (`date`), with the BOE open-data API mocked. The law is made up;
its shapes (versions with fecha_vigencia only, a version with an empty fecha_vigencia, a repeal
that is just a later version saying "(Derogado)") are the ones the real Código Civil has."""
import datetime

import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import es

LAW = "BOE-A-2000-1"
TODAY = datetime.date.today().strftime("%Y%m%d")
FUTURE = (datetime.date.today() + datetime.timedelta(days=400)).strftime("%Y%m%d")


def _v(norma, vig, text, cls="articulo"):
    return (f'<version id_norma="{norma}" fecha_publicacion="{vig or "20000101"}" fecha_vigencia="{vig}">'
            f'<p class="{cls}">{text}</p><p class="parrafo">Texto de {norma}.</p></version>')


def _b(bid, *versions, tipo="precepto"):
    return f'<bloque id="{bid}" tipo="{tipo}" titulo="{bid}">{"".join(versions)}</bloque>'


XML = ("<response><data><texto>"
       + _b("t1", _v("BOE-A-2000-1", "20000101", "TÍTULO I", "titulo"), tipo="encabezado")
       + _b("a1", _v("BOE-A-2000-1", "20000101", "Artículo 1."),
            _v("BOE-A-2011-5", "20110927", "Artículo 1."))
       + _b("a2", _v("BOE-A-2010-9", "20100301", "Artículo 2."))                      # inserted later
       + _b("a3", _v("BOE-A-2000-1", "20000101", "Artículo 3."),
            _v("BOE-A-2005-7", "20050101", "Artículo 3. (Derogado)"))                  # repealed
       + _b("a4", _v("BOE-A-2000-1", "20000101", "Artículo 4."),
            _v("BOE-A-2015-3", "", "Artículo 4."),                                     # no date
            _v("BOE-A-2017-4", "20210430", "Artículo 4."))
       + _b("a5", _v("BOE-A-2000-1", "20000101", "Artículo 5."),
            _v("BOE-A-2040-1", FUTURE, "Artículo 5."))                                 # scheduled
       + "</texto></data></response>").encode()
META = {"data": [{"titulo": "Ley de prueba", "url_html_consolidada": "https://www.boe.es/buscar/act.php?id=" + LAW,
                  "estado_consolidacion": {"texto": "Finalizado"}, "fecha_actualizacion": "20260101T000000Z"}]}


class Boe:
    def __init__(self):
        self.calls = []

    async def __call__(self, url, accept, **kw):
        self.calls.append(url)
        if url.endswith("/metadatos"):
            return type("R", (), {"json": lambda s: META, "content": b""})()
        return type("R", (), {"content": XML})()


@pytest.fixture
def boe(monkeypatch):
    b = Boe()
    monkeypatch.setattr(es, "_get", b)
    for name in ("_laws", "_raws", "_dlaws"):
        monkeypatch.setattr(es, name, {})
    monkeypatch.setattr(server, "_cache", {})
    return b


async def prov(label, date=None):
    return await server.get_legislation_provision("es", LAW, label, **({"date": date} if date else {}))


async def test_version_changes_on_the_start_day(boe):
    old, new = await prov("Artículo 1", "2011-09-26"), await prov("Artículo 1", "2011-09-27")
    assert "Version: BOE-A-2000-1, in force 2000-01-01 to 2011-09-26" in old and "Texto de BOE-A-2000-1." in old
    assert "Version: BOE-A-2011-5, in force from 2011-09-27, still current" in new
    assert "Texto de BOE-A-2011-5." in new and "Asked for: 2011-09-27" in new


async def test_no_extra_request_and_undated_cache_untouched(boe):
    await prov("Artículo 1", "2011-09-26")
    await prov("Artículo 1", "2012-01-01")
    assert sum(c.endswith("/texto") for c in boe.calls) == 1   # one /texto serves every date
    cur = await prov("Artículo 1")
    assert "Version:" not in cur and "Texto de BOE-A-2011-5." in cur   # today's parse, not a dated one
    assert sum(c.endswith("/texto") for c in boe.calls) == 2


async def test_block_with_no_version_yet_is_not_found(boe):
    out = await prov("Artículo 2", "2010-02-28")
    assert out.startswith("Not found (es)") and "Artículo 2 had no version yet" in out
    assert "BOE-A-2010-9, from 2010-03-01" in out and "Texto de BOE-A-2010-9" not in out
    assert "Texto de BOE-A-2010-9." in await prov("Artículo 2", "2010-03-01")


async def test_toc_and_text_leave_out_blocks_that_did_not_exist(boe):
    toc = await server.get_legislation_toc("es", LAW, date="2009-01-01")
    assert "Artículo 1" in toc and "Artículo 2" not in toc
    assert "Left out: 1 of the provisions in the current text" in toc
    text = await server.get_legislation_text("es", LAW, date="2009-01-01")
    assert "Texto de BOE-A-2000-1." in text and "Texto de BOE-A-2010-9." not in text
    assert "in force 2005-01-01 to 2010-02-28" in text   # the law as a whole changes when any block does


async def test_before_the_law_exists_is_not_found(boe):
    out = await server.get_legislation_text("es", LAW, date="1999-12-31")
    assert out.startswith("Not found (es)") and "the law's text has no version yet" in out
    assert "from 2000-01-01" in out


async def test_repealed_block_shows_the_repeal_version(boe):
    before, after = await prov("Artículo 3", "2004-12-31"), await prov("Artículo 3", "2005-01-01")
    assert "Texto de BOE-A-2000-1." in before and "(Derogado)" not in before
    assert "(Derogado)" in after and "Version: BOE-A-2005-7, in force from 2005-01-01" in after


async def test_empty_fecha_vigencia_is_skipped_and_flagged(boe):
    out = await prov("Artículo 4", "2016-01-01")
    assert "Version: BOE-A-2000-1, in force from 2000-01-01; the source gives no end date" in out
    assert "BOE-A-2015-3" in out and "may be the one in force on the date asked for" in out
    late = await prov("Artículo 4", "2021-04-30")
    assert "BOE-A-2017-4" in late and "no start date" not in late
    assert "Artículo 4" in await server.get_legislation_toc("es", LAW, date="2016-01-01")   # no crash, no sort bug


async def test_future_date(boe):
    held = await prov("Artículo 5", "2099-01-01")
    assert "BOE-A-2040-1" in held and "scheduled and not yet in force today" in held
    today = await prov("Artículo 1", "2099-01-01")
    assert "BOE-A-2011-5" in today and "2099-01-01 is after today" in today and "scheduled" not in today
    between = await prov("Artículo 5", "2027-01-01")
    assert "BOE-A-2000-1" in between and "scheduled" not in between and "after today" in between


async def test_undated_parse_still_marks_a_not_yet_block(boe):
    only_future = _b("a9", _v("BOE-A-2040-2", FUTURE, "Artículo 9."))
    blocks = es._parse(("<r>" + only_future + "</r>").encode())
    assert blocks[0]["paras"][0].startswith("_No vigente todavía")
