"""Offline tests for us_law/new_york.py. The JSON is a tiny invented stand-in with the shape the NY Senate
Open Legislation docs show; none of it is statute text. The key below is a fake."""
import json

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import new_york as ny

KEY = "FAKEKEY-9f3a7c1d"
SAW = "The Fontes maintainer read the terms page on 2026-12-02 and found nothing restricting this use."

DOC = {"success": True, "message": "", "responseType": "law-doc-info-detail", "result": {
    "lawId": "PEN", "lawName": "Penal", "locationId": "130.35", "title": "Sample heading",
    "docType": "SECTION", "docLevelId": "130.35", "activeDate": "2024-01-02", "text": "Sample body text.",
    "parentLocationIds": [], "parents": []}}

TREE = {"success": True, "message": "", "responseType": "law-tree", "result": {
    "lawVersion": {"lawId": "PEN", "activeDate": "2024-01-02"},
    "info": {"lawId": "PEN", "name": "Penal", "lawType": "CONSOLIDATED", "chapter": "40"},
    "documents": {"lawId": "PEN", "locationId": "-CH40", "title": "Penal", "docType": "CHAPTER",
                  "docLevelId": "40", "text": None, "repealed": False, "documents": {"size": 1, "items": [
                      {"lawId": "PEN", "locationId": "A1", "title": "Short title", "docType": "ARTICLE",
                       "docLevelId": "1", "text": "Article text.", "repealed": False, "documents": {"size": 2, "items": [
                           {"lawId": "PEN", "locationId": "1.00", "title": "One", "docType": "SECTION",
                            "docLevelId": "1.00", "text": "Body one.", "repealed": False,
                            "documents": {"items": [], "size": 0}},
                           {"lawId": "PEN", "locationId": "1.05", "title": "Two", "docType": "SECTION",
                            "docLevelId": "1.05", "text": "Body two.", "repealed": True,
                            "documents": {"items": [], "size": 0}}]}}]}}}}

ERR21 = {"success": False, "message": "The requested law document was not found", "responseType": "error",
         "errorCode": 21}


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv(ny.ENV, KEY)
    _http.set_min_interval(ny.HOST, 0)


def serve(monkeypatch, handler):
    """Fake the transport under _http._fetch, so redirect handling and error text are the real ones."""
    seen = []

    def h(request: httpx.Request):
        seen.append(request)
        return handler(request)
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(h), follow_redirects=True))
    return seen


def jr(body, status=200):
    return lambda req: httpx.Response(status, json=body)


def no_key(*texts):
    for t in texts:
        assert KEY not in t


def test_interface():
    assert ny.HOST == "legislation.nysenate.gov" and ny.MIN_INTERVAL[ny.HOST] == 0.5
    assert ny.SOURCE.official and ny.SOURCE.auth == "free key"
    assert SAW in ny.SOURCE.warning and "WLM_US_NY_KEY" in ny.SOURCE.warning
    assert not hasattr(ny, "search_legislation")


def test_warning_says_licence_not_stated():
    assert "licence is not stated" in ny.SOURCE.warning


def test_enabled(monkeypatch):
    assert ny.enabled()
    monkeypatch.setenv(ny.ENV, "  ")
    assert not ny.enabled()
    monkeypatch.delenv(ny.ENV)
    assert not ny.enabled()
    assert not hasattr(ny, "KEY") and KEY not in repr(vars(ny))


@pytest.mark.parametrize("call", [
    lambda: ny.get_legislation_provision("PEN", "130.35"),
    lambda: ny.get_legislation_toc("PEN"),
    lambda: ny.get_legislation_text("PEN")])
async def test_missing_key_no_request(monkeypatch, call):
    monkeypatch.delenv(ny.ENV)
    seen = serve(monkeypatch, jr(DOC))
    with pytest.raises(BadRequest, match="WLM_US_NY_KEY"):
        await call()
    assert seen == []


async def test_provision(monkeypatch):
    seen = serve(monkeypatch, jr(DOC))
    p = await ny.get_legislation_provision("pen", "Section 130.35")
    req = seen[0]
    assert len(seen) == 1 and str(req.url.copy_with(query=None)) == "https://legislation.nysenate.gov/api/3/laws/PEN/130.35"
    assert req.url.params["key"] == KEY and req.url.scheme == "https"
    assert p.law_id == "PEN" and p.provision == "130.35" and p.as_of == "2024-01-02"
    assert p.text == "**SECTION 130.35. Sample heading**\n\nSample body text."
    assert p.url == "https://legislation.nysenate.gov/api/3/laws/PEN/130.35" and "Penal" in p.law_title
    no_key(repr(p), p.url, p.note)


async def test_toc_and_text(monkeypatch):
    seen = serve(monkeypatch, jr(TREE))
    t = await ny.get_legislation_toc("PEN")
    assert seen[0].url.params.get("full") is None
    assert [(e.title, e.level, e.provision) for e in t.entries] == [
        ("Chapter 40. Penal", 0, "-CH40"), ("Article 1. Short title", 1, "A1"),
        ("1.00. One", 2, "1.00"), ("1.05. Two (repealed)", 2, "1.05")]
    assert t.url == "https://legislation.nysenate.gov/api/3/laws/PEN"
    x = await ny.get_legislation_text("PEN")
    assert seen[1].url.params["full"] == "true"
    assert "Body one." in x.text and "Article text." in x.text and x.as_of == "2024-01-02"
    no_key(repr(t), repr(x))


@pytest.mark.parametrize("bad", ["PE", "PENA", "P3N", "", "../x", "PEN/1", "ПЕН"])
async def test_bad_law_id(monkeypatch, bad):
    seen = serve(monkeypatch, jr(TREE))
    for call in (ny.get_legislation_toc(bad), ny.get_legislation_text(bad), ny.get_legislation_provision(bad, "1")):
        with pytest.raises(BadRequest):
            await call
    assert seen == []


@pytest.mark.parametrize("bad", ["", "1/2", "1?key=x", "1 2", "a\n1", "1..2", ".5", "5.", "x" * 41, "١٢", "%2e", "1#"])
async def test_bad_provision(monkeypatch, bad):
    seen = serve(monkeypatch, jr(DOC))
    with pytest.raises(BadRequest):
        await ny.get_legislation_provision("PEN", bad)
    assert seen == []


async def test_not_found(monkeypatch):
    serve(monkeypatch, jr(ERR21, 404))
    with pytest.raises(NotFound):
        await ny.get_legislation_provision("PEN", "999")
    serve(monkeypatch, jr(ERR21, 200))
    with pytest.raises(NotFound):
        await ny.get_legislation_provision("PEN", "999")
    serve(monkeypatch, jr({"success": False, "responseType": "error"}, 404))
    with pytest.raises(NotFound):
        await ny.get_legislation_toc("ZZZ")


async def test_wrong_document_never_returned(monkeypatch):
    other = json.loads(json.dumps(DOC))
    other["result"]["locationId"] = "130.30"
    serve(monkeypatch, jr(other))
    with pytest.raises(SourceError, match="different document"):
        await ny.get_legislation_provision("PEN", "130.35")
    other = json.loads(json.dumps(TREE))
    other["result"]["lawVersion"]["lawId"] = "CVP"
    serve(monkeypatch, jr(other))
    with pytest.raises(SourceError):
        await ny.get_legislation_toc("PEN")


@pytest.mark.parametrize("status", [400, 500, 503])
async def test_errors_map_to_source_error(monkeypatch, status):
    seen = serve(monkeypatch, jr({"success": False, "message": f"x {KEY}", "responseType": "error"}, status))
    with pytest.raises(SourceError) as e:
        await ny.get_legislation_toc("PEN")
    assert e.value.status == status and len(seen) == 1   # a 503 is not retried either
    no_key(str(e.value), repr(e.value))


async def test_401_names_the_variable_not_the_key(monkeypatch):
    serve(monkeypatch, jr({"success": False, "message": f"bad {KEY}"}, 401))
    with pytest.raises(SourceError, match="WLM_US_NY_KEY") as e:
        await ny.get_legislation_toc("PEN")
    no_key(str(e.value), repr(e.value))


@pytest.mark.parametrize("status", [403, 429])
async def test_403_429_stop_without_retry(monkeypatch, status):
    seen = serve(monkeypatch, lambda req: httpx.Response(status, headers={"Retry-After": "1"}, json={"success": False}))
    with pytest.raises(SourceError, match="not retried") as e:
        await ny.get_legislation_provision("PEN", "1")
    assert e.value.status == status and len(seen) == 1
    no_key(str(e.value))


async def test_redirect_is_an_error_and_not_followed(monkeypatch):
    seen = serve(monkeypatch, lambda req: httpx.Response(
        302, headers={"Location": f"https://evil.example/x?key={KEY}"}) if req.url.host == ny.HOST else httpx.Response(200, json=DOC))
    with pytest.raises(SourceError, match="redirect") as e:
        await ny.get_legislation_provision("PEN", "1")
    assert [r.url.host for r in seen] == [ny.HOST]
    no_key(str(e.value), repr(e.value))


async def test_transport_error_does_not_leak_key(monkeypatch):
    def boom(req):
        raise httpx.ConnectError(f"cannot reach {req.url}")
    serve(monkeypatch, boom)
    with pytest.raises(SourceError) as e:
        await ny.get_legislation_provision("PEN", "1")
    no_key(str(e.value), repr(e.value), repr(e.value.__cause__), repr(e.value.__context__) if e.value.__suppress_context__ is False else "")
    assert e.value.__cause__ is None and e.value.__context__ is None


async def test_too_large_error_has_no_key(monkeypatch):
    monkeypatch.setattr(ny, "MAX_BYTES", 10)
    serve(monkeypatch, lambda req: httpx.Response(200, content=b"x" * 100))
    with pytest.raises(SourceError) as e:
        await ny.get_legislation_text("PEN")
    no_key(str(e.value))


async def test_not_json_or_odd_shape(monkeypatch):
    serve(monkeypatch, lambda req: httpx.Response(200, text="<html>challenge</html>"))
    with pytest.raises(SourceError):
        await ny.get_legislation_toc("PEN")
    serve(monkeypatch, jr({"success": True, "result": {}}))
    with pytest.raises(SourceError):
        await ny.get_legislation_toc("PEN")


# ---- the key never reaches a log; one request at a time; no key in __cause__ or __context__ ----
import asyncio
import logging


def _all_log_text(caplog):
    out = []
    for rec in caplog.records:
        out += [rec.getMessage(), str(rec.msg), repr(rec.args), rec.name]
    return "\n".join(out)


def _bodies(kind):
    if kind == "success":
        return lambda req: httpx.Response(200, json=DOC)
    if kind == "404":
        return lambda req: httpx.Response(404, json=ERR21)

    def boom(req):
        raise httpx.ConnectError(f"cannot reach {req.url}")
    return boom


@pytest.mark.parametrize("kind", ["success", "404", "transport"])
async def test_key_never_reaches_a_log(monkeypatch, caplog, kind):
    caplog.set_level(logging.DEBUG)
    logging.getLogger("httpx").setLevel(logging.INFO)
    serve(monkeypatch, _bodies(kind))
    try:
        await ny.get_legislation_provision("PEN", "130.35")
    except (NotFound, SourceError):
        pass
    text = _all_log_text(caplog)
    assert KEY not in text and f"key={KEY}" not in text
    if kind != "transport":
        assert any("HTTP Request: GET" in r.getMessage() and "legislation.nysenate.gov/api/3/laws/PEN/130.35" in r.getMessage()
                   and "key=[removed]" in r.getMessage() for r in caplog.records)


async def test_redaction_works_when_installed_late(monkeypatch, caplog):
    for f in [f for f in logging.getLogger("httpx").filters if isinstance(f, ny._Redact)]:
        logging.getLogger("httpx").removeFilter(f)     # as if the filter had never been added before this call
    caplog.set_level(logging.DEBUG)
    serve(monkeypatch, jr(DOC))
    await ny.get_legislation_provision("PEN", "130.35")
    assert KEY not in _all_log_text(caplog)


async def test_redaction_leaves_other_hosts_and_content_alone(monkeypatch, caplog):
    caplog.set_level(logging.DEBUG)
    serve(monkeypatch, jr(DOC))
    r = await _http.get("https://example.org/a?key=other&x=1")
    assert r.status_code == 200
    msgs = [rec.getMessage() for rec in caplog.records if "HTTP Request" in rec.getMessage()]
    assert any("https://example.org/a?key=other&x=1" in m for m in msgs)
    assert not any("[removed]" in m for m in msgs)
    rec = logging.LogRecord("httpx", logging.INFO, "f", 1, "HTTP Request: %s %s", ("GET", f"https://{ny.HOST}/x?a=1&key=zzz&b=2"), None)
    assert ny._Redact().filter(rec) and rec.getMessage() == f"HTTP Request: GET https://{ny.HOST}/x?a=1&key=[removed]&b=2"
    rec = logging.LogRecord("httpx", logging.INFO, "f", 1, f"plain {KEY} and {KEY[:4]}", (), None)
    ny._Redact().filter(rec)
    assert rec.getMessage() == f"plain [removed] and {KEY[:4]}"


async def test_one_request_at_a_time(monkeypatch):
    state = {"now": 0, "peak": 0}

    class T(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request):
            state["now"] += 1
            state["peak"] = max(state["peak"], state["now"])
            await asyncio.sleep(0.02)
            state["now"] -= 1
            return httpx.Response(200, json=DOC)
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=T(), follow_redirects=True))
    res = await asyncio.gather(*(ny.get_legislation_provision("PEN", "130.35") for _ in range(6)))
    assert len(res) == 6 and state["peak"] == 1


def _failures(monkeypatch):
    """Each failure path of _get, as a zero-argument coroutine factory."""
    def boom(req):
        raise httpx.ConnectError(f"cannot reach {req.url}")

    async def too_big(*a, **k):
        raise SourceError(f"too large {KEY}", 413)
    paths = {
        "transport": lambda: (serve(monkeypatch, boom), ny.get_legislation_provision("PEN", "1"))[1],
        "sourceerror": lambda: (monkeypatch.setattr(_http, "_fetch", too_big), ny.get_legislation_provision("PEN", "1"))[1],
    }
    return paths


@pytest.mark.parametrize("name", ["transport", "sourceerror"])
async def test_no_cause_or_context_and_scrubbed(monkeypatch, name):
    with pytest.raises(SourceError) as e:
        await _failures(monkeypatch)[name]()
    assert e.value.__cause__ is None and e.value.__context__ is None
    no_key(str(e.value), repr(e.value))
    if name == "sourceerror":
        assert e.value.status == 413 and "[key]" in str(e.value)


@pytest.mark.parametrize("status", [302, 403, 401, 429, 500])
async def test_status_errors_have_no_cause_or_context(monkeypatch, status):
    serve(monkeypatch, lambda req: httpx.Response(status, json={"success": False}))
    with pytest.raises(SourceError) as e:
        await ny.get_legislation_provision("PEN", "1")
    assert e.value.__cause__ is None and e.value.__context__ is None
    serve(monkeypatch, jr(ERR21, 404))
    with pytest.raises(NotFound) as e:
        await ny.get_legislation_provision("PEN", "1")
    assert e.value.__cause__ is None and e.value.__context__ is None


# --- text defects found by the live check (2026-12-01) ---

def _doc(**over):
    d = json.loads(json.dumps(DOC))
    d["result"].update(over)
    return d


async def test_no_second_heading_when_the_text_starts_with_its_own_section_line(monkeypatch):
    serve(monkeypatch, jr(_doc(text="§ 130.35 Sample heading.\\n  A person is guilty.")))
    p = await ny.get_legislation_provision("PEN", "130.35")
    assert p.text.startswith("§ 130.35 Sample heading.") and "**SECTION" not in p.text
    serve(monkeypatch, jr(_doc(text="§130.35 Sample heading.")))
    assert not (await ny.get_legislation_provision("PEN", "130.35")).text.startswith("**")
    serve(monkeypatch, jr(_doc(text="A person is guilty of § 130.35.")))      # not at the start: heading stays
    assert (await ny.get_legislation_provision("PEN", "130.35")).text.startswith("**SECTION 130.35. Sample heading**")


async def test_backslash_n_pairs_become_line_breaks_and_the_note_says_so(monkeypatch):
    serve(monkeypatch, jr(_doc(text="§ 130.35 Sample.\\n  First.\\n  Second.")))
    p = await ny.get_legislation_provision("PEN", "130.35")
    assert "\\n" not in p.text and p.text == "§ 130.35 Sample.\n  First.\n  Second."
    assert "he source writes line breaks as \\n; shown as line breaks" in p.note
    serve(monkeypatch, jr(DOC))                      # no pairs in the source: no such sentence
    assert "line breaks" not in (await ny.get_legislation_provision("PEN", "130.35")).note
    tree = json.loads(json.dumps(TREE))
    tree["result"]["documents"]["documents"]["items"][0]["text"] = "One.\\n  Two."
    serve(monkeypatch, jr(tree))
    x = await ny.get_legislation_text("PEN")
    assert "One.\n  Two." in x.text and "\\n" not in x.text and "line breaks" in x.note


async def test_toc_titles_keep_their_own_trailing_dots(monkeypatch):
    tree = json.loads(json.dumps(TREE))
    tree["result"]["documents"]["documents"]["items"][0]["title"] = "Fees, etc..."
    tree["result"]["documents"]["documents"]["items"][0]["documents"]["items"][0]["title"] = "Ends with a dot."
    tree["result"]["documents"]["documents"]["items"][0]["documents"]["items"][1]["title"] = ""
    serve(monkeypatch, jr(tree))
    titles = [e.title for e in (await ny.get_legislation_toc("PEN")).entries]
    assert titles[1] == "Article 1. Fees, etc..." and titles[2] == "1.00. Ends with a dot."
    assert titles[3] == "1.05 (repealed)" or titles[3].startswith("1.05")


def _hostile(text_key):
    from urllib.parse import quote, quote_plus
    k = "KEY/with+odd chars=1"
    return k, {"raw": k, "quote": quote(k, safe=""), "plus": quote_plus(k)}[text_key]


@pytest.mark.parametrize("form", ["raw", "quote", "plus"])
async def test_the_key_is_scrubbed_from_every_server_supplied_string(monkeypatch, form):
    k, shown = _hostile(form)
    monkeypatch.setenv(ny.ENV, k)
    t = f"T-{shown}-T"
    doc = _doc(title=t, text=f"body {shown} body", lawName=f"N{shown}", docType=f"X{shown}", docLevelId=f"L{shown}",
               activeDate=f"D{shown}")
    serve(monkeypatch, jr(doc))
    p = await ny.get_legislation_provision("PEN", "130.35")
    tree = json.loads(json.dumps(TREE))
    r = tree["result"]
    r["info"]["name"] = f"N{shown}"
    r["lawVersion"]["activeDate"] = f"D{shown}"
    r["info"]["chapter"] = f"C{shown}"
    r["documents"]["title"] = t
    r["documents"]["text"] = f"x{shown}x"
    r["documents"]["docLevelId"] = f"L{shown}"
    r["documents"]["locationId"] = f"-CH{shown}"
    r["documents"]["documents"]["items"][0]["title"] = t
    serve(monkeypatch, jr(tree))
    toc, txt = await ny.get_legislation_toc("PEN"), await ny.get_legislation_text("PEN")
    for out in (repr(p), repr(toc), repr(txt)):
        for f in (k, shown):
            assert f not in out
    assert "[removed]" in p.text


# --- a "different document" answer must not echo the key through lawId or locationId ---

@pytest.mark.parametrize("form", ["raw", "quote", "plus"])
async def test_the_different_document_error_scrubs_server_supplied_ids(monkeypatch, form):
    k, shown = _hostile(form)
    monkeypatch.setenv(ny.ENV, k)
    serve(monkeypatch, jr(_doc(lawId=f"L{shown}", locationId=f"X{shown}")))
    with pytest.raises(SourceError, match="different document") as e:
        await ny.get_legislation_provision("PEN", "130.35")
    assert k not in str(e.value) and shown not in str(e.value) and "[removed]" in str(e.value)


def test_the_source_says_how_the_key_travels_and_that_the_maintainer_read_the_terms():
    for text in (ny.SOURCE.warning, ny.SOURCE.licence):
        assert "web address" in text and "legislation.nysenate.gov" in text
        assert SAW in text
        assert "bot check" not in text.lower() and "not read" not in text.lower()
        assert "Cloudflare" not in text
    assert ny.SOURCE.commercial_use is None and ny.SOURCE.ai_use is None


def test_docstring_claims_no_more_live_testing_than_the_logs_show():
    doc = " ".join(ny.__doc__.split())
    assert "Tested on 2026-12-01 against the live API" not in doc and "at most 10 keyed requests" in doc
    for must in ("never read", "full text", "no raw body", SAW,
                 "401", "429", "redirect"):
        assert must in doc, must


def test_the_terms_sentence_claims_no_more_than_the_maintainer_reading():
    for text in (ny.SOURCE.warning, ny.SOURCE.licence):
        assert SAW in text
        assert "permit" not in text.lower() and "granted" not in text.lower()
    assert "bot check" not in repr(ny.SOURCE).lower()
    assert " ".join(ny.__doc__.split()).count(SAW) == 1 and "behind a Cloudflare" not in ny.__doc__
    assert "and the terms page" not in " ".join(ny.__doc__.split())
    assert "Licence not stated" in ny.SOURCE.licence and "WLM_US_NY_KEY" in ny.SOURCE.licence
