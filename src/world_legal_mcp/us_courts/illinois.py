"""Illinois Supreme Court and Appellate Court opinions, from the Illinois Courts' own site.

Id (after "us-court/illinois/"): the neutral citation printed on the opinion, for example
"2026 IL 132703" (Supreme Court) or "2026 IL App (1st) 252208-U" (Appellate Court, "-U" marks
a Rule 23 order). The site gives no per-opinion page or id that can be read on its own, so the
citation is looked up in the court's two RSS feeds and the PDF named there is read.

What this reaches: the newest 100 opinions of each feed, nothing older. The site's own search
is an ASP.NET postback form; it was not tried and is not used. search_caselaw is a title and
citation match over those 100 items per feed, not a text search.
"""
from __future__ import annotations

import asyncio
import html
import re
import time
from urllib.parse import quote, urlsplit, urlunsplit

from lxml import etree

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.illinoiscourts.gov"
BLOB_HOST = "ilcourtsaudio.blob.core.windows.net"
HOSTS = (HOST, BLOB_HOST)
# robots.txt (read 2026-12-01) has no Crawl-delay; 2 s is our own choice. PDFs redirect to BLOB_HOST,
# which is throttled too because the redirect is followed by hand below.
MIN_INTERVAL = {HOST: 2.0, BLOB_HOST: 2.0}

FEEDS = {
    "supreme": "https://www.illinoiscourts.gov/views/courts/rss/opinions-supreme.aspx",
    "appellate": "https://www.illinoiscourts.gov/views/courts/rss/opinions-appellate.aspx",
}
_NS = {"o": "https://www.illinoiscourts.gov/top-level-opinions/"}
MAX_PDF = 5 * 2**20
FEED_TTL = 300.0

SOURCE = Source(
    name="Illinois Courts (illinoiscourts.gov), Supreme and Appellate Court opinions",
    url="https://www.illinoiscourts.gov/top-level-opinions",
    covers=("caselaw",),
    licence="",
    auth="none",
    rate_limit="No Crawl-delay in robots.txt and no limit measured (checked 2026-12-01); "
               "Fontes waits 2 s between requests to each host.",
    terms_url="",
    warning="Only the newest 100 opinions of each court feed (Supreme; Appellate) can be reached; "
            "older opinions and full-text search are not available here. Slip opinions: the court "
            "may revise them. No terms of use page was found on the site (checked 2026-12-01); "
            "robots.txt allows opinions.",
)

_feeds: dict[str, tuple[float, list[dict]]] = {}

_CITE = re.compile(r"^\d{4} IL(?: App \((?:1st|2d|3d|4th|5th)\))? \d+(?:-U|-UB)?$", re.I)


# Docket number from the head of the PDF. Supreme Court: "(Docket No. 132703)". Appellate: a line
# "No. 2-26-0451" (district-year-number); the trial court's own number ("No. 26-CF-353") has a
# different shape and is not matched. No match means no Docket entry, never a guess.
_DOCKET = (re.compile(r"\(Docket Nos?\. (\d[\d, and&-]*\d)\)"),
           re.compile(r"^Nos?\. (\d-\d{2}-\d{4}(?:\s*(?:,|&|and)\s*\d-\d{2}-\d{4})*)\s*$", re.M | re.I))


def _docket(text: str) -> str:
    head = text[:1500]
    for rx in _DOCKET:
        m = rx.search(head)
        if m:
            return " ".join(m.group(1).split())
    return ""


def _norm(cite: str) -> str:
    return re.sub(r"\s+", " ", str(cite or "")).strip().lower()


def _name(s: str) -> str:
    """Case name from the feed: it is escaped twice and carries <em> tags. Plain text, spaces collapsed."""
    s = html.unescape(html.unescape(s or ""))
    return _http.clean(re.sub(r"<[^>]*>", "", s))


def _iso(d: str) -> str:
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", (d or "").strip())
    return f"{m[3]}-{int(m[1]):02d}-{int(m[2]):02d}" if m else ""


def _parse_feed(data: bytes) -> list[dict]:
    try:
        root = etree.fromstring(data)
    except etree.XMLSyntaxError as e:
        raise SourceError(f"Illinois Courts feed is not readable XML: {e}", "parse") from e
    out = []
    for it in root.iter("item"):
        def f(tag, it=it):
            return _http.clean(it.findtext(f"o:{tag}", default="", namespaces=_NS))
        cite = f("citationnum")
        if not cite:
            continue
        notes = html.unescape(html.unescape(it.findtext("o:notes", default="", namespaces=_NS) or ""))
        m = re.search(r'href="([^"]+)"', notes)
        out.append({"title": _name(f("casename") or it.findtext("title") or ""), "cite": cite,
                    "date": _iso(f("filingdate")), "court": f("court"), "type": f("type"),
                    "pdf": f("pdf") or _http.clean(it.findtext("link")), "summary_url": m[1] if m else ""})
    return out


async def _feed(kind: str) -> list[dict]:
    hit = _feeds.get(kind)
    if hit and time.monotonic() - hit[0] < FEED_TTL:
        return hit[1]
    try:
        r = await _http.get(FEEDS[kind])
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"Illinois Courts feed: {e}", "network") from e
    if r.status_code != 200:
        raise SourceError("Illinois Courts feed failed", r.status_code)
    items = _parse_feed(r.content)
    _feeds[kind] = (time.monotonic(), items)
    return items


def _kind_of(cite: str) -> str:
    return "appellate" if re.search(r"\bIL App\b", cite, re.I) else "supreme"


def _enc(url: str) -> str:
    """The one place every emitted URL is encoded: path percent-encoded (spaces, parentheses), '%' kept."""
    p = urlsplit(url.strip())
    return urlunsplit((p.scheme, p.netloc, quote(p.path, safe="/%"), p.query, ""))


def _safe_pdf_url(url: str) -> str:
    parts = urlsplit(url)
    if parts.scheme != "https" or (parts.hostname or "").lower() != HOST or not parts.path.lower().endswith(".pdf"):
        raise SourceError(f"Illinois Courts feed gave an unexpected PDF address: {url}", "parse")
    return _enc(f"https://{HOST}{parts.path}")


async def _read_pdf(url: str) -> bytes:
    """GET the PDF, following the one redirect to the court's blob store by hand (both hosts throttled)."""
    try:
        r = await _http.get(url, follow_redirects=False, max_bytes=MAX_PDF)
        if r.status_code in (301, 302, 303, 307, 308):
            loc = r.headers.get("location", "")
            if (urlsplit(loc).hostname or "").lower() not in HOSTS or urlsplit(loc).scheme != "https":
                raise SourceError(f"Illinois Courts PDF redirected somewhere unexpected: {loc}", "redirect")
            r = await _http.get(loc, follow_redirects=False, max_bytes=MAX_PDF)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"Illinois Courts PDF: {e}", "network") from e
    if r.status_code == 404:
        raise NotFound("Illinois Courts PDF: not found")
    if r.status_code != 200:
        raise SourceError("Illinois Courts PDF failed", r.status_code)
    return r.content


async def get_decision(id: str) -> Decision:
    cite = _http.clean(id)
    if not _CITE.match(cite):
        raise BadRequest(f"{id!r} is not an Illinois neutral citation. Use e.g. '2026 IL 132703' "
                         "(Supreme Court) or '2026 IL App (1st) 252208-U' (Appellate Court).")
    kind = _kind_of(cite)
    item = next((i for i in await _feed(kind) if _norm(i["cite"]) == _norm(cite)), None)
    if item is None:
        raise NotFound(f"{cite}: not in the newest 100 opinions of the Illinois "
                       f"{'Appellate' if kind == 'appellate' else 'Supreme'} Court feed. "
                       "Older opinions cannot be reached here; this does not show the opinion does not exist.")
    url = _safe_pdf_url(item["pdf"])
    data = await _read_pdf(url)
    try:
        text = await asyncio.to_thread(_http.pdf_text, data)
    except Exception as e:
        raise SourceError(f"Illinois Courts PDF could not be read: {e}", "parse") from e
    meta = {"Citation": item["cite"], "Type": item["type"], "Status": "Slip opinion"}
    docket = _docket(text)
    if docket:
        meta["Docket"] = docket
    if item["summary_url"]:
        meta["Official summary (PDF)"] = _enc(item["summary_url"])
    note = ""
    if re.search(r"-U", item["cite"], re.I):
        note = "Filed as a Rule 23 order (unpublished); check Illinois Supreme Court Rule 23 before citing it."
    if not text:
        note = (note + " " if note else "") + "The PDF has no text layer; open the PDF address for the opinion."
    else:
        # Never return text that does not belong to the citation asked for.
        flat = re.sub(r"\s+", " ", text).lower()
        if _norm(item["cite"]) not in flat and _norm(item["title"]) not in flat:
            raise SourceError(f"The PDF the court links for {item['cite']} does not contain that "
                              "citation or the case name; not returning it.", "mismatch")
    # case_number stays the neutral citation: the feed gives no docket, and the docket is read from the
    # PDF head only when it can be matched (metadata "Docket"). Other adapters put the docket here.
    return Decision(id=item["cite"], title=item["title"], text=text, url=url, court=item["court"],
                    date=item["date"], case_number=item["cite"], metadata=meta, note=note)


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    """Title, citation and court match over the newest ~100 items of each feed. Not a text search."""
    words = [w for w in re.split(r"\s+", (query or "").lower().strip()) if w]
    items: list[dict] = []
    for kind in FEEDS:
        items += await _feed(kind)
    items.sort(key=lambda i: i["date"], reverse=True)
    hits = [i for i in items if all(w in f"{i['title']} {i['cite']} {i['court']} {i['type']}".lower() for w in words)]
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=i["cite"], title=i["title"], court=i["court"], date=i["date"],
                       case_number=i["cite"], url=_enc(i["pdf"])) for i in hits[start:start + limit]]
    note = ("Matched against case name, citation and court only, in the newest ~100 opinions of each of the "
            "Supreme and Appellate Court feeds. No full-text search; older opinions are not reachable here.")
    if not hits:
        note += (" Nothing matched in the listing. This is NOT a finding that no opinion deals with the "
                 "subject: only case names and citations were searched, not the text of opinions.")
    return Results(items=out, total=len(hits), note=note, incomplete=True)
