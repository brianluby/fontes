"""Live checks of US state statutes in Lexifina's record. Needs network, no key."""
import pytest

from world_legal_mcp import server, us_cite


@pytest.mark.parametrize("cite,path", [
    ("Cal. Bus. & Prof. Code § 16600", "california/statutes/bpc/16600.md"),
    ("N.Y. Penal Law § 125.25", "new-york/acts/penal-law/sec-0125-0025.md"),
    ("Tex. Tax Code § 11.13", "texas/acts/tax-code/sec-0011-13.md"),
    ("720 ILCS 5/9-1", "illinois/acts/ilcs-720-5-article-0009/sec-0009-0001.md"),
])
async def test_us_states_citation(cite, path):
    assert [r["path"] for r in await us_cite.rows(*us_cite.parse(cite))] == ["united-states/" + path]


async def test_us_states_provision_and_toc():
    out = await server.get_legislation_provision("us-states", "united-states/california/statutes/bpc", "16600")
    assert "lawful profession" in out and "not the official publisher" in out
    assert "INCOMPLETE" in await server.get_legislation_toc("us-states", "united-states/california/statutes/bpc")
