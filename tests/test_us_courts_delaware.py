"""Delaware courts adapter, offline: the listing fixture is three rows copied from courts.delaware.gov, the PDFs are stubs."""
from pathlib import Path

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_courts import delaware as de

LIST = (Path(__file__).parent / "fixtures" / "us_de_list.html").read_bytes()


class _R:
    def __init__(self, content=b"", status=200, ctype="application/pdf"):
        self.content, self.status_code, self.headers = content, status, {"content-type": ctype}


PDFS = {
    "404290": "IN THE COURT OF CHANCERY OF THE STATE OF DELAWARE\nFLAGLER HOLDINGS VI BETA, )\nv. ) C.A. No. 2023-0050-SKR\n"
              "POST-TRIAL MEMORANDUM OPINION\nSubmitted: August 10, 2026\nDecided: November 30, 2026\nbody",
    "404010": "IN THE SUPREME COURT OF THE STATE OF DELAWARE\nDEMARIUS BRADLEY,\n§ No. 319, 2026\nDecided: November 30, 2026\nORDER",
    "404999": "Some unrelated page text without any court heading at all",
}


@pytest.fixture(autouse=True)
def _fake(monkeypatch):
    calls = []

    async def get(url, **kw):
        calls.append(url)
        if "download.aspx" in url:
            i = url.split("id=")[1]
            if i in PDFS:
                return _R(b"%PDF-stub " + i.encode())
            return _R(b"<!DOCTYPE html><html>Page not found</html>", 200, "text/html; charset=utf-8")
        return _R(LIST, 200, "text/html; charset=utf-8")

    monkeypatch.setattr(_http, "get", get)
    monkeypatch.setattr(_http, "pdf_text", lambda b: PDFS.get(b.decode().split(" ", 1)[1], ""))
    yield calls


def test_constants_and_source():
    assert de.HOST == "courts.delaware.gov" and de.HOSTS == [de.HOST]
    assert de.MIN_INTERVAL[de.HOST] >= 1
    assert de.SOURCE.official and de.SOURCE.auth == "none" and de.SOURCE.covers == ("caselaw",)
    assert de.SOURCE.commercial_use is None and de.SOURCE.terms_url.endswith("/terms.aspx")
    assert "All rights, including any copyright" in de.SOURCE.warning
    assert de._NOTICE in de.SOURCE.warning and "courts.delaware.gov/opinions/index.aspx" in de.SOURCE.warning
    assert de._NOTICE.startswith("Please note: These electronic orders may contain computer-generated errors")
    assert de._NOTICE.endswith("the later version controls.")


async def test_get_decision_chancery(_fake):
    d = await de.get_decision("404290")
    assert d.id == "404290" and d.court == "Court of Chancery" and d.date == "2026-11-30"
    assert d.case_number == "2023-0050-SKR" and d.url.endswith("download.aspx?id=404290")
    assert "FLAGLER" in d.text and de._NOTICE in d.note and de._NOTICE_URL in d.note
    assert de._COPYRIGHT in d.note and "are reserved.\"" in d.note
    assert (await de.get_decision(" 404290 ")).id == "404290"


async def test_get_decision_supreme():
    d = await de.get_decision("404010")
    assert d.court == "Supreme Court" and d.case_number == "319, 2026" and d.date == "2026-11-30"


async def test_missing_id_is_not_found():
    with pytest.raises(NotFound):
        await de.get_decision("9999999")      # the site answers 200 with an HTML page


async def test_bad_ids_refused_without_a_request(_fake):
    for bad in ("", "abc", "12 34", "../x", "404290&x=1"):
        with pytest.raises(BadRequest):
            await de.get_decision(bad)
    assert _fake == []


async def test_ids_robots_txt_lists_are_fetched_like_any_other(_fake):
    assert not hasattr(de, "_ROBOTS_DISALLOWED")
    for i in ("71240", "0071240", "144670"):
        with pytest.raises(NotFound):                    # the stub site has no such PDF; a request is made
            await de.get_decision(i)
    assert len(_fake) == 3 and all("download.aspx" in u for u in _fake)


async def test_wrong_header_is_an_error():
    PDFS["404998"] = ""
    with pytest.raises(SourceError):
        await de.get_decision("404999")     # a PDF that does not look like a court opinion
    with pytest.raises(SourceError):
        await de.get_decision("404998")     # no text layer
    PDFS.pop("404998")


async def test_search_parses_listing(_fake):
    r = await de.search_caselaw("Flagler", limit=10, page=1, filters={"court": "chancery", "year": 2026})
    url = _fake[0]
    assert "ag=Court%20of%20Chancery" in url and "ss=Flagler" in url and "period=year" in url and "year=2026" in url
    assert sorted(h.id for h in r.items) == ["404010", "404200", "404290"]
    h = next(x for x in r.items if x.id == "404290")
    assert h.court == "Court of Chancery" and h.date == "2026-11-30" and h.case_number == "2023-0050 SKR"
    assert h.url.endswith("download.aspx?id=404290") and h.title.startswith("Flagler Holdings")
    assert r.incomplete and "not the full text" in r.note
    assert de._COPYRIGHT in r.note and "All rights, including any copyright" in r.note


async def test_search_paging_and_filters(_fake):
    await de.search_caselaw("x", limit=25, page=2)
    assert "page=2" in _fake[0] and "ag=All%20Courts" in _fake[0] and "results=25" in _fake[0]
    with pytest.raises(BadRequest):
        await de.search_caselaw("x", limit=10, page=1, filters={"court": "nonsense"})
    with pytest.raises(BadRequest):
        await de.search_caselaw("x" * 26, limit=10, page=1)
