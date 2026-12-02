"""Florida Statutes, live from Online Sunshine, the Florida Legislature's own site.

Checked 2026-12-01 (8 requests):
  * robots.txt (https://www.leg.state.fl.us/robots.txt): "User-agent: *  Disallow: /employees/" plus
    Disallow: / for the bots Drifter and SemrushBot. No Crawl-delay, nothing about AI. Nothing used here
    is under /employees/.
  * Terms: the only policy page is the Privacy Statement
    (/cgi-bin/View_Page.pl?File=privacy.html&Directory=welcome/&Location=app&Tab=info_center&Submenu=4).
    No terms of use and no limit on automated reading were found. The footer says "Copyright
    1995-2026 The Florida Legislature".
  * Chapter n lives in a folder of one hundred chapters: chapter 768 is 0700-0799/0768/. Pages, all GET
    on /statutes/index.cfm with App_mode=Display_Statute and URL=<folder>/<page>:
      the whole chapter    <folder>/<chapter>/<chapter>.html          (parts, section index, all sections)
      one section          <folder>/<chapter>/Sections/<chapter>.<fraction>.html
    The chapter is padded to four digits (0768.81 is section 768.81, 0020.055 is 20.055).
  * A section that does not exist answers HTTP 200 with the text "The statute you have selected cannot
    be found." (no 404), so that text is what decides NotFound. A section page holds one
    <div class="Section"> whose SectionNumber is the section's own number; it is compared with the
    number asked for before anything is returned.
  * Search: GET /statutes/index.cfm?Mode=Search%20Statutes&AppMode=Display_Results&Search_String=...
    &Start=<1, 11, 21..>&NumPerPage=10&Submenu=2&Tab=statutes. It works without a key, ten hits a page
    with "(84 returns)" in the header. Hits are sections, with a short abstract.
  * The site serves the current edition only ("The 2026 Florida Statutes"); it gives no edition date, so
    as_of stays empty and the edition year is put in the note.
"""
from __future__ import annotations

import re
from urllib.parse import quote_plus

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import LawHit, LawText, Provision, Results, Toc, TocEntry

HOST = "www.leg.state.fl.us"
MIN_INTERVAL = {HOST: 1.0}
BASE = f"https://{HOST}/statutes/index.cfm"
SEARCH_TIPS = f"https://{HOST}/index.cfm?Mode=Search%20Statutes&Submenu=2&Tab=statutes"
MAX_BYTES = 5 * 2**20
PER_PAGE = 10
MAX_LISTED = 1000   # the site's results page lists pages up to 100 of 10 (seen 2026-12-01 for a query reporting 1000)

SOURCE = Source(
    "Online Sunshine, Florida Statutes (The Florida Legislature)", f"https://{HOST}/statutes",
    covers=("legislation",),
    licence="Not stated on the site: no terms of use found, only a Privacy Statement; the footer reads "
            "Copyright 1995-2026 The Florida Legislature",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; no Crawl-delay in robots.txt, 1 s spacing here, no 429 seen in 8 requests (2026-12)",
    terms_url=f"https://{HOST}/cgi-bin/View_Page.pl?File=privacy.html&Directory=welcome/&Location=app"
              "&Tab=info_center&Submenu=4",
    official=True)

_CHAPTER = re.compile(r"[0-9]{1,4}")
_SECTION = re.compile(r"([0-9]{1,4})\.([0-9]{2,6})")
_NOT_FOUND = "statute you have selected cannot be found"
_EMSP = " "


def _t(el) -> str:
    """Text of an element; the site puts each em dash in its own span, so no spaces around it."""
    return re.sub(r"\s*\u2014\s*", "\u2014", _http.text(el)).strip(_EMSP + " ")


def _chapter(id_: str) -> int:
    s = (id_ or "").strip()
    if not _CHAPTER.fullmatch(s) or not 1 <= int(s) <= 1999:
        raise BadRequest(f"A Florida law id is a chapter number such as 768 (got {id_!r}).")
    return int(s)


_SUB = re.compile(r"((?:\s*\((?:[0-9]{1,3}|[A-Za-z]{1,3})\)){1,6})$")


def _split_sub(label: str) -> tuple[str, str]:
    """('95.11', '(3)(a)') for '95.11(3)(a)'; the section number is validated by _section afterwards."""
    s = _http.clean(label)
    m = _SUB.search(s)
    return (s[:m.start()].rstrip(), re.sub(r"\s+", "", m[1])) if m else (s, "")


def _section(label: str) -> tuple[int, str]:
    s = _http.clean(label)
    s = re.sub(r"(?i)^(fla\.? ?stat(?:utes|s)?\.?|f\.? ?s\.?|florida statutes)\s+", "", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§)\s*", "", s)
    s = re.sub(r"(?i)\s*(f\.s\.|fla\. stat\.|florida statutes)\.?$", "", s).strip()
    m = _SECTION.fullmatch(s)
    if not m and _CHAPTER.fullmatch(s):
        n = int(s)
        if not 1 <= n <= 1999:
            raise BadRequest(f"'{n}' is a chapter number out of range (chapters run from 1 to 1999), and a chapter is "
                             "not a section anyway. A provision is a section number such as 768.81.")
        raise BadRequest(f"'{n}' is a chapter, not a section. A provision is a section number such as {n}.81; for "
                         f"the whole chapter use get_legislation_toc or get_legislation_text with the chapter as "
                         f"the id ({n}).")
    if not m:
        raise BadRequest(f"A Florida provision is a section number such as 768.81 (got {label!r}).")
    return int(m[1]), m[2]


def _dir(ch: int) -> str:
    lo = ch // 100 * 100
    return f"{lo:04d}-{lo + 99:04d}"


def _chapter_url(ch: int) -> str:
    return f"{BASE}?App_mode=Display_Statute&URL={_dir(ch)}/{ch:04d}/{ch:04d}.html"


def _section_url(ch: int, frac: str) -> str:
    return f"{BASE}?App_mode=Display_Statute&URL={_dir(ch)}/{ch:04d}/Sections/{ch:04d}.{frac}.html"


async def _page(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"Online Sunshine could not be reached for {what} ({type(e).__name__}); try again shortly",
                          "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: not found on Online Sunshine")
    if r.status_code != 200:
        raise SourceError(f"Online Sunshine failed for {what} (HTTP {r.status_code})", r.status_code)
    return r


def _cls(el, name: str) -> list:
    return el.xpath(f".//*[contains(concat(' ', normalize-space(@class), ' '), ' {name} ')]")


def _first(el, name: str) -> str:
    found = _cls(el, name)
    return _t(found[0]) if found else ""


def _edition(doc) -> str:
    m = re.search(r"The (\d{4}) Florida Statutes", _http.text(doc))
    return m[1] if m else ""


def _note(doc) -> str:
    year = _edition(doc)
    return (f"The {year} Florida Statutes, the edition the site shows now; the site gives no edition date. "
            if year else "The edition the site shows now; the site gives no edition date. ") + \
        "Check the page at the link, it is the official text."


def _block(div) -> list[str]:
    """Paragraphs of one level of a section's body: its number and own text, then nested levels."""
    out: list[str] = []
    own = [c for c in div if c.tag == "span"]
    line = re.sub(r"\s*\u2014\s*", "\u2014", " ".join(_t(c) for c in own if _t(c)))
    if line:
        out.append(line)
    for c in div:
        if c.tag == "div":
            out += _block(c)
        elif c.tag not in ("span", "sup") and _t(c):   # <p> notes, tables: kept, never dropped
            out.append(_t(c))
    return out


def _section_md(sec) -> str:
    num = _first(sec, "SectionNumber")
    head = " ".join(_t(c) for c in sec if c.tag == "span" and "SectionBody" not in (c.get("class") or ""))
    head = re.sub(r"\s*\u2014\s*", "\u2014", head)
    parts = [f"**{head}**" if head else f"**{num}**"]
    for body in (c for c in sec if c.tag == "span" and "SectionBody" in (c.get("class") or "")):
        direct = [c for c in body if c.tag == "span"]
        for c in direct:
            if _t(c):
                parts.append(_t(c))
        for c in body:
            if c.tag == "div":
                parts += _block(c)
            elif c.tag not in ("span", "sup") and _t(c):
                parts.append(_t(c))
    for c in sec:
        if c.tag == "div":
            parts += _block(c)
        elif c.tag not in ("span", "sup") and _t(c):
            parts.append(_t(c))
    return "\n\n".join(p for p in parts if p)


def _sections(doc) -> list:
    return doc.xpath("//div[@class='Section']")


async def _provision_page(ch: int, frac: str, num: str):
    url = _section_url(ch, frac)
    r = await _page(url, f"section {num}")
    doc = lhtml.fromstring(r.text)
    secs = _sections(doc)
    if not secs:
        if _NOT_FOUND in _http.text(doc).lower():
            raise NotFound(f"Florida Statutes section {num} does not exist in the edition on Online Sunshine "
                           f"(the site says it cannot be found). Check {url}")
        raise SourceError(f"Online Sunshine answered section {num} in a layout this adapter does not know; "
                          f"open {url} to read it", r.status_code)
    if len(secs) != 1 or _first(secs[0], "SectionNumber") != num:
        shown = ", ".join(_first(s, "SectionNumber") or "?" for s in secs)
        raise SourceError(f"Online Sunshine's page for section {num} showed {shown} instead; nothing is "
                          f"returned. Open {url}", r.status_code)
    return doc, secs[0], url


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ch = _chapter(id)
    base, sub = _split_sub(provision)
    pch, frac = _section(base)
    if pch != ch:
        raise BadRequest(f"Section {pch}.{frac} is in chapter {pch}, not chapter {ch}. "
                         f"Use id {pch} for it, or a section of chapter {ch}.")
    num = f"{ch}.{frac}"
    doc, sec, url = await _provision_page(ch, frac, num)
    note = _note(doc)
    if sub:
        note = (f"You asked for subsection {sub} of section {num}; the whole section {num} is returned, "
                f"read the subsection inside it. ") + note
    return Provision(law_id=str(ch), law_title=f"Florida Statutes chapter {ch}", provision=num,
                     text=_section_md(sec), url=url, as_of="", note=note)


def _chapter_parts(doc, ch: int):
    secs = _sections(doc)
    if not secs:
        raise SourceError("Online Sunshine answered chapter %d in a layout this adapter does not know" % ch, 200)
    name = f"{_first(doc, 'ChapterNumber')} {_first(doc, 'ChapterName')}".strip()
    return name or f"CHAPTER {ch}", secs


async def _chapter_doc(ch: int):
    url = _chapter_url(ch)
    r = await _page(url, f"chapter {ch}")
    doc = lhtml.fromstring(r.text)
    if not _sections(doc):
        if _NOT_FOUND in _http.text(doc).lower():
            raise NotFound(f"Florida Statutes chapter {ch} does not exist on Online Sunshine "
                           f"(the site says it cannot be found). Check {url}")
        # a chapter with no sections is not something the site shows; do not guess
        raise SourceError(f"Online Sunshine answered chapter {ch} in a layout this adapter does not know; "
                          f"open {url}", r.status_code)
    for s in _sections(doc):
        n = _first(s, "SectionNumber")
        m = _SECTION.fullmatch(n)
        if not m or int(m[1]) != ch:
            raise SourceError(f"Online Sunshine's page for chapter {ch} held section {n or '?'}; nothing is "
                              f"returned. Open {url}", r.status_code)
    return doc, url


async def get_legislation_toc(id: str) -> Toc:
    ch = _chapter(id)
    doc, url = await _chapter_doc(ch)
    title, _ = _chapter_parts(doc, ch)
    entries: list[TocEntry] = []
    parted = bool(doc.xpath("//div[@class='Part']"))
    for el in doc.xpath("//div[@class='Part']/div[@class='PartTitle'] | //div[@class='Section']"):
        if el.get("class") == "PartTitle":
            entries.append(TocEntry(_http.clean(_http.text(el)), 0, ""))
        else:
            num = _first(el, "SectionNumber")
            cat = _first(el, "CatchlineText")
            entries.append(TocEntry(f"{num} {cat}".strip(), 1 if parted else 0, num))
    return Toc(id=str(ch), title=f"Florida Statutes, {title}", url=url, entries=entries, note=_note(doc))


async def get_legislation_text(id: str) -> LawText:
    ch = _chapter(id)
    doc, url = await _chapter_doc(ch)
    title, secs = _chapter_parts(doc, ch)
    parts = []
    for el in doc.xpath("//div[@class='Part']/div[@class='PartTitle'] | //div[@class='Section']"):
        parts.append(f"## {_http.clean(_http.text(el))}" if el.get("class") == "PartTitle" else _section_md(el))
    return LawText(id=str(ch), title=f"Florida Statutes, {title}", text="\n\n".join(parts), url=url,
                   as_of="", metadata={"sections": str(len(secs))}, note=_note(doc))


def _strip_abstract_head(abstract: str, num: str) -> str:
    """The abstract opens "F.S. 120.536 120.536 Rulemaking..." (the number is shown twice; a footnote digit may sit
    between): drop that head and keep the heading words. A cut-off abstract that is only the head gives ""."""
    n = re.escape(num)
    return re.sub(rf"^F\.S\. {n}(?!\d)\s*(?:\d{{1,3}}\s+(?={n}(?!\d)))?(?:{n}(?!\d)\s*)?", "", abstract)


async def search_legislation(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    q = _http.clean(query)
    if not q:
        raise BadRequest("Give search words for the Florida Statutes.")
    if len(q) > 100:
        raise BadRequest("Online Sunshine takes at most 100 characters of search words.")
    if filters:
        raise BadRequest("The Florida Statutes search has no filters.")
    page = max(1, int(page or 1))
    url = (f"{BASE}?Mode=Search%20Statutes&AppMode=Display_Results&Search_String={quote_plus(q)}"
           f"&Start={(page - 1) * PER_PAGE + 1}&NumPerPage={PER_PAGE}&Submenu=2&Tab=statutes")
    r = await _page(url, "the search")
    doc = lhtml.fromstring(r.text)
    text = _http.text(doc)
    m = re.search(r"\((\d+) returns?\)", text)
    total = int(m[1]) if m else (0 if re.search(r"(?i)no (documents|results|returns|matches)|0 returns", text) else None)
    items: list[LawHit] = []
    for a in doc.xpath("//a[contains(@href,'App_mode=Display_Statute') and contains(@href,'/Sections/')]"):
        hm = re.search(r"URL=\d{4}-\d{4}/(\d{4})/Sections/\1\.(\d+)\.html", a.get("href") or "")
        if not hm:
            continue
        ch, num = int(hm[1]), f"{int(hm[1])}.{hm[2]}"
        row = a.xpath("ancestor::tr[1]")
        abstract = ""
        if row:
            abstract = _http.clean(_http.text(row[0]).split("Abstract:", 1)[-1])
        cm = re.search(rf"(?:^|\s){re.escape(num)}\s+([A-Z][^—]*?)\.—", abstract)
        catch = cm[1] if cm else ""
        snippet = _strip_abstract_head(abstract, num)
        items.append(LawHit(id=str(ch), title=f"{num} {catch}".strip(), type="Florida Statutes section",
                            number=num, snippet=snippet[:300], url=_section_url(ch, hm[2])))
    if total is None and not items:
        raise SourceError("Online Sunshine's search answered in a layout this adapter does not know; "
                          f"try {SEARCH_TIPS}", r.status_code)
    note = ("Each hit is a section: its id is the chapter, its number is the section to read with "
            "get_legislation_provision. " + _note(doc))
    if total is not None and total >= MAX_LISTED:
        note = (f"The site reports {total} matches and lists no more than {MAX_LISTED} (its page list ends at page "
                f"{MAX_LISTED // PER_PAGE}), so the true number of matches may be larger: not verified. Narrow the words. " + note)
    return Results(items=items[:limit], total=total, note=note)
