"""Zambia: Acts of Parliament from the National Assembly of Zambia (www.parliament.gov.zm).
Legislation only; no case law.

Source (Drupal 7 site, server-rendered HTML):
  * Index GET /acts-of-parliament?page=N (N = 0..51 on 2026-12-03; 20 rows per page, the last
    page fewer). Newest first, grouped by year: <h3> year heading, then rows
    <a href="/node/NNNN">Title <div class='act-number-appended'>( Act No. 75 of  2026)</div></a>.
    Older rows have no number ("( Act No.  of  )"). The tail of the list (last page or two) is
    not in year order: Acts with odd or missing dates are mixed (1994, 1995, 2010, 1930 ...).
  * Detail /node/<id>: h1#page-title and a link to the Act's PDF under
    /sites/default/files/documents/acts/*.pdf. Other .pdf links on the page are site
    publications (sidebar), not the Act.
  * The PDF has a text layer (checked 2026-12-03, Act No. 75 of 2026): the Act as enacted, with
    the side notes ("Short title", "Cap. 87") and page headers mixed into the lines.
  * The id used here is the Drupal node id.

Verified 2026-12-03:
  * robots.txt: "User-agent: *  Crawl-delay: 10", Disallow /includes/ /misc/ /modules/ /profiles/
    /scripts/ /themes/ /admin/ /search/ /user/... ; not /acts-of-parliament, /node/N or
    /sites/default/files. min_interval below is that 10 s.
  * No terms-of-use page found; the footer copyright line is empty.

A cold read of the whole index is 52 requests at 10 s. Searches therefore scan pages in order
from the cache, fetch at most FETCH_BUDGET new pages per call, and say when they stopped early
(repeat the call to continue: pages already fetched stay cached in the process).
"""
from __future__ import annotations

import re
from urllib.parse import unquote, urljoin, urlsplit

from lxml import html as LH

from .. import _http
from ..base import BadRequest, Jurisdiction, NotFound, Source, SourceError
from ..models import LawHit, LawText, Provision, Results, Toc, TocEntry

HOST = "www.parliament.gov.zm"
BASE = f"https://{HOST}"
INDEX = f"{BASE}/acts-of-parliament"
FETCH_BUDGET = 10          # new index pages one search may fetch (10 s apart)
_NUMBER = re.compile(r"Act\s+No\.?\s*(\d+)\s+of\s+(\d{4})", re.I)
_YEAR = re.compile(r"\b(1[89]\d\d|20\d\d)\b")
_SECTION = re.compile(r"^(\d{1,3})([A-Z]{0,2})\.\s+(\S.*)$")
_ASSENT = re.compile(r"Date of Assent:\s*(.+)", re.I)

_pages: dict[int, list[dict]] = {}     # index page number -> parsed rows
_laws: dict[str, dict] = {}            # node id -> {title, pdf, lines}
_last = [51]                           # last index page number (read from the pager)


# --------------------------------------------------------------------------- #
# parsing
# --------------------------------------------------------------------------- #
def _parse_index(html: str) -> list[dict]:
    doc = LH.fromstring(html)
    rows, heading = [], 0
    for el in doc.xpath('//div[contains(@class,"view-content")]//h3 | '
                        '//div[contains(@class,"view-content")]//li[contains(@class,"views-row")]'):
        if el.tag == "h3":
            m = _YEAR.search(el.text_content())
            heading = int(m[1]) if m else 0
            continue
        a = el.xpath(".//a[starts-with(@href,'/node/')]")
        if not a:
            continue
        a = a[0]
        title = _http.clean("".join(a.xpath("./text()")))
        n = _NUMBER.search(a.text_content())
        rows.append({"id": a.get("href").rsplit("/", 1)[1], "title": title,
                     "number": f"{n[1]} of {n[2]}" if n else "",
                     "year": int(n[2]) if n else heading})
    m = re.search(r'pager-last[^>]*>\s*<a[^>]*page=(\d+)', html)
    if m:
        _last[0] = int(m[1])
    return rows


def _parse_node(html: str) -> tuple[str, str]:
    """(title, absolute PDF url of the Act). NotFound when the page carries no Act PDF."""
    doc = LH.fromstring(html)
    h1 = doc.xpath('//h1[@id="page-title"]')
    title = _http.clean(h1[0].text_content()) if h1 else ""
    for href in doc.xpath("//a/@href"):
        if re.search(r"/sites/default/files/documents/acts/[^?#]*\.pdf$", href, re.I):
            return title, urljoin(BASE + "/", href)
    raise NotFound(f"{title or 'This page'} has no Act PDF at the National Assembly site "
                   "(it is not an Act page, or the Act is not published there).")


def _node_id(id) -> str:
    s = str(id).strip()
    m = re.fullmatch(r"(?:https?://[^/]+)?/?(?:node/)?(\d+)/?", s)
    if not m:
        raise BadRequest("Use the node id from search_legislation, e.g. '13367' "
                         "(The Penal Code (Amendment) Act, 2026).")
    return m[1]


def _sections(lines: list[str]) -> list[dict]:
    """Numbered sections ('1. text', '2A. text') found in order in the PDF's lines. A line only
    opens a section when its number is the next one (same number with a later letter, or +1), so
    margin notes, page numbers and cross-references are not mistaken for sections."""
    secs, n, suf = [], 0, ""
    for ln in lines:
        m = _SECTION.match(ln)
        if m:
            num, s = int(m[1]), m[2]
            if num == n + 1 or (num == n and s > suf and (suf or s)):
                n, suf = num, s
                secs.append({"label": f"{num}{s}", "lines": [ln]})
                continue
        if secs:
            secs[-1]["lines"].append(ln)
    return secs


def _md(lines: list[str]) -> str:
    """Hard-wrapped PDF lines to paragraphs: a new paragraph before '(a)', '(1)', '1.' lines."""
    out: list[str] = []
    for ln in lines:
        if out and not re.match(r"^(\(\w{1,4}\)|\d{1,3}[A-Z]{0,2}\.\s)", ln):
            out[-1] += " " + ln
        else:
            out.append(ln)
    return "\n\n".join(out)


def _label(p: str) -> str:
    s = _http.clean(p).rstrip(".")
    s = re.sub(r"^(?:section|sec\.?|s\.|§)\s*", "", s, flags=re.I)
    return s.upper().replace(" ", "")


def _year_filter(f: dict) -> tuple[int, int] | None:
    y = _http.clean(str(f.get("year") or ""))
    if not y:
        return None
    m = re.fullmatch(r"(\d{4})(?:\s*-\s*(\d{4}))?", y)
    if not m or int(m[1]) > int(m[2] or m[1]):
        raise BadRequest("year must be like 2022 or a range 2020-2022.")
    return int(m[1]), int(m[2] or m[1])


# --------------------------------------------------------------------------- #
# fetching
# --------------------------------------------------------------------------- #
async def _fetch_page(n: int, budget: list) -> list[dict]:
    """Index page n from the cache, else fetched (counts one against the budget)."""
    if n not in _pages:
        budget[0] -= 1
        r = await _http.get_or_raise(f"{INDEX}?page={n}", f"Acts of Parliament index page {n}")
        _pages[n] = _parse_index(r.text)
    return _pages[n]


async def _start_page(y2: int, budget: list) -> int:
    """First index page that may hold year y2 (years fall page by page: bisect on each page's
    first row). The year can start on the page before, so one page earlier is returned."""
    lo, hi = 0, _last[0]
    while lo < hi and budget[0] > 0:
        mid = (lo + hi) // 2
        rows = await _fetch_page(mid, budget)
        if rows and rows[0]["year"] <= y2:
            hi = mid
        else:
            lo = mid + 1
    return max(lo - 1, 0)


async def _law(id: str) -> dict:
    nid = _node_id(id)
    if nid not in _laws:
        r = await _http.get_or_raise(f"{BASE}/node/{nid}", f"Act page node {nid}")
        title, pdf = _parse_node(r.text)
        host = (urlsplit(pdf).hostname or "").lower()
        if host != HOST:
            raise SourceError(f"The Act PDF is hosted at {host}, not {HOST}; not fetched.")
        pr = await _http.get_or_raise(pdf, f"Act PDF for node {nid}")
        text = _http.pdf_text(pr.content)
        if not text:
            raise SourceError(f"The PDF of {title} has no text layer (scanned); read it at {pdf}.")
        _http.lru_put(_laws, nid, {"title": title, "pdf": pdf, "lines": text.splitlines()}, 8)
    return _laws[nid]


class Zambia(Jurisdiction):
    code = "zm"
    name = "Zambia"
    languages = ("en",)
    aliases = ("zambia", "zmb")
    sources = (
        Source(
            name="National Assembly of Zambia: Acts of Parliament (parliament.gov.zm)",
            url=BASE, covers=("legislation",),
            licence="no terms page found; robots.txt allows these pages (2026-12-03)",
            commercial_use=None, ai_use=None, auth="none",
            rate_limit="documented: Crawl-delay 10 in robots.txt; 10 s spacing kept (52 index pages "
                       "make a cold full scan about 9 minutes)",
            terms_url=f"{BASE}/robots.txt",
            warning="Acts as enacted, not consolidated (amendments are separate Acts). A search without the "
                    "year filter may be partial: repeat it to go further.",
        ),
    )
    legislation_filters = {
        "year": "year of the Act, e.g. 2024, or a range 2020-2022 (the source's year grouping; "
                "found by bisecting the index, so it is much faster than an unfiltered search)",
    }
    min_interval = {HOST: 10.0}
    notes = ("Acts of Parliament as enacted (the Act PDFs), newest first, from the National Assembly "
             "of Zambia: about 1,000 listed, no consolidated texts (amendments are separate Acts). "
             "Each search fetches at most 10 index pages at 10 s apart: a search without the year "
             "filter may be partial; repeat it to go further. No case law.")
    gaps = (
        "Consolidated Laws of Zambia (the /acts/volumes pages): not built, texts not verified",
        "Case law: no official source built for Zambia",
        "Section headings: the PDFs put them in the margin, so they are not in the TOC (first words "
        "of each section are shown instead)",
    )
    samples = {"legislation_query": "penal code", "law_id": "13367", "provision": "1"}

    async def search_legislation(self, query, *, limit, page, filters):
        yr = _year_filter(filters or {})
        words = _http.fold_ascii(query or "").lower().split()
        need = page * limit
        budget = [FETCH_BUDGET]
        n = await _start_page(yr[1], budget) if yr else 0
        found, scanned, state = [], 0, "end"
        while n <= _last[0]:
            if n not in _pages and budget[0] <= 0:
                state = "budget"
                break
            rows = await _fetch_page(n, budget)
            scanned += 1
            for r in rows:
                if yr and not yr[0] <= r["year"] <= yr[1]:
                    continue
                if all(w in _http.fold_ascii(r["title"]).lower() for w in words):
                    found.append(r)
            if len(found) >= need:
                state = "enough"
                break
            if yr and rows and all(r["year"] < yr[0] for r in rows):
                state = "year"
                break
            n += 1
        items = [LawHit(id=r["id"], title=r["title"], type="Act", number=r["number"],
                        url=f"{BASE}/node/{r['id']}") for r in found[(page - 1) * limit:need]]
        done = state in ("end", "year")
        if done and yr:
            note = (f"All index pages that can hold {yr[0]}" + (f"-{yr[1]}" if yr[1] != yr[0] else "")
                    + " were read. The last pages of the source's list are not in year order "
                      "(Acts with missing or odd dates), so a year filter can miss those; "
                      "search without it to include them.")
        elif done:
            note = "The whole Acts of Parliament list was read (title words only; no full-text search)."
        else:
            why = ("enough matches for this page were found" if state == "enough"
                   else f"the limit of {FETCH_BUDGET} new index pages per call (10 s apart, "
                        "the site's crawl delay) was reached")
            note = (f"Partial: {why}; {len(_pages)} of {_last[0] + 1} index pages have been read "
                    "(newest first), so older Acts may match too. Repeat the search to read further"
                    + ("" if yr else ", or add a year filter") + ".")
        return Results(items=items, total=len(found) if done else None, note=note, incomplete=not done)

    async def get_legislation_toc(self, id):
        law = await _law(id)
        secs = _sections(law["lines"])
        entries = [TocEntry(title=_http.clean(f"{s['label']}. {s['lines'][0].split('. ', 1)[1]}")[:90],
                            level=0, provision=s["label"]) for s in secs]
        note = ("Sections are detected from the PDF's text layer; the section headings sit in the "
                "margin and are not separated, so first words are shown." if secs else
                "No numbered sections were detected in this PDF; use get_legislation_text.")
        return Toc(id=_node_id(id), title=law["title"], url=f"{BASE}/node/{_node_id(id)}",
                   entries=entries, note=note)

    async def get_legislation_provision(self, id, provision):
        law = await _law(id)
        secs = _sections(law["lines"])
        want = _label(provision)
        for s in secs:
            if s["label"] == want:
                return Provision(
                    law_id=_node_id(id), law_title=law["title"], provision=s["label"],
                    text=f"## Section {s['label']}\n\n" + _md(s["lines"]),
                    url=f"{BASE}/node/{_node_id(id)}",
                    note="PDF text layer: margin notes and page headers can sit inside the text; "
                         "the last section also carries any Schedule. Check the PDF for anything "
                         "that matters: " + law["pdf"])
        some = ", ".join(s["label"] for s in secs[:8]) or "none detected"
        raise NotFound(f"No section {provision!r} in {law['title']}. Detected sections: {some}.")

    async def get_legislation_text(self, id):
        law = await _law(id)
        text = "\n".join(law["lines"])
        md = {}
        m = _ASSENT.search(text)
        if m:
            d = re.match(r"(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+),?\s+(\d{4})", m[1].strip())
            if d:
                md["Date of assent"] = _http.en_date(f"{d[2]} {int(d[1])}, {d[3]}")
        md["PDF"] = law["pdf"]
        md = {k: v for k, v in md.items() if v}
        return LawText(id=_node_id(id), title=law["title"], text=_md(law["lines"]),
                       url=f"{BASE}/node/{_node_id(id)}", metadata=md,
                       note="The Act as enacted, from the PDF text layer (margin notes and page "
                            "headers are mixed into the text). Not a consolidated version.")
