"""Dated official text for Japan (`date`, e-Gov `asof`), with the e-Gov API mocked."""
import json

import pytest

from world_legal_mcp import server
from world_legal_mcp._http import today
from world_legal_mcp.base import BadRequest
from world_legal_mcp.jurisdictions import jp

LAW = "129AC0000000089"
REVS = [  # newest first, as e-Gov lists them
    ("20290623_9", "2029-06-23", "UnEnforced", "scheduled"),
    ("20200401_B", "2020-04-01", "PreviousEnforced", "later one the same day"),
    ("20200401_A", "2020-04-01", "PreviousEnforced", "first one the same day"),
    ("20170602_1", "2017-06-02", "PreviousEnforced", "earlier"),
    ("20260624_5", "2026-06-24", "CurrentEnforced", "current"),
]
TEXT = {r[0]: f"{r[3]}-text" for r in REVS}


def _xml(rid: str) -> bytes:
    _, start, status, label = next(r for r in REVS if r[0] == rid)
    enf = f"<amendment_enforcement_date>{start}</amendment_enforcement_date>" if status != "UnEnforced" \
        else f"<amendment_scheduled_enforcement_date>{start}</amendment_scheduled_enforcement_date>"
    return (f"<r><law_info><law_id>{LAW}</law_id><law_num>n</law_num></law_info>"
            f"<revision_info><law_revision_id>{LAW}_{rid}</law_revision_id><law_title>民法</law_title>{enf}"
            f"<amendment_law_title>{label}</amendment_law_title><repeal_status>None</repeal_status>"
            f"<current_revision_status>{status}</current_revision_status></revision_info>"
            f"<law_full_text><Law><LawBody><LawTitle>民法</LawTitle><MainProvision><Article Num=\"415\">"
            f"<ArticleTitle>第四百十五条</ArticleTitle><Paragraph Num=\"1\"><ParagraphNum/><ParagraphSentence>"
            f"<Sentence>{label}-text</Sentence></ParagraphSentence></Paragraph></Article></MainProvision>"
            f"</LawBody></Law></law_full_text></r>").encode()


class Resp:
    def __init__(self, content=b"", data=None):
        self.content, self._d = content, data
        self.status_code = 200

    def json(self):
        return self._d


class Egov:
    def __init__(self):
        self.calls = []

    async def __call__(self, path, params):
        self.calls.append((path, dict(params)))
        if path.startswith("law_revisions/"):
            return Resp(data={"revisions": [{"law_revision_id": f"{LAW}_{r[0]}", "amendment_enforcement_date": r[1]}
                                            for r in REVS]})
        asof = params.get("asof")
        if asof and asof < "2017-04-01":
            raise BadRequest("e-Gov rejected the request: asof must be 2017-04-01 or later")
        if not asof:
            return Resp(_xml("20260624_5"))
        held = sorted((r for r in REVS if r[1] <= asof and r[2] != "UnEnforced" or r[1] <= asof and asof > today()),
                      key=lambda r: (r[1], r[0]))
        return Resp(_xml(held[-1][0]))


@pytest.fixture
def egov(monkeypatch):
    e = Egov()
    monkeypatch.setattr(jp, "_api", e)
    monkeypatch.setattr(jp, "_cache", {})
    monkeypatch.setattr(server, "_cache", {})
    return e


async def prov(date=None):
    return await server.get_legislation_provision("jp", LAW, "415", **({"date": date} if date else {}))


async def test_proof_dates_pick_different_revisions(egov):
    old = await prov("2018-01-01")
    assert "earlier-text" in old and "in force 2017-06-02 to 2020-03-31" in old
    new = await prov("2020-04-01")
    assert "later one the same day-text" in new and "in force 2020-04-01 to 2026-06-23" in new


async def test_boundary_day_before_and_of_the_change(egov):
    assert "earlier-text" in await prov("2020-03-31")
    assert "text" in await prov("2020-04-01") and "earlier-text" not in await prov("2020-04-01")


async def test_several_revisions_on_one_date_are_said(egov):
    assert "2 revisions take effect on 2020-04-01; e-Gov gives the last of them" in await prov("2020-04-01")
    assert "revisions take effect" not in await prov("2018-01-01")


async def test_before_2017_04_01_is_not_found_not_an_error(egov):
    out = await prov("2010-01-01")
    assert out.startswith("Not found (jp)") and "dated text starts 2017-04-01" in out
    assert "Nothing was returned in its place" in out


async def test_future_date_gives_scheduled_revision_never_in_force(egov):
    out = await prov("2035-01-01")
    assert "scheduled-text" in out and "scheduled and not yet in force today" in out
    assert "Text as of: 2029-06-23" in out and "from 2029-06-23" in out


async def test_future_date_before_the_scheduled_start_is_todays_version(egov):
    out = await prov("2027-01-01")
    assert "current-text" in out and "is after today" in out and "scheduled and not yet" not in out


async def test_toc_and_text_carry_the_version(egov):
    assert "Version:" in await server.get_legislation_toc("jp", LAW, date="2018-01-01")
    assert "in force 2017-06-02" in await server.get_legislation_text("jp", LAW, date="2018-01-01")


async def test_dated_text_never_shares_the_undated_cache(egov):
    await prov("2018-01-01")
    cur = await prov()
    assert "current-text" in cur and "Version:" not in cur
    again = await prov("2018-01-01")
    assert "earlier-text" in again
    assert sum(c[0].startswith("law_data/") for c in egov.calls) == 2   # dated and undated, each once
