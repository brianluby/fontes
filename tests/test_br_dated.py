"""Dated official text for Brazil (`date`), with normas.leg.br mocked."""
import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import br

URN = "urn:lex:br:federal:lei:2015-03-16;13105"


def ver(frag, start, text, end=None, kind="Original_Version", name="Art. 12."):
    v = {"legislationDate": start, "legislationType": kind, "text": text, "name": name,
         "legislationIdentifier": f"{URN}@{start}!{frag}",
         "@id": f"https://normas.leg.br/?urn={URN}@{start}!{frag}"}
    if end:
        v["temporalCoverage"] = f"{start}/{end}"
    return v


def node(frag, kind, versions, parts=()):
    return {"legislationIdentifier": f"{URN}!{frag}", "legislationType": {"@id": f"x:{kind}"},
            "workExample": versions, "hasPart": list(parts)}


def norm():
    cap = node("art12_cpt", "caput", [
        ver("art12_cpt", "2015-03-16", "deverão obedecer à ordem", end="2016-02-03", name=""),
        ver("art12_cpt", "2016-02-04", "atenderão, preferencialmente, à ordem", name=""),
        ver("art12_cpt", "2023-04-24", "atenderão, preferencialmente, à ordem", kind="Court_Decision_Version", name="")])
    art12 = node("art12", "artigo", [ver("art12", "2015-03-16", "")], [cap])
    art99 = node("art99", "artigo", [ver("art99", "2021-08-27", "Texto novo.", name="Art. 99.")])
    root = node("root", "lei", [], [art12, art99])
    return {"hasPart": root, "headline": "Lei 13.105", "dateModified": "2025-03-13"}


class R:
    status_code = 200

    def __init__(self, d):
        self.d = d

    def json(self):
        return self.d


@pytest.fixture
def normas(monkeypatch):
    data = {"d": norm()}

    async def fake_get(url, **kw):
        return R(data["d"])

    monkeypatch.setattr(br._http, "get", fake_get)
    monkeypatch.setattr(br, "_cache", {})
    monkeypatch.setattr(server, "_cache", {})
    return data


async def prov(date=None, art="Art. 12"):
    return await server.get_legislation_provision("br", URN, art, **({"date": date} if date else {}))


async def test_last_day_of_the_old_text_and_first_day_of_the_new(normas):
    old = await prov("2016-02-03")
    assert "deverão obedecer" in old and "in force 2015-03-16 to 2016-02-03" in old
    new = await prov("2016-02-04")
    assert "atenderão" in new and "in force from 2016-02-04, still current" in new


async def test_court_annotation_is_not_a_version(normas):
    out = await prov("2023-04-24")
    assert "in force from 2016-02-04" in out and "2023-04-24, still" not in out


async def test_article_not_yet_in_the_law_is_not_found(normas):
    out = await prov("2020-01-01", "Art. 99")
    assert out.startswith("Not found (br)") and "from 2021-08-27" in out
    assert "Texto novo" in await prov("2021-08-27", "Art. 99")


async def test_before_the_law_is_not_found(normas):
    out = await prov("2015-03-15")
    assert out.startswith("Not found (br)") and "from 2015-03-16" in out


async def test_toc_leaves_out_later_articles(normas):
    out = await server.get_legislation_toc("br", URN, date="2016-02-03")
    assert "Art. 12" in out and "Art. 99" not in out and "in force 2015-03-16 to 2016-02-03" in out


async def test_future_date_gets_todays_version_with_a_note(normas):
    out = await prov("2099-01-01")
    assert "atenderão" in out and "is after today" in out


async def test_flat_norm_has_no_dated_text(normas):
    normas["d"] = {"sameAs": ["http://legis.senado.leg.br/legislacao/DetalhaSigen.action?id=1"]}
    out = await server.get_legislation_provision("br", "urn:lex:br:federal:decreto.lei:1940-12-07;2848",
                                                 "Art. 121", date="2000-01-01")
    assert out.startswith("Not found (br)") and "no version history" in out


async def test_undated_is_unchanged(normas):
    out = await prov()
    assert "atenderão" in out and "Version:" not in out and "Asked for" not in out


async def test_text_as_of_is_the_version_start_when_dated(normas):
    out = await prov("2015-03-16")
    assert "Text as of: 2015-03-16" in out and "2025-03-13" not in out
    txt = await server.get_legislation_text("br", URN, date="2016-02-04")
    assert "Text as of: 2016-02-04" in txt
    assert "Text as of: 2025-03-13" in await prov()
