"""Dated official text for Austria (`date`), with the RIS OGD API mocked. NOR ids other than the
two real ABGB § 21 ones are made up."""
import time

import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import at

TODAY = time.strftime("%Y-%m-%d")
ABGB = "10001622"


def _hit(nor, start, end="", label="§ 21"):
    k = {"Gesetzesnummer": ABGB, "ArtikelParagraphAnlage": label, "Inkrafttretensdatum": start}
    if end:
        k["Ausserkrafttretensdatum"] = end
    return {"Metadaten": {"Technisch": {"ID": nor}, "Bundesrecht": {"Kurztitel": "ABGB", "BrKons": k},
                          "Allgemein": {"DokumentUrl": f"https://ogd.ris.bka.gv.at/eli/jgs/1811/946/P21/{nor}"}}}


VERSIONS = [_hit("NOR12017711", "1973-07-01", "2001-06-30"),
            _hit("NOR40013297", "2001-07-01", "2018-06-30"),
            _hit("NOR40192976", "2018-07-01")]


class Ris:
    """Stands in for at._search: a paragraph's versions, filtered by Fassung.FassungVom like RIS does."""

    def __init__(self, versions=VERSIONS):
        self.versions, self.calls = versions, []

    async def __call__(self, path, params, size, page_no):
        self.calls.append(dict(params))
        d = params.get("Fassung.FassungVom")
        out = [v for v in self.versions if d is None or (
            v["Metadaten"]["Bundesrecht"]["BrKons"]["Inkrafttretensdatum"] <= d and
            (not v["Metadaten"]["Bundesrecht"]["BrKons"].get("Ausserkrafttretensdatum")
             or d <= v["Metadaten"]["Bundesrecht"]["BrKons"]["Ausserkrafttretensdatum"]))]
        return out, len(out)


@pytest.fixture
def ris(monkeypatch):
    r = Ris()

    async def content(folder, doc_id):
        return f'<div class="contentBlock"><p>Text of {doc_id}</p></div>'.encode()

    monkeypatch.setattr(at, "_search", r)
    monkeypatch.setattr(at, "_content", content)
    monkeypatch.setattr(at, "_toc_cache", {})
    monkeypatch.setattr(server, "_cache", {})
    return r


async def test_proof_date_sends_the_date_and_names_the_version(ris):
    out = await server.get_legislation_provision("at", ABGB, "21", date="2010-01-01")
    assert ris.calls[0]["Fassung.FassungVom"] == "2010-01-01"
    assert "Version: NOR40013297, in force 2001-07-01 to 2018-06-30" in out
    assert "- Asked for: 2010-01-01" in out and "Text as of: 2001-07-01" in out
    assert "Text of NOR40013297" in out and "/P21/NOR40013297" in out


async def test_boundary_days_end_is_inclusive(ris):
    old = await server.get_legislation_provision("at", ABGB, "21", date="2018-06-30")
    new = await server.get_legislation_provision("at", ABGB, "21", date="2018-07-01")
    assert "NOR40013297" in old and "to 2018-06-30" in old
    assert "NOR40192976, in force from 2018-07-01, still current" in new


async def test_undated_call_still_sends_today(ris):
    out = await server.get_legislation_provision("at", ABGB, "21")
    assert ris.calls[0]["Fassung.FassungVom"] == TODAY
    assert "Version:" not in out and f"Text as of: {TODAY}" in out


async def test_before_the_record_is_not_found_not_did_not_exist(ris):
    out = await server.get_legislation_provision("at", ABGB, "21", date="1960-01-01")
    assert out.startswith("Not found (at)")
    assert "holds no version of this law for 1960-01-01" in out
    assert "does not mean the provision did not exist" in out
    assert "NOR12017711, from 1973-07-01" in out and "Nothing was returned in its place" in out
    assert "Fassung.FassungVom" not in ris.calls[1]   # the second call lists every version


async def test_future_date_in_force_today_is_noted(ris):
    out = await server.get_legislation_provision("at", ABGB, "21", date="2099-01-01")
    assert "NOR40192976" in out and "2099-01-01 is after today" in out and "scheduled" not in out


async def test_future_start_is_scheduled(monkeypatch, ris):
    ris.versions = VERSIONS[:2] + [_hit("NOR40192976", "2018-07-01", "2099-12-31"),
                                   _hit("NOR99999999", "2100-01-01")]
    out = await server.get_legislation_provision("at", ABGB, "21", date="2100-06-01")
    assert "NOR99999999" in out and "scheduled and not yet in force today" in out


async def test_toc_with_date_and_no_provisions_on_that_date(ris):
    ris.versions = [_hit("NOR1", "1992-07-01", label="§ 879")]
    ok = await server.get_legislation_toc("at", ABGB, date="2000-01-01")
    assert "§ 879" in ok and "The provisions RIS held on 2000-01-01" in ok
    assert ris.calls[0]["Fassung.FassungVom"] == "2000-01-01"
    none = await server.get_legislation_toc("at", ABGB, date="1980-01-01")
    assert none.startswith("Not found (at)") and "NOR1, from 1992-07-01" in none


async def test_dated_toc_is_not_served_from_the_undated_cache(ris):
    await server.get_legislation_toc("at", ABGB)
    await server.get_legislation_toc("at", ABGB, date="2000-01-01")
    assert [c["Fassung.FassungVom"] for c in ris.calls] == [TODAY, "2000-01-01"]
