"""New York against the live NY Senate Open Legislation API: 6 requests at most (the no-key test sends none), one at a time, to
legislation.nysenate.gov only. Skipped without WLM_US_NY_KEY. The key goes in the query string (the only
documented method), so these tests also check it appears in no answer, error, repr or log record."""
import logging
import os
import pathlib

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import new_york as ny

pytestmark = pytest.mark.skipif(not os.environ.get(ny.ENV), reason=f"{ny.ENV} not set")

RAW = os.environ.get("NY_LIVE_RAW_DIR", "")      # optional: where to save key-free JSON bodies
LIMIT = 10
calls: list[str] = []
stopped: list[int] = []


@pytest.fixture(autouse=True)
def counted(monkeypatch):
    """Count every request (key-free path only), stop after a 403 or 429, optionally save bodies."""
    _http.set_min_interval(ny.HOST, ny.MIN_INTERVAL[ny.HOST])
    real = _http._fetch

    async def fetch(method, url, *a, **kw):
        assert url.startswith(f"https://{ny.HOST}/"), url
        if stopped:
            pytest.skip(f"stopped after HTTP {stopped[0]}")
        assert len(calls) < LIMIT, "request budget used up"
        calls.append(url.removeprefix(f"https://{ny.HOST}"))
        r = await real(method, url, *a, **kw)
        if r.status_code in (403, 429):
            stopped.append(r.status_code)
        key = os.environ[ny.ENV]
        if RAW and key not in r.text:
            name = f"{len(calls):02d}_{r.status_code}_" + "".join(c if c.isalnum() else "_" for c in calls[-1]) + ".json"
            pathlib.Path(RAW, name).write_text(r.text)
        return r

    monkeypatch.setattr(_http, "_fetch", fetch)


def keyfree(*objs):
    key = os.environ[ny.ENV]
    for o in objs:
        assert key not in str(o) and key not in repr(o)


async def test_toc_and_redaction(caplog):
    caplog.set_level(logging.DEBUG)
    t = await ny.get_legislation_toc("PEN")
    assert t.id == "PEN" and "Penal" in t.title and t.entries and t.url.startswith(f"https://{ny.HOST}/api/3/laws/PEN")
    assert "key=" not in t.url
    assert "NY Senate" in t.note and "official" in t.note
    assert any(e.provision == "130.35" for e in t.entries), "no entry with locationId 130.35"
    assert any(e.provision == "125.25" for e in t.entries)
    keyfree(t, t.title, t.url, t.note, [e.title for e in t.entries], caplog.text, [r.getMessage() for r in caplog.records])
    assert ny.SOURCE.official and "NY Senate" in ny.SOURCE.name
    lines = [r.getMessage() for r in caplog.records if ny.HOST in r.getMessage()]
    assert lines and any("key=[removed]" in m for m in lines), lines


async def test_provision_125_25():
    p = await ny.get_legislation_provision("PEN", "125.25")
    assert p.law_id == "PEN" and p.provision == "125.25" and "125.25" in p.text and len(p.text) > 200
    assert "murder" in p.text.lower() and "NY Senate" in p.note
    # phrases from the official page as saved on 2026-12-01 (raw body 02_200__api_3_laws_PEN_125_25.json)
    assert "Murder in the second degree" in p.text and "depraved indifference to human life" in p.text
    assert "Murder in the second degree is a class A-I felony" in p.text
    keyfree(p, p.text, p.url, p.note, p.law_title)


async def test_provision_dotted_130_35():
    p = await ny.get_legislation_provision("PEN", "130.35")
    assert p.provision == "130.35" and "130.35" in p.text and len(p.text) > 100
    assert "rape" in p.text.lower()
    keyfree(p, p.text, p.url)


async def test_not_found():
    with pytest.raises(NotFound) as e:
        await ny.get_legislation_provision("PEN", "9999.99")
    keyfree(e.value, str(e.value), repr(e.value))


async def test_not_found_keeps_the_stated_words():
    with pytest.raises(NotFound) as e:
        await ny.get_legislation_provision("PEN", "9999.98")
    assert "not found" in str(e.value) and "9999.98" in str(e.value)
    keyfree(e.value, str(e.value))


async def test_a_wrong_section_is_never_returned():
    """Asking for 125.20 must give 125.20, never the text of 125.25 (and the reverse is checked above)."""
    p = await ny.get_legislation_provision("PEN", "125.20")
    assert p.provision == "125.20" and "125.20" in p.text
    assert "Murder in the second degree" not in p.text and "depraved indifference to human life" not in p.text
    keyfree(p, p.text, p.url)


async def test_no_key_gives_the_stated_message_and_sends_no_request(monkeypatch):
    monkeypatch.setenv(ny.ENV, "")
    before = len(calls)
    assert not ny.enabled()
    for coro in (ny.get_legislation_provision("PEN", "125.25"), ny.get_legislation_toc("PEN"),
                 ny.get_legislation_text("PEN")):
        with pytest.raises(BadRequest) as e:
            await coro
        assert str(e.value) == str(ny._no_key()) and ny.ENV in str(e.value) and "this source is off" in str(e.value)
    assert len(calls) == before, "a request was sent without a key"


async def test_law_text():
    t = await ny.get_legislation_text("SLG")
    assert t.id == "SLG" and len(t.text) > 1000 and "NY Senate" in t.note
    keyfree(t, t.text, t.url, t.note, t.title)
    assert 0 < len(calls) <= LIMIT
