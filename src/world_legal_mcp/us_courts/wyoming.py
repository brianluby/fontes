"""Wyoming Supreme Court opinions, listed from the court's own opinions host (opinions.courts.state.wy.us).

Source and what was checked (2026-12-03):
  * The court's page https://www.wyocourts.gov/wy-supreme-court-opinions/ fills its table from
    https://opinions.courts.state.wy.us/Home/GetOpinions?StartDate=..&EndDate=..&Appellant=..&Appellee=..
    (JSON, no key). One request with a wide date range returned all 3573 opinions from 2006-01-04 to
    2026-11-25 (882 KB). Each row: OpinionID ("2026 WY 117"), date_heard, Appellant, Appellee,
    DocketNumber, DocumentName (the PDF file name). A consolidated appeal is one row per docket with
    the same OpinionID and PDF; those rows are merged here.
  * https://opinions.courts.state.wy.us/robots.txt answers 404 (no robots.txt), so nothing is disallowed
    and there is no Crawl-delay. The host's home page is an unmodified ASP.NET template with no terms.
    wyocourts.gov has no terms page that was found (/privacy-policy/ is 404; the footer links only a
    social media terms page). This endpoint is not a documented API.
  * The PDFs live on another host (stwjbopinions.blob.core.usgovcloudapi.net/wsc-opinions/, an Azure
    government blob store). Checked 2026-12-03: /robots.txt answers 400 (an Azure XML error, no robots
    file), so nothing is disallowed and there is no Crawl-delay; no terms or copyright page exists on the
    host, and three PDFs read (2026 WY 112, 2024 WY 139, 2006 WY 1) carry no copyright notice, only a
    "NOTICE: This opinion is subject to formal revision before publication in Pacific Reporter Third".
    Each PDF has a text layer; its second line is the neutral citation ("2026 WY 112"). get_decision reads
    one PDF per request (no cache), and returns its text only when that header line equals the requested
    citation. Older PDFs may have no text layer (then metadata and the link only).

Official or not: neither the court's page nor the opinions host nor the PDFs say the listed text is the official
opinion (the PDFs say they are subject to formal revision), so SOURCE.official is False.

Ids: "2026-WY-117" (the neutral citation, also accepted as "2026 WY 117"), exactly as the court lists it.
"""
from __future__ import annotations

import re
import time
from datetime import datetime, timezone
from urllib.parse import quote
from zoneinfo import ZoneInfo

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "opinions.courts.state.wy.us"
PAGE = "https://www.wyocourts.gov/wy-supreme-court-opinions/"
PDF_HOST = "stwjbopinions.blob.core.usgovcloudapi.net"
HOSTS = [HOST, PDF_HOST]
MIN_INTERVAL = {HOST: 1.0, PDF_HOST: 1.0}
COURT = "Supreme Court of Wyoming"
_PDF_BASE = f"https://{PDF_HOST}/wsc-opinions/"
_PDF_MAX = 5 * 2**20
_TTL = 3600.0
_FIRST_YEAR = 2006

SOURCE = Source(
    name="Wyoming Judicial Branch: Supreme Court opinions",
    url=PAGE,
    covers=("caselaw",),
    auth="none",
    rate_limit=("the opinions host has no robots.txt (404), so no Crawl-delay; we wait 1 s between requests "
                "(our own choice, checked 2026-12) on both hosts, and read the whole list in one request, kept "
                "for an hour; a PDF host with no robots.txt (400) is read one PDF per request"),
    terms_url=PAGE,
    commercial_use=None,
    warning=("Supreme Court only, 2006 on. get_decision returns the text of the opinion PDF (read per request, "
             "not cached, from the start of the PDF; the text is returned only when the PDF's header citation "
             "matches the id, and older scans may give no text). Search matches party names, docket numbers "
             "and citations, not the text. The PDF host stwjbopinions.blob.core.usgovcloudapi.net has no "
             "robots.txt (it answers 400) and no terms page, and the PDFs read carried no copyright notice "
             "(only 'subject to formal revision before publication in Pacific Reporter Third'). No terms of "
             "use were found on the court's sites (wyocourts.gov /privacy-policy/ is 404, the opinions host "
             "has no robots.txt and no terms page); the list endpoint is the one the court's own page "
             "uses, not a documented API."),
    official=False,
)

_ID = re.compile(r"^\s*(\d{4})[\s-]*WY[\s-]*(\d+)\s*$", re.I)
_DENVER = ZoneInfo("America/Denver")
_list: tuple[float, list[dict]] | None = None


def _key(year, num) -> str:
    return f"{int(year)}-WY-{int(num)}"


def _date(raw: str) -> str:
    m = re.search(r"-?\d+", raw or "")
    if not m:
        return ""
    return datetime.fromtimestamp(int(m.group()) / 1000, timezone.utc).astimezone(_DENVER).date().isoformat()


def _parse(data: bytes) -> list[dict]:
    import json
    try:
        rows = json.loads(data)
    except ValueError as e:
        raise SourceError(f"Wyoming opinion list: not readable ({e})", "format") from e
    if not isinstance(rows, list):
        raise SourceError("Wyoming opinion list: unexpected shape", "format")
    out: dict[str, dict] = {}
    for r in rows:
        m = _ID.match(str(r.get("OpinionID") or ""))
        doc = str(r.get("DocumentName") or "")
        if not m or not doc.lower().endswith(".pdf"):
            continue   # never invent a citation: a row without one is not addressable
        k = _key(m.group(1), m.group(2))
        docket = _http.clean(str(r.get("DocketNumber") or ""))
        if k in out:
            if docket and docket not in out[k]["dockets"]:
                out[k]["dockets"].append(docket)
            continue
        a, b = _http.clean(str(r.get("Appellant") or "")), _http.clean(str(r.get("Appellee") or ""))
        out[k] = {"key": k, "cite": f"{int(m.group(1))} WY {int(m.group(2))}", "title": f"{a} v. {b}".strip(),
                  "dockets": [docket] if docket else [], "date": _date(str(r.get("date_heard") or "")),
                  "url": _PDF_BASE + quote(doc)}
    if not out:
        raise SourceError("Wyoming opinion list: no opinions found in it", "format")
    return list(out.values())


async def _items() -> list[dict]:
    global _list
    if _list and time.monotonic() - _list[0] < _TTL:
        return _list[1]
    end = datetime.now(timezone.utc).date().isoformat()
    url = (f"https://{HOST}/Home/GetOpinions?StartDate={_FIRST_YEAR}-01-01&EndDate={end}"
           "&Appellant=&Appellee=")
    r = await _http.get_or_raise(url, "Wyoming opinion list", max_bytes=3 * 2**20)
    items = _parse(r.content)
    _list = (time.monotonic(), items)
    return items


def _note(items: list[dict]) -> str:
    dates = sorted(i["date"] for i in items if i["date"])
    span = f" ({dates[0]} to {dates[-1]})" if dates else ""
    return (f"Wyoming Supreme Court opinions as the court lists them{span}: {len(items)} opinions. The "
            "date is the court's date_heard field. get_decision returns the text of the PDF.")


def _header_key(text: str) -> str:
    """The neutral citation printed on its own line near the top of the PDF, as an id; '' if none."""
    for ln in text[:800].splitlines():
        m = _ID.match(ln)
        if m:
            return _key(m.group(1), m.group(2))
    return ""


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Wyoming ids look like 2026-WY-117 (the neutral citation, 2026 WY 117).")
    key = _key(m.group(1), m.group(2))
    items = await _items()
    i = next((x for x in items if x["key"] == key), None)
    if not i:
        raise NotFound(f"Wyoming: {m.group(1)} WY {int(m.group(2))} is not in the "
                       f"court's list of opinions ({_FIRST_YEAR} on).")
    meta = {"Citation": i["cite"], "PDF": i["url"]}
    r = await _http.get_or_raise(i["url"], f"Wyoming opinion {i['cite']}", max_bytes=_PDF_MAX)
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:  # unreadable PDF
        raise SourceError(f"Wyoming opinion {i['cite']}: the PDF could not be read ({e})", "format") from e
    note = "Text of the opinion PDF as the court publishes it; read per request, not cached."
    if not text:
        note = "The PDF has no text layer (a scan): no text returned; read the PDF at the link."
    elif i["key"] != _header_key(text):
        raise SourceError(f"Wyoming: the PDF listed for {i['cite']} does not carry that citation in its "
                          "header, so its text was not returned; read the PDF at the link.", "format")
    return Decision(id=i["key"], title=i["title"], text=text, url=i["url"], court=COURT, date=i["date"],
                    case_number=", ".join(i["dockets"]), metadata=meta, note=note)


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    items = await _items()
    q = (query or "").strip()
    cm = _ID.match(q)
    if cm:
        key = _key(cm.group(1), cm.group(2))
        hits = [i for i in items if i["key"] == key]
    else:
        words = _http.fold_ascii_ws(q).split()
        hay = [(i, _http.fold_ascii_ws(f"{i['title']} {i['cite']} {' '.join(i['dockets'])}")) for i in items]
        hits = [i for i, h in hay if all(w in h for w in words)]
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=i["key"], title=i["title"], court=COURT, date=i["date"], case_number=i["cite"],
                       snippet="Dockets: " + ", ".join(i["dockets"]) if i["dockets"] else "", url=i["url"],
                       has_text=True) for i in hits[start:start + limit]]
    note = _note(items) + " This matches party names, docket numbers and citations only, not the text."
    if not hits:
        note += (" Nothing matched. This is NOT a finding that no opinion deals with the subject: only "
                 "names, dockets and citations were searched, not the text of opinions.")
    return Results(items=out, total=len(hits), incomplete=True, note=note)
