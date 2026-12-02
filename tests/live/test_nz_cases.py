"""New Zealand case law from OpenLaw NZ against the real API. Needs your own key (WLM_NZ_OPENLAW_KEY).
At most 6 requests in total, 2 s apart (a decision is 2 requests)."""
import os

import pytest

from world_legal_mcp import _http, nz_cases as N
from world_legal_mcp.base import NotFound

pytestmark = pytest.mark.skipif(not os.environ.get(N.ENV), reason=f"needs {N.ENV}")


@pytest.fixture(autouse=True)
def _throttle():
    _http.set_min_interval(N.HOST, 2.0)


async def test_acc_decision_by_citation():        # 2 requests
    d = await N.get("[2019] NZACC 101")
    assert d.id == "nzol:2019NZACC101" and d.metadata["Neutral citation"] == "[2019] NZACC 101"
    assert len(d.text) > 500 and "Unofficial" in d.note and "Clean Slate" in d.note


async def test_missing_citation():                # 1 request
    with pytest.raises(NotFound):
        await N.get("[1900] NZSC 1")


async def test_section_48_and_48_1_are_separate():   # 2 requests
    a = await N.search("Care of Children Act 2004 s 48", limit=5, page=1)
    b = await N.search("Care of Children Act 2004 s 48(1)", limit=5, page=1)
    assert a.items and all(h.id.startswith("nzol:") for h in a.items)
    dated = [h.date for h in a.items if h.date]
    assert dated == sorted(dated, reverse=True)
    assert "section '48(1)'" in b.note and "section '48'" in a.note
    assert {h.id for h in a.items} != {h.id for h in b.items} or b.total != a.total
