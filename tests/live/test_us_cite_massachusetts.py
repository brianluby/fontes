"""Massachusetts citations against Lexifina's record (no key; Lexifina allows 1 call per second, which lexifina.py sets
for the host on import). One request. Seen by the builder on 2026-12-03 (output in the f-lane scratch folder):
C.rows(*C.parse("M.G.L. c. 266, § 30")) gave one row, path united-states/massachusetts/acts/gl-chapter-0266/sec-0030.md,
heading "Section 30: Larceny; general provisions and penalties". The runner records whether it still does."""
import pytest

from world_legal_mcp import lexifina, us_cite as C

pytestmark = pytest.mark.skipif(not lexifina.enabled(), reason="needs Lexifina (WLM_LEXIFINA is 0)")


async def test_mgl_266_30_is_the_record_section_30_or_nothing_never_another_section():
    got = await C.rows(*C.parse("M.G.L. c. 266, § 30"))
    print("LIVE M.G.L. c. 266, s. 30 ->", got)
    assert got == [] or (len(got) == 1 and C.has_number(got[0]["heading"], "30")
                         and got[0]["path"] == "united-states/massachusetts/acts/gl-chapter-0266/sec-0030.md")
