"""New Mexico Supreme Court and Court of Appeals opinions, read from NMOneSource (nmonesource.com).

NMOneSource is the New Mexico Compilation Commission's public site (the operator is named on
https://www.nmcompcomm.us/scope-of-coverage-2/; the software is Lexum's Decisia). Checked 2026-12-02:
  * robots.txt on nmonesource.com: "User-agent: BUbiNG / Disallow: /" and, for every other agent, four
    /icm/icm/... item paths. Nothing on /nmos/. No Crawl-delay. www.nmcompcomm.us/robots.txt only
    disallows /wp-admin/.
  * No terms-of-use, disclaimer or copyright page was found on nmonesource.com (the home page links only
    Home, Scope of Coverage and Contact Us) or on the scope page. Every opinion page carries one line:
    "Electronic decisions may contain computer-generated errors or other deviations from the official
    version filed by the Supreme Court." Nothing here claims permission beyond the terms, which were not found.
  * Opinion pages are plain HTML when asked with ?iframe=true; the full-text search page is JavaScript
    only (its results are not in the HTML we get), so it is not used. What is read instead are the
    court's date listings: /nmos/{nmsc|nmca}/en/{year}/nav_date.do, 25 opinions a page, newest first.
    A search here is therefore a match on case names, citations and filing dates inside those listings.

Ids (the part after "us-court/new-mexico/"):
  "nmsc-538815"   court (nmsc = Supreme Court, nmca = Court of Appeals) and the item number NMOneSource
                  itself uses. A neutral citation such as 2026-NMSC-001 is shown on reported opinions
                  but cannot be looked up without the full-text search, so it is not accepted as an id.
The page's own Collection must be the requested court and its docket number must appear in the opinion
text, otherwise nothing is returned. An unknown item number is a true 404 (checked live).
"""
from __future__ import annotations

import re
from datetime import date as _date

from lxml import html as lh

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "nmonesource.com"
HOSTS = [HOST]
BASE = f"https://{HOST}"
MIN_INTERVAL = {HOST: 1.0}
COURTS = {"nmsc": "Supreme Court of New Mexico", "nmca": "Court of Appeals of New Mexico"}
COURT = "New Mexico Supreme Court and Court of Appeals"
MAX_PAGES = 6            # listing pages read per court for one search (25 opinions each)
_MAX_HTML = 3 * 2**20

SOURCE = Source(
    name="NMOneSource (New Mexico Compilation Commission): Supreme Court and Court of Appeals opinions",
    url=f"{BASE}/nmos/en/nav.do",
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt on nmonesource.com has no Crawl-delay and nothing disallowed under /nmos/ for "
                "general agents; we wait 1 s between requests (our own choice, checked 2026-12)"),
    terms_url="https://www.nmcompcomm.us/scope-of-coverage-2/",
    commercial_use=None,
    warning=("Electronic copies from the New Mexico Compilation Commission's NMOneSource site, which says "
             "they may contain computer-generated errors or other deviations from the official version "
             "filed by the court. No terms-of-use page was found on the site, so no re-use right is "
             "claimed here. Search matches case names, citations and dates in the court's date listings "
             "(newest first), one year at a time, not the text of opinions."),
    official=True,
)

_ID = re.compile(r"^\s*(nmsc|nmca)\s*[-/:]\s*(\d{1,9})\s*$", re.I)
_DATE = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")


def _iso(s: str) -> str:
    m = _DATE.match(_http.clean(s))
    return f"{m.group(3)}-{m.group(1)}-{m.group(2)}" if m else ""


def _hid(court: str, n: str) -> str:
    return f"{court}-{int(n)}"


def _parse_listing(text: str, court: str) -> tuple[list[dict], int, int]:
    """(items, total results, number of pages) from one nav_date.do page."""
    doc = lh.fromstring(text)
    items = []
    for li in doc.xpath('//li[contains(@class,"list-item-expanded")]'):
        a = li.xpath('.//span[@class="title"]/a[contains(@href,"/item/")]')
        if not a:
            continue
        m = re.search(r"/nmos/(nmsc|nmca)/en/item/(\d+)/", a[0].get("href", ""))
        if not m or m.group(1) != court:
            continue   # never list an item that is not in the court asked for
        cite = li.xpath('.//span[@class="citation"]')
        d = li.xpath('.//span[@class="publicationDate"]')
        kind = li.xpath('.//div[@class="subMetadata"]/span[2]')
        items.append({"id": _hid(court, m.group(2)), "title": _http.clean(a[0].text_content()),
                      "cite": _http.clean(cite[0].text_content()) if cite else "",
                      "date": _iso(d[0].text_content()) if d else "",
                      "kind": _http.clean(kind[0].text_content()) if kind else ""})
    tot = re.search(r"(\d+)\s*(?:&nbsp;|\xa0|\s)*result", text)
    pages = [int(p) for p in re.findall(r"nav_date\.do\?(?:[^\"']*&)?page=(\d+)", text)]
    return items, int(tot.group(1)) if tot else len(items), max(pages + [1])


def _listing_url(court: str, year: int, page: int) -> str:
    return f"{BASE}/nmos/{court}/en/{year}/nav_date.do?iframe=true" + (f"&page={page}" if page > 1 else "")


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("New Mexico ids look like nmsc-538815 (nmsc = Supreme Court, nmca = Court of "
                         "Appeals, then NMOneSource's item number from a search result). A neutral "
                         "citation such as 2026-NMSC-001 cannot be looked up here.")
    court, n = m.group(1).lower(), str(int(m.group(2)))
    url = f"{BASE}/nmos/{court}/en/item/{n}/index.do"
    try:
        r = await _http.get_or_raise(url + "?iframe=true", "New Mexico opinion", max_bytes=_MAX_HTML)
    except NotFound:
        raise NotFound(f"New Mexico: no {COURTS[court]} item {n} on NMOneSource.") from None
    doc = lh.fromstring(r.text)
    meta = {}
    for tr in doc.xpath('//div[@class="metadata"]//table//tr'):
        k = tr.xpath('./td[@class="label"]')
        v = tr.xpath('./td[@class="metadata"]')
        if k and v:
            meta[_http.clean(k[0].text_content())] = _http.clean(v[0].text_content())
    title = _http.clean(" ".join(doc.xpath('//div[@class="metadata"]/h3[@class="title"]//text()')))
    body = doc.xpath('//div[@class="documentcontent"]')
    if not title or not body:
        raise SourceError(f"New Mexico: item {n} did not return an opinion page; open {url}.", "format")
    if meta.get("Collection") != COURTS[court]:
        raise SourceError(f"New Mexico: item {n} is not in the {COURTS[court]} collection (the page says "
                          f"{meta.get('Collection') or 'nothing'}); nothing is returned. Open {url} to check.",
                          "mismatch")
    text = _http.html_to_md(lh.tostring(body[0], encoding="unicode"))
    if not text:
        raise SourceError(f"New Mexico: item {n} has no text; open {url}.", "format")
    docket, cite = meta.get("Docket Numbers", ""), meta.get("Official Citation", "")
    keys = [x.strip() for x in re.split(r"[;,]\s*", docket) if x.strip()] or ([cite] if cite else [])
    flat = re.sub(r"\s+", "", text[:6000]).lower()
    if not keys or not any(re.sub(r"\s+", "", k).lower() in flat for k in keys):
        raise SourceError(f"New Mexico: the opinion text of item {n} does not show the docket number or "
                          f"citation the page lists ({docket or cite or 'none'}); nothing is returned. "
                          f"Open {url} to check.", "mismatch")
    out = {"Collection": meta["Collection"]}
    for k in ("Official Citation", "Opinion Type", "Decision-maker(s)"):
        if meta.get(k):
            out[k] = meta[k]
    return Decision(
        id=_hid(court, n), title=title, text=text, url=url, court=COURTS[court],
        date=_iso(meta.get("Date", "")), case_number=docket, metadata=out,
        note=("Electronic copy from NMOneSource; the site says electronic decisions may contain "
              "computer-generated errors or other deviations from the official version filed by the court."))


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    f = filters or {}
    yr = f.get("year")
    try:
        year = int(yr) if yr not in (None, "") else int(_http.today()[:4])
    except (TypeError, ValueError):
        raise BadRequest("New Mexico: filter year must be a four-digit year, e.g. 2025.") from None
    if not 1852 <= year <= _date.today().year + 1:
        raise BadRequest("New Mexico: filter year must be between 1852 and the current year.")
    cf = str(f.get("court") or "").lower().replace("supreme", "nmsc").replace("appeals", "nmca")
    if cf and cf not in COURTS:
        raise BadRequest("New Mexico: filter court is nmsc (Supreme Court) or nmca (Court of Appeals).")
    courts = [cf] if cf else list(COURTS)
    words = _http.fold_ascii_ws(query).split()
    hits, partial, listed = [], [], 0
    for c in courts:
        p, pages = 1, 1
        while p <= pages:
            if p > MAX_PAGES:
                partial.append(COURTS[c])
                break
            r = await _http.get_or_raise(_listing_url(c, year, p), "New Mexico opinion listing", max_bytes=_MAX_HTML)
            items, total, n_pages = _parse_listing(r.text, c)
            pages = n_pages if p == 1 else pages
            listed += len(items)
            for i in items:
                if all(w in _http.fold_ascii_ws(f"{i['title']} {i['cite']} {i['date']}") for w in words):
                    hits.append(i)
            p += 1
    hits.sort(key=lambda i: i["date"], reverse=True)
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=i["id"], title=i["title"], court=COURTS[i["id"][:4]], date=i["date"],
                       case_number=i["cite"],
                       url=f"{BASE}/nmos/{i['id'][:4]}/en/item/{i['id'][5:]}/index.do") for i in hits[start:start + limit]]
    note = (f"Opinions filed in {year} that NMOneSource lists for {' and '.join(COURTS[c] for c in courts)} "
            f"({listed} read), matched on case name, citation and date only, not on the text of opinions; "
            f"use the year and court filters to look elsewhere. Electronic copies may deviate from the "
            f"official version.")
    if partial:
        note += (f" Only the first {MAX_PAGES} listing pages ({MAX_PAGES * 25} opinions) of the "
                 f"{' and '.join(partial)} were read, so later ones of that year are not searched.")
    if not hits:
        note += (" Nothing matched. This is NOT a finding that no opinion deals with the subject: only "
                 "names, citations and dates were searched.")
    return Results(items=out, total=len(hits), incomplete=True, note=note)
