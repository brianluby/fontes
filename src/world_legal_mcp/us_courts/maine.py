"""Maine Supreme Judicial Court published opinions, read from the court's own site (www.courts.maine.gov).

What was checked (2026-12-02):
  * robots.txt on www.courts.maine.gov answers 404: the site has none, so nothing is disallowed and no
    Crawl-delay is set. We wait 1 s between requests (our own choice).
  * No terms-of-use, disclaimer or copyright page was found on the court's site. The opinions page footer says
    only "Copyright (c) 2026 State of Maine Judicial Branch All rights reserved"; it says nothing about copying
    or automated access. The Maine.gov policies page (www.maine.gov/portal/policies/) answered 403 and was not
    pursued. Nothing here claims permission beyond that.
  * The opinions page says: "These opinions are subject to motions for reconsideration pursuant to Rule 14(b) of
    the Maine Rules of Appellate Procedure, and to revision and correction before final publication ... The
    permanent, official versions of Maine Supreme Judicial Court's opinions are those published in the Atlantic
    Reporter (2d Series and 3d Series)." Every answer carries that line.

Sources (one host, no key):
  * the current year's list  /courts/sjc/opinions.html
  * one list per earlier year  /courts/sjc/lawcourt/YYYY/index.html, only for the years the current page links
    (2017 on, checked 2026-12). Older years are not linked from there and are not reached.
  * the PDFs, read from the link the list gives for each row, never built from the number (older files have
    names such as 17me1em.pdf).
The court offers no keyword search that was checked here, so search_caselaw matches only case names and citations
in the lists.

Ids (the part after "us-court/maine/"): the neutral citation, "2026-ME-1" (also accepted as "2026 ME 1").
The PDF's own header ("Decision: 2026 ME 1") must show the same citation, otherwise nothing is returned.
"""
from __future__ import annotations

import re
import time
from urllib.parse import urljoin, urlsplit

from lxml import etree
from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.courts.maine.gov"
HOSTS = [HOST]
BASE = f"https://{HOST}"
PAGE = f"{BASE}/courts/sjc/opinions.html"
MIN_INTERVAL = {HOST: 1.0}
COURT = "Maine Supreme Judicial Court"
_TTL = 3600.0
_MAX_PDF = 5 * 2**20
_DIR = "/courts/sjc/lawcourt/"

SOURCE = Source(
    name="Maine Judicial Branch: Supreme Judicial Court published opinions",
    url=PAGE,
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt answers 404 (none), so no Crawl-delay is set; we wait 1 s between requests "
                "(our own choice, checked 2026-12)"),
    terms_url=PAGE,
    commercial_use=None,
    warning=("Opinions as posted by the court: subject to motions for reconsideration and to revision and "
             "correction before final publication; the official versions are those in the Atlantic Reporter. "
             "Only the Supreme Judicial Court (Maine has no intermediate appellate court), only the years the "
             "court's page lists (2017 on), and only published opinions with a neutral citation, not memoranda "
             "of decision. There is no search of opinion text. The site has no terms-of-use or disclaimer page "
             "that was found; its footer reads 'Copyright (c) State of Maine Judicial Branch All rights "
             "reserved' and says nothing on copying or automated reading."),
    official=True,
)

_CITE = re.compile(r"(\d{4})\s*ME\s*(\d+)\b", re.I)
_QCITE = re.compile(r"\b(\d{4})[\s-]*ME[\s-]*0*(\d+)\b", re.I)   # in a query: "2026 ME 1" or "2026-ME-1"
_ID = re.compile(r"^\s*(\d{4})[\s-]*ME[\s-]*0*(\d+)\s*$", re.I)
_HEAD = re.compile(r"Decision:\s*(\d{4})\s*ME\s*(\d+)\b", re.I)
_DATE = re.compile(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})")
_MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
_YEAR_LINK = re.compile(r"lawcourt/(\d{4})/index\.html$")

_cache: dict[str, tuple[float, object]] = {}


def _date_iso(s: str) -> str:
    m = _DATE.search(s or "")
    mo = _MONTHS.get((m.group(1) or "")[:3].lower()) if m else None
    return f"{int(m.group(3)):04d}-{mo:02d}-{int(m.group(2)):02d}" if m and mo else ""


def _key(year, num) -> str:
    return f"{int(year)}-ME-{int(num)}"


def _parse(data: bytes, page_url: str) -> tuple[list[dict], list[int]]:
    try:
        root = lhtml.fromstring(data)
    except (etree.ParserError, etree.XMLSyntaxError, ValueError) as e:
        raise SourceError(f"Maine opinions list: not readable ({e})", "format") from e
    items = []
    for tr in root.xpath("//tr[td]"):
        tds = tr.xpath("./td")
        links = tr.xpath(".//a[@href]")
        m = _CITE.fullmatch(_http.clean(tds[0].text_content())) if tds else None
        if not (m and links and len(tds) >= 3):
            continue   # a row without a citation and a link is not addressable
        url = urljoin(page_url, links[0].get("href").strip())
        u = urlsplit(url)
        if u.hostname != HOST or not u.path.startswith(_DIR) or not u.path.lower().endswith(".pdf"):
            continue
        stem = u.path.rsplit("/", 1)[1][:-4]
        items.append({"cite": f"{m.group(1)} ME {int(m.group(2))}", "key": _key(m.group(1), m.group(2)),
                      "name": _http.clean(links[0].text_content()), "url": url, "stem": stem,
                      "date": _date_iso(tds[-1].text_content()),
                      "flag": "OLD" if stem.upper().endswith("OLD") else
                              "REPLACED" if stem.upper().endswith("REPLACED") else ""})
    if not items:
        raise SourceError("Maine opinions list: no opinions found in it", "format")
    years = sorted({int(m.group(1)) for h in root.xpath("//a/@href") if (m := _YEAR_LINK.search(h))}, reverse=True)
    return items, years


async def _page(url: str) -> tuple[list[dict], list[int]]:
    hit = _cache.get(url)
    if hit and time.monotonic() - hit[0] < _TTL:
        return hit[1]
    r = await _http.get_or_raise(url, "Maine opinions list", max_bytes=3 * 2**20)
    out = _parse(r.content, url)
    _cache[url] = (time.monotonic(), out)
    return out


async def _current() -> tuple[int, list[dict], list[int]]:
    items, years = await _page(PAGE)
    return max(int(i["key"][:4]) for i in items), items, years


async def _year(year: int) -> list[dict]:
    cur, items, years = await _current()
    if year == cur:
        return items
    if year not in years:
        have = ", ".join(str(y) for y in [cur, *years])
        raise NotFound(f"Maine: no list for {year} on the court's page (it lists {have}); older opinions "
                       f"are not reachable here.")
    return (await _page(f"{BASE}{_DIR}{year}/index.html"))[0]


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Maine ids look like 2026-ME-1 (the neutral citation, 2026 ME 1).")
    year, key = int(m.group(1)), _key(m.group(1), m.group(2))
    found = [i for i in await _year(year) if i["key"] == key]
    if not found:
        raise NotFound(f"Maine: {year} ME {int(m.group(2))} is not in the court's list of published opinions.")
    i = found[0]
    r = await _http.get_or_raise(i["url"], "Maine opinion PDF", max_bytes=_MAX_PDF)
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:
        raise SourceError(f"Maine opinion PDF could not be read ({type(e).__name__}); open {i['url']} "
                          f"directly.", "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {i['url']} directly.", "format")
    head = text[:1500]
    hm = _HEAD.search(head)
    if not hm or _key(hm.group(1), hm.group(2)) != key:
        raise SourceError(f"The court's list gives this PDF for {i['cite']} but the PDF's own header does not "
                          f"show that citation; nothing is returned. Open {i['url']} to check.", "mismatch")
    dm = re.search(r"Decided:\s*([A-Za-z]+\s+\d{1,2},\s*\d{4})", head)
    date = _date_iso(dm.group(1)) if dm else i["date"]
    dk = re.search(r"Docket:\s*(.+)", head)
    pn = re.search(r"Panel:\s*(.+)", head)
    note = ("Opinion as posted by the court: subject to motions for reconsideration and to revision and "
            "correction before final publication; the official text is the Atlantic Reporter.")
    if i["flag"]:
        note += (f" The court's list marks this file as {i['flag']} (its file name ends in {i['flag']}): it may "
                 f"have been superseded.")
    meta = {"Citation": i["cite"], "Source file": i["url"],
            "Text status": "As posted by the court; the official text is the Atlantic Reporter"}
    if pn:
        meta["Panel"] = _http.clean(pn.group(1))
    return Decision(id=key, title=i["name"], text=text, url=i["url"], court=COURT, date=date,
                    case_number=_http.clean(dk.group(1)) if dk else "", metadata=meta, note=note)


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    filters = filters or {}
    cur, items, years = await _current()
    cm = _QCITE.search(query or "")
    # A neutral citation matches that number exactly ("2026 ME 1" is not 2026 ME 110); the rest is free text.
    words = _http.fold_ascii_ws(_QCITE.sub(" ", query or "") if cm else query).split()
    want = filters.get("year")
    if want not in (None, ""):
        try:
            want = int(want)
        except (TypeError, ValueError):
            raise BadRequest("Maine: the year filter must be a four-digit year.") from None
    elif cm:
        want = int(cm.group(1))
    if want:
        pool, scope = await _year(want), f"{want}"
    else:
        prev = [y for y in years if y == cur - 1]
        pool = list(items)
        if prev:
            pool += await _year(prev[0])
        scope = f"{cur} and {prev[0]}" if prev else f"{cur}"
    hay = [(i, _http.fold_ascii_ws(f"{i['name']} {i['cite']}")) for i in pool]
    hits = [i for i, h in hay if all(w in h for w in words)
            and (not cm or i["key"] == _key(cm.group(1), cm.group(2)))]
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=i["key"], title=i["name"], court=COURT, date=i["date"], case_number=i["cite"],
                       url=i["url"]) for i in hits[start:start + limit]]
    note = (f"Published opinions of the Maine Supreme Judicial Court from the court's own lists, year(s) {scope}; "
            f"other years: use the year filter (the court's page lists {', '.join(str(y) for y in [cur, *years])}). "
            f"The official text is the Atlantic Reporter. This matches case names and citations only, not the "
            f"text of the opinions.")
    if not hits:
        note += (" Nothing matched in the listing. This is NOT a finding that no opinion deals with the "
                 "subject: only case names and citations were searched, not the text of opinions.")
    return Results(items=out, total=len(hits), incomplete=True, note=note)
