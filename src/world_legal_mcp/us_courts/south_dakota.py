"""South Dakota Supreme Court opinions, read from the court's own site (ujs.sd.gov).

Source and what was checked (2026-12-01):
  * robots.txt on ujs.sd.gov is "User-agent: * / Allow: /": no Crawl-delay, nothing disallowed.
  * The opinions page and the RSS feed say: the opinions posted are slip (initial) opinions,
    subject to revision and correction; the official opinions are those in the bound North
    Western Reporter volumes. Every answer carries that line.
  * The site footer links a "Disclaimer" (KB0010221) and a "Privacy Policy" on www.sd.gov. The
    Disclaimer, read 2026-12-01 in a browser (the page is JavaScript-only), lets anyone view, copy
    or distribute information on the State's website for personal or informational use; it gives
    no warranty of accuracy and no warranty that materials are free of copyright claims; it says
    nothing about automated access. The privacy notice mentions a "Terms of Use Agreement" that it
    does not link; that agreement was NOT read. Nothing here claims permission beyond the
    Disclaimer's words.
  * The feed https://ujs.sd.gov/supreme-court/opinions/?rss=1 holds the newest 1000 items
    (2014 to today, about 300 KB). Each item has a title "CASE NAME, 2026 S.D. 59", the PDF
    link and the posting date. There is no full-text search that robots/terms were checked
    for, so search here only matches case names and citations inside the feed.

Ids (the part after "us-court/south-dakota/"):
  "2026-SD-59"            the neutral citation (also accepted as "2026 S.D. 59")
  "2015-SD-14@27342"      when the feed lists the same citation twice, the PDF file name
                          (without .pdf) picks one; the plain citation is then refused.
The citation is matched exactly against the feed, and the PDF's own header must show the
same citation, otherwise nothing is returned. (Checked live: the feed titles 2016 S.D. 14 and 15
as "2015 S.D. 14" and "15"; those two are refused, not guessed.)
"""
from __future__ import annotations

import re
import time
from urllib.parse import urlsplit

from lxml import etree

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "ujs.sd.gov"
HOSTS = [HOST]
FEED = f"https://{HOST}/supreme-court/opinions/?rss=1"
PAGE = f"https://{HOST}/supreme-court/opinions/"
MIN_INTERVAL = {HOST: 1.0}
COURT = "Supreme Court of South Dakota"
_FEED_TTL = 3600.0
_MAX_PDF = 5 * 2**20

_DISCLAIMER = ("https://www.sd.gov/cs?id=kb_article_view&sysparm_article=KB0010221"
               "&sys_kb_id=d9449aa41b8c811062c8a8eae54bcbf2&spa=1")

SOURCE = Source(
    name="South Dakota Unified Judicial System: Supreme Court opinions",
    url=PAGE,
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt allows everything and sets no Crawl-delay; we wait 1 s between "
                "requests (our own choice, checked 2026-12)"),
    terms_url=_DISCLAIMER,
    commercial_use=None,
    warning=("Slip opinions, as posted by the court: subject to revision and correction. The "
             "official text is the North Western Reporter, not these PDFs. Only the Supreme "
             "Court, and only the latest 1000 items of the court's feed (2014 on). Terms: the "
             "State's disclaimer (www.sd.gov, KB0010221) lets anyone view, copy or distribute "
             "information on the State's website for personal or informational use; it gives no "
             "warranty of accuracy and no warranty that materials are free of copyright claims. "
             "The Terms of Use Agreement named in the State's privacy notice was not read."),
    official=True,
)

_CITE = re.compile(r"(\d{4})\s*S\s*\.?\s*D\s*\.?\s*(\d+)\b", re.I)
_ID = re.compile(r"^\s*(\d{4})[\s-]*S\s*\.?\s*D\s*\.?[\s-]*(\d+)\s*(?:@\s*([\w.-]+?)(?:\.pdf)?)?\s*$", re.I)
_NS = {"a10": "http://www.w3.org/2005/Atom"}

_feed: tuple[float, list[dict]] | None = None


def _canon(year: str, num: str) -> str:
    return f"{year}-SD-{int(num)}"


def _parse_feed(data: bytes) -> list[dict]:
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    try:
        root = etree.fromstring(data, parser)
    except etree.XMLSyntaxError as e:
        raise SourceError(f"South Dakota feed: not readable ({e})", "format") from e
    items = []
    for it in root.iter("item"):
        title = _http.clean(it.findtext("title") or "")
        link = (it.findtext("link") or "").strip()
        m = _CITE.search(title)
        if not m or urlsplit(link).hostname != HOST or not link.lower().endswith(".pdf"):
            continue   # never invent a citation: an item without one is not addressable
        name = _http.clean(title[:m.start()]).rstrip(",").strip()
        stem = link.rsplit("/", 1)[1][:-4]
        date = (it.findtext("a10:updated", namespaces=_NS) or "")[:10]
        items.append({"cite": f"{m.group(1)} S.D. {int(m.group(2))}", "key": _canon(m.group(1), m.group(2)),
                      "name": name, "url": link, "stem": stem, "date": date})
    if not items:
        raise SourceError("South Dakota feed: no opinions found in it", "format")
    return items


async def _items() -> list[dict]:
    global _feed
    if _feed and time.monotonic() - _feed[0] < _FEED_TTL:
        return _feed[1]
    r = await _http.get_or_raise(FEED, "South Dakota opinions feed", max_bytes=3 * 2**20)
    items = _parse_feed(r.content)
    _feed = (time.monotonic(), items)
    return items


def _dup_keys(items: list[dict]) -> set[str]:
    seen, dup = set(), set()
    for i in items:
        (dup if i["key"] in seen else seen).add(i["key"])
    return dup


def _hit_id(i: dict, dups: set[str]) -> str:
    return f"{i['key']}@{i['stem']}" if i["key"] in dups else i["key"]


def _note(items: list[dict]) -> str:
    dates = sorted(i["date"] for i in items if i["date"])
    span = f" ({dates[0]} to {dates[-1]})" if dates else ""
    return (f"Slip opinions of the South Dakota Supreme Court from the court's own feed of its newest "
            f"{len(items)} items{span}; the official text is the North Western Reporter. Dates are "
            f"the posting dates in the feed. A few feed titles carry typos (a wrong year, odd spacing); "
            f"an opinion is returned only when its own PDF header shows the same citation.")


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("South Dakota ids look like 2026-SD-59 (the neutral citation, 2026 S.D. 59); "
                         "for a citation the court's feed lists twice, 2015-SD-14@27342.")
    key, stem = _canon(m.group(1), m.group(2)), m.group(3)
    items = await _items()
    found = [i for i in items if i["key"] == key]
    if not found:
        raise NotFound(f"South Dakota: {key[:4]} S.D. {int(m.group(2))} is not in the court's opinion "
                       f"feed (newest {len(items)} items; older opinions are not reachable here).")
    if stem:
        found = [i for i in found if i["stem"] == stem]
        if not found:
            raise NotFound(f"South Dakota: no {key} with PDF {stem} in the court's feed.")
    elif len(found) > 1:
        opts = ", ".join(f"{i['name']} ({_hit_id(i, {key})})" for i in found)
        raise BadRequest(f"South Dakota: the feed lists {found[0]['cite']} more than once; "
                         f"pick one by id: {opts}.")
    i = found[0]
    r = await _http.get_or_raise(i["url"], "South Dakota opinion PDF", max_bytes=_MAX_PDF)
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:
        raise SourceError(f"South Dakota opinion PDF could not be read ({type(e).__name__}); open "
                          f"{i['url']} directly.", "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {i['url']} directly.", "format")
    head = _CITE.findall(text[:1500])
    if not any(_canon(y, n) == key for y, n in head):
        raise SourceError(f"The feed lists {i['cite']} for this PDF but the PDF's own header does not show "
                          f"that citation; nothing is returned. Open {i['url']} to check.", "mismatch")
    first = text.split("\n", 1)[0]
    dockets = ", ".join(re.findall(r"#\s*(\d{4,6})", first)) if first.lstrip().startswith("#") else ""
    date, note = i["date"], ("Slip opinion as posted by the court (subject to revision and correction); the "
                             "official text is the North Western Reporter. Date is the posting date in the "
                             "court's feed.")
    fm = re.search(r"OPINION\s+FILED\s+(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})\b", text[:2500], re.I)
    if fm:
        mo, dd, yy = int(fm.group(1)), int(fm.group(2)), int(fm.group(3))
        yy += 2000 if yy < 100 else 0
        if 1 <= mo <= 12 and 1 <= dd <= 31:
            date = f"{yy:04d}-{mo:02d}-{dd:02d}"
            note = ("Slip opinion as posted by the court (subject to revision and correction); the official "
                    f"text is the North Western Reporter. Date is the filing date in the PDF; the court's "
                    f"feed posted it on {i['date']}.")
    meta = {"Citation": i["cite"], "Source file": i["url"],
            "Text status": "Slip opinion from the court's site; the official text is the North Western Reporter"}
    return Decision(
        id=_hit_id(i, _dup_keys(items)), title=i["name"], text=text, url=i["url"], court=COURT,
        date=date, case_number=dockets, metadata=meta, note=note)


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    items = await _items()
    dups = _dup_keys(items)
    words = _http.fold_ascii_ws(query).split()
    hay = [(i, _http.fold_ascii_ws(f"{i['name']} {i['cite']}")) for i in items]
    hits = [i for i, h in hay if all(w in h for w in words)]
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=_hit_id(i, dups), title=i["name"], court=COURT, date=i["date"],
                       case_number=i["cite"], url=i["url"]) for i in hits[start:start + limit]]
    note = _note(items) + " This matches case names and citations only, not the text of the opinions."
    if not hits:
        note += (" Nothing matched in the listing. This is NOT a finding that no opinion deals with the "
                 "subject: only case names and citations were searched, not the text of opinions.")
    return Results(items=out, total=len(hits), incomplete=True, note=note)
