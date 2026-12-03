"""Ohio court opinions, read from the Supreme Court of Ohio's own Reporter of Decisions site.

Source and what was checked (2026-12-03, through the VPN the user had on):
  * robots.txt on supremecourt.ohio.gov is "User-agent: * / Disallow: /cms/ / Disallow:
    /Content/ODCMB/": no Crawl-delay; /ROD/ (the opinion search) and /rod/docs/pdf/ are not disallowed.
  * Terms: the site has no terms-of-use, disclaimer or copyright page. Its footer links only Home,
    Contact Us and Search, and carries one line: "(c) 2026 The Supreme Court of Ohio & The Ohio
    Judicial Branch. All rights reserved." The home page, the opinion search page and the Office of the
    Reporter page were read for any sentence on automated access or re-use: there is none. The PDFs
    carry no copyright notice. Nothing here claims permission beyond that.
  * No documented API, RSS or bulk endpoint was found for opinions. The court's own public opinion
    search page https://www.supremecourt.ohio.gov/ROD/docs/ is an ASP.NET form; this module sends the
    form the way a browser does (one GET for its hidden fields, one POST), once per request, with no cache.
  * Each opinion is a PDF with a text layer at /rod/docs/pdf/<court number>/<year>/<year>-Ohio-<n>.pdf.
    The court number is 0 for the Supreme Court and 1 to 12 for the districts of the Court of Appeals,
    so the PDF address is taken from the form's "WebCite" lookup, never built from the id.

Ids: the court's WebCite, the neutral citation "2026-Ohio-4747" (also "2026 Ohio 4747"). The number
runs across all Ohio courts. The lookup row must show the same WebCite and the PDF's first page must
show the same citation, otherwise nothing is returned.

Not done: no paging (the grid pages by a postback that did not work when tried: page 1 only, up to 200
rows, narrow with filters instead), the search shows at most the 1000 newest rows of a query, years
1992 on, and the daily "Case Announcements" rows are left out of searches.
"""
from __future__ import annotations

import re

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.supremecourt.ohio.gov"
HOSTS = [HOST]
FORM_URL = f"https://{HOST}/ROD/docs/"
MIN_INTERVAL = {HOST: 1.0}
COURT = "Supreme Court of Ohio"
_MAX_PDF = 5 * 2**20
_ROWS = (5, 10, 25, 50, 100, 200)
_F = "ctl00$MainContent$"

_ORD = ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth",
        "Eleventh", "Twelfth")
_COURTS = {0: COURT, **{i + 1: f"{o} District Court of Appeals" for i, o in enumerate(_ORD)},
           13: "Court of Claims of Ohio"}

SOURCE = Source(
    name="Supreme Court of Ohio: Reporter of Decisions, opinions of the Supreme Court and the Courts of Appeals",
    url=FORM_URL,
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt sets no Crawl-delay; we wait 1 s between requests (our own choice, checked "
                "2026-12). Each search is two requests, each opinion three."),
    terms_url="https://www.supremecourt.ohio.gov/",
    commercial_use=None,
    warning=("Slip opinions as posted by the court: subject to formal revision before they appear in the Ohio "
             "Official Reports. The site has no terms-of-use or copyright page (no terms were found); its footer "
             "says \"All rights reserved\" and nothing about automated access or re-use, so each request is made "
             "for one user's question, nothing is stored. Search runs through the court's public search form "
             "(first page only, at most 1000 rows per query, 1992 on); the court publishes no API for it."),
    official=True,
)

_ID = re.compile(r"^\s*(\d{4})[\s-]*Ohio[\s-]*0*(\d{1,6})\s*$", re.I)
_LINK = re.compile(r"/rod/docs/pdf/(\d+)/(\d{4})/(\d{4})-Ohio-(\d+)\.pdf$", re.I)


def _hidden(page: str) -> dict:
    doc = lhtml.fromstring(page)
    f = {i.get("name"): i.get("value") or "" for i in doc.xpath("//input[@type='hidden']") if i.get("name")}
    if "__VIEWSTATE" not in f:
        raise SourceError("Ohio opinion search: the form page changed shape (no hidden state); nothing was read.",
                          "format")
    return f


def _iso(s: str) -> str:
    m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*$", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def _rows(page: str) -> tuple[int, list[dict]]:
    m = re.search(r"This search returned ([\d,]+) rows", page)
    if not m:
        raise SourceError("Ohio opinion search: the answer has no row count; nothing was read.", "format")
    doc = lhtml.fromstring(page)
    out = []
    for tr in doc.xpath("//table[@id='MainContent_gvResults']//tr"):
        tds = tr.xpath("./td")
        a = tds[0].xpath(".//a/@href") if len(tds) == 8 else []
        lm = _LINK.search(a[0]) if a else None
        if not lm or lm.group(3) != lm.group(2):
            continue
        t = [_http.clean(td.text_content()) for td in tds]
        out.append({"url": a[0], "court": int(lm.group(1)), "year": lm.group(3), "num": int(lm.group(4)),
                    "title": t[0], "case_number": t[1], "topics": t[2], "author": t[3],
                    "cite_or_county": t[4], "date": _iso(t[5]), "posted": _iso(t[6]), "webcite": t[7]})
    return int(m.group(1).replace(",", "")), out


def _court(n: int) -> str:
    return _COURTS.get(n, f"Ohio court (site number {n})")


async def _post(fields: dict) -> str:
    form = await _http.get_or_raise(FORM_URL, "Ohio opinion search form")
    data = {**_hidden(form.text), f"{_F}ddlDecidedYearMin": "1992", f"{_F}ddlDecidedYearMax": "2026",
            f"{_F}ddlCourt": "0", f"{_F}ddlCounty": "", f"{_F}ddlRowsPerPage": "10",
            f"{_F}btnSubmit": "Submit", **fields}
    r = await _http.post(FORM_URL, data=data)
    if r.status_code != 200:
        raise SourceError(_http.error("Ohio opinion search", "the search form", r.status_code,
                                      f"Open {FORM_URL} to search by hand."), r.status_code)
    return r.text


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Ohio ids look like 2026-Ohio-4747 (the court's WebCite, the neutral citation "
                         "2026-Ohio-4747; the number runs across all Ohio courts).")
    year, num = m.group(1), int(m.group(2))
    key = f"{year}-Ohio-{num}"
    page = await _post({f"{_F}tbWebCiteYear": year, f"{_F}tbWebCiteNumber": str(num)})
    _, rows = _rows(page)
    rows = [r for r in rows if r["year"] == year and r["num"] == num and r["webcite"] == key]
    if not rows:
        raise NotFound(f"Ohio: {key} is not in the court's opinion list (1992 on).")
    row = rows[0]
    r = await _http.get_or_raise(row["url"], "Ohio opinion PDF", max_bytes=_MAX_PDF)
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:
        raise SourceError(f"Ohio opinion PDF could not be read ({type(e).__name__}); open {row['url']} "
                          f"directly.", "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {row['url']} directly.", "format")
    if not re.search(rf"{year}[\s-]*Ohio[\s-]*0*{num}\b", text[:3000], re.I):
        raise SourceError(f"The court's list gives this PDF for {key} but the PDF's first page does not show "
                          f"that citation; nothing is returned. Open {row['url']} to check.", "mismatch")
    court = _court(row["court"])
    meta = {"Citation": key, "Source file": row["url"], "Author": row["author"],
            "Topics and issues": row["topics"], "Posted": row["posted"],
            "Text status": "Slip opinion from the court's site, subject to formal revision before the Ohio "
                           "Official Reports"}
    if row["court"]:
        meta["County"] = row["cite_or_county"]
    return Decision(id=key, title=row["title"], text=text, url=row["url"], court=court, date=row["date"],
                    case_number=row["case_number"], metadata=meta,
                    note="Slip opinion as posted by the Supreme Court of Ohio's Reporter of Decisions "
                         "(subject to formal revision). Date is the decision date in the court's list.")


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    f = filters or {}
    if not (query or "").strip():
        raise BadRequest("Ohio search needs words to look for (the court's own full-text search).")
    if page != 1:
        raise BadRequest("Ohio: only the first page of a search can be read (the court's grid pages by a "
                         "postback that does not work here); narrow with filters court, year_from, year_to.")
    court = str(f.get("court", "0")).strip().lower()
    court = "0" if court == "supreme" else court
    if not court.isdigit() or int(court) not in _COURTS:
        raise BadRequest("Ohio filter court: 0 or 'supreme' (Supreme Court), 1 to 12 (district of the Court "
                         "of Appeals), 13 (Court of Claims).")
    fields = {f"{_F}tbQueryText": query.strip(), f"{_F}ddlCourt": court}
    for name, box in (("year_from", "ddlDecidedYearMin"), ("year_to", "ddlDecidedYearMax")):
        if f.get(name) is not None:
            y = str(f[name])
            if not re.fullmatch(r"(199[2-9]|20\d\d)", y):
                raise BadRequest(f"Ohio filter {name}: a four-digit year from 1992.")
            fields[_F + box] = y
    limit = max(1, min(limit, _ROWS[-1]))
    fields[f"{_F}ddlRowsPerPage"] = str(next(n for n in _ROWS if n >= limit))
    total, rows = _rows(await _post(fields))
    rows = [r for r in rows if "case announcements" not in r["title"].lower()]
    items = [DecisionHit(id=f"{r['year']}-Ohio-{r['num']}", title=r["title"], court=_court(r["court"]),
                         date=r["date"], case_number=r["case_number"], url=r["url"]) for r in rows[:limit]]
    note = ("Opinions of the Supreme Court of Ohio and its Courts of Appeals from the court's own search "
            "(1992 on); the first page only, at most the 1000 newest rows of a query. Slip opinions, subject "
            "to formal revision. Rows count the court's daily \"Case Announcements\" too, which are left "
            "out of the list.")
    if not items:
        note += " Nothing matched; try other words or filters."
    return Results(items=items, total=total, incomplete=True, note=note)
