"""West Virginia appellate opinions, read from the judiciary's own site (www.courtswv.gov).

Source and what was checked (2026-12-01 and 12-02):
  * robots.txt has one group, "User-agent: *", with no Crawl-delay. It allows the opinion list pages,
    their filters and /sites/default/pubfilesmnt/ (the PDFs). It disallows /search/ and /search?:
    this module never requests a path under /search.
  * https://www.courtswv.gov/terms-use has no sentence on copying, automated access, bots or reuse.
    Its only conduct sentence is in the Security Notice and is quoted in SOURCE.warning. What counts
    as "intended purposes" is not defined; the site says it is kept "for public information
    purposes". Nothing here claims permission beyond those words.
  * The terms say opinions on the site are slip opinions, not the final official opinions, subject
    to modification, rehearing and clerical correction until printed in the West Virginia Reports.
  * We set no interval of our own: the project default spacing applies.

Pages read (never a PDF name built from a docket; the name always comes from a list row):
  Supreme Court of Appeals, current term: one HTML table of every opinion of the term.
  Intermediate Court of Appeals, current term: the same layout.
  Supreme Court archive (prior terms): the page's own filter, ?combine=<text>, which matches the
    row (case name and docket), not the opinion text. The Intermediate Court's archive is not read.

Ids (the part after "us-court/west-virginia/"):
  "25-399", "26-ICA-9", "19-0030"   the docket number
  "24-81@<PDF file name>"            when a docket has several documents (a signed opinion and separate
                                     opinions), the file name without .pdf, as shown in the hit, picks one.
The docket is matched exactly against the list rows, and the PDF's own header must show the same
docket, otherwise nothing is returned.
"""
from __future__ import annotations

import re
import time
from datetime import datetime
from urllib.parse import quote, unquote, urljoin, urlsplit

from lxml import html as lxml_html

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.courtswv.gov"
HOSTS = [HOST]
BASE = f"https://{HOST}"
SCA_LIST = f"{BASE}/appellate-courts/supreme-court-of-appeals/opinions"
ICA_LIST = f"{BASE}/appellate-courts/intermediate-court-of-appeals/opinions"
ARCHIVE = f"{SCA_LIST}/prior-terms"
TERMS = f"{BASE}/terms-use"
MIN_INTERVAL: dict[str, float] = {}      # none stated by the site: the project default spacing applies
SCA = "Supreme Court of Appeals of West Virginia"
ICA = "Intermediate Court of Appeals of West Virginia"
_TTL = 600.0
_MAX_PDF = 5 * 2**20
_MAX_PAGE = 3 * 2**20
_ARCHIVE_PAGES = 3          # at most this many archive result pages (10 rows each) when looking for a docket

_SECURITY = ("Unauthorized attempts to defeat or circumvent security features, to use the system for other "
             "than intended purposes, to deny service to authorized users, to access, obtain, alter, damage, "
             "or destroy information, or otherwise to interfere with the system or its operation is prohibited.")

SOURCE = Source(
    name="West Virginia Judiciary: Supreme Court of Appeals and Intermediate Court of Appeals opinions",
    url=SCA_LIST,
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt sets no Crawl-delay; the project default spacing applies. The site-wide /search "
                "is disallowed by robots.txt and is never used"),
    terms_url=TERMS,
    commercial_use=None,
    warning=("Slip opinions as posted by the court, not the final official opinions: they can change by "
             "later orders, rehearing or clerical correction until printed in the West Virginia Reports, "
             "which control. The terms page says copies are not the official versions and gives no "
             "warranty of accuracy. It has no rule on automated access; its only conduct sentence reads: "
             f"\"{_SECURITY}\" We claim no permission beyond what that page says. Current term of both "
             "courts plus the Supreme Court's archive; the Intermediate Court's archive is not read. "
             "No search of opinion text."),
    official=True,
)

_DOCKET = re.compile(r"\b(\d{2}-(?:ICA-)?\d{1,6})\b", re.I)
_ID = re.compile(r"^\s*(\d{2}-(?:ICA-)?\d{1,6})\s*(?:@\s*(.+?)(?:\.pdf)?)?\s*$", re.I)
_STATUS = ("Slip opinion as posted by the court; later orders, rehearing or clerical correction can change it "
           "until it is printed in the West Virginia Reports, which control.")

_cache: dict[str, tuple[float, list[dict], int | None]] = {}


def _canon(d: str) -> str:
    return re.sub(r"-ica-", "-ICA-", d.strip(), flags=re.I)


def _iso(s: str) -> str:
    try:
        return datetime.strptime(s.strip(), "%m/%d/%Y").date().isoformat()
    except ValueError:
        return ""


def _parse(data: bytes | str, court: str, page_url: str) -> tuple[list[dict], int | None]:
    """Rows of the opinion table: date, docket(s), case name linking the PDF, case type, decision type."""
    try:
        doc = lxml_html.fromstring(data)
    except Exception as e:
        raise SourceError(f"West Virginia list page: not readable ({type(e).__name__})", "format") from e
    total = None
    m = re.search(r"Total Opinions:\s*([\d,]+)", doc.text_content())
    if m:
        total = int(m.group(1).replace(",", ""))
    table = doc.xpath("//table[contains(@class,'views-table')]")
    if not table and total == 0 and doc.xpath("//div[contains(@class,'view-empty')]"):
        return [], 0        # a filter with no match: "Total Opinions: 0" and a "No Entries Found." block
    if not table:
        raise SourceError("West Virginia list page: no opinion table found in it", "format")
    rows = []
    for tr in table[0].xpath(".//tbody/tr"):
        td = tr.xpath("./td")
        if len(td) < 5:
            continue
        links = td[2].xpath(".//a/@href")
        if not links:
            continue
        url = urljoin(page_url, links[0].strip())
        parts = urlsplit(url)
        if parts.hostname != HOST or not parts.path.startswith("/sites/default/pubfilesmnt/") \
                or not parts.path.lower().endswith(".pdf"):
            continue        # only the court's own PDF folder; anything else is not addressable
        dockets = [_canon(d) for d in _DOCKET.findall(td[1].text_content())]
        if not dockets:
            continue        # never invent a docket: a row without one is not addressable
        rows.append({"dockets": dockets, "date": _iso(td[0].text_content()), "court": court,
                     "name": _http.clean(td[2].text_content()), "url": url,
                     "stem": unquote(parts.path.rsplit("/", 1)[1])[:-4],
                     "ctype": _http.clean(td[3].text_content()), "dtype": _http.clean(td[4].text_content())})
    return rows, total


async def _page(url: str, court: str, what: str) -> tuple[list[dict], int | None]:
    if urlsplit(url).path.startswith("/search"):      # robots.txt disallows it; never requested
        raise BadRequest("West Virginia: the site's /search is disallowed by robots.txt and is not used.")
    hit = _cache.get(url)
    if hit and time.monotonic() - hit[0] < _TTL:
        return hit[1], hit[2]
    r = await _http.get_or_raise(url, what, max_bytes=_MAX_PAGE)
    rows, total = _parse(r.content, court, url)
    _cache[url] = (time.monotonic(), rows, total)
    return rows, total


def _archive_url(text: str, page: int = 0) -> str:
    q = f"?field_sca_opinion_year_value=All&field_sca_opinion_term_value=All&combine={quote(text)}"
    return ARCHIVE + q + (f"&page={page}" if page else "")


def _dups(rows: list[dict], docket: str) -> bool:
    return sum(1 for r in rows if docket in r["dockets"]) > 1


def _hit_id(r: dict, docket: str, rows: list[dict]) -> str:
    return f"{docket}@{r['stem']}" if _dups(rows, docket) else docket


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("West Virginia ids look like 25-399 (Supreme Court of Appeals) or 26-ICA-9 "
                         "(Intermediate Court of Appeals), the docket number; when a docket has several "
                         "documents, 24-81@<PDF file name without .pdf>.")
    docket, stem = _canon(m.group(1)), (m.group(2) or "").strip()
    ica = "-ICA-" in docket
    court, listing = (ICA, ICA_LIST) if ica else (SCA, SCA_LIST)
    searched = [f"{court} current-term list"]
    rows, _ = await _page(listing, court, f"West Virginia {'ICA' if ica else 'SCA'} opinion list")
    found = [r for r in rows if docket in r["dockets"]]
    if not found and not ica:
        searched.append("Supreme Court archive (prior terms)")
        for p in range(_ARCHIVE_PAGES):
            arows, total = await _page(_archive_url(docket, p), SCA, "West Virginia opinion archive")
            found = [r for r in arows if docket in r["dockets"]]
            rows = arows
            if found or len(arows) < 10:
                break
    if not found:
        raise NotFound(f"West Virginia: docket {docket} is not in the pages searched ({'; '.join(searched)}). "
                       "Older Intermediate Court opinions and opinions not listed on those pages are not "
                       "reachable here.")
    if stem:
        found = [r for r in found if r["stem"].lower() == stem.lower()]
        if not found:
            raise NotFound(f"West Virginia: docket {docket} has no document named {stem} on the pages searched.")
    elif len(found) > 1:
        opts = "; ".join(f"{r['stem']} ({docket}@{r['stem']})" for r in found)
        raise BadRequest(f"West Virginia: docket {docket} has {len(found)} documents; pick one by id: {opts}.")
    r = found[0]
    resp = await _http.get_or_raise(r["url"], "West Virginia opinion PDF", max_bytes=_MAX_PDF)
    try:
        text = _http.pdf_text(resp.content)
    except Exception as e:
        raise SourceError(f"West Virginia opinion PDF could not be read ({type(e).__name__}); open "
                          f"{r['url']} directly.", "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {r['url']} directly.", "format")
    head = [_canon(d) for d in _DOCKET.findall(text[:3000])]
    if docket not in head:
        raise SourceError(f"The court's list shows docket {docket} for this PDF but the PDF's own header does "
                          f"not show that docket; nothing is returned. Open {r['url']} to check.", "mismatch")
    meta = {"Docket": docket, "Case type": r["ctype"], "Decision type": r["dtype"], "Source file": r["url"],
            "Text status": "Slip opinion from the court's site; the West Virginia Reports control",
            "Searched": "; ".join(searched)}
    note = (_STATUS + f" Date is the date filed in the court's list. One docket can have several documents "
            "(a signed opinion, separate opinions); this is one document of the docket.")
    return Decision(id=_hit_id(r, docket, rows), title=r["name"], text=text, url=r["url"], court=r["court"],
                    date=r["date"], case_number=docket, metadata=meta, note=note)


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    words = _http.fold_ascii_ws(query).split()
    sca, _ = await _page(SCA_LIST, SCA, "West Virginia SCA opinion list")
    ica, _ = await _page(ICA_LIST, ICA, "West Virginia ICA opinion list")
    rows = [*sca, *ica]
    extra = ""
    if words:
        arch, total = await _page(_archive_url(query.strip()), SCA, "West Virginia opinion archive")
        seen = {r["url"] for r in rows}
        rows += [r for r in arch if r["url"] not in seen]
        if total is not None and total > len(arch):
            extra = (f" The archive matched {total} rows for this text; only the first {len(arch)} are shown "
                     "here, so narrow the query.")
    def hay(r):
        return _http.fold_ascii_ws(f"{r['name']} {' '.join(r['dockets'])}")
    hits = [r for r in rows if all(w in hay(r) for w in words)]
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=_hit_id(r, r["dockets"][0], rows), title=r["name"], court=r["court"], date=r["date"],
                       case_number=", ".join(r["dockets"]), url=r["url"]) for r in hits[start:start + limit]]
    note = ("Slip opinions from the West Virginia judiciary's own site; the West Virginia Reports control. "
            "Searched: the current-term lists of the Supreme Court of Appeals and the Intermediate Court of "
            "Appeals, and the Supreme Court's archive filter (case names and dockets). The Intermediate "
            "Court's archive was not searched. This matches case names and dockets only, not the text of "
            "the opinions." + extra)
    if not hits:
        note += (" Nothing matched in the pages searched. This is NOT a finding that no opinion deals with the "
                 "subject: only case names and dockets were searched, not the text of opinions.")
    return Results(items=out, total=len(hits), incomplete=True, note=note)
