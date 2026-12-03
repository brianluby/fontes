"""country_pages, coverage_map and languages list New Zealand as keyed official legislation (like France),
with no case law claimed, while the adapter itself still answers from Lexifina when no key is set."""
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import country_pages  # noqa: E402
import coverage_map  # noqa: E402
import languages  # noqa: E402
from world_legal_mcp import registry  # noqa: E402
from world_legal_mcp.jurisdictions import nz  # noqa: E402


@pytest.fixture(autouse=True)
def no_keys(monkeypatch):
    monkeypatch.delenv(nz.ENV, raising=False)
    monkeypatch.delenv("WLM_NZ_OPENLAW_KEY", raising=False)
    registry.discover()


def test_country_page_list_includes_nz():
    codes = [j.code for j in country_pages.listed()]
    assert "nz" in codes
    assert "us-states" in codes and "fr" in codes


def test_nz_page_is_legislation_only_from_the_official_source():
    j = registry.get("nz")
    with country_pages.nz_keyed():
        html = country_pages.page(j)
    assert "legislation for your AI app" in html and "case law" not in html.split("<h2>Sources</h2>")[0]
    assert "New Zealand Legislation" in html
    assert "OpenLaw" not in html.split("What it does not cover")[0]
    assert "Case law: not covered" in html


def test_map_shades_nz_and_counts_it():
    cat, names = coverage_map.scorecard()
    assert names["nz"] == registry.get("nz").name
    assert cat["nz"] in ("covered", "partial")


def test_languages_include_nz():
    assert "nz" in languages.codes_listed()


def test_runtime_is_unchanged_and_env_restored(monkeypatch):
    country_pages.listed()
    coverage_map.scorecard()
    languages.codes_listed()
    j = registry.get("nz")
    assert os.environ.get(nz.ENV) is None and j.via_lexifina and "Lexifina" in j.sources[0].name
    monkeypatch.setenv(nz.ENV, "real")
    coverage_map.scorecard()
    assert os.environ[nz.ENV] == "real"
