"""Dated official text for Trinidad and Tobago (`date`), with laws.gov.tt mocked (snapshots by 'as at' label)."""
import datetime
from types import SimpleNamespace

import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import tt

LABELS = {  # doc -> label, newest first as on the page
    "106658": "as at December 31st 2016 2006 Revised Edition",
    "90001": "as at December 31st 2015 *Unofficial Update",
    "56826": "as at December 31st 2009",
    "40001": "as at December 1990 1980 Revised Edition",
    "11826": "as at January 1941",
    "56802": "Original Ordinance/Act",
}
FUT = (datetime.date.today() + datetime.timedelta(days=100)).isoformat()


def page():
    vs = "".join(f'<a class="clear" href="/ttdll-web/revision/download/{d}?type=act">{l}</a>' for d, l in LABELS.items())
    return ('<html><body><div><a href="#showact">Income Tax Act Chap. 75:01</a>'
            f"<p>Year - 1938 Act Number - 5 Commencement Date - 1938-12-22 Classification - Revised Versions</p>{vs}</div></body></html>")


@pytest.fixture
def dll(monkeypatch):
    fetched = []

    async def fake_get(url, *a, **k):
        fetched.append(url)
        if "list?currentid=562" in url:
            return SimpleNamespace(status_code=200, text=page())
        doc = url.split("download/")[1].split("?")[0]
        return SimpleNamespace(status_code=200, content=b"%PDF-" + doc.encode(), text="")

    monkeypatch.setattr(tt._http, "get", fake_get)
    monkeypatch.setattr(tt._http, "pdf_text", lambda b: f"1. This is the text of doc {b[5:].decode()}.\n2. Second.")
    monkeypatch.setattr(tt, "_split", lambda raw: ([], {"1": raw}, raw))
    monkeypatch.setattr(tt, "_laws", {})
    monkeypatch.setattr(server, "_cache", {})
    return fetched


async def prov(date=None):
    return await server.get_legislation_provision("tt", "562", "1", **({"date": date} if date else {}))


async def test_proof_dates_2009_and_2016(dll):
    a = await prov("2010-06-01")
    assert "text of doc 56826" in a and "Text as of: 2009-12-31" in a and "Asked for: 2010-06-01" in a
    assert "a snapshot of the law as at 2009-12-31" in a
    b = await prov("2017-01-01")
    assert "text of doc 106658" in b and "Text as of: 2016-12-31" in b


async def test_boundaries(dll):
    assert "doc 56826" in await prov("2009-12-31")
    assert "doc 40001" in await prov("2009-12-30")
    assert "doc 90001" in await prov("2015-12-31") and "doc 90001" in await prov("2016-12-30")
    assert "doc 106658" in await prov("2016-12-31")


async def test_unofficial_snapshot_says_so(dll):
    assert "Unofficial Update" in await prov("2016-06-01") and "not official text" in await prov("2016-06-01")


async def test_month_only_label_uses_first_of_month_and_warns_about_scans(dll):
    out = await prov("1995-01-01")
    assert "doc 40001" in out and "Text as of: 1990-12-01" in out and "only by month" in out
    assert "scans with machine-read text" in out and "doc 40001" not in await prov("1990-11-30")
    assert "doc 40001" in await prov("1990-12-01")


async def test_before_the_oldest_snapshot_and_the_undated_original(dll):
    out = await prov("1940-12-31")
    assert out.startswith("Not found (tt)") and "1941-01-01" in out and "Nothing was returned" in out
    assert "56802" not in "".join(dll)


async def test_future_date_is_the_newest_snapshot(dll):
    out = await prov(FUT)
    assert "doc 106658" in out and "after today" in out and "scheduled" not in out.lower()


async def test_u_ids_have_no_versions(dll):
    out = await server.get_legislation_provision("tt", "u119113", "1", date="2020-01-01")
    assert out.startswith("Not found (tt)") and "no dated versions" in out and not dll


async def test_cache_keeps_snapshots_apart(dll, monkeypatch):
    async def none():
        return []
    monkeypatch.setattr(tt, "_recent_rows", none)
    assert "doc 106658" in await prov()
    assert "doc 56826" in await prov("2010-01-01")
    assert "doc 106658" in await prov()
    assert "Version:" not in await prov()


async def test_toc_and_text_with_date(dll):
    assert "as at December 31st 2009" in await server.get_legislation_toc("tt", "562", date="2010-01-01")
    assert "doc 56826" in await server.get_legislation_text("tt", "562", date="2010-01-01")


async def test_dated_answer_has_no_version_page_line_only_the_pdf_source(dll):
    out = await prov("2010-06-01")
    assert "Version page:" not in out and "download/56826?type=act" in out
