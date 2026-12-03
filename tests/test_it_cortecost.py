"""Italy, Corte costituzionale: offline tests of the local open-data index (tiny fixture zip)."""
import io
import json
import time
import zipfile

import httpx
import pytest

from world_legal_mcp import _http, server
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.jurisdictions import it

XML = """<?xml version="1.0" encoding="UTF-8" standalone="no"?><elenco_pronunce>{}</elenco_pronunce>"""
DEC = """<pronuncia><pronuncia_testata><anno_pronuncia>{y}</anno_pronuncia><numero_pronuncia>{n}</numero_pronuncia>
<ecli>ECLI:IT:COST:{y}:{n}</ecli><tipologia_pronuncia>{t}</tipologia_pronuncia><presidente>ROSSI</presidente>
<relatore_pronuncia>Mario Bianchi</relatore_pronuncia><redattore_pronuncia>Mario Bianchi</redattore_pronuncia>
<data_decisione>{dec}</data_decisione><data_deposito>{dep}</data_deposito></pronuncia_testata>
<pronuncia_testo><collegio><titolo>LA CORTE COSTITUZIONALE</titolo>composta da:&#13;
 Presidente: Mario ROSSI;</collegio><epigrafe>ha pronunciato la seguente<titolo>SENTENZA</titolo>nel giudizio su {subject}.</epigrafe>
<testo><fatto>Ritenuto in fatto</fatto>1.- {body}&#13;
 2.- Seconda riga.<diritto>Considerato in diritto</diritto>3.- Motivi.</testo>
<dispositivo>per questi motivi&#13;
 dichiara non fondata la questione.</dispositivo></pronuncia_testo></pronuncia>"""


def _zip(*years: tuple[int, list[str]]) -> bytes:
    outer = io.BytesIO()
    with zipfile.ZipFile(outer, "w") as zo:
        for y, decs in years:
            inner = io.BytesIO()
            with zipfile.ZipFile(inner, "w") as zi:
                zi.writestr(f"Cc_Opendata_Pronunce_{y}.xml", XML.format("".join(decs)))
            zo.writestr(f"Cc_Opendata_Pronunce_{y}.zip", inner.getvalue())
    return outer.getvalue()


NEW = _zip(
    (2014, [DEC.format(y=2014, n=238, t="S", dec="22/10/2014", dep="22/10/2014",
                       subject="immunità giurisdizionale degli Stati", body="Il Tribunale di Firenze solleva la questione."),
            DEC.format(y=2014, n=5, t="O", dec="01/02/2014", dep="05/02/2014",
                       subject="la responsabilità civile", body="Questione manifestamente inammissibile.")]),
    (2023, [DEC.format(y=2023, n=159, t="S", dec="20/06/2023", dep="04/07/2023",
                       subject="le immunità degli Stati stranieri", body="Immunità e giurisdizione civile.")]))
OLD = _zip((1999, [DEC.format(y=1999, n=7, t="S", dec="10/01/1999", dep="20/01/1999",
                              subject="la libertà personale", body="Habeas corpus e libertà.")]))
OLDER = _zip((1960, [DEC.format(y=1960, n=3, t="O", dec="01/03/1960", dep="05/03/1960",
                                subject="il diritto di proprietà", body="Proprietà.")]))


@pytest.fixture
def cc(tmp_path, monkeypatch):
    monkeypatch.setenv("FONTES_CACHE_DIR", str(tmp_path / "cache"))
    calls = []

    async def fake_download(key, dest):
        calls.append(key)
        data = {"2001_oggi": NEW, "1981_2000": OLD, "1956_1980": OLDER}[key]
        dest.write_bytes(data)
        return len(data)

    monkeypatch.setattr(it, "_cc_download", fake_download)
    monkeypatch.setattr(it, "_cc_failed", {})
    return calls


async def search(q="", **filters):
    return await it.Italy().search_caselaw(q, limit=10, page=1, filters=filters)


async def test_first_search_downloads_once_and_attributes(cc, tmp_path):
    r = await search("immunità Stati")
    assert [h.id for h in r.items] == ["ECLI:IT:COST:2014:238", "ECLI:IT:COST:2023:159"] or \
        [h.id for h in r.items] == ["ECLI:IT:COST:2023:159", "ECLI:IT:COST:2014:238"]
    assert r.total == 2
    assert "downloaded" in r.note and "MB" in r.note
    for must in ("Corte costituzionale", "CC BY-SA 3.0", "creativecommons.org/licenses/by-sa/3.0/",
                 "dati.cortecostituzionale.it"):
        assert must in r.note
    r2 = await search("immunità Stati")
    assert cc == ["2001_oggi"] and "downloaded" not in r2.note and "CC BY-SA 3.0" in r2.note
    assert (tmp_path / "cache" / "corte-costituzionale" / "pronunce_2001_oggi.sqlite").exists()


async def test_hit_fields(cc):
    h = (await search("responsabilità civile")).items[0]
    assert h.id == "ECLI:IT:COST:2014:5" and h.title == "Corte costituzionale, ordinanza n. 5/2014"
    assert h.date == "2014-02-01" and h.case_number == "5/2014" and h.court == "Corte costituzionale"
    assert "responsabilità" in h.snippet and h.url.startswith("https://")


async def test_accent_folding_and_and_semantics(cc):
    assert (await search("immunita giurisdizionale")).total == 1      # no accent, both words needed
    assert (await search("immunità libertà")).total == 0
    assert (await search('"immunità giurisdizionale"')).total == 1    # phrase


async def test_citation_and_filters(cc):
    for q in ("sentenza 238/2014", "n. 238 del 2014", "ECLI:IT:COST:2014:238"):
        r = await search(q)
        assert [h.id for h in r.items] == ["ECLI:IT:COST:2014:238"], q
    assert [h.id for h in (await search(type="ordinanza")).items] == ["ECLI:IT:COST:2014:5"]
    assert (await search(year="2023")).total == 1
    assert (await search(year_from="2015")).total == 1
    assert (await search(number="159")).total == 1
    for bad in ({"year": "14"}, {"type": "decreto"}, {"number": "x"}, {"year_from": "2020", "year_to": "2010"}):
        with pytest.raises(BadRequest):
            await search("x", **bad)
    with pytest.raises(BadRequest):
        await search("")


async def test_pagination_and_listing_order(cc):
    r = await it.Italy().search_caselaw("", limit=2, page=1, filters={"year_from": "2001"})
    assert [h.id for h in r.items] == ["ECLI:IT:COST:2023:159", "ECLI:IT:COST:2014:238"] and r.total == 3
    r = await it.Italy().search_caselaw("", limit=2, page=2, filters={"year_from": "2001"})
    assert [h.id for h in r.items] == ["ECLI:IT:COST:2014:5"]


async def test_get_decision_roundtrip(cc):
    d = await it.Italy().get_decision("ECLI:IT:COST:2014:238")
    assert d.id == "ECLI:IT:COST:2014:238" and d.date == "2014-10-22" and d.case_number == "238/2014"
    assert d.metadata["Relatore"] == "Mario Bianchi" and d.metadata["Tipo"] == "sentenza"
    assert "## Ritenuto in fatto" in d.text and "## Considerato in diritto" in d.text
    assert "1.- Il Tribunale" in d.text and "\r" not in d.text and "<" not in d.text
    assert "CC BY-SA 3.0" in d.note
    assert (await it.Italy().get_decision("238/2014")).id == d.id
    for bad in ("ECLI:IT:COST:2014:9999", "ECLI:IT:COST:1950:1"):
        with pytest.raises(NotFound):
            await it.Italy().get_decision(bad)
    with pytest.raises(BadRequest):
        await it.Italy().get_decision("foo")


async def test_old_years_download_the_older_file_only_when_asked(cc):
    r = await search("libertà")
    assert r.total == 0 and cc == ["2001_oggi"]
    r = await search("libertà", year_to="2000")
    assert r.total == 1 and cc == ["2001_oggi", "1981_2000", "1956_1980"]
    assert "downloaded" in r.note
    d = await it.Italy().get_decision("ECLI:IT:COST:1999:7")
    assert d.date == "1999-01-10"
    assert (await search("libertà")).total == 1       # cached older period now part of the default scope


def _age(tmp_path, days):
    meta = tmp_path / "cache" / "corte-costituzionale" / "pronunce_2001_oggi.json"
    m = json.loads(meta.read_text())
    m["checked_at"] = time.time() - days * 86400
    meta.write_text(json.dumps(m))


async def test_refresh_after_30_days_and_offline_fallback(cc, tmp_path, monkeypatch):
    await search("immunità")
    _age(tmp_path, 10)
    assert "downloaded" not in (await search("immunità")).note and cc == ["2001_oggi"]
    _age(tmp_path, 31)
    r = await search("immunità")
    assert cc == ["2001_oggi", "2001_oggi"] and "refreshed" in r.note
    _age(tmp_path, 31)

    async def offline(key, dest):
        raise httpx.ConnectError("no network")

    monkeypatch.setattr(it, "_cc_download", offline)
    r = await search("immunità")
    assert r.total == 2 and "Could not refresh" in r.note and "using the copy from" in r.note
    assert "CC BY-SA 3.0" in r.note


async def test_offline_without_a_copy_is_a_source_error(cc, monkeypatch):
    async def offline(key, dest):
        raise httpx.ConnectError("no network")

    monkeypatch.setattr(it, "_cc_download", offline)
    with pytest.raises(SourceError, match="57 MB"):
        await search("immunità")


async def test_through_the_server_tool(cc):
    out = await server.search_caselaw("it", "immunità", limit=5)
    assert "ECLI:IT:COST:2014:238" in out and "CC BY-SA 3.0" in out and "57 MB" in out
    out = await server.get_decision("it", "ECLI:IT:COST:2014:238")
    assert "Considerato in diritto" in out and "CC BY-SA 3.0" in out


async def test_download_function_streams_to_disk_and_checks_zip(tmp_path, monkeypatch):
    def handler(request):
        assert request.headers["user-agent"].startswith("Fontes/")
        assert request.url.host == "dati.cortecostituzionale.it"
        return httpx.Response(200, content=NEW if "2001" in request.url.path else b"<html>not a zip</html>")

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), headers={"User-Agent": _http.UA})
    monkeypatch.setattr(_http, "get_client", lambda: client)
    monkeypatch.setattr(_http, "_throttle", lambda url: _noop())
    assert await it._cc_download("2001_oggi", tmp_path / "a.zip") == len(NEW)
    assert zipfile.is_zipfile(tmp_path / "a.zip") and not (tmp_path / "a.part").exists()
    with pytest.raises(SourceError):
        await it._cc_download("1981_2000", tmp_path / "b.zip")
    assert not (tmp_path / "b.zip").exists()


async def _noop():
    return None


def _corte_source():
    return next(s for s in it.Italy.sources if "cortecostituzionale" in s.url)


def test_source_ai_use_is_unknown_and_commercial_rests_on_licence():
    s = _corte_source()
    assert s.ai_use is None and s.commercial_use is True
    assert "CC BY-SA 3.0" in s.licence


def test_source_warning_discloses_disk_use_location_and_deletion():
    w = _corte_source().warning
    for must in ("149 MB", "140 MB more", "1956-2000", "corte-costituzionale", "FONTES_CACHE_DIR", "delete"):
        assert must in w, must


async def test_notes_disclose_disk_use_path_and_deletion(cc, tmp_path):
    folder = str(tmp_path / "cache" / "corte-costituzionale")
    first = await search("immunità Stati")            # builds the index
    later = await search("immunità Stati")            # served from the cache
    dec = await it.Italy().get_decision("ECLI:IT:COST:2014:238")
    for note in (first.note, later.note, dec.note):
        assert "149 MB" in note and "about 140 MB more" in note and "1956-2000" in note and folder in note and "delete that folder" in note
        assert "rebuilt on next use" in note


async def test_pre_2001_note_only_while_those_years_are_not_cached(cc):
    first = await search("immunità Stati")
    assert "separate download" in first.note
    await search("libertà", year_from="1990", year_to="1999")          # fetches 1981-2000
    await search("proprietà", year_from="1960", year_to="1960")        # fetches 1956-1980
    later = await search("immunità Stati", year_from="2001")
    assert "separate download" not in later.note
