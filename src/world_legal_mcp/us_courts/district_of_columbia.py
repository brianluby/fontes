"""District of Columbia Court of Appeals opinions, read from the court's own site (dccourts.gov).

Source and what was checked (2026-12-02):
  * robots.txt on www.dccourts.gov: "User-agent: *" with Allow lines for CSS/JS/images and Disallow
    for /core/, /profiles/, /admin/, /search/, /user/... (Drupal defaults). No Crawl-delay. The opinion
    list lives at /court-of-appeals/opinions-and-memorandum-of-judgments (query string search=, type=,
    page=), which is not under a Disallow line; the PDFs are under /sites/default/files/.
  * The footer links a Disclaimer and a Privacy Policy (both "Last Updated 01/14/2026", under
    /dc-courts/policies/). The Disclaimer says the site was "created by the DC Courts as a public
    service", that the Courts "do not warrant or guarantee the accuracy or availability of the content"
    and that "Official statutes, court rules, and orders should be consulted". The Privacy Policy lists
    the navigational data collected. Neither page says anything about automated access, copying or
    re-use. No other terms page is linked from the home page. Nothing here claims permission beyond that.
  * The opinion notice on every PDF: "This opinion is subject to formal revision before publication in
    the Atlantic and Maryland Reporters." Every answer carries that line.
  * The list is a table (appeal number, case name, date, disposition, judge), 10 rows a page, newest first,
    filterable with type=Opinions (published opinions, each with a PDF) or type=Memorandums (MOJs: only
    names and numbers are posted, no text). Only Opinions are used here. The site's search box matched
    docket numbers and case names in the checks made; whether it also reads opinion text is unverified.

Ids (the part after "us-court/district-of-columbia/"):
  "23-CF-0331"        the appeal number as the court lists it (a trailing "+" the court adds to some
                      corrected opinions is dropped; a missing zero is accepted, 23-CF-331)
  "06-FM-1556@06-FM-1556p"   when the list holds two opinions for one appeal number, the PDF file name
                      (without extension) picks one.
The PDF's own caption must show the same appeal number ("No. 23-CF-0331" or "Nos. ... & ..."),
otherwise nothing is returned. (Checked: the list's 08-PR-665 sits in a file named 06-PR-665_MTD.PDF.)
"""
from __future__ import annotations

import re
from urllib.parse import quote, unquote, urlencode, urljoin, urlsplit

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.dccourts.gov"
HOSTS = [HOST]
PAGE = f"https://{HOST}/court-of-appeals/opinions-and-memorandum-of-judgments"
MIN_INTERVAL = {HOST: 1.0}
COURT = "District of Columbia Court of Appeals"
_PAGE_SIZE = 10
_MAX_PDF = 5 * 2**20
_MAX_SITE_PAGES = 3

_TERMS = f"https://{HOST}/dc-courts/policies/disclaimer"

SOURCE = Source(
    name="District of Columbia Courts: Court of Appeals opinions",
    url=PAGE,
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt sets no Crawl-delay; we wait 1 s between requests (our own choice, checked "
                "2026-12)"),
    terms_url=_TERMS,
    commercial_use=None,
    warning=("Opinions as posted by the court: subject to formal revision before publication in the "
             "Atlantic and Maryland Reporters. Only the published opinions of the Court of Appeals (the "
             "unpublished Memorandum Opinions and Judgments are listed on the site by name only, with no "
             "text). Search uses the court's own list search, checked on appeal numbers and case names; "
             "it is not a full-text search. Terms: the Disclaimer and Privacy Policy on dccourts.gov say "
             "nothing about automated access or re-use; the Disclaimer gives no warranty of accuracy."),
    official=True,
)

_DOCKET = re.compile(r"\b(\d{2})\s*-\s*([A-Za-z]{2})\s*-\s*(\d{1,5})\b")
_ID = re.compile(r"^\s*(\d{2})\s*-\s*([A-Za-z]{2})\s*-\s*0*(\d{1,5})\s*\+?\s*(?:@\s*([\w .%()-]+?)(?:\.pdf)?)?\s*$", re.I)
_MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct",
                                       "nov", "dec"), 1)}


def _key(yy: str, ct: str, num: str) -> tuple[str, str, int]:
    return (yy, ct.upper(), int(num))


def _canon(k: tuple[str, str, int]) -> str:
    return f"{k[0]}-{k[1]}-{k[2]:04d}"


def _list_date(s: str) -> str:
    m = re.match(r"\s*([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2}),\s*(\d{4})", s or "")
    if not m or m[1].lower() not in _MONTHS:
        return ""
    return f"{int(m[3]):04d}-{_MONTHS[m[1].lower()]:02d}-{int(m[2]):02d}"


def _parse_list(data: bytes) -> tuple[list[dict], int | None]:
    """Rows with a PDF link, and the site's total (None when the page shows none)."""
    try:
        doc = lhtml.fromstring(data)
    except Exception as e:
        raise SourceError(f"District of Columbia list: not readable ({type(e).__name__})", "format") from e
    rows = []
    for tr in doc.xpath("//table//tbody/tr"):
        tds = tr.xpath("./td")
        if len(tds) < 3:
            continue
        a = tds[0].xpath(".//a[@href]")
        label = _http.clean(tds[0].text_content())
        m = _DOCKET.search(label)
        if not m or not a:
            continue          # no appeal number, or no PDF (an MOJ): not addressable here
        url = urljoin(PAGE, a[0].get("href"))
        sp = urlsplit(url)
        if sp.hostname != HOST or not sp.path.lower().endswith(".pdf"):
            continue
        rows.append({"key": _key(*m.groups()), "label": label, "name": _http.clean(tds[1].text_content()),
                     "date": _list_date(tds[2].text_content()), "url": url,
                     "stem": unquote(sp.path.rsplit("/", 1)[1])[:-4]})
    tm = re.search(r"Total\s+([\d,]+)\s+items", _http.clean(doc.text_content()))
    return rows, int(tm[1].replace(",", "")) if tm else None


async def _list(query: str, page0: int) -> tuple[list[dict], int | None]:
    params = {"search": query, "date": "", "date_range": "", "type": "Opinions"}
    if page0:
        params["page"] = str(page0)
    r = await _http.get_or_raise(f"{PAGE}?{urlencode(params, quote_via=quote)}", "District of Columbia opinion list",
                                 max_bytes=3 * 2**20)
    return _parse_list(r.content)


def _hit_id(row: dict, dups: bool) -> str:
    c = _canon(row["key"])
    return f"{c}@{row['stem']}" if dups else c


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("District of Columbia ids look like 23-CF-0331 (the appeal number); for an appeal "
                         "number the court lists twice, 06-FM-1556@06-FM-1556p.")
    key, stem = _key(m[1], m[2], m[3]), m[4]
    num = m[3]
    tried, rows = set(), []
    for q in (_canon(key), f"{key[0]}-{key[1]}-{key[2]}", f"{key[0]}-{key[1]}-{num}"):
        if q in tried:
            continue
        tried.add(q)
        for p in range(_MAX_SITE_PAGES):
            got, _ = await _list(q, p)
            rows += [r for r in got if r["key"] == key and r not in rows]
            if rows or len(got) < _PAGE_SIZE:
                break
        if rows:
            break
    if stem:
        rows = [r for r in rows if r["stem"].lower() == stem.lower()]
    if not rows:
        raise NotFound(f"District of Columbia: no published opinion for appeal number {_canon(key)}"
                       + (f" with PDF {stem}" if stem else "") + " in the court's list.")
    if len(rows) > 1:
        opts = ", ".join(f"{r['name']} ({_hit_id(r, True)})" for r in rows)
        raise BadRequest(f"District of Columbia: the court lists {_canon(key)} more than once; pick one by id: {opts}.")
    row = rows[0]
    r = await _http.get_or_raise(row["url"], "District of Columbia opinion PDF", max_bytes=_MAX_PDF)
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:
        raise SourceError(f"District of Columbia opinion PDF could not be read ({type(e).__name__}); open "
                          f"{row['url']} directly.", "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {row['url']} directly.", "format")
    cap = re.search(r"Nos?\.\s*([^\n]+(?:\n[^\n]+)?)", text[:2500])
    raw = [f"{a}-{b.upper()}-{c}" for a, b, c in _DOCKET.findall(cap[1])] if cap else []
    shown = {_key(*d) for d in _DOCKET.findall(cap[1])} if cap else set()
    if key not in shown:
        raise SourceError(f"The court's list gives {_canon(key)} for this PDF but the PDF's own caption does not "
                          f"show that appeal number; nothing is returned. Open {row['url']} to check.", "mismatch")
    date, note = row["date"], ("Opinion as posted by the court, subject to formal revision before publication in "
                               "the Atlantic and Maryland Reporters. Date is the date in the court's list.")
    dm = re.search(r"Decided:?\s+([A-Za-z]+\s+\d{1,2},\s*\d{4})", text[:3000])
    if dm and _http.en_date(dm[1]):
        date = _http.en_date(dm[1])
        note = ("Opinion as posted by the court, subject to formal revision before publication in the Atlantic "
                "and Maryland Reporters. Date is the decision date printed in the PDF.")
    dockets = ", ".join(dict.fromkeys(raw))      # as printed in the PDF caption
    meta = {"Appeal number": dockets, "Source file": row["url"],
            "Text status": "Opinion from the court's site; subject to formal revision before publication"}
    return Decision(id=_canon(key), title=row["name"], text=text, url=row["url"], court=COURT, date=date,
                    case_number=dockets, metadata=meta, note=note)


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    query = _http.clean(query)
    if len(query) > 128:
        raise BadRequest("District of Columbia: the court's search takes at most 128 characters.")
    limit, page = max(1, min(int(limit), 30)), max(int(page), 1)
    start = (page - 1) * limit
    first, last = start // _PAGE_SIZE, (start + limit - 1) // _PAGE_SIZE
    rows, total = [], None
    for p in range(first, min(last, first + _MAX_SITE_PAGES - 1) + 1):
        got, t = await _list(query, p)
        total = t if t is not None else total
        rows += got
        if len(got) < _PAGE_SIZE:
            if total is None:
                total = p * _PAGE_SIZE + len(got)
            break
    offset = start - first * _PAGE_SIZE
    chosen = rows[offset:offset + limit]
    counts: dict = {}
    for r in rows:
        counts[r["key"]] = counts.get(r["key"], 0) + 1
    out = [DecisionHit(id=_hit_id(r, counts[r["key"]] > 1), title=r["name"], court=COURT, date=r["date"],
                       case_number=_canon(r["key"]), url=r["url"]) for r in chosen]
    note = ("Published opinions of the D.C. Court of Appeals from the court's own list (newest first), matched on "
            "appeal numbers and case names by the court's search, not on the text of opinions. Unpublished "
            "Memorandum Opinions and Judgments are not included.")
    if not out:
        note += (" Nothing matched. This is NOT a finding that no opinion deals with the subject: only appeal "
                 "numbers and case names were searched.")
    return Results(items=out, total=total, incomplete=True, note=note)
