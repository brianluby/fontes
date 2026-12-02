"""Colorado Supreme Court opinions, read from the Colorado Judicial Branch's own site.

Source and what was checked (2026-12-02):
  * www.coloradojudicial.gov/robots.txt (Drupal default plus "Disallow: /search/", "/dockets",
    "/sealed-case"): no Crawl-delay; the opinions list, its /node/ pages and /system/files/ PDFs
    are not disallowed. (courts.state.co.us, the old host, now redirects here.)
  * No terms-of-use, disclaimer or copyright page was found: the footer, the A-Z directory and the
    "Access Guide to Public Records" were read. The Access Guide speaks only of requests for
    compiled data not tied to a case (Chief Justice Directive 05-01). Nothing here claims
    permission beyond robots.txt, and every answer says the written terms were not found.
  * https://www.coloradojudicial.gov/supreme-court/opinions is a hand-edited list: a date line,
    then rows "26 CO 72, 25SC165 Crabtree, Charles v. People", each citation linking to a /node/
    page, which links the PDF under /system/files/opinions-YYYY-MM/. Only recent opinions are
    listed (mid-2025 on). Older opinions and ALL Court of Appeals opinions are only in "Colorado
    Case Law Search" (research.coloradojudicial.gov), run by vLex; it was not read and is not used.
  * Rows that share a paragraph with another row, rows without a /node/ link, and the /media/
    link of one 2025 row are not addressable here and are skipped.

Ids (the part after "us-court/colorado/"):
  "2026-CO-72"           the neutral citation (also accepted as "2026 CO 72", "26CO72")
  "2026-CO-67M-2"        a modified opinion keeps its suffix
  "2026-CO-37@24SA315"   when one citation heads two separate pages, the docket picks one
The citation is matched exactly against the list, and the PDF's own header must show the same
citation and one of the listed docket numbers, otherwise nothing is returned.
"""
from __future__ import annotations

import re
import time
from urllib.parse import unquote, urljoin, urlsplit

from lxml import html as lxml_html

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.coloradojudicial.gov"
HOSTS = [HOST]
LISTING = f"https://{HOST}/supreme-court/opinions"
MIN_INTERVAL = {HOST: 1.0}
COURT = "Colorado Supreme Court"
_LIST_TTL = 3600.0
_MAX_PDF = 5 * 2**20

SOURCE = Source(
    name="Colorado Judicial Branch: Supreme Court opinions",
    url=LISTING,
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt sets no Crawl-delay; we wait 1 s between requests (our own choice, "
                "checked 2026-12)"),
    terms_url=f"https://{HOST}/access-guide-public-records",
    commercial_use=None,
    warning=("Slip opinions as posted by the court's website: subject to modification, rehearing, "
             "withdrawal or clerical correction. Only the Supreme Court, and only the opinions on the "
             "court's current list (mid-2025 on): older opinions and all Court of Appeals opinions are "
             "only in the vLex-run Colorado Case Law Search, which is not used here. No terms-of-use "
             "page was found on the site; only robots.txt (which allows these pages) was checked."),
    official=True,
)

_CITE = r"(\d{2}|\d{4})\s*CO\s*0*(\d+)(M(?:-\d+)?)?(?![\w])"
_CITE_RE = re.compile(_CITE, re.I)
_ID = re.compile(rf"^\s*(\d{{2}}|\d{{4}})[\s-]*CO[\s-]*0*(\d+)(M(?:-\d+)?)?\s*(?:@\s*(\w+))?\s*$", re.I)
_DOCKET = re.compile(r"\b(\d{2}[A-Z]{2}\d+)\b", re.I)
_DATE = re.compile(r"^(January|February|March|April|May|June|July|August|September|October|November|"
                   r"December)\s+(\d{1,2}),\s*(\d{4})$")
_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
           "October", "November", "December"]
_PDF_DATE = re.compile(r"\b(" + "|".join(_MONTHS) + r")\s+(\d{1,2}),\s*(\d{4})\b")

_list: tuple[float, list[dict]] | None = None


def _key(year: str, num: str, suffix: str | None) -> str:
    y = int(year) + (2000 if len(year) == 2 else 0)
    return f"{y}-CO-{int(num)}{(suffix or '').upper()}"


def _iso(m: re.Match) -> str:
    return f"{int(m.group(3)):04d}-{_MONTHS.index(m.group(1)) + 1:02d}-{int(m.group(2)):02d}"


def _text(el) -> str:
    return re.sub(r"\s+", " ", el.text_content().replace("\xa0", " ")).strip()


def _parse_list(data: bytes) -> list[dict]:
    try:
        root = lxml_html.fromstring(data)
    except Exception as e:
        raise SourceError(f"Colorado opinions list: not readable ({e})", "format") from e
    date, rows = "", {}
    for p in root.iter("p"):
        t = _text(p)
        dm = _DATE.match(t)
        if dm:
            date = _iso(dm)
            continue
        for a in p.iter("a"):
            href = a.get("href") or ""
            sp = urlsplit(urljoin(f"https://{HOST}/", href))
            cm = _CITE_RE.fullmatch(_text(a))
            if not cm or sp.hostname != HOST or not re.fullmatch(r"/node/\d+", sp.path):
                continue
            after = t.split(_text(a), 1)[1] if _text(a) in t else ""
            nxt = _CITE_RE.search(after)
            after = after[:nxt.start()] if nxt else after
            dockets = [d.upper() for d in _DOCKET.findall(after)[:1]]
            name = re.sub(r"^[\s,;-]*(?:\d{2}[A-Za-z]{2}\d+)?[\s,;-]*(?:SCP\s*\d+)?[\s,;-]*", "", after)
            name = re.sub(r"\s*\*no orals held|\s*\(no oral arguments were held\)", "", name, flags=re.I).strip(" ,;-")
            key = _key(*cm.groups())
            node = sp.path
            e = rows.setdefault((key, node), {
                "key": key, "cite": f"{key[:4]} CO {key.split('-CO-')[1]}", "url": f"https://{HOST}{node}", "node": node,
                "dockets": [], "names": [], "date": date})
            e["dockets"] += [d for d in dockets if d not in e["dockets"]]
            if name and name not in e["names"]:
                e["names"].append(name)
    items = list(rows.values())
    for i in items:
        i["name"] = "; ".join(i["names"]) or i["cite"]
    if not items:
        raise SourceError("Colorado opinions list: no opinions found in it", "format")
    return items


async def _items() -> list[dict]:
    global _list
    if _list and time.monotonic() - _list[0] < _LIST_TTL:
        return _list[1]
    r = await _http.get_or_raise(LISTING, "Colorado opinions list", max_bytes=3 * 2**20)
    items = _parse_list(r.content)
    _list = (time.monotonic(), items)
    return items


def _dup_keys(items: list[dict]) -> set[str]:
    seen, dup = set(), set()
    for i in items:
        (dup if i["key"] in seen else seen).add(i["key"])
    return dup


def _hit_id(i: dict, dups: set[str]) -> str:
    return f"{i['key']}@{i['dockets'][0]}" if i["key"] in dups and i["dockets"] else i["key"]


def _note(items: list[dict]) -> str:
    dates = sorted(i["date"] for i in items if i["date"])
    span = f" ({dates[0]} to {dates[-1]})" if dates else ""
    return (f"Slip opinions of the Colorado Supreme Court from the court's own current list of "
            f"{len(items)} opinions{span}. Court of Appeals opinions and older Supreme Court opinions "
            f"are not available here. Dates are the dates the court lists them under.")


async def _pdf_urls(i: dict) -> list[str]:
    r = await _http.get_or_raise(i["url"], "Colorado opinion page")
    try:
        root = lxml_html.fromstring(r.content)
    except Exception as e:
        raise SourceError(f"Colorado opinion page: not readable ({e})", "format") from e
    urls = []
    for a in root.iter("a"):
        sp = urlsplit(urljoin(i["url"], a.get("href") or ""))
        if sp.hostname == HOST and sp.path.startswith("/system/files/") and sp.path.lower().endswith(".pdf"):
            u = f"https://{HOST}{sp.path}"
            if u not in urls:
                urls.append(u)
    named = [u for u in urls if any(d.lower() in unquote(u).lower() for d in i["dockets"])]
    return (named or urls)[:3]


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Colorado ids look like 2026-CO-72 (the neutral citation, 2026 CO 72); a "
                         "modified opinion keeps its suffix (2026-CO-67M-2); for a citation that heads "
                         "two pages, 2026-CO-37@24SA315.")
    key, dkt = _key(m.group(1), m.group(2), m.group(3)), (m.group(4) or "").upper()
    items = await _items()
    found = [i for i in items if i["key"] == key]
    if not found:
        raise NotFound(f"Colorado: {key.replace('-CO-', ' CO ')} is not on the court's list of Supreme "
                       f"Court opinions ({len(items)} opinions, mid-2025 on; older opinions and Court of "
                       f"Appeals opinions are not reachable here).")
    if dkt:
        found = [i for i in found if dkt in i["dockets"]]
        if not found:
            raise NotFound(f"Colorado: no {key} with docket {dkt} on the court's list.")
    elif len(found) > 1:
        dups = {key}
        opts = ", ".join(f"{i['name']} ({_hit_id(i, dups)})" for i in found)
        raise BadRequest(f"Colorado: the list shows {found[0]['cite']} on more than one page; "
                         f"pick one by id: {opts}.")
    i = found[0]
    urls = await _pdf_urls(i)
    if not urls:
        raise SourceError(f"The court's page for {i['cite']} links no PDF; open {i['url']} directly.", "format")
    for u in urls:
        r = await _http.get_or_raise(u, "Colorado opinion PDF", max_bytes=_MAX_PDF)
        try:
            text = _http.pdf_text(r.content)
        except Exception as e:
            raise SourceError(f"Colorado opinion PDF could not be read ({type(e).__name__}); open "
                              f"{u} directly.", "format") from e
        if not text:
            raise SourceError(f"The PDF has no text layer; open {u} directly.", "format")
        head = text[:1500]
        cites = {_key(*c) for c in _CITE_RE.findall(head)}
        dockets_ok = not i["dockets"] or any(d in head.upper() for d in i["dockets"])
        if key in cites and dockets_ok:
            break
    else:
        raise SourceError(f"The court's page lists these PDFs for {i['cite']}, but none has that citation "
                          f"and docket number in its own header; nothing is returned. Open {i['url']} "
                          f"to check.", "mismatch")
    date, note = i["date"], ("Slip opinion as posted by the court (subject to modification, rehearing, "
                             "withdrawal or clerical correction). Date is the date the court lists it under.")
    dm = _PDF_DATE.search(head)
    if dm:
        date = _iso(dm)
        note = ("Slip opinion as posted by the court (subject to modification, rehearing, withdrawal or "
                f"clerical correction). Date is the date printed in the PDF; the court lists it under {i['date']}. "
                "No terms-of-use page was found on the court's site.")
    meta = {"Citation": i["cite"], "Source file": u,
            "Text status": "Slip opinion from the court's site; subject to modification or correction"}
    return Decision(id=_hit_id(i, _dup_keys(items)), title=i["name"], text=text, url=u, court=COURT,
                    date=date, case_number=", ".join(i["dockets"]), metadata=meta, note=note)


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    items = await _items()
    dups = _dup_keys(items)
    words = _http.fold_ascii_ws(query).split()
    hay = [(i, _http.fold_ascii_ws(f"{i['name']} {i['cite']} {' '.join(i['dockets'])}")) for i in items]
    hits = [i for i, h in hay if all(w in h for w in words)]
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=_hit_id(i, dups), title=i["name"], court=COURT, date=i["date"],
                       case_number=i["cite"], url=i["url"]) for i in hits[start:start + limit]]
    note = _note(items) + " This matches case names, citations and docket numbers only, not the text of the opinions."
    if not hits:
        note += (" Nothing matched in the listing. This is NOT a finding that no opinion deals with the "
                 "subject: only case names, citations and docket numbers were searched, not the text of "
                 "opinions, and only the court's current list.")
    return Results(items=out, total=len(hits), incomplete=True, note=note)
