"""Live checks against gov.za (about 8 requests).

    uv run pytest tests/live -k "test_za or [za]"
"""
import pytest

from world_legal_mcp import registry, server
from world_legal_mcp.base import BadRequest, NotFound

registry.discover()
J = registry.get("za")
EXPROP = "acts/expropriation-act-13-2024-english-sepedi-24-jan-2025"
QUOTE = "only for non-commercial informational or reference purposes."


async def test_search_finds_expropriation_act_and_quotes_terms():
    out = await server.search_legislation("za", "expropriation")
    assert "Expropriation Act 13 of 2024" in out and EXPROP in out and QUOTE in out


async def test_search_ids_round_trip_to_text():
    r = await J.search_legislation("expropriation", limit=3, page=1, filters={})
    assert r.items and all(h.url.startswith("https://www.gov.za/documents/") for h in r.items)
    t = await J.get_legislation_text(r.items[0].id)
    assert len(t.text) > 2000 and t.title and QUOTE in t.note


async def test_text_of_known_act_is_cleaned():
    t = await J.get_legislation_text(EXPROP)
    assert "Expropriation Act" in t.text and "GOVERNMENT GAZETTE" not in t.text and "ﬁ" not in t.text
    assert t.metadata["Act"] == "13 of 2024" and "not consolidated with later amendments" in t.note


async def test_unknown_id_and_provision_refusal():
    with pytest.raises(NotFound):
        await J.get_legislation_text("acts/this-act-does-not-exist-1-1900")
    with pytest.raises(BadRequest):
        await J.get_legislation_provision(EXPROP, "1")
    out = await server.get_legislation_provision("za", EXPROP, "1")
    assert QUOTE in out
