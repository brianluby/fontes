"""Dated official text for Australia (`date`), with the Federal Register API mocked.

The register ids other than C2025C00129 are made up for these tests.
"""
import io
import re
import zipfile

import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import au
from world_legal_mcp.models import LawText, Version

TID = "C2013A00020"


def _epub(s34: str) -> bytes:
    ncx = ('<?xml version="1.0"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/"><navMap>'
           '<navPoint><navLabel><text>34 Residence requirements</text></navLabel>'
           '<content src="ch.xhtml#s34"/></navPoint></navMap></ncx>')
    page = f'<html><body><p id="s34" class="ActHead5">34 Residence requirements</p><p>{s34}</p></body></html>'
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("OEBPS/toc.ncx", ncx)
        z.writestr("OEBPS/ch.xhtml", page)
    return b.getvalue()


def _row(n, start, end, rid, **kw):
    return {"compilationNumber": n, "start": f"{start}T00:00:00", "end": f"{end}T00:00:00" if end else None,
            "registerId": rid, "isLatest": end is None, "retrospectiveStart": None, **kw}


ROWS = [
    _row(0, "2013-03-28", "2013-07-01", "TESTRID0"),
    _row(22, "2025-02-21", "2025-11-01", "C2025C00129"),
    _row(23, "2025-11-01", None, "TESTRID23"),
]


class Fake:
    """Stands in for au.get: routes by URL and records every request."""

    def __init__(self, rows=ROWS, page=100, rect=0):
        self.rows, self.page, self.rect, self.calls = rows, page, rect, []

    async def __call__(self, url, params=None, headers=None):
        self.calls.append((url, dict(params or {})))
        return self._answer(url, params or {})

    def _answer(self, url, params):
        def ok(obj):
            return type("R", (), {"status_code": 200, "text": "", "content": b"", "json": lambda s: obj})()
        if url.endswith("/versions"):
            ordered = sorted(self.rows, key=lambda r: r["start"], reverse=True)
            skip = int(params.get("$skip", 0))
            return ok({"@odata.count": len(ordered), "value": ordered[skip:skip + self.page]})
        if url.endswith("/documents"):
            return ok({"value": [{"rectificationVersionNumber": self.rect}]})
        if "/documents/find(registerId=" in url:
            assert f"rectificationVersionNumber={self.rect})" in url
            rid = re.search(r"registerId='([^']+)'", url)[1]
            body = _epub(f"Text of s 34 in {rid}.")
            return type("R", (), {"status_code": 200, "text": "", "content": body})()
        if "asatspecification='Latest'" in url and "documents" in url:
            return type("R", (), {"status_code": 200, "text": "", "content": _epub("Latest text of s 34.")})()
        if "versions/find" in url:
            return ok({"start": "2025-11-01T00:00:00", "compilationNumber": 23, "registerId": "TESTRID23"})
        if "/titles('" in url:
            return ok({"id": TID, "name": "National Disability Insurance Scheme Act 2013",
                       "collection": "Act", "status": "InForce"})
        raise AssertionError(url)


@pytest.fixture
def fake(monkeypatch):
    f = Fake()
    monkeypatch.setattr(au, "get", f)
    monkeypatch.setattr(au, "_DOCS", {})
    monkeypatch.setattr(server, "_cache", {})
    monkeypatch.setattr(au.Australia, "min_interval", {})
    return f


async def test_dated_provision_is_the_compilation_in_force(fake):
    out = await server.get_legislation_provision("au", TID, "s 34", date="2025-06-01")
    assert "Version: Compilation No. 22 (C2025C00129), in force 2025-02-21 to 2025-10-31" in out
    assert "(dates of the whole law's version; this provision may not have changed)" in out
    assert "- Asked for: 2025-06-01" in out
    assert "- Version page: https://www.legislation.gov.au/C2013A00020/2025-02-21/text" in out
    assert "- Text as of: 2025-02-21" in out
    assert "Text of s 34 in C2025C00129." in out
    assert any("registerId='C2025C00129'" in u for u, _ in fake.calls)


async def test_the_last_day_is_inclusive_and_the_next_version_starts_the_day_after(fake):
    last = await server.get_legislation_provision("au", TID, "s 34", date="2025-10-31")
    nxt = await server.get_legislation_provision("au", TID, "s 34", date="2025-11-01")
    assert "Compilation No. 22 (C2025C00129), in force 2025-02-21 to 2025-10-31" in last
    assert "Compilation No. 23 (TESTRID23), in force from 2025-11-01, still current" in nxt


async def test_toc_and_text_take_the_date(fake):
    toc = await server.get_legislation_toc("au", TID, date="2013-04-01")
    assert "Version: Compilation No. 0 (TESTRID0), in force 2013-03-28 to 2013-06-30" in toc
    assert "(dates of the whole law's version" not in toc
    text = await server.get_legislation_text("au", TID, date="2013-04-01")
    assert "Text of s 34 in TESTRID0." in text and "Asked for: 2013-04-01" in text


async def test_before_the_first_compilation_is_not_found_and_names_the_nearest(fake):
    out = await server.get_legislation_provision("au", TID, "s 34", date="2013-01-01")
    assert out.startswith("Not found (au): The source holds no version of this law for 2013-01-01")
    assert "Compilation No. 0, from 2013-03-28" in out
    assert "Text of s 34" not in out
    assert not any("documents" in u for u, _ in fake.calls)


async def test_a_gap_is_not_found(fake):
    out = await server.get_legislation_provision("au", TID, "s 34", date="2014-01-01")
    assert out.startswith("Not found (au)") and "a gap" in out
    assert "Compilation No. 22, from 2025-02-21" in out


async def test_a_repealed_row_with_no_text_says_repealed_not_uncompiled(fake):
    fake.rows = ROWS[:2] + [_row(None, "2017-04-01", None, None, status="Repealed")]
    out = await server.get_legislation_provision("au", TID, "s 34", date="2020-01-01")
    assert out.startswith("Not found (au)") and "not compiled yet" not in out
    assert "repealed from 2017-04-01, so it holds no text for that date" in out
    assert "Compilation No. 0, from 2013-03-28" in out


async def test_a_future_version_with_no_text_is_not_found_and_names_the_latest_with_text(fake):
    fake.rows = ROWS[:2] + [_row(23, "2025-11-01", "2098-01-01", "TESTRID23"),
                            _row(24, "2098-01-01", None, None)]
    out = await server.get_legislation_provision("au", TID, "s 34", date="2099-06-01")
    assert out.startswith("Not found (au)") and "not compiled yet" in out
    assert "Compilation No. 24 is listed from 2098-01-01" in out
    assert "Compilation No. 23, from 2025-11-01" in out
    assert "Text of s 34" not in out


async def test_a_compiled_version_that_has_not_started_is_scheduled(fake):
    fake.rows = ROWS[:2] + [_row(23, "2025-11-01", "2098-01-01", "TESTRID23"),
                            _row(24, "2098-01-01", None, "TESTRID24")]
    out = await server.get_legislation_provision("au", TID, "s 34", date="2099-06-01")
    assert "Compilation No. 24 (TESTRID24), in force from 2098-01-01, still current" in out
    assert "This version is scheduled and not yet in force today (" in out


async def test_a_future_date_in_the_current_version_says_it_may_change(fake):
    out = await server.get_legislation_provision("au", TID, "s 34", date="2099-06-01")
    assert "Compilation No. 23 (TESTRID23)" in out
    assert "is after today" in out and "scheduled" not in out


async def test_rectified_compilation_uses_the_highest_rectification_and_says_so(fake):
    fake.rect = 1
    out = await server.get_legislation_provision("au", TID, "s 34", date="2025-06-01")
    assert "rectified (rectification 1)" in out


async def test_retrospective_start_is_noted(fake):
    fake.rows = [_row(22, "2025-02-21", None, "C2025C00129", retrospectiveStart="2025-01-01T00:00:00")]
    out = await server.get_legislation_provision("au", TID, "s 34", date="2025-06-01")
    assert "retrospective start of 2025-01-01" in out


async def test_versions_are_paged_when_the_api_caps_top(fake):
    fake.page = 1
    out = await server.get_legislation_provision("au", TID, "s 34", date="2013-04-01")
    assert "Compilation No. 0" in out
    skips = [p["$skip"] for u, p in fake.calls if u.endswith("/versions")]
    assert skips == ["0", "1", "2"]


async def test_parsed_text_is_cached_by_register_id(fake):
    await server.get_legislation_provision("au", TID, "s 34", date="2025-06-01")
    await server.get_legislation_provision("au", TID, "s 34", date="2025-07-01")
    assert sum("documents/find" in u for u, _ in fake.calls) == 1


async def test_unsupported_jurisdiction_says_so_and_points_to_get_law_on_date():
    out = await server.get_legislation_provision("it", "x", "2", date="2020-01-01")
    assert out == ("Bad request (it): Italy gives only the current text from its official source. "
                   "For a past date use get_law_on_date (Lexifina's record, not the official publisher).")
    assert (await server.get_legislation_toc("it", "x", date="2020-01-01")).startswith(
        "Bad request (it): Italy gives only")
    assert (await server.get_legislation_text("it", "x", date="2020-01-01")).startswith(
        "Bad request (it): Italy gives only")


async def test_a_bad_date_is_rejected_before_any_request(fake):
    out = await server.get_legislation_provision("au", TID, "s 34", date="01/06/2025")
    assert out.startswith("Bad request: `date` must be YYYY-MM-DD") and not fake.calls


async def test_cache_key_includes_the_date(monkeypatch):
    seen = []

    async def fake_text(self, id, *, date=None):
        seen.append(date)
        return LawText(id=id, title="T", text=f"text {date}", url="u", as_of=date or "",
                       version=Version(id="v" + str(date), start=date or "2000-01-01") if date else None)
    monkeypatch.setattr(au.Australia, "get_legislation_text", fake_text)
    monkeypatch.setattr(server, "_cache", {})
    a = await server.get_legislation_text("au", TID, date="2020-01-01")
    b = await server.get_legislation_text("au", TID, date="2021-01-01")
    a2 = await server.get_legislation_text("au", TID, date="2020-01-01")
    undated = await server.get_legislation_text("au", TID)
    today = await server.get_legislation_text("au", TID, date="today")
    assert seen == ["2020-01-01", "2021-01-01", None]   # a2 cached; "today" is the undated key
    assert a == a2 and a != b and "Version:" not in undated and undated == today


async def test_undated_call_is_unchanged(fake):
    out = await server.get_legislation_provision("au", TID, "s 34")
    assert out.startswith("# National Disability Insurance Scheme Act 2013: s 34\n")
    assert "- Text as of: 2025-11-01\n- Source: https://www.legislation.gov.au/C2013A00020/latest/text\n\n" in out
    assert "Version" not in out and "Asked for" not in out
    assert not any("/versions" in u and "$filter" in p for u, p in fake.calls)
    toc = await server.get_legislation_toc("au", TID)
    assert "Version" not in toc and "- Source: https://www.legislation.gov.au/C2013A00020/latest/text" in toc


async def test_list_jurisdictions_shows_past_dates_for_au_only():
    out = await server.list_jurisdictions("au")
    assert "- Past dates: get_legislation_provision, get_legislation_text and get_legislation_toc take `date` (" in out
    assert "Past dates" not in await server.list_jurisdictions("it")


def test_date_is_accepted_on_exactly_the_three_tools():
    tools = {t.name: t for t in server.mcp._tool_manager.list_tools()}
    has = {n for n, t in tools.items() if "date" in t.parameters["properties"]}
    assert has == {"get_legislation_toc", "get_legislation_provision", "get_legislation_text", "get_law_on_date"}


async def test_a_version_without_a_compilation_number_shows_its_register_id(fake):
    fake.rows = [_row(None, "2012-07-03", "2017-03-01", "TESTRID9")]
    out = await server.get_legislation_provision("au", TID, "s 34", date="2013-01-01")
    assert "- Version: TESTRID9, in force 2012-07-03 to 2017-02-28" in out
