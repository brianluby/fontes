"""Massachusetts General Laws (MGL), live from the General Court's website (malegislature.gov). UNOFFICIAL, by the site's own words.

Checked 2026-12-03 from one machine (about 30 requests to malegislature.gov, the first ones by curl with a generic agent,
the rest through _http.py; the saved pages are the evidence):
  * robots.txt (https://malegislature.gov/robots.txt) reads "User-agent: *" and "Disallow:" (empty): nothing is disallowed
    and there is no Crawl-delay. 1 s between requests is kept here (MIN_INTERVAL).
  * Terms, https://malegislature.gov/StateHouse/TermsAndConditions ("Terms And Conditions", linked in every footer):
    "By using the General Court website you agree to these terms and conditions." Under "Images and Copyright": "With
    respect to material copyrighted by the General Court, including the design, layout, and other features of this
    website, the General Court forbids any copying or use other than "fair use" under the Copyright Act. "Fair use"
    includes activities such as comment, news reporting, criticism, teaching, research, and other related activities."
    Under "Disclaimer": "The information contained in this website is for general information purposes only." and "Any
    reliance you place on such information is therefore strictly at your own risk." The page says nothing about bots,
    automated access, scraping, AI or commercial use, and does not say whether the text of the laws is "material
    copyrighted by the General Court". So commercial_use and ai_use are None (not stated). The footer says "Copyright (c)
    2026 The General Court of the Commonwealth of Massachusetts".
  * Official status: the index page https://malegislature.gov/Laws/GeneralLaws says "This site provides an unofficial
    version of the General Laws" and, in a box, "NOTICE: This is NOT the official version of the General Laws of
    Massachusetts. ... do not rely on this information without first checking the Official Edition of the General Laws of
    Massachusetts." and "This site includes all amendments to the General Laws passed before May 31, 2026 [as read on
    2026-12-03]". The section and chapter pages carry no such notice, so every answer quotes the index page's words.
    SOURCE.official is False.
  * Reach: the pages were read from one machine on 2026-12-03 and no block, CAPTCHA or non-US refusal was seen. Whether the
    site refuses addresses outside the United States was NOT tested; that is a limit, and it is stated in SOURCE.warning
    and in every note.
  * Pages (ordinary HTML GETs, no key):
      /Laws/GeneralLaws/Chapter266                 301 to /Laws/GeneralLaws/PartIV/TitleI/Chapter266 (the Part and Title are
                                                   never needed from the caller: the one redirect is followed by hand, same host)
      .../Chapter266/Section30                     one section; the short form redirects likewise. 404 when it does not exist.
        h2#skipTo "Section 30: <small>Larceny; general provisions and penalties</small>", then the text as paragraphs that
        follow that h2 inside its div; <title> "General Law - Part IV, Title I, Chapter 266, Section 30". A repealed
        section has the heading ("Section 6: Repealed, 1932, 192, Sec. 3") and an empty body.
      the chapter page: h2#skipTo "Chapter 266: CRIMES AGAINST PROPERTY", ul.generalLawsList of "Section N <title>" links
      /Laws/Search?SearchTerms=larceny&Page=1&Refinements[lawslawtype]=47656e6572616c204c6177 (hex of "General Law"): 25
        rows a page, "Showing results 1 to 25 of about 54 results.", each row the Chapter and Section links, the heading
        and a snippet with the hit in <strong>. /Laws/GeneralLaws/Search?SearchTerms= redirects to it.
    Odd labels seen in the chapter 266 list: "Section 3, 4" (href Section3,%204) and "Section 102A1/2" (href Section102A1~2).
    They are not built from the label: the href is taken from the chapter page, so such a section costs one more request.
  * Not used: GetChaptersForTitle and GetJsTree (the page's own scripts), get_legislation_text (a chapter is many sections;
    read the table of contents and then each section). Not seen, so not guessed: a section with a table or image, and a
    chapter page grouped under headings (it is read as the plain list it is; any row not read is a SourceError).

Ids: a chapter "266" or "93A" ("Chapter 266", "c. 266" and "ch. 266" too). A provision is a section number such as "30",
"24L" or "1A", with or without "Section", "§" or "c. 266, §"; a chapter in the provision must be the id's chapter.
"""
from __future__ import annotations

import re
import time
from urllib.parse import quote, urlsplit

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import LawHit, Provision, Results, Toc, TocEntry

HOST = "malegislature.gov"
MIN_INTERVAL = {HOST: 1.0}
BASE = f"https://{HOST}"
GL = f"{BASE}/Laws/GeneralLaws"
MAX_BYTES = 3 * 2**20
PER_PAGE = 25
CACHE_SECONDS = 3600
LAW_TYPE = "47656e6572616c204c6177"       # hex of "General Law", the site's own refinement token

TERMS_URL = f"{BASE}/StateHouse/TermsAndConditions"
NOTICE_QUOTE = ("NOTICE: This is NOT the official version of the General Laws of Massachusetts. While reasonable efforts "
                "have been made to ensure the accuracy of the data provided, do not rely on this information without "
                "first checking the Official Edition of the General Laws of Massachusetts.")
UPTO_QUOTE = "This site includes all amendments to the General Laws passed before May 31, 2026"
FAIR_QUOTE = ("With respect to material copyrighted by the General Court, including the design, layout, and other "
              "features of this website, the General Court forbids any copying or use other than \"fair use\" under the "
              "Copyright Act.")
RELY_QUOTE = "Any reliance you place on such information is therefore strictly at your own risk."
COPYRIGHT_QUOTE = "Copyright © 2026 The General Court of the Commonwealth of Massachusetts"
REACH = ("Limit: the site was read from one machine on 2026-12-03 with no block seen; whether it refuses addresses outside "
         "the United States was not tested, so it may not answer from outside the United States.")
NOTE = (f"Unofficial copy: the General Court's index page ({GL}) says \"{NOTICE_QUOTE}\" and \"{UPTO_QUOTE}\" (as read "
        f"2026-12-03). Its terms ({TERMS_URL}) say \"{FAIR_QUOTE}\" and \"{RELY_QUOTE}\" The terms do not say whether the "
        f"text of the laws is covered by that copyright notice, and do not mention bots. {REACH}")

SOURCE = Source(
    "Massachusetts General Laws (General Court, malegislature.gov; unofficial version)", GL,
    covers=("legislation",), official=False,
    licence=f"General Court website terms ({TERMS_URL}): \"{FAIR_QUOTE}\" The terms do not say whether the text of the laws "
            f"is such material, and say nothing about automated access, AI or commercial use. The footer says "
            f"\"{COPYRIGHT_QUOTE}\"",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="robots.txt allows everything and states no Crawl-delay; no rate limit is documented; 1 s between requests "
               "here; no 429 seen in about 30 requests (2026-12)",
    terms_url=TERMS_URL,
    warning=f"{NOTE} Check the official edition before relying on a section.")

_CH = r"[0-9]{1,3}[A-Z]{0,2}"
_SEC = r"[0-9]{1,4}[A-Z]{0,3}(?:\s?1/2)?"
_CHAPTER = re.compile(_CH)
_PLAIN = re.compile(r"[0-9]{1,4}[A-Z]{0,3}")
_SECS = rf"{_SEC}(?:\s*(?:,|to|TO)\s*{_SEC})*"          # "3, 4", "44 to 46"
_ODD = re.compile(_SECS)
_LEAD = re.compile(rf"^(?:(?:m\.?\s*g\.?\s*l\.?(?:\s*a\.?)?|g\.?\s*l\.?)\s*)?(?:(?:chapter|ch|c)\.?\s*({_CH})\s*[,;]?\s*)?"
                   rf"(?:(?:section|sec|s)\.?\s*|§+\s*)?", re.I)
_CACHE: dict[str, tuple[float, str, str]] = {}      # url -> (time, final url, body)


# --------------------------------------------------------------------------- inputs
def _chapter(id_: str) -> str:
    s = _http.clean(id_).upper()
    s = re.sub(r"^(?:CHAPTER|CH|C)\.?\s*", "", s)
    if not _CHAPTER.fullmatch(s) or s.lstrip("0") != s or not s:
        raise BadRequest("A Massachusetts General Laws id is a chapter number such as 266 or 93A (a chapter of Parts I to "
                         f"IV, 1 to 282); got {id_!r}.")
    return s


def _section(label: str, chapter: str) -> str:
    s = _http.clean(label)
    m = _LEAD.match(s)
    if m and m[1] and m[1].upper() != chapter:
        raise BadRequest(f"Section {s[m.end():]} is cited in chapter {m[1].upper()}, but the id is chapter {chapter}.")
    num = s[m.end():].strip(" .").upper() if m else s.upper()
    if not _ODD.fullmatch(num):
        raise BadRequest("A Massachusetts General Laws provision is a section number such as 30, 24L or 1A (with or "
                         f"without \"Section\", § or \"c. {chapter},\"); got {label!r}.")
    return num


# --------------------------------------------------------------------------- fetching
def _t(el) -> str:
    return _http.clean(el.text_content()) if el is not None else ""


async def _get(url: str, what: str, *, redirects: int = 0) -> tuple[str, str]:
    """(final url, body). One same-host redirect is followed by hand so that the throttle counts both requests."""
    hit = _CACHE.get(url)
    now = time.monotonic()
    if hit and now - hit[0] < CACHE_SECONDS:
        return hit[1], hit[2]
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Massachusetts General Court site could not be reached for {what} ({type(e).__name__}); "
                          f"try again shortly. {REACH}", "network") from None
    if r.status_code in (301, 302, 307, 308):
        loc = urlsplit(r.headers.get("Location", ""))
        if redirects or loc.hostname not in (None, HOST) or not loc.path.startswith("/Laws/"):
            raise SourceError(f"The Massachusetts site redirected {what} somewhere this adapter does not follow; nothing "
                              f"is returned. Open {url}", r.status_code)
        target = f"{BASE}{loc.path}" + (f"?{loc.query}" if loc.query else "")
        final, body = await _get(target, what, redirects=1)
        _CACHE[url] = (now, final, body)
        return final, body
    if r.status_code == 404:
        raise NotFound(f"{what}: not found on malegislature.gov (HTTP 404). Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Massachusetts General Court site failed for {what} (HTTP {r.status_code}); nothing is "
                          f"returned. Open {url}. {REACH}", r.status_code)
    _http.lru_put(_CACHE, url, (now, url, r.text), 64)
    return url, r.text


def _doc(body: str, what: str, url: str):
    try:
        return lhtml.fromstring(body)
    except Exception:
        raise SourceError(f"The Massachusetts page for {what} could not be read; nothing is returned. Open {url}",
                          200) from None


def _head(doc, what: str, url: str):
    h = doc.xpath("//h2[@id='skipTo']")
    if len(h) != 1:
        raise SourceError(f"The Massachusetts page for {what} is not in the shape this adapter reads (no heading); "
                          f"nothing is returned. Open {url}", 200)
    return h[0]


async def _chapter_page(chapter: str):
    """(final url, doc) of a chapter's page; the Part and Title come from the site's own redirect."""
    what = f"chapter {chapter}"
    url, body = await _get(f"{GL}/Chapter{chapter}", what)
    if not re.fullmatch(rf"{re.escape(GL)}/Part[IVX]+/Title[IVXLC]+/Chapter{chapter}", url):
        raise SourceError(f"The Massachusetts page for {what} did not redirect to its Part and Title as expected "
                          f"({url}); nothing is returned.", 200)
    doc = _doc(body, what, url)
    heading = re.fullmatch(rf"Chapter {chapter}:\s*(.*)", _t(_head(doc, what, url)))
    if not heading:
        raise SourceError(f"The Massachusetts page for {what} shows another chapter ({_t(_head(doc, what, url))!r}); "
                          f"nothing is returned. Open {url}", 200)
    return url, doc, heading[1]


def _rows(doc, chapter: str, url: str) -> list[tuple[str, str, str]]:
    """[(section label, title, href)] of a chapter page."""
    out = []
    for a in doc.xpath("//ul[contains(@class,'generalLawsList')]/li/a"):
        label = _t(a.xpath("./span[contains(@class,'section')]")[0]) if a.xpath("./span[contains(@class,'section')]") else ""
        title = _t(a.xpath("./span[contains(@class,'sectionTitle')]")[0]) if a.xpath("./span[contains(@class,'sectionTitle')]") else ""
        href = a.get("href", "")
        m = re.fullmatch(rf"Section ({_SECS})", label)
        if not m or not re.fullmatch(rf"/Laws/GeneralLaws/Part[IVX]+/Title[IVXLC]+/Chapter{chapter}/Section[^/?#]+", href):
            raise SourceError(f"The Massachusetts list for chapter {chapter} has a row this adapter does not read "
                              f"({label[:60]!r}); nothing is returned. Open {url}", 200)
        out.append((m[1], title, href))
    return out


# --------------------------------------------------------------------------- provision
async def get_legislation_provision(id: str, provision: str) -> Provision:
    chapter = _chapter(id)
    num = _section(provision, chapter)
    what = f"section {num} of chapter {chapter}"
    if _PLAIN.fullmatch(num):
        url, body = await _get(f"{GL}/Chapter{chapter}/Section{num}", what)
    else:
        curl, cdoc, _ = await _chapter_page(chapter)
        hrefs = [h for lab, _, h in _rows(cdoc, chapter, curl) if re.sub(r"\s+", "", lab).upper() == re.sub(r"\s+", "", num)]
        if not hrefs:
            raise NotFound(f"{what}: the table of contents of chapter {chapter} ({curl}) has no such section")
        url, body = await _get(f"{BASE}{hrefs[0]}", what)
    doc = _doc(body, what, url)
    h = _head(doc, what, url)
    hm = re.fullmatch(r"Section (\S.*?):\s*(.*)", _t(h))
    ti = _t(doc.xpath("//title")[0]) if doc.xpath("//title") else ""
    tm = re.fullmatch(rf"General Law - (Part [IVX]+, Title [IVXLC]+), Chapter {chapter}, Section (.+)", ti)
    if not hm or not tm or re.sub(r"\s+", "", hm[1].upper()) != re.sub(r"\s+", "", num):
        raise SourceError(f"The Massachusetts page for {what} showed another section or chapter ({ti!r}, {_t(h)[:60]!r}); "
                          f"nothing is returned. Open {url}", 200)
    paras = []
    for sib in h.itersiblings():
        if sib.tag != "p":
            continue
        s = _t(sib)
        if s:
            paras.append(s)
    head = f"Section {hm[1]}: {hm[2]}".strip().rstrip(":")
    text = "\n\n".join([f"**{head}**", *paras])
    extra = ("The page's own heading says \"Repealed\" (or Reserved or Renumbered), and has no text; its words are shown."
             if not paras and re.match(r"(?:\[?(?:repealed|reserved|renumbered))", hm[2], re.I) else "")
    return Provision(law_id=chapter, law_title=f"Massachusetts General Laws, {tm[1]}, Chapter {chapter}",
                     provision=hm[1], text=text, url=url, as_of="", note=" ".join(x for x in (extra, NOTE) if x))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    chapter = _chapter(id)
    url, doc, name = await _chapter_page(chapter)
    entries = [TocEntry(f"Section {lab}: {title}".rstrip(": "), 0, lab) for lab, title, _ in _rows(doc, chapter, url)]
    if not entries:
        raise SourceError(f"The Massachusetts page {url} listed no sections this adapter knows; open it", 200)
    return Toc(id=chapter, title=f"Massachusetts General Laws, Chapter {chapter}: {name}", url=url, entries=entries,
               note="Sections of the chapter; read one with get_legislation_provision. " + NOTE)


# --------------------------------------------------------------------------- search


def _search_rows(doc, final: str) -> tuple[int | None, list[LawHit]]:
    summary = _t(doc.xpath("//div[contains(@class,'searchResultSummary')]")[0]) if doc.xpath(
        "//div[contains(@class,'searchResultSummary')]") else ""
    rows = doc.xpath("//table[@id='searchTable']/tbody/tr")
    m = re.search(r"of (?:about )?([0-9,]+) results?", summary)
    total = int(m[1].replace(",", "")) if m else (0 if not rows and re.search(r"(?i)\bno (results|laws)|0 results", _t(doc)) else None)
    if total is None and not rows:
        raise SourceError("The Massachusetts search answered in a layout this adapter does not know; try the words on "
                          f"{GL}", 200)
    items: list[LawHit] = []
    for tr in rows:
        links = tr.xpath("./td[contains(@class,'lawCol')]/a/@href")
        cm = re.fullmatch(r"/Laws/GeneralLaws/Part[IVX]+/Title[IVXLC]+/Chapter(" + _CH + r")/Section([^/?#]+)", links[0]) if links else None
        t = tr.xpath("./td[contains(@class,'longTitle')]")
        label = _t(tr.xpath("./td[contains(@class,'lawCol')]/a")[0]) if links else ""
        sm = re.fullmatch(rf"Section ({_SECS})", label)
        if not cm or not t or not sm:
            raise SourceError(f"The Massachusetts search has a row this adapter does not read ({label[:40]!r}); nothing is "
                              f"returned. Open {final}", 200)
        title = _t(t[0].xpath("./a")[0]) if t[0].xpath("./a") else ""
        snippet = _t(t[0].xpath("./p")[0]) if t[0].xpath("./p") else ""
        items.append(LawHit(id=cm[1], title=f"Chapter {cm[1]}, Section {sm[1]}: {title}".rstrip(": "), type="General Law section",
                            number=sm[1], snippet=snippet[:300], url=f"{BASE}{links[0]}"))
    return total, items


async def search_legislation(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    q = _http.clean(query)
    if not q:
        raise BadRequest("Give search words for the Massachusetts General Laws.")
    if filters:
        raise BadRequest("The Massachusetts General Laws search has no filters.")
    limit, page = max(1, min(int(limit or 10), PER_PAGE)), max(1, int(page or 1))
    first = (page - 1) * limit
    site_page, skip = first // PER_PAGE + 1, first % PER_PAGE
    items: list[LawHit] = []
    total = None
    for sp in (site_page, site_page + 1):
        if sp > site_page and (skip + limit <= PER_PAGE or total is None or total <= (sp - 1) * PER_PAGE):
            break
        url = f"{BASE}/Laws/Search?SearchTerms={quote(q)}&Page={sp}&Refinements%5Blawslawtype%5D={LAW_TYPE}"
        final, body = await _get(url, "the search")
        total, got = _search_rows(_doc(body, "the search", final), final)
        items += got
    items = items[skip:skip + limit]
    note = ("Each hit is a section: its id is the chapter, its number is the section to read with get_legislation_provision. "
            + NOTE)
    return Results(items=items, total=total, note=note)
