"""Live smoke tests against Riigi Teataja. Needs network."""
from world_legal_mcp import server
from world_legal_mcp.base import SourceError
from world_legal_mcp.jurisdictions import ee

VOS = "120062026018"  # Võlaõigusseadus, wording valid 2026-09-01..2026-12-31


async def test_ee_search_full_text_links_translation():
    out = await server.search_legislation("ee", "üürileping", limit=10,
                                          filters={"in_text": "true"})
    assert "Estonia (ee) legislation" in out and "riigiteataja.ee/akt/" in out
    # title hits come first; full-text hits after them carry the matching § as snippet
    assert "\n> § " in out and "English translation: https://www.riigiteataja.ee/" in out


async def test_ee_superscript_provision_variants():
    for label in ("§ 11¹", "11^1", "11.1", "para11b1"):
        out = await server.get_legislation_provision("ee", VOS, label)
        assert ": § 11¹" in out


async def test_ee_repealed_section_and_url_id():
    out = await server.get_legislation_provision("ee", f"https://www.riigiteataja.ee/akt/{VOS}", "34")
    assert "Kehtetu" in out and "RT I, 31.12.2013, 1" in out


async def test_ee_robots_listed_act_is_not_refused_for_robots():
    # robots.txt is information only now; a robots.txt-listed act is fetched like any other (it may still fail for
    # another reason, such as the Cloudflare wall, but never with a robots.txt refusal)
    try:
        await ee._law("13310465")
    except SourceError as e:
        assert "robots.txt" not in str(e)
