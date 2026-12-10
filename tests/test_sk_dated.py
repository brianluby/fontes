"""Dated official text for Slovakia (`date`), with Slov-Lex mocked. Only exact version start dates
resolve on the static mirror, so the tests also check that the right page is the one fetched."""
import datetime

import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import sk

FUT = (datetime.date.today() + datetime.timedelta(days=100)).isoformat()
FUT_END = (datetime.date.today() + datetime.timedelta(days=300)).isoformat()
ROWS = [  # start, last day (inclusive)
    ("1964-04-01", "2000-07-31"),
    ("2000-08-01", "2001-08-31"),
    ("2001-09-01", "2026-07-30"),
    ("2026-07-31", FUT),
    ((datetime.date.fromisoformat(FUT) + datetime.timedelta(days=1)).isoformat(), FUT_END),   # announced, not served
]
CUR = "2026-07-31"


def iri(start):
    return "/SK/ZZ/1964/40/" + start.replace("-", "")


def page(start):
    rows = '<tr class="effectivenessHistoryItem" data-iri="/SK/ZZ/1964/40/vyhlasene_znenie"></tr>' + "".join(
        f'<tr class="effectivenessHistoryItem" data-iri="{iri(s)}" data-ucinnostod="{s}" data-ucinnostdo="{e}"></tr>'
        for s, e in ROWS)
    return (f'<html><body><table>{rows}</table><div id="predpis"><div class="paragraf Skupina" id="paragraf-5">'
            f'<div class="Oznacenie">§ 5</div><div class="text">znenie od {start}</div></div></div></body></html>')


class R:
    def __init__(self, text):
        self.content, self.status_code = text.encode(), 200


@pytest.fixture
def slovlex(monkeypatch):
    fetched = []

    async def fake_json(url, what, **kw):
        return {"docs": [{"iri": iri(CUR), "cislo": "40/1964 Zb.", "nazov": "Občiansky zákonník"}]}

    async def fake_get(url, what, **kw):
        fetched.append(url)
        d = url.rsplit("/", 1)[1][:8]
        return R(page(f"{d[:4]}-{d[4:6]}-{d[6:]}"))

    monkeypatch.setattr(sk, "_json", fake_json)
    monkeypatch.setattr(sk, "_get", fake_get)
    monkeypatch.setattr(sk, "_laws", {})
    monkeypatch.setattr(server, "_cache", {})
    return fetched


async def prov(date=None):
    return await server.get_legislation_provision("sk", "40/1964 Zb.", "§ 5", **({"date": date} if date else {}))


async def test_picks_the_version_by_its_start_date_and_fetches_that_exact_page(slovlex):
    out = await prov("2000-08-01")
    assert "znenie od 2000-08-01" in out and "in force 2000-08-01 to 2001-08-31" in out
    assert "https://static.slov-lex.sk/static/SK/ZZ/1964/40/20000801.html" in slovlex   # a start date, never the asked date
    mid = await prov("2010-05-05")
    assert "znenie od 2001-09-01" in mid
    assert "https://static.slov-lex.sk/static/SK/ZZ/1964/40/20100505.html" not in slovlex


async def test_boundary_last_day_and_next_start(slovlex):
    assert "znenie od 2001-09-01" in await prov("2026-07-30")
    assert "znenie od 2026-07-31" in await prov("2026-07-31")


async def test_current_version_needs_no_second_page(slovlex):
    await prov("2026-07-31")
    assert len(slovlex) == 1


async def test_before_the_first_dated_version_is_not_found(slovlex):
    out = await prov("1960-01-01")
    assert out.startswith("Not found (sk)") and "from 1964-04-01" in out and "znenie" not in out


async def test_future_version_in_the_list_is_not_served(slovlex):
    start = ROWS[-1][0]
    out = await prov(start)
    assert out.startswith("Not found (sk)") and f"a version starting {start} is announced but not served" in out
    assert "from 2026-07-31" in out
    assert not any(start.replace("-", "") in u for u in slovlex)


async def test_future_date_inside_the_current_version_is_marked_after_today(slovlex):
    out = await prov((datetime.date.today() + datetime.timedelta(days=10)).isoformat())
    assert "znenie od 2026-07-31" in out and "is after today" in out


async def test_toc_text_and_undated(slovlex):
    assert "Version:" in await server.get_legislation_toc("sk", "40/1964 Zb.", date="2000-08-01")
    assert "in force 2000-08-01" in await server.get_legislation_text("sk", "40/1964 Zb.", date="2000-08-01")
    cur = await prov()
    assert "znenie od 2026-07-31" in cur and "Version:" not in cur


async def test_version_in_the_id_and_a_date_together_are_refused(slovlex):
    out = await server.get_legislation_provision("sk", "/SK/ZZ/1964/40/20000801", "§ 5", date="2001-01-01")
    assert out.startswith("Bad request")
