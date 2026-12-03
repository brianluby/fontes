"""README table rows follow the adapters: overrides keyed by source index must not drift (offline)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import readme_tables  # noqa: E402
from world_legal_mcp import registry  # noqa: E402


def _row(rows, code, needle):
    hits = [r for r in rows if r.startswith(f"| {code} |") and needle in r]
    assert len(hits) == 1, (code, needle, hits)
    return hits[0]


def test_ch_overrides_match_sources():
    ch = registry.get("ch")
    assert "entscheidsuche" in ch.sources[1].name and "Fedlex" in ch.sources[2].name
    rows = readme_tables.source_rows()
    es = _row(rows, "ch", "entscheidsuche.ch, Federal Supreme Court")
    assert "UNOFFICIAL" in es and "bot check" in es and "fedlex" not in es.lower()
    fx = _row(rows, "ch", "Fedlex (fedlex.data.admin.ch SPARQL")
    assert "filestore" in fx and "entscheidsuche" not in fx.lower()


def test_ch_coverage_mentions_unofficial_fallback():
    row = _row(readme_tables.coverage_rows(), "`ch`", "Federal Supreme Court (bger.ch)")
    assert "entscheidsuche.ch" in row and "unofficial" in row


def test_tr_gib_is_on_and_its_source_row_records_robots_as_information():
    row = _row(readme_tables.coverage_rows(), "`tr`", "Bedesten")
    assert row.count("Bedesten, Constitutional Court") == 1 and "OFF" not in row and "{off}" not in row
    gib = _row(readme_tables.source_rows(), "tr", "gib.gov.tr")
    assert "robots.txt disallows automated access" in gib and "information" in gib
    assert "maintainer decided" not in gib and "legal review" not in gib
    assert "Allow: /'" not in gib and "WLM_PERMITTED" not in gib


def test_massachusetts_oregon_states():
    by = {s["slug"]: s for s in readme_tables.us_state_status()}
    ma, orr = by["massachusetts"], by["oregon"]
    assert "unofficial" in ma["law"] and "no word search" in ma["law"]
    assert "unofficial" in orr["law"] and "no word search" in orr["law"]
    for slug in ("massachusetts", "delaware", "pennsylvania"):
        assert by[slug]["cite"].startswith("Partly (needs the"), slug
    assert "c. 266" in by["massachusetts"]["cite"]


US_NETWORK_LIMIT = "may not answer from outside the United States"


def test_us_network_limit_is_in_both_tables_for_il_mi_ne_ma():
    by = {s["slug"]: s for s in readme_tables.us_state_status()}
    src = " ".join(readme_tables.source_rows())
    for slug, needle in (("illinois", "Illinois Compiled Statutes"), ("michigan", "Michigan Compiled Laws"),
                         ("nebraska", "Nebraska Revised Statutes"), ("massachusetts", "Massachusetts General Laws")):
        assert US_NETWORK_LIMIT in by[slug]["law"], slug
        row = _row(readme_tables.source_rows(), "us-states", needle)
        assert US_NETWORK_LIMIT in row, slug
    assert src.count(US_NETWORK_LIMIT) == 4
