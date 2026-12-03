"""Live checks of us_law/michigan.py against the Michigan Legislature website (run only this file, one process).

Server hits (limit 15 per host per file): test_provision 1 (750.316), test_lettered_section 1 (750.317a),
test_own_numbering 1 (15.231), test_repealed 1 (750.319), test_toc 2 (chapter 750 page, Act 328 page; the act has 93
divisions, more than MAX_DIVISIONS, so none is opened), test_missing_section 1 (750.99999), test_missing_chapter 1
(chapter 999: the module accepts 1 to 3 digits, so it is asked; the highest real chapter on the index is 830; a 4-digit
id such as 9999 is a BadRequest before any request). Total 8. Spacing is the module's
MIN_INTERVAL (2 s; the site's Automated Data Collection Policy allows one request per second; robots.txt answers 404).
The site answered only through a US VPN in the 2026-12 survey: without it a failure to connect is expected and says so.
Phrases from the pages saved on 2026-12-03 (750.316 and its first paragraphs, 750.319, the chapter 750 and Act 328 rows,
the division XLV caption of 750.317a, the two 400 pages). Pages 750.317a ("Sec. 317a.") and 15.231 ("Sec. 1.", the act's own numbering) were read
live on 2026-12-03 (saved in tests/fixtures/us_law/mi_sec_*.html). There is no
search test: the module has no search (the site's search is a different page, not used).
"""
from datetime import datetime, timezone

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import NotFound
from world_legal_mcp.us_law import michigan

_http.set_min_interval(michigan.HOST, michigan.MIN_INTERVAL[michigan.HOST])


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time just before it is sent, URL, status). Never a header, body or key."""
    real = httpx.AsyncClient.send

    async def send(self, request, *a, **k):
        t = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        try:
            r = await real(self, request, *a, **k)
        except Exception as e:
            print(f"REQ {t} {request.url} -> {type(e).__name__}")
            raise
        print(f"REQ {t} {request.url} -> {r.status_code}")
        return r
    monkeypatch.setattr(httpx.AsyncClient, "send", send)


async def test_provision():
    p = await michigan.get_legislation_provision("750", "316")
    assert p.provision == "750.316" and p.law_id == "750"
    assert p.url == "https://legislature.mi.gov/Laws/MCL?objectName=mcl-750-316"
    assert p.text.startswith("**750.316 First degree murder; incarceration order upon conviction; penalty; definitions.**")
    assert "a person who commits any of the following is guilty of first degree murder and shall be punished by imprisonment for life without eligibility for parole:" in p.text
    assert "(a) Murder perpetrated by means of poison, lying in wait, or any other willful, deliberate, and premeditated killing." in p.text
    assert "History:" not in p.text and "Constitutionality" not in p.text and "Former Law" not in p.text
    assert "not intended to replace official versions" in p.note and "Complete Through PA" in p.note
    assert michigan.SOURCE.official is False


async def test_lettered_section():
    p = await michigan.get_legislation_provision("750", "317a")
    assert p.provision == "750.317a"          # a wrong section would fail the heading guard, never be returned
    assert p.text.startswith("**750.317a Delivery of schedule 1 or 2 controlled substance; death as felony; penalty.**")
    assert p.url.endswith("objectName=mcl-750-317a")


async def test_own_numbering():
    p = await michigan.get_legislation_provision("15", "231")
    assert p.provision == "15.231" and p.text.startswith("**15.231 Short title; public policy.**")
    assert "act's own numbering" in p.note


async def test_repealed():
    p = await michigan.get_legislation_provision("750", "319")
    assert p.text.startswith("**750.319 Repealed. 2015, Act 210, Eff. Mar. 14, 2016.**")
    assert "The repealed section pertained to death as a result of duel." in p.text


async def test_toc():
    t = await michigan.get_legislation_toc("750")
    assert t.title == "Michigan Compiled Laws, Chapter 750 MICHIGAN PENAL CODE"
    assert t.entries[0].title == "Act 328 of 1931 THE MICHIGAN PENAL CODE (750.1-750.569)"
    assert t.entries[1].provision == "750.1" and t.entries[1].title == "750.1 Michigan penal code; short title."
    assert any(e.title.startswith("CHAPTER XLV HOMICIDE (750.316") for e in t.entries)
    assert "not opened" in t.note and "not intended to replace official versions" in t.note


async def test_missing_section():
    with pytest.raises(NotFound):
        await michigan.get_legislation_provision("750", "99999")


async def test_missing_chapter():
    with pytest.raises(NotFound):
        await michigan.get_legislation_toc("999")
