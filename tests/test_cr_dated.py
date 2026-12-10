"""Dated official text for Costa Rica (`date`), with SINALEVI mocked (bisection over version numbers)."""
import datetime

import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import cr

FUT = (datetime.date.today() + datetime.timedelta(days=200)).isoformat()
# version number -> (idVersionNorma, date dd/mm/yyyy, ISO); 3 and 4 share a day
V = {1: (1001, "04/05/1970"), 2: (1002, "04/05/1970"), 3: (1003, "12/05/2010"), 4: (1004, "12/05/2010"),
     5: (1005, "24/06/2010"), 6: (1006, "12/05/2026")}
M = len(V)
LAST_VID = V[M][0]


def card(n):
    return (f'<div class="estilo-headerCard">Ley: 4573 del 04/05/1970</div><div class="k-card-title pb-3"><b>Código Penal</b></div>'
            f"<p>Ente Emisor: Asamblea Fecha de vigencia desde: 15/11/1970 Versión de la Norma: {n} de {M} del {V[n][1]}</p>")


def text(n):
    return ('<html><body><p>Artículo 57.- version %d wording</p></body></html>' % n
            + '<div class="pb-5 pt-2"><a class="enlaceFicha" href="x">Ficha Artículo 57</a></div>')


@pytest.fixture
def sinalevi(monkeypatch):
    seen = []

    async def post(url, data):
        seen.append((url.rsplit("/", 1)[1], dict(data)))
        end = url.rsplit("/", 1)[1]
        if end == "_CargarFicha":
            if data["version"] == -1:
                return {"redireccionar": True, "direccion": f"x?param2={LAST_VID}"}
            n = next(k for k, v in V.items() if v[0] == int(data["version"]))
            return {"html": card(n)}
        if end == "_BuscarVersionNorma":
            n = data["numeroVersion"]
            return {"html": card(n), "idVersionNorma": V[n][0]} if n in V else {"html": "", "idVersionNorma": 0}
        if end == "_CargarTextoCompleto":
            return {"html": text(next(k for k, v in V.items() if v[0] == int(data["version"])))}
        raise AssertionError(url)

    monkeypatch.setattr(cr, "_post", post)
    monkeypatch.setattr(cr, "_cache", {})
    monkeypatch.setattr(server, "_cache", {})
    return seen


async def prov(date=None):
    return await server.get_legislation_provision("cr", "5027", "57", **({"date": date} if date else {}))


async def test_proof_date_picks_the_version_dated_on_or_before(sinalevi):
    out = await prov("2010-06-15")
    assert "version 4 wording" in out and "Text as of: 2010-05-12" in out and "Asked for: 2010-06-15" in out
    assert "Version 4 of 6 (1004), in force 2010-05-12 to 2010-06-23" in out


async def test_boundary_days(sinalevi):
    assert "version 3 wording" not in await prov("2010-05-12") and "version 4 wording" in await prov("2010-05-12")
    assert "version 4 wording" in await prov("2010-06-23")
    assert "version 5 wording" in await prov("2010-06-24")
    assert "version 2 wording" in await prov("2010-05-11")


async def test_same_day_versions_take_the_highest_number(sinalevi):
    assert "version 2 wording" in await prov("1970-05-04")


async def test_before_the_first_version(sinalevi):
    out = await prov("1970-05-03")
    assert out.startswith("Not found (cr)") and "1970-05-04" in out and "Nothing was returned" in out
    assert not [s for s in sinalevi if s[0] == "_CargarTextoCompleto"]


async def test_future_date_is_the_latest_text(sinalevi):
    out = await prov(FUT)
    assert "version 6 wording" in out and "after today" in out and "still current" in out
    assert "scheduled" not in out.lower()


async def test_old_and_new_are_separate_in_the_cache(sinalevi):
    assert "version 6 wording" in await prov()
    assert "version 4 wording" in await prov("2010-06-15")
    assert "version 6 wording" in await prov()
    assert "Version:" not in await prov()


async def test_bisection_is_short(sinalevi):
    await prov("2010-06-15")
    assert len([s for s in sinalevi if s[0] == "_BuscarVersionNorma"]) <= 6


async def test_toc_and_text_with_date(sinalevi):
    assert "Version 4 of 6" in await server.get_legislation_toc("cr", "5027", date="2010-06-15")
    t = await server.get_legislation_text("cr", "5027", date="2010-06-15")
    assert "version 4 wording" in t and "Version 4 of 6" in t and "Vigencia desde" not in t



async def test_dated_answer_prints_no_version_page_line(sinalevi):
    out = await prov("2010-06-15")
    assert "Version:" in out and "Version page:" not in out and "- Source:" in out
