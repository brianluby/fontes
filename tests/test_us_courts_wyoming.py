"""Wyoming Supreme Court adapter, offline: the listing fixture is seven rows copied from the court's list endpoint."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import wyoming as wy

LIST = (Path(__file__).parent / "fixtures" / "us_wy_opinions.json").read_bytes()


FIX = Path(__file__).parent / "fixtures"
MUNOZ = (FIX / "us_wy_munoz.txt").read_text()
PDF_HOST = "https://stwjbopinions.blob.core.usgovcloudapi.net/wsc-opinions/"


class _R:
    def __init__(self, content=b"", status=200):
        self.content, self.status_code = content, status


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    wy._list = None
    calls = []
    # the PDF body is a stand-in; pdf_text is patched to map it to a saved text fixture
    texts = {"Munoz": MUNOZ, "Holliday": "IN THE SUPREME COURT, STATE OF WYOMING\nSee 2024 WY 139 cited below.\n[¶1] Other.",
             "Pronghorn": "IN THE SUPREME COURT, STATE OF WYOMING\n2026 WY 999\nOther.", "Ware": ""}

    async def get(url, **kw):
        calls.append(url)
        if url.startswith(PDF_HOST):
            if "Missing" in url:
                return _R(b"", 404)
            assert kw.get("max_bytes", 0) <= 5 * 2**20
            return _R(next(t for k, t in texts.items() if k in url).encode())
        assert url.startswith("https://opinions.courts.state.wy.us/Home/GetOpinions?"), url
        return _R(LIST)

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: b.decode())
    yield calls
    wy._list = None


def test_source_and_interval():
    assert wy.MIN_INTERVAL["opinions.courts.state.wy.us"] >= 1
    assert wy.MIN_INTERVAL["stwjbopinions.blob.core.usgovcloudapi.net"] >= 1
    assert "stwjbopinions.blob.core.usgovcloudapi.net" in wy.HOSTS
    s = wy.SOURCE
    assert s.official is False and s.auth == "none" and s.covers == ("caselaw",)
    assert "no robots.txt" in s.rate_limit and "No terms" in s.warning
    assert "robots.txt" in s.warning and "No terms" in s.warning and "not cached" in s.warning
    assert "NOT returned" not in s.warning


async def test_get_decision_returns_pdf_text_from_the_opinion_start(_fake):
    d = await wy.get_decision("2026 WY 112")
    assert d.id == "2026-WY-112" and d.court == wy.COURT and d.date == "2026-10-15"
    assert d.case_number == "S-24-0216, S-25-0188"
    assert d.text.startswith("IN THE SUPREME COURT, STATE OF WYOMING\n2026 WY 112")
    assert "[¶1] A jury found Johnny Angel Munoz" in d.text
    assert d.url.startswith(PDF_HOST) and " " not in d.url and d.metadata["Citation"] == "2026 WY 112"
    assert _fake[-1] == d.url and len(_fake) == 2     # one list read, one PDF read
    await wy.get_decision("2026-wy-0112")
    assert len(_fake) == 3                             # list kept, the PDF is read again, never cached


async def test_header_must_match_the_requested_citation():
    # the PDF behind 2026 WY 117 says 2026 WY 999: never hand it back as 117
    with pytest.raises(SourceError, match="2026 WY 117"):
        await wy.get_decision("2026-WY-117")
    # a citation that only appears in the body (not as the header line) does not count
    with pytest.raises(SourceError):
        await wy.get_decision("2024-WY-139")


async def test_no_text_layer_gives_metadata_and_link():
    d = await wy.get_decision("2024-WY-1")
    assert d.text == "" and d.url.startswith(PDF_HOST) and "no text" in d.note.lower()


async def test_pdf_404_is_not_found(monkeypatch):
    real = _http.get

    async def get(url, **kw):
        return _R(b"", 404) if url.startswith(PDF_HOST) else await real(url, **kw)

    monkeypatch.setattr(_http, "get", get)
    with pytest.raises(NotFound):
        await wy.get_decision("2026-WY-112")


async def test_pdf_url_keeps_the_listing_name():
    r = await wy.search_caselaw("stephens", limit=10, page=1, filters={})
    assert r.items[0].url == PDF_HOST + "Pronghorn%20v.%20Stephens%20S-26-0031%200032%20Final%2011.2.pdf"


async def test_missing_is_not_found():
    with pytest.raises(NotFound):
        await wy.get_decision("2026-WY-999")


async def test_bad_id():
    with pytest.raises(BadRequest):
        await wy.get_decision("Pronghorn v. Stephens")


async def test_search_by_party_and_citation():
    r = await wy.search_caselaw("stephens", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2026-WY-117"] and r.total == 1
    assert r.items[0].has_text is True and r.items[0].case_number == "2026 WY 117"
    r = await wy.search_caselaw("2024 WY 1", limit=10, page=1, filters={})
    assert [h.id for h in r.items] == ["2024-WY-1"]
    r = await wy.search_caselaw("nobody", limit=10, page=1, filters={})
    assert r.items == [] and "NOT a finding" in r.note and r.incomplete


async def test_search_paging():
    r = await wy.search_caselaw("wyoming", limit=2, page=2, filters={})
    assert r.total >= 3 and len(r.items) >= 1


async def test_us_states_note_and_metadata_follow_official_flag(monkeypatch):
    """Wyoming's source is not official: the us-states note and the decision's Source line must not say 'Official'."""
    from world_legal_mcp.jurisdictions import us_states as U
    from world_legal_mcp.models import Decision, DecisionHit, Results

    async def live(query, *, limit=10, page=1, filters=None):
        return Results(items=[DecisionHit(id="2026-WY-1", title="T")], total=1, note="x")

    async def dec(id_):
        return Decision(id=id_, title="T", url="u", text="t")
    monkeypatch.setattr(wy, "search_caselaw", live)
    monkeypatch.setattr(wy, "get_decision", dec)
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    j = U.UnitedStatesStates()
    r = await j.search_caselaw("smith", limit=5, page=1, filters={"state": "Wyoming"})
    assert r.note.startswith("Unofficial court site, read live:") and "Official court site" not in r.note
    d = await j.get_decision("us-court/wyoming/2026-WY-1")
    assert d.metadata["Source"].startswith("Unofficial court site, read live:")
