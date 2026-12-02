"""New York consolidated laws, live from the NY Senate Open Legislation API (legislation.nysenate.gov).

Read 2026-12-01 (6 requests to the host) from the API's own docs, https://legislation.nysenate.gov/static/docs/html/
(index, getting_started, conventions, laws, search_api); robots.txt there is "User-agent: *" with no Disallow.
  * Key: "To make an API request using your key, set the key string as the value of the key request
    parameter in the request URL." (getting_started). No header is documented, so the query parameter is
    the only way; "Because your key is part of each request URL, error messages and logs that include the
    URL also include your key." Hence every URL this module shows or raises is built without the key and
    the key is added only inside _get, never kept anywhere. A missing or invalid key is HTTP 401.
  * Laws (laws): GET /api/3/laws/{lawId} (tree, optional full=true for all text), GET
    /api/3/laws/{lawId}/{locationId} (one document). lawId is three letters (EDN, TAX); locationId is the
    document id without the law id (-CH50-A, A1, T1, 100).
  * Errors (conventions): success=false, responseType "error", errorCode; 400 bad parameter, 401 key,
    404 not found, 429 rate limit (Retry-After), 503 unavailable. The message text is for people only.
  * Rate (getting_started): from 2026-12-01, 10 requests a second and 4 at once per key; "Send your
    requests one at a time, each started at least 0.1 seconds after the previous one." Here: 0.5 s, one at a
    time, and 403 or 429 stops with an error, never a retry.
  * The docs do not describe a law search result's fields, so there is no search here.
  * The Fontes maintainer read the terms page on 2026-12-02 and found nothing restricting this use.
Live testing, 2026-12-01, with a key, three runs of tests/live/test_us_new_york.py (4, 5 and 1 tests, each
made to send one request, so at most 10 keyed requests; the logs show request lines only for the table of
contents test, so 10 is counted from the tests, not from a request log). Covered: the PEN table of contents
(HTTP 200), sections 125.25 and 130.35 (200) and PEN 9999.99 (404); their key-free bodies were
saved outside the repo and the module was replayed on them offline. The live table of contents test
failed both times on an assertion of the test itself, not in this module, and was not rerun live. The full
text of SLG was fetched once (that test passed) but saved no raw body, so the full text path was never
compared with a real body. What was never read live: a 401, a 403 or 429, a redirect, a 503 and a search (there is
none). Those paths are tested only against mocked answers.
The key goes in the URL query, the only documented method, and only to exactly legislation.nysenate.gov over https with no redirect followed. The source is no
longer held out: it is enabled only when the user sets WLM_US_NY_KEY (see enabled()); without the key the
module answers nothing and sends no request.
"""
from __future__ import annotations

import asyncio
import logging
import os
import re
import weakref
from urllib.parse import quote, quote_plus

import httpx

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import LawText, Provision, Toc, TocEntry

HOST = "legislation.nysenate.gov"
MIN_INTERVAL = {HOST: 0.5}
API = f"https://{HOST}/api/3"
ENV = "WLM_US_NY_KEY"
MAX_BYTES = 5 * 2**20

_HOW = ("The key travels in the web address (the URL query) to the state's server, legislation.nysenate.gov, "
        "as the API's only documented method. The Fontes maintainer read the terms page on 2026-12-02 and "
        "found nothing restricting this use. ")

SOURCE = Source(
    "NY Senate Open Legislation (NYS Laws)", f"https://{HOST}/static/docs/html/",
    covers=("legislation",),
    licence=_HOW + "Licence not stated. Each user supplies their own free key (WLM_US_NY_KEY).",
    commercial_use=None, ai_use=None, auth="free key",
    rate_limit="10 requests a second and 4 at once per key from 2026-12-01 (API docs); 0.5 s spacing here, "
               "one at a time, no retry after 429 or 403",
    terms_url="", official=True,
    warning=_HOW + "The licence is not stated. Each user supplies their own free key (WLM_US_NY_KEY).")

_LAW = re.compile(r"[A-Za-z]{3}")
# Location ids seen in the docs: -CH50-A, A1, T1, 100, 8. Letters, digits, hyphen and dot only (the dot, as
# in a section number, is not shown in the docs); no slash, query or space can reach the URL.
_LOC = re.compile(r"-?[A-Za-z0-9]+(?:[.\-][A-Za-z0-9]+)*")
_BREAKS = "the source writes line breaks as \\n; shown as line breaks. "
_NOTE = ("From the NY Senate Open Legislation API, the Senate's official feed of the consolidated laws; "
         "opening the link needs your own key. ")


def _scrub(value) -> str:
    """A server-supplied string with the key removed in its raw, quoted and quote_plus forms (read now)."""
    s = str(value if value is not None else "")
    key = os.environ.get(ENV, "").strip()
    if key:
        for form in {key, quote(key, safe=""), quote_plus(key)}:
            s = s.replace(form, "[removed]")
    return s


def _c(value) -> str:
    """Cleaned and key-scrubbed server-supplied text for a title, name or label."""
    return _scrub(_http.clean(str(value if value is not None else "")))


def _lines(text: str) -> tuple[str, bool]:
    """The API writes line breaks as a backslash and n; turn them into line breaks. (text, changed)."""
    return (text.replace("\\n", "\n"), True) if "\\n" in text else (text, False)


def enabled() -> bool:
    """True only when the user has set their own key. The key itself is never kept."""
    return bool(os.environ.get(ENV, "").strip())


def _law(id_: str) -> str:
    s = (id_ or "").strip()
    if not _LAW.fullmatch(s):
        raise BadRequest(f"A New York law id is three letters such as PEN, CVP or GOB (got {id_!r}).")
    return s.upper()


def _loc(provision: str) -> str:
    s = _http.clean(provision)
    s = re.sub(r"(?i)^(section|sec\.?|§)\s*", "", s)
    if len(s) > 40 or not _LOC.fullmatch(s):
        raise BadRequest("A New York provision is the document's location id as the table of contents "
                         f"shows it, such as 130.35, A2 or -CH50-A (got {provision!r}).")
    return s


def _no_key() -> BadRequest:
    return BadRequest(f"New York needs your own free key from the NY Senate Open Legislation site: set "
                      f"{ENV} to it. Without it this source is off.")


class _Redact(logging.Filter):
    """httpx logs every request URL at INFO ("HTTP Request: GET <url> ..."), and the key is in the URL. This
    filter, on the loggers httpx and httpcore write to, removes the key (read from the environment now)
    and any key=... query value of a URL on HOST from the finished message."""
    _QUERY = re.compile(r"([?&]key=)[^&\s\"'<>]*")

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            msg = record.getMessage()
        except Exception:
            msg = str(record.msg)
        out = msg
        key = os.environ.get(ENV, "").strip()
        if key:
            out = out.replace(key, "[removed]")
        if HOST in out:
            out = self._QUERY.sub(r"\1[removed]", out)
        if out != msg:
            record.msg, record.args = out, ()
        return True


def _install_redaction() -> None:
    for name in ("httpx", "httpcore"):
        lg = logging.getLogger(name)
        if not any(isinstance(f, _Redact) for f in lg.filters):
            lg.addFilter(_Redact())


_install_redaction()
_locks: "weakref.WeakKeyDictionary[asyncio.AbstractEventLoop, asyncio.Lock]" = weakref.WeakKeyDictionary()


def _lock() -> asyncio.Lock:
    """One lock per event loop, so at most one NY request is in flight at a time."""
    loop = asyncio.get_running_loop()
    if loop not in _locks:
        _locks[loop] = asyncio.Lock()
    return _locks[loop]


async def _get(path: str, what: str, params: dict | None = None):
    """One GET of API + path. The key is read here, sent only to HOST over https, never followed to a
    redirect, never retried, never logged, and never part of anything returned or raised."""
    key = os.environ.get(ENV, "").strip()
    if not key:
        raise _no_key()
    url = API + path                                  # key-free: the only URL that is ever shown
    assert url.startswith(f"https://{HOST}/")
    _install_redaction()
    fail: tuple[str, str | int] | None = None         # key-free message only; raised outside the except block
    r = None
    async with _lock():
        try:
            await _http._throttle(url)
            r = await _http._fetch("GET", url, MAX_BYTES,
                                   {"params": {**(params or {}), "key": key}, "follow_redirects": False})
        except SourceError as e:                      # e.g. "too large"; its text holds the key-free url only
            fail = (str(e).replace(key, "[key]"), e.status)
        except Exception as e:
            fail = (f"NY Senate Open Legislation could not be reached for {what} ({type(e).__name__}); "
                    "try again shortly", "network")
    if fail:
        raise SourceError(*fail)
    sc = r.status_code
    if 300 <= sc < 400:
        raise SourceError(f"NY Senate Open Legislation answered {what} with a redirect (HTTP {sc}); it is not "
                          "followed, so the key goes nowhere else. Nothing was read.", sc)
    if sc in (403, 429):
        raise SourceError(f"NY Senate Open Legislation refused {what} (HTTP {sc}); stopped, not retried. "
                          "Wait before trying again.", sc)
    if sc == 401:
        raise SourceError(f"NY Senate Open Legislation did not accept the key in {ENV} for {what} (HTTP 401: "
                          "missing, invalid or not allowed).", sc)
    body = None
    try:
        body = r.json()
    except Exception:
        pass
    if sc == 404 or (isinstance(body, dict) and body.get("errorCode") == 21):
        raise NotFound(f"{what}: not found at NY Senate Open Legislation")
    if sc != 200:
        raise SourceError(f"NY Senate Open Legislation failed for {what} (HTTP {sc})", sc)
    if not isinstance(body, dict) or body.get("success") is not True or not isinstance(body.get("result"), dict):
        raise SourceError(f"NY Senate Open Legislation answered {what} in a shape this adapter does not "
                          "know; nothing is returned.", sc)
    return body["result"], url


def _title(info: dict, law: str) -> str:
    name = _c(info.get("lawName") or info.get("name") or "")
    return f"New York {name} Law ({law})" if name else f"New York law {law}"


async def get_legislation_provision(id: str, provision: str) -> Provision:
    law, loc = _law(id), _loc(provision)
    res, url = await _get(f"/laws/{law}/{quote(loc, safe='')}", f"{law} {loc}")
    if str(res.get("lawId", "")).upper() != law or str(res.get("locationId", "")).upper() != loc.upper():
        raise SourceError(f"NY Senate Open Legislation answered {law} {loc} with a different document "
                          f"({_c(res.get('lawId'))} {_c(res.get('locationId'))}); nothing is returned.", 200)
    text, broken = _lines(_scrub(str(res.get("text") or "").strip()))
    head = _c(" ".join(str(res.get(k) or "") for k in ("docType", "docLevelId")))
    title = _c(res.get("title") or "")
    note = _NOTE + ("" if text else "This document has no text of its own; read its parts from the table of contents. ")
    note += (_BREAKS[0].upper() + _BREAKS[1:]) if broken else ""
    own = re.match(r"§\s*\d", text)              # the text already opens with its own '§ 130.35 Title.' line
    heading = f"**{head}. {title}**" if title and not own else ""
    return Provision(law_id=law, law_title=_title(res, law), provision=loc,
                     text="\n\n".join(p for p in (heading, text) if p), url=url, as_of=_scrub(res.get("activeDate") or ""), note=note.strip())


def _walk(node: dict, depth: int, out: list[TocEntry]) -> None:
    kind = str(node.get("docType") or "")
    lvl = _c(node.get("docLevelId") or "")
    title = _c(node.get("title") or "")
    label = (f"{kind.title()} {lvl}" if kind and kind != "SECTION" else lvl).strip()
    if node.get("repealed"):
        title = (title + " (repealed)").strip()
    out.append(TocEntry(f"{label}. {title}" if title and label else title or label, depth,
                        _scrub(node.get("locationId") or "")))
    for ch in (node.get("documents") or {}).get("items", []):
        _walk(ch, depth + 1, out)


async def _tree(id_: str, full: bool):
    law = _law(id_)
    res, url = await _get(f"/laws/{law}", f"law {law}", {"full": "true"} if full else None)
    root, info = res.get("documents"), res.get("info") or {}
    if str((res.get("lawVersion") or {}).get("lawId", info.get("lawId", ""))).upper() != law or not isinstance(root, dict):
        raise SourceError(f"NY Senate Open Legislation answered law {law} with a different or unreadable "
                          "structure; nothing is returned.", 200)
    return law, res, root, info, url


async def get_legislation_toc(id: str) -> Toc:
    law, res, root, info, url = await _tree(id, False)
    entries: list[TocEntry] = []
    _walk(root, 0, entries)
    return Toc(id=law, title=_title(info, law), url=url, entries=entries,
               note=_NOTE + f"Text as of {_scrub((res.get('lawVersion') or {}).get('activeDate', 'an unstated date'))}.")


async def get_legislation_text(id: str) -> LawText:
    law, res, root, info, url = await _tree(id, True)
    parts: list[str] = []
    broken: list[bool] = []

    def walk(n: dict, depth: int) -> None:
        h = _c(" ".join(str(n.get(k) or "") for k in ("docType", "docLevelId", "title")))
        if h:
            parts.append("#" * min(depth + 2, 6) + " " + h)
        if str(n.get("text") or "").strip():
            t, b = _lines(_scrub(str(n["text"]).strip()))
            broken.append(b)
            parts.append(t)
        for c in (n.get("documents") or {}).get("items", []):
            walk(c, depth + 1)
    walk(root, 0)
    as_of = _scrub((res.get("lawVersion") or {}).get("activeDate") or "")
    return LawText(id=law, title=_title(info, law), text="\n\n".join(parts), url=url, as_of=as_of,
                   metadata={"lawType": _c(info.get("lawType") or ""), "chapter": _c(info.get("chapter") or "")},
                   note=(_NOTE + (_BREAKS[0].upper() + _BREAKS[1:] if any(broken) else "")).strip())
