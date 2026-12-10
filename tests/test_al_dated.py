"""Dated official text for Albania (`date`), with QBZ mocked."""
import datetime

import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import al

FUT = (datetime.date.today() + datetime.timedelta(days=100)).isoformat()
VERS = [{"id": 10648 + n, "versionNo": n + 1, "validFrom": d, "word": {"url": f"/files/v{n + 1}"}}
        for n, d in enumerate(["2019-07-18", "2020-04-16", "2026-01-28"])]
ACT = {"id": 122686, "title": "KODI PENAL", "number": "7895", "type": "Ligj", "date": "1995-01-27",
       "word": {"url": "/files/orig"}}


@pytest.fixture
def qbz(monkeypatch, request):
    versions = getattr(request, "param", VERS)
    calls = []

    async def fake_json(url, what):
        return dict(ACT) if url.endswith("/acts/122686") else list(versions)

    async def fake_file(url, what):
        calls.append(url)
        return url.encode()

    def fake_paras(data):
        n = data.decode().rsplit("/", 1)[1]
        return [f"Neni 50", f"Heading", f"wording of {n}"]

    monkeypatch.setattr(al, "_json", fake_json)
    monkeypatch.setattr(al, "_file", fake_file)
    monkeypatch.setattr(al, "word_paragraphs", fake_paras)
    monkeypatch.setattr(al, "_act_cache", {})
    monkeypatch.setattr(al, "_text_cache", {})
    monkeypatch.setattr(server, "_cache", {})
    return calls


async def prov(date=None):
    return await server.get_legislation_provision("al", "122686", "Neni 50", **({"date": date} if date else {}))


async def test_proof_dates_and_boundaries(qbz):
    out = await prov("2019-07-18")
    assert "wording of v1" in out and "Text as of: 2019-07-18" in out and "Asked for: 2019-07-18" in out
    assert "a snapshot of the law as at 2019-07-18" in out and "Consolidated version 1 (10648)" in out
    assert "wording of v1" in await prov("2020-04-15")
    assert "wording of v2" in await prov("2020-04-16")
    assert "wording of v3" in await prov("2026-01-28")
    assert "wording of v2" in await prov("2026-01-27")


async def test_before_the_first_version_never_the_original(qbz):
    out = await prov("2019-07-17")
    assert out.startswith("Not found (al)") and "2019-07-18" in out and "Nothing was returned" in out
    assert "wording of orig" not in out and not qbz


async def test_future_date_is_the_latest_not_scheduled(qbz):
    out = await prov(FUT)
    assert "wording of v3" in out and "after today" in out and "scheduled" not in out.lower()


@pytest.mark.parametrize("qbz", [[]], indirect=True)
async def test_act_without_versions(qbz):
    out = await prov("2024-01-01")
    assert out.startswith("Not found (al)") and "only the text as published" in out
    assert "wording of orig" in await prov()


async def test_cache_keeps_versions_and_undated_apart(qbz):
    assert "wording of v3" in await prov()
    assert "wording of v1" in await prov("2019-07-18")
    assert "wording of v3" in await prov()
    assert "Version:" not in await prov()


async def test_toc_and_text_with_date(qbz):
    assert "Consolidated version 2" in await server.get_legislation_toc("al", "122686", date="2020-05-01")
    t = await server.get_legislation_text("al", "122686", date="2020-05-01")
    assert "wording of v2" in t and "konsoliduar nr. 2" in t
