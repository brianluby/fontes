"""Dated official text for the Netherlands (`date`), with the BWB repository mocked."""
import datetime

import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import nl

BWB = "BWBR0005289"
TODAY = datetime.date.today().isoformat()
FUT = (datetime.date.today() + datetime.timedelta(days=300)).isoformat()
EXPS = [  # label, start, end (inclusive; "9999-12-31" = open)
    ("2002-04-12_0", "2002-04-12", "2002-11-30"),
    ("2025-06-28_0", "2025-06-28", "2025-06-30"),
    ("2025-07-01_0", "2025-07-01", "2025-07-01"),
    ("2025-07-01_1", "2025-07-01", "2025-07-01"),   # two on one day: the higher suffix is the state at day end
    ("2025-07-02_0", "2025-07-02", "2026-01-31"),
    ("2026-03-01_0", "2026-03-01", "9999-12-31"),   # a gap 2026-02-01..2026-02-28 before it
    (f"{FUT}_0", FUT, "9999-12-31"),
]


def manifest() -> bytes:
    es = "".join(f'<expression label="{l}"><metadata><datum_inwerkingtreding>{s}</datum_inwerkingtreding>'
                 f'<einddatum>{e}</einddatum></metadata><manifestation label="xml"><item label="{BWB}_{l}.xml"/>'
                 f'</manifestation></expression>' for l, s, e in EXPS)
    return (f'<work label="{BWB}" _latestItem="2026-03-01_0/xml/{BWB}_2026-03-01_0.xml">'
            f'<metadata><datum_inwerkingtreding>1992-01-01</datum_inwerkingtreding></metadata>{es}</work>').encode()


def toestand(label: str, start: str) -> bytes:
    return (f'<toestand bwb-id="{BWB}" inwerkingtreding="{start}"><wetgeving><wet-besluit><wettekst>'
            f'<artikel label="Artikel 2"><kop><nr>2</nr></kop><al>tekst van {label}</al></artikel>'
            f'</wettekst></wet-besluit></wetgeving></toestand>').encode()


class R:
    def __init__(self, content, status=200):
        self.content, self.status_code = content, status


@pytest.fixture
def repo(monkeypatch):
    calls = []

    async def fake_get(url, **kw):
        calls.append(url)
        if url.endswith("manifest.xml"):
            return R(manifest())
        label = url.rsplit(f"{BWB}_", 1)[1][:-4]
        start = label.split("_")[0]
        return R(toestand(label, start))

    monkeypatch.setattr(nl._http, "get", fake_get)
    monkeypatch.setattr(nl, "_toestand_cache", {})
    monkeypatch.setattr(server, "_cache", {})
    return calls


async def prov(date=None):
    return await server.get_legislation_provision("nl", BWB, "2", **({"date": date} if date else {}))


async def test_boundary_inclusive_end_then_next_start(repo):
    a, b = await prov("2025-06-30"), await prov("2025-07-02")
    assert "tekst van 2025-06-28_0" in a and "in force 2025-06-28 to 2025-06-30" in a
    assert "tekst van 2025-07-02_0" in b and "in force 2025-07-02 to 2026-01-31" in b


async def test_two_versions_on_one_day_take_the_higher_suffix(repo):
    out = await prov("2025-07-01")
    assert "tekst van 2025-07-01_1" in out and "tekst van 2025-07-01_0" not in out


async def test_before_the_first_expression_names_the_first_and_never_returns_text(repo):
    out = await prov("2000-01-01")
    assert out.startswith("Not found (nl)") and "from 2002-04-12" in out and "tekst van" not in out
    assert not any("_2002-04-12_0.xml" in c for c in repo)


async def test_gap_between_versions_is_not_found(repo):
    out = await prov("2026-02-15")
    assert out.startswith("Not found (nl)") and "holds no consolidated version" in out
    assert "from 2026-03-01" in out


async def test_future_date_before_a_scheduled_expression_is_todays_version(repo):
    out = await prov((datetime.date.today() + datetime.timedelta(days=5)).isoformat())
    assert "tekst van 2026-03-01_0" in out and "is after today" in out and "scheduled" not in out


async def test_scheduled_expression_is_marked_not_in_force(repo):
    out = await prov((datetime.date.today() + datetime.timedelta(days=400)).isoformat())
    assert f"tekst van {FUT}_0" in out and "scheduled and not yet in force today" in out


async def test_toc_and_text_carry_the_version(repo):
    assert "Version: 2025-06-28_0" in await server.get_legislation_toc("nl", BWB, date="2025-06-29")
    assert "Version: 2025-06-28_0" in await server.get_legislation_text("nl", BWB, date="2025-06-29")


async def test_undated_is_the_latest_item_without_a_version(repo):
    out = await prov()
    assert "tekst van 2026-03-01_0" in out and "Version:" not in out
