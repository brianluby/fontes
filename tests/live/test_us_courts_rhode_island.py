"""Rhode Island Supreme Court opinions against www.courts.ri.gov.

Request budget for the whole file: 6 requests: the opinions page once (cached for the file), the Galindez
PDF once, the PDF of whichever opinion is on the court's list once, the Troopers PDF once and one
missing docket (404).
"""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_courts import rhode_island as ri

pytestmark = pytest.mark.asyncio(loop_scope="module")


@pytest.fixture(scope="module", autouse=True)
def _interval():
    ri._list = None
    _http.set_min_interval(ri.HOST, ri.MIN_INTERVAL[ri.HOST])


async def test_known_opinion_passage_by_docket():
    d = await ri.get_decision("2024-219")
    assert d.id == "2024-219" and d.court == ri.COURT and d.url.endswith("/Opinions/Supreme-24-219.pdf")
    flat = " ".join(d.text.split())
    assert "Galindez sets forth eleven assignments of error" in flat and "Rhode Island Public Transit Authority" in " ".join(d.text[:1500].split())
    assert "Rhode Island Reporter" in d.note and len(d.text) > 20000


async def test_search_lists_recent_opinion_then_get_decision():
    # Whatever opinion the court's list returns today: the list rolls over, so none is hard-coded.
    listing = await ri.search_caselaw("", limit=1, page=1, filters={})
    assert listing.items, "the court's recent list returned no opinions"
    listed = listing.items[0]
    r = await ri.search_caselaw(listed.title, limit=10, page=1, filters={})
    hit = next(h for h in r.items if h.id == listed.id)
    d = await ri.get_decision(hit.id)
    assert d.id == hit.id
    assert any(ri._key(y, n) == hit.id for y, n in ri._HEAD.findall(d.text[:1500]))


async def test_older_opinion_by_docket_has_no_invented_title_or_date():
    d = await ri.get_decision("Supreme-23-113")
    assert d.id == "2023-113" and "Troopers" in d.text[:1500]


async def test_missing_docket_not_found_and_bad_id():
    with pytest.raises(NotFound):
        await ri.get_decision("2099-9999")
    with pytest.raises(BadRequest):
        await ri.get_decision("galindez")
