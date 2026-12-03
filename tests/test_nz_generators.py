"""The README and COVERAGE generators show New Zealand (keyed, official legislation) while the adapter
itself still answers from Lexifina when no key is set (offline)."""
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import catalogue  # noqa: E402
import readme_tables  # noqa: E402
from world_legal_mcp import registry  # noqa: E402
from world_legal_mcp.jurisdictions import nz  # noqa: E402


@pytest.fixture(autouse=True)
def no_keys(monkeypatch):
    monkeypatch.delenv(nz.ENV, raising=False)
    monkeypatch.delenv("WLM_NZ_OPENLAW_KEY", raising=False)


def _nz_row(rows):
    return [r for r in rows if r.startswith("| `nz` |") or r.startswith("| nz |")]


def test_coverage_table_has_nz_legislation_only():
    (row,) = _nz_row(readme_tables.coverage_rows())
    cells = [c.strip() for c in row.strip("|").split("|")]
    assert "New Zealand" in cells[1]
    assert cells[2] == "—"                      # no case law claimed
    assert "New Zealand Legislation" in cells[3]


def test_sources_table_marks_the_key():
    rows = _nz_row(readme_tables.source_rows())
    assert len(rows) == 1                      # the official source only; OpenLaw NZ is not listed
    assert "New Zealand Legislation" in rows[0] and "your own API key" in rows[0]
    assert "Lexifina" not in rows[0] and "OpenLaw" not in rows[0]


def test_coverage_md_no_longer_says_lexifina_only_for_nz():
    text = catalogue.render()
    assert "| `nz` | New Zealand | Legislation API needs a PCO-issued key" not in text
    assert "## New Zealand (`nz`)" in text
    section = text.split("## New Zealand (`nz`)")[1].split("\n## ")[0]
    assert "New Zealand Legislation (Parliamentary Counsel Office)" in section
    assert "OpenLaw" not in section.split("Not reached")[0]
    assert "Case law: not covered" in section


def test_runtime_is_unchanged():
    readme_tables.coverage_rows()
    catalogue.render()
    j = registry.get("nz")
    assert os.environ.get(nz.ENV) is None
    assert j.via_lexifina and j.lexifina_legislation and "Lexifina" in j.sources[0].name


def test_the_real_environment_is_restored(monkeypatch):
    monkeypatch.setenv(nz.ENV, "real")
    monkeypatch.setenv("WLM_NZ_OPENLAW_KEY", "real2")
    readme_tables.coverage_rows()
    assert os.environ[nz.ENV] == "real" and os.environ["WLM_NZ_OPENLAW_KEY"] == "real2"


def test_coverage_md_detail_row_claims_no_case_law():
    row = [r for r in catalogue.render().splitlines() if r.startswith("| `nz` |") and "| yes |" in r or
           r.startswith("| `nz` |") and "| no |" in r]
    detail = [r for r in row if "|" in r and r.count("|") >= 9]
    assert detail and detail[0].split("|")[3].strip() == "no" and detail[0].split("|")[4].strip() == "yes"
