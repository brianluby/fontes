"""Dated official text for New Zealand (`date`), with the PCO API mocked through nz._get."""
import datetime

import pytest

from world_legal_mcp import server
from world_legal_mcp.base import NotFound
from world_legal_mcp.jurisdictions import nz

WID = "act_public_1961_43"
BASE = "https://www.legislation.govt.nz/act/public/1961/43/en/"
FUTURE = (datetime.date.today() + datetime.timedelta(days=400)).isoformat()
# version suffix -> as-at in the XML (None = the as-enacted text, which has none), section 322 wording
VERS = {"2026-09-23": ("2026-09-23", "latest wording"), "2010-06-01": ("2010-06-01", "in chambers"),
        "2009-12-08B": ("2009-12-08", "second same-day wording"),
        "2009-12-08": ("2009-12-08", "when sitting in court or in Chambers"),
        "2007-09-03": ("2007-09-03", "wording of 2007"), "1961-11-01": (None, "as enacted")}


def rec(suffix):
    path = "latest" if suffix == "2026-09-23" else suffix
    return {"work_id": WID, "version_id": f"{WID}_en_{suffix}", "title": "Crimes Act 1961",
            "formats": [{"type": "xml", "url": f"{BASE}{path}.xml"}, {"type": "html", "url": f"{BASE}{path}/"}]}


def xml(at, text):
    a = f' date.as.at="{at}"' if at else ""
    return (f'<?xml version="1.0"?><act{a}><cover><title>Crimes Act 1961</title></cover><body>'
            f'<prov><label>322</label><heading>Heading</heading><prov.body><subprov><para><text>{text}</text></para>'
            '</subprov></prov.body></prov></body></act>')


class Resp:
    def __init__(self, body, ctype="application/json"):
        self.body, self.headers, self.status_code = body, {"content-type": ctype}, 200
        self.content = body.encode() if isinstance(body, str) else b""

    def json(self):
        return self.body


@pytest.fixture
def pco(monkeypatch):
    seen = []

    async def fake_get(url, params=None):
        seen.append((url, params))
        if url.endswith(f"/v0/works/{WID}/versions/"):
            page, per = params.get("page", 1), params.get("per_page", 20)
            res = [rec(s) for s in VERS]
            return Resp({"total": len(res), "results": res[(page - 1) * per:page * per]})
        for s, (at, text) in VERS.items():
            if url == rec(s)["formats"][0]["url"]:
                return Resp(xml(at, text), "application/xml")
        raise AssertionError(url)

    monkeypatch.setenv(nz.ENV, "dummy-nz-key-0123456789")
    monkeypatch.setattr(nz, "_get", fake_get)
    monkeypatch.setattr(nz, "_docs", {})
    monkeypatch.setattr(server, "_cache", {})
    return seen


async def prov(date=None, prov_="322"):
    return await server.get_legislation_provision("nz", WID, prov_, **({"date": date} if date else {}))


async def test_proof_dates(pco):
    out = await prov("2010-06-01")
    assert "in chambers" in out and "Chambers" not in out
    assert "Text as of: 2010-06-01" in out and "Asked for: 2010-06-01" in out
    assert "in force 2010-06-01 to 2026-09-22" in out


async def test_same_day_letter_version_is_newer_and_ends_before_next(pco):
    out = await prov("2009-12-08")
    assert "second same-day wording" in out and "2009-12-08 to 2010-05-31" in out


async def test_boundary_days(pco):
    assert "wording of 2007" in await prov("2009-12-07")
    assert "in chambers" in await prov("2010-06-01")
    assert "second same-day" in await prov("2010-05-31")


async def test_gap_after_enacted_text_is_not_found(pco):
    for d in ("1999-01-01", "1961-11-01"):
        out = await prov(d)
        assert out.startswith("Not found (nz)") and "2007-09-03" in out and "as enacted" not in out.split("Nothing")[0]


async def test_before_the_records(pco):
    out = await prov("1950-01-01")
    assert out.startswith("Not found (nz)") and "1961-11-01" in out and "Nothing was returned" in out


async def test_future_date_is_todays_text(pco):
    out = await prov(FUTURE)
    assert "latest wording" in out and "after today" in out and "scheduled" not in out.lower()
    assert "Text as of: 2026-09-23" in out


async def test_toc_and_text_with_date(pco):
    assert "Version:" in await server.get_legislation_toc("nz", WID, date="2010-06-01")
    t = await server.get_legislation_text("nz", WID, date="2010-06-01")
    assert "in chambers" in t and "Text as of: 2010-06-01" in t


async def test_cache_keeps_dated_and_undated_apart(pco):
    assert "latest wording" in await prov()
    assert "in chambers" in await prov("2010-06-01")
    assert "latest wording" in await prov()


async def test_paging_over_one_page(pco, monkeypatch):
    real = nz._api

    async def small(path, params=None):
        return await real(path, {**(params or {}), "per_page": 2})

    monkeypatch.setattr(nz, "_api", small)
    assert "wording of 2007" in await prov("2008-01-01")
    assert sum(1 for u, p in pco if u.endswith("/versions/")) >= 3


async def test_nulldate_regulation_is_undated(pco, monkeypatch):
    monkeypatch.setattr(nz, "_docs", {})
    monkeypatch.setitem(VERS, "2026-09-23", ("nulldate", "reg text"))
    out = await prov("2027-01-01")
    assert out.startswith("Not found (nz)") and "reg text" not in out


async def test_undated_call_does_not_page_versions(pco):
    await prov()
    assert not [p for u, p in pco if p and "page" in p]
