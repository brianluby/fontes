"""Delaware court opinions and orders, read from the Judiciary's own site (courts.delaware.gov).

Source and what was checked (2026-12-03):
  * robots.txt on courts.delaware.gov is "User-agent: *" followed by Disallow lines for nine named
    download ids (/opinions/download.aspx?ID=144670, 135640, 80280, 160340, 213920, 71240, 206330,
    203680, 237150), one Superior Court PDF and /_declt. No Crawl-delay. Recorded for information;
    robots.txt does not decide whether Fontes fetches an opinion (the terms below and the 1 s spacing do).
  * Terms of Use (https://courts.delaware.gov/terms.aspx): "Although the information on the site is
    believed to be correct, its accuracy cannot be guaranteed." and, under Copyright Notice, "All
    rights, including any copyright or other proprietary interest of the State of Delaware, in the
    information and material contained in this web site are reserved." and "To obtain any required
    permission to reproduce or otherwise use information (text or graphic) contained on the
    Judiciary web site, submit the specifics of your request to the State Court Administrator."
    The page says nothing about robots, scrapers or automated access. Nothing here claims
    permission beyond what the terms say; the maintainer should decide whether the reservation is met by
    fetching one opinion per user request and storing nothing, which is all this module does.
  * The opinions page (https://courts.delaware.gov/opinions/index.aspx, paragraph under the heading
    "Opinions and Orders", read 2026-12-03) says, verbatim: "Please note: These electronic orders may contain computer-generated errors or other deviations from the official printed versions. In case of discrepancies between the print and electronic versions of orders, the print version controls. In case of discrepancies between the print and electronic versions of orders and any later official version of them, the later version controls."
  * The listing https://courts.delaware.gov/opinions/index.aspx takes GET parameters (court `ag`,
    `period`, `year`, `results` 25/50/100, search text `ss`, `page`); the page's own script builds
    that URL. Each row has parties, date, file number, court, type, judicial officer and a one-line
    summary, and links /opinions/download.aspx?id=N, a PDF with a text layer. The search box takes
    25 characters and matched party names and the summary line (checked: "Reargument" found orders
    whose summary has it); it is not a full-text search.
  * An unknown id answers HTTP 200 with an HTML page, not a PDF: that is treated as not found.

Ids (the part after "us-court/delaware/"): the site's own download id, e.g. "404290". The id is not
printed inside the PDF, so the check is that the bytes are a PDF with a text layer whose first lines
are a Delaware court heading ("IN THE COURT OF CHANCERY OF THE STATE OF DELAWARE"); anything else is
refused. The title, the parties and the file number printed in the PDF are not reliably separable, so
get_decision titles a result by court and file number; search hits carry the site's own party names.
"""
from __future__ import annotations

import re
from datetime import date as _date, datetime
from urllib.parse import quote

from lxml import html as lxml_html

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "courts.delaware.gov"
HOSTS = [HOST]
BASE = f"https://{HOST}"
LIST = f"{BASE}/opinions/index.aspx"
DOWNLOAD = f"{BASE}/opinions/download.aspx?id="
MIN_INTERVAL = {HOST: 1.0}
COURT = "Delaware courts"
_MAX_PDF = 5 * 2**20

COURTS = {
    "supreme": "Supreme Court", "chancery": "Court of Chancery", "superior": "Superior Court",
    "family": "Family Court", "common-pleas": "Court of Common Pleas", "jp": "Justice Of The Peace Court",
}

_COPYRIGHT = ("Delaware Judiciary Terms of Use, Copyright Notice: \"All rights, including any copyright or other "
              "proprietary interest of the State of Delaware, in the information and material contained in this "
              "web site are reserved.\" and \"To obtain any required permission to reproduce or otherwise use "
              "information (text or graphic) contained on the Judiciary web site, submit the specifics of your "
              "request to the State Court Administrator.\"")

_NOTICE = ("Please note: These electronic orders may contain computer-generated errors or other deviations from the official printed versions. In case of discrepancies between the print and electronic versions of orders, the print version controls. In case of discrepancies between the print and electronic versions of orders and any later official version of them, the later version controls.")
_NOTICE_URL = f"{BASE}/opinions/index.aspx"

_NOTE = (f"The court's opinions page ({_NOTICE_URL}) says: \"{_NOTICE}\" " + _COPYRIGHT)

SOURCE = Source(
    name="Delaware Judiciary: opinions and orders",
    url=f"{BASE}/opinions/",
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt sets no Crawl-delay (it lists nine download ids as disallowed; noted, not applied); "
                "we wait 1 s between requests (our own choice, checked 2026-12)"),
    terms_url=f"{BASE}/terms.aspx",
    licence=_COPYRIGHT,
    commercial_use=None,
    warning=("Opinions and orders as posted by the Delaware Judiciary (PDF). The court's opinions page ("
             f"{_NOTICE_URL}) says: \"{_NOTICE}\" The Terms of Use say: \"Although the information on the site is believed "
             "to be correct, its accuracy cannot be guaranteed.\" and \"All rights, including any copyright or "
             "other proprietary interest of the State of Delaware, in the information and material contained in "
             "this web site are reserved.\" and \"To obtain any required permission to reproduce or otherwise use "
             "information (text or graphic) contained on the Judiciary web site, submit the specifics of your "
             "request to the State Court Administrator.\" They say nothing about automated access, and this "
             "server claims no permission beyond the terms: it fetches one opinion when you ask and stores "
             "nothing; the maintainer should decide whether that fits the reservation. The search matches party "
             "names and the court's one-line summary, not the full text, and the box takes 25 characters."),
    official=True,
)

_ID = re.compile(r"^\s*(\d{1,9})\s*$")
_HEAD = re.compile(r"IN THE\b.{0,80}?COURT|COURT OF (?:CHANCERY|COMMON PLEAS)|SUPREME COURT|SUPERIOR COURT|FAMILY COURT",
                   re.I | re.S)
_COURT_BY_HEAD = [("COURT OF CHANCERY", "Court of Chancery"), ("SUPREME COURT", "Supreme Court"),
                  ("SUPERIOR COURT", "Superior Court"), ("FAMILY COURT", "Family Court"),
                  ("COURT OF COMMON PLEAS", "Court of Common Pleas"), ("JUSTICE OF THE PEACE", "Justice Of The Peace Court")]
_DOCKET = re.compile(r"(?:C\.\s?A\.\s*)?No\.?\s*([0-9][^\n§)]*?)\s*(?:\n|$|§)")
_DECIDED = re.compile(r"Decided:\s*([A-Z][a-z]+\.? \d{1,2}, \d{4})")


def _iso_long(s: str) -> str:
    for f in ("%B %d, %Y", "%b %d, %Y", "%b. %d, %Y"):
        try:
            return datetime.strptime(s, f).date().isoformat()
        except ValueError:
            pass
    return ""


def _iso_us(s: str) -> str:
    try:
        return datetime.strptime(s.strip(), "%m/%d/%Y").date().isoformat()
    except ValueError:
        return ""


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Delaware ids are the site's own download number, like 404290 (from a search hit).")
    n = int(m.group(1))
    url = f"{DOWNLOAD}{n}"
    r = await _http.get_or_raise(url, "Delaware opinion", max_bytes=_MAX_PDF)
    if not r.content.startswith(b"%PDF"):
        raise NotFound(f"Delaware: the court's site has no opinion with id {n} (it answered with a web page, "
                       "not a PDF).")
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:
        raise SourceError(f"Delaware opinion PDF could not be read ({type(e).__name__}); open {url} directly.",
                          "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {url} directly.", "format")
    head = text[:1200]
    if not _HEAD.search(head[:600]):
        raise SourceError(f"The file served for id {n} does not start with a court heading; nothing is "
                          f"returned. Open {url} to check.", "mismatch")
    up = head.upper()
    court = next((name for key, name in _COURT_BY_HEAD if key in up), "Delaware court")
    dm = _DOCKET.search(head)
    docket = _http.clean(dm.group(1)) if dm else ""
    dd = _DECIDED.search(head)
    date = _iso_long(dd.group(1)) if dd else ""
    title = f"{court} {docket}".strip() if docket else f"{court} opinion {n}"
    meta = {"Court site id": str(n), "Source file": url,
            "Text status": "Electronic copy from the court's site; see the note for the court's own notice"}
    return Decision(id=str(n), title=title, text=text, url=url, court=court, date=date,
                    case_number=docket, metadata=meta, note=_NOTE)


def _params(query: str, limit: int, page: int, filters: dict) -> str:
    court = filters.get("court")
    ag = "All Courts"
    if court:
        key = str(court).strip().lower().replace(" ", "-")
        if key not in COURTS:
            raise BadRequest(f"Delaware court filter must be one of: {', '.join(COURTS)}.")
        ag = COURTS[key]
    year = filters.get("year")
    if year:
        try:
            y = int(year)
        except (TypeError, ValueError):
            raise BadRequest("Delaware year filter must be a four-digit year.") from None
        period = f"period=year&year={y}"
    else:
        period = f"period={_date.today().year}"      # the site's own "This year"
    results = 25 if limit <= 25 else 50 if limit <= 50 else 100
    return (f"{LIST}?ag={quote(ag)}&typ=&div=&{period}&results={results}&ss={quote(query)}"
            f"&srt=&srtord=&page={max(page, 1)}")


def _parse(data: bytes) -> list[DecisionHit]:
    doc = lxml_html.fromstring(data)
    hits = []
    for tr in doc.iter("tr"):
        tds = tr.findall("td")
        a = tr.find(".//a[@href]")
        if len(tds) < 6 or a is None or "download.aspx" not in a.get("href", ""):
            continue
        mid = re.search(r"id=(\d+)", a.get("href"), re.I)
        if not mid:
            continue
        cells = [_http.clean(td.text_content()) for td in tds]
        hits.append(DecisionHit(id=mid.group(1), title=cells[0], court=cells[3], date=_iso_us(cells[1]),
                                case_number=cells[2], snippet=" | ".join(c for c in (cells[4], cells[5], cells[6] if len(cells) > 6 else "") if c),
                                url=f"{DOWNLOAD}{mid.group(1)}"))
    return hits


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    q = _http.clean(query)
    if len(q) > 25:
        raise BadRequest("Delaware's search box takes at most 25 characters; use a party name or a short phrase.")
    r = await _http.get_or_raise(_params(q, limit, page, filters or {}), "Delaware opinions listing",
                                 max_bytes=3 * 2**20)
    hits = _parse(r.content)[:limit]
    note = ("Delaware court opinions and orders from the Judiciary's own list; the search matches party names "
            "and the court's one-line summary, not the full text. Without a year filter only this year is "
            "listed. The court's opinions page (" + _NOTICE_URL + ") says: \"" + _NOTICE + "\" " + _COPYRIGHT)
    if not hits:
        note += (" Nothing matched. This is NOT a finding that no opinion deals with the subject: the full "
                 "text was not searched.")
    return Results(items=hits, total=None, note=note, incomplete=True)
