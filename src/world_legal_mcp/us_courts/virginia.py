"""Virginia Supreme Court and published Court of Appeals opinions, from the Virginia courts' own site.

Source and what was checked (2026-12-01):
  * robots.txt on www.vacourts.gov has one group (User-agent: *) that disallows /search/ and some
    system paths, not /opinions/, /static/opinions/ or the listings; it sets no Crawl-delay.
    robots.txt on webdev.vacourts.gov (where the listings are served from) holds only comments and
    sets nothing. The site's own search (/search/) is never used.
  * No terms, copyright or disclaimer page was found on vacourts.gov (/terms and /privacy answer
    404, the footer links none). Nothing here claims permission beyond robots.txt, and every
    answer says so.
  * Two listings, each one big HTML page (about 2.7 MB and 1.8 MB), newest first, with record
    number, case name, date and a PDF link: https://www.vacourts.gov/scndex (Supreme Court of
    Virginia, back to 1995) and https://www.vacourts.gov/wpcap (published Court of Appeals of
    Virginia, back to 1995). Both redirect to webdev.vacourts.gov. The unpublished Court of
    Appeals listing (/wpcau) is not read. Each listing is read at most once an hour.
  * The PDF address is always the link the listing gives, never built from a record number
    (18 Supreme Court links carry a trailing letter).

Ids (the part after "us-court/virginia/"):
  Supreme Court   "250051"     the six-digit record number
  Court of Appeals "2181-25-4"  the record number as the opinion prints it (2181254 also works)
  When one record number is listed with more than one PDF (an opinion and a later order), the id
  ends in "@" and the PDF file name without .pdf, e.g. "260169@1260169d"; the plain record number
  is then refused with the choices. The shape of the number picks the court. The opinion's own
  header must show the record number, otherwise nothing is returned.
"""
from __future__ import annotations

import datetime
import html
import re
import time
from urllib.parse import urljoin

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.vacourts.gov"
HOSTS = [HOST, "webdev.vacourts.gov"]
BASE = f"https://{HOST}/"
INDEX = {"supreme": f"{BASE}scndex", "appeals": f"{BASE}wpcap"}
MIN_INTERVAL: dict[str, float] = {}   # robots.txt states no Crawl-delay: the project default applies
PAGE = f"{BASE}opinions/home"
COURTS = {"supreme": "Supreme Court of Virginia", "appeals": "Court of Appeals of Virginia"}
_DIR = {"supreme": "opnscvwp", "appeals": "opncavwp"}
_TTL = 3600.0
_MAX_LIST = 5 * 2**20
_MAX_PDF = 5 * 2**20

NOTE = ("No terms page was found on vacourts.gov (checked 2026-12-01), so nothing here claims permission beyond "
        "robots.txt; these are the court's own posted opinions, shown as the court posts them (later corrections "
        "or orders can change them; check the court's PDF).")

SOURCE = Source(
    name="Virginia Judicial System (vacourts.gov): Supreme Court and Court of Appeals opinions",
    url=PAGE,
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt on both hosts sets no Crawl-delay; Fontes uses the project's default spacing between "
                "requests, and reads each of the two big listings at most once an hour (checked 2026-12-01)"),
    terms_url="",
    commercial_use=None,
    warning=("No terms page was found on vacourts.gov (checked 2026-12-01): nothing is claimed beyond what robots.txt "
             "allows, and these are the court's own posted opinions as the court posts them. Only the Supreme Court "
             "and the published Court of Appeals opinions; the unpublished Court of Appeals opinions are not read. "
             "No text search: only names, record numbers and dates in the court's listings can be searched."),
    official=True,
)

_ID = re.compile(r"^\s*(?:record\s+nos?\.?\s*)?(\d{6}|\d{4}-?\d{2}-?\d)\s*(?:@\s*([\w.-]+?)(?:\.pdf)?)?\s*$", re.I)
_PARA = re.compile(r"(?=<p[\s>])", re.I)
_NAME = re.compile(r"<b>(.*?)</b>\s*(\d\d)/(\d\d)/(\d{4})", re.S | re.I)
_HREF = re.compile(r'<a\s+href="(opinions/(opnscvwp|opncavwp)/([^"/]+)\.pdf)"', re.I)
_TAGS = re.compile(r"<[^>]*>")
_REC = re.compile(r"Record\s+Nos?\.?\s*(\d[\d-]*(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+)\d[\d-]*)*)", re.I)
_MONTHS = {m: i for i, m in enumerate("january february march april may june july august september october "
                                      "november december".split(), 1)}
_MON = "(" + "|".join(_MONTHS) + ")"
_DATE_A = re.compile(rf"\b{_MON}\s+(\d{{1,2}}),?\s+(\d{{4}})\b", re.I)
_DATE_B = re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)\s+day\s+of\s+{_MON},?\s+(\d{{4}})\b", re.I)
_PLACEHOLDER = "8888881"   # the Court of Appeals listing's "Cases Appealed to Supreme Court of Virginia" line, not an opinion

_lists: dict[str, tuple[float, list[dict]]] = {}


def _shape(label: str, which: str) -> str:
    """The record number as the court prints it, or '' when the label is not one."""
    if which == "supreme":
        return label if re.fullmatch(r"\d{6}", label) else ""
    return f"{label[:4]}-{label[4:6]}-{label[6]}" if re.fullmatch(r"\d{7}", label) else ""


def _parse(data: bytes, which: str) -> list[dict]:
    page = data.decode("utf-8", "replace")
    items: dict[tuple[str, str], dict] = {}
    for chunk in _PARA.split(page):
        nm, hr = _NAME.search(chunk), _HREF.search(chunk)
        if not nm or not hr or hr[2].lower() != _DIR[which]:
            continue
        # the first link in a row is the opinion; a row that is part of a combined case links the lead's PDF
        label = _http.clean(html.unescape(_TAGS.sub(" ", chunk[:nm.start()])))
        record = _shape(label, which)
        stem = hr[3]
        if not record or stem == _PLACEHOLDER:
            continue   # never invent a record number: a row without one is not addressable
        try:
            date = datetime.date(int(nm[4]), int(nm[2]), int(nm[3])).isoformat()
        except ValueError:
            date = ""
        name = _http.clean(html.unescape(_TAGS.sub("", nm[1])))
        it = items.setdefault((record, stem), {
            "which": which, "record": record, "stem": stem, "url": urljoin(BASE, hr[1]), "names": [], "dates": []})
        if name and name not in it["names"]:
            it["names"].append(name)
        if date and date not in it["dates"]:
            it["dates"].append(date)
    out = [i for i in items.values() if i["names"]]
    if not out:
        raise SourceError(f"Virginia {COURTS[which]} listing: no opinions found in it (the page may have changed).",
                          "format")
    count: dict[str, int] = {}
    for i in out:
        count[i["record"]] = count.get(i["record"], 0) + 1
    for i in out:
        i["id"] = f"{i['record']}@{i['stem']}" if count[i["record"]] > 1 else i["record"]
    return out


async def _items(which: str) -> list[dict]:
    got = _lists.get(which)
    if got and time.monotonic() - got[0] < _TTL:
        return got[1]
    r = await _http.get_or_raise(INDEX[which], f"Virginia {COURTS[which]} listing", max_bytes=_MAX_LIST)
    items = _parse(r.content, which)
    _lists[which] = (time.monotonic(), items)
    return items


def _records(text: str) -> set[str]:
    out: set[str] = set()
    for m in _REC.finditer(text[:1500]):
        out.update(t.replace("-", "") for t in re.findall(r"\d[\d-]*", m[1]))
    return out


def _pdf_dates(text: str) -> set[str]:
    out = set()
    head = text[:3000]
    for mon, day, year in [(a[0], a[1], a[2]) for a in _DATE_A.findall(head)] + \
                          [(a[1], a[0], a[2]) for a in _DATE_B.findall(head)]:
        try:
            out.add(datetime.date(int(year), _MONTHS[mon.lower()], int(day)).isoformat())
        except ValueError:
            pass
    return out


def _us(date: str) -> str:
    return f"{date[5:7]}/{date[8:10]}/{date[:4]}" if date else ""


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Virginia ids are the record number: six digits for the Supreme Court (250051), or "
                         "like 2181-25-4 for the Court of Appeals; when one record has several PDFs, "
                         "260169@1260169d.")
    digits, stem = m[1].replace("-", ""), m[2]
    which = "supreme" if len(digits) == 6 else "appeals"
    record = _shape(digits, which)
    items = await _items(which)
    found = [i for i in items if i["record"] == record]
    if not found:
        raise NotFound(f"Virginia: record No. {record} is not in the {COURTS[which]} listing "
                       f"({len(items)} entries).")
    if stem:
        found = [i for i in found if i["stem"] == stem]
        if not found:
            raise NotFound(f"Virginia: no listing of record No. {record} with PDF {stem}.")
    elif len(found) > 1:
        raise BadRequest(f"Virginia: record No. {record} is listed with more than one PDF; pick one by id: "
                         + ", ".join(f"{i['names'][0]} ({i['id']})" for i in found) + ".")
    i = found[0]
    r = await _http.get_or_raise(i["url"], "Virginia opinion PDF", max_bytes=_MAX_PDF)
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:
        raise SourceError(f"Virginia opinion PDF could not be read ({type(e).__name__}); open {i['url']} "
                          "directly.", "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {i['url']} directly.", "format")
    if digits not in _records(text):
        raise SourceError(f"The listing gives this PDF for record No. {record} but the PDF's own header does not "
                          f"show that record number; nothing is returned. Open {i['url']} to check.", "mismatch")
    dates = i["dates"]
    if len(dates) == 1:
        date, dnote = dates[0], "Date is the date in the court's listing."
    else:
        both = [d for d in dates if d in _pdf_dates(text)]
        date = both[0] if both else ""
        dnote = ("Date is the one the PDF's header shows, among the listing dates." if date else
                 "The listing shows this PDF on several dates and the PDF's header date was not shown among "
                 "them, so no single date is given.")
    meta = {"Record No.": record, "Source file": i["url"], "Listing dates": ", ".join(dates) or "none"}
    if len(i["names"]) > 1:
        meta["Also listed as"] = "; ".join(i["names"][1:])
    return Decision(id=i["id"], title=i["names"][0], text=text, url=i["url"], court=COURTS[which], date=date,
                    case_number=record, metadata=meta, note=f"{NOTE} {dnote}")


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    items = [*await _items("supreme"), *await _items("appeals")]
    words = _http.fold_ascii_ws(query).split()

    def hay(i: dict) -> str:
        dates = " ".join(f"{d} {_us(d)}" for d in i["dates"])
        return _http.fold_ascii_ws(f"{' '.join(i['names'])} {i['record']} {i['record'].replace('-', '')} {dates}")

    hits = [i for i in items if all(w in hay(i) for w in words)]
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=i["id"], title=i["names"][0], court=COURTS[i["which"]],
                       date=i["dates"][0] if len(i["dates"]) == 1 else "", case_number=i["record"], url=i["url"])
           for i in hits[start:start + limit]]
    note = (f"This search matches names, record numbers and dates in the court's two listings ({len(items)} entries: Supreme Court of "
            "Virginia and published Court of Appeals of Virginia, back to 1995), not the text of the opinions; "
            "the unpublished Court of Appeals opinions are not searched. " + NOTE)
    if not hits:
        note += (" Nothing matched in the listings. This is NOT a finding that no opinion deals with the subject: "
                 "only case names, record numbers and dates were searched, not the text of opinions.")
    return Results(items=out, total=len(hits), incomplete=True, note=note)
