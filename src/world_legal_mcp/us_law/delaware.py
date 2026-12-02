"""Delaware Code, live from the Delaware Code site (delcode.delaware.gov).

Checked 2026-12-02 from the saved pages and notes of the wave 3 research (13 requests in all: 11 to delcode.delaware.gov,
2 to legis.delaware.gov); nothing else is claimed here.
  * robots.txt (https://delcode.delaware.gov/robots.txt) answers HTTP 404 (IIS "404 - File or directory not found."):
    no rules, no Crawl-delay, no statement on AI. The default spacing of _http is kept.
  * Terms: no terms, copyright or reuse page was found on delcode.delaware.gov (the footer links General Assembly,
    Judicial, Executive, Contact, Twitter and Help). The home page has a Notice: "The Delaware Code appearing on this
    site is prepared by the Delaware Code Revisors and the editorial staff of LexisNexis in cooperation with the
    Division of Legislative Services of the General Assembly, and is considered an official version of the State of
    Delaware statutory code." It adds that the version "includes all acts enacted as of" a date it names (on the
    2026-12-02 check, October 01, 2026) and a Disclaimer that is a no-warranty text. The sister site
    legis.delaware.gov says "All Rights Reserved" on its Copyright page without mentioning the Code or LexisNexis.
    So the licence, commercial use and AI use are not stated and stay None.
  * Static pages under https://delcode.delaware.gov/ :
      title8/index.html                  the chapters of title 8 (div.title-links, links ../title8/c001/index.html)
      title8/c001/index.html             a chapter WITH subchapters: links to title8/c001/sc01/index.html ... and no text
      title8/c001/sc01/index.html        a subchapter page: every section of it
      title8/c005/index.html             a chapter WITHOUT subchapters: the sections are on this page itself
    A section page starts with <ul class="chaptersections"> (one <li><a href="#102"> per section on the page),
    then div#TitleHead (h1 "TITLE 8", h4 the title's name, h3 "CHAPTER 1. ...", h4 the subchapter) and div#CodeBody
    with one <div class="Section"> per section: <div class="SectionHead" id="102"> "§ 102. Heading." (a note can
    sit inside it: "[For application of this section, see ...]") and the text as <p> paragraphs. After the last <p>
    come the history (a bare text node) and links to the session laws: all of that is left out here.
  * A chapter or subchapter page that does not exist is HTTP 404. A section that does not exist on an existing page
    is only a missing div id (no server signal), so a section is NotFound when its id is not on the page the
    section numbers point to. The site's own date is on the home page only; the pages state none, so as_of stays
    empty and the note points to the home page (no extra request is made for it).
  * No keyless word search was verified (the site's search box goes to a page built by JavaScript): there is no
    search here, and no whole-chapter text.

Finding the page of a section costs requests, because only the pages themselves say which sections they hold:
the title page (chapter list), the chapter page, and, for a chapter with subchapters, subchapter pages. The chapter
is guessed from the number (Delaware numbers a section as chapter times 100 plus a counter: 102 is in chapter 1,
10101 in chapter 101, a Uniform Commercial Code number 2-301 in chapter 2), the subchapter is found by halving the
list, and when a page's section list shows the number lies before or after it the neighbouring chapter is read.
A lookup stops with a SourceError after MAX_FETCHES (8) network requests: the title page, the chapter page and up
to 5 halving steps for a chapter of up to 32 subchapters, plus one more for a neighbouring chapter. The id "8/1" or
"8/1/1" names the chapter or subchapter and skips the search. Pages are kept in memory for an hour, so a second
section nearby costs 0 to 1 requests.

Limits: the chapter is a guess, and a wrong guess walks to the neighbouring chapters, each costing a chapter page and
its halving, so a lookup can exceed the 8-request cap; it then ends in a clean SourceError, never a wrong answer. A chapter
with more than 32 subchapters may not resolve within the cap. A repealed or empty subchapter page met at a halving
midpoint has no section list to say before or after, so that lookup is a SourceError (use the 8/1/1 id to skip the search).
A whole repealed section does exist on the site (8 Del. C. 506: its heading and a "Repealed by 77 Del. Laws" line).
For a hyphenated number (a UCC article) the chapter is the lettered chapter named before the hyphen when the title lists
it (2A-101 is in chapter 2A), else the numeric guess.

Chapter folders seen on the title lists of titles 1, 6, 11 and 29 (2026-12-02 probe, 5 more requests): c001 (three digits),
c002a (a lowercase letter, any of a to m: "Article 2A. Leases"), c000a ("Article A. Transitional Provisions"), c012_1
(underscore and a digit: "Chapter 12. DELAWARE FALSE CLAIMS AND REPORTING ACT") beside c012 ("Article 12. Controllable
Electronic Records"); links are written ../title6/c012a/index.html and the chapter page of an article lists its parts
as ../../title6/c002a/sc01/index.html ("Part 1. General Provisions"). The chapter number is the folder's, upper-cased
without leading zeros: "2A", "12", "12_1" (Chapter 12 of title 6 is 6/12_1, Article 12 is 6/12), "A". Title 6 lists
the UCC articles as "Article N" and the rest as "Chapter N": a hyphenated section number is searched among the articles
only, a plain one among the others. Seen on the chapter page of article 2A: the breadcrumb "Title 6 > Article 2A".
Seen on the part pages of article 2A (title6/c002a/sc01 and sc03, 2 more requests): the section ids are "2A-101" ...
"2A-301" (the heading "§ 2A-101. Short title."), and #TitleHead is h1 "TITLE 6", h3 "Commerce and Trade", h2 "SUBTITLE I",
h3 "Uniform Commercial Code", h3 "ARTICLE 2A. Leases", h4 "Part 1", h4 "General Provisions": the first h3 is NOT the
chapter, so the guard takes the one h3 that starts with CHAPTER or ARTICLE (none or two of them is refused).
UNVERIFIED (not fetched): the breadcrumb of c012_1 (only its number up to "_" is compared), the section pages of
Article 12 and of c012_1, and multi-letter or other folder forms in titles not
listed above (such a link makes the title list a SourceError "linked somewhere unexpected", never a wrong page).

Ids: a title "8", a chapter "8/1" or a subchapter "8/1/1" (the number of its folder: sc01 is 1). A provision is a
section number such as "102", "10101" or "2-301" (a leading section sign is accepted, and "8 Del. C." before it).
"""
from __future__ import annotations

import re
import time
from urllib.parse import urljoin

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "delcode.delaware.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
BASE = f"https://{HOST}/"
MAX_BYTES = 5 * 2**20
CACHE_SECONDS = 3600
CACHE_PAGES = 24
MAX_FETCHES = 8      # network requests for one lookup; see the module text

NOTICE = ("The site's Notice says the Code on it \"is prepared by the Delaware Code Revisors and the editorial staff of "
          "LexisNexis in cooperation with the Division of Legislative Services of the General Assembly, and is "
          "considered an official version of the State of Delaware statutory code\" and \"includes all acts enacted "
          "as of\" the date the home page states.")
NO_DATE = ("The section pages state no date: see the home page https://delcode.delaware.gov/ for the date the Code "
           "is current through.")
UNSTATED = ("The site states no terms of reuse. The sister site legis.delaware.gov says \"All Rights Reserved\" on its "
            "Copyright page without mentioning the Code.")

SOURCE = Source(
    "Delaware Code (Delaware Code Revisors and Division of Legislative Services, delcode.delaware.gov)", BASE,
    covers=("legislation",),
    licence="Not stated: delcode.delaware.gov has no terms, copyright or reuse page, and its Notice and Disclaimer say "
            "nothing on reuse (the Disclaimer is a no-warranty text). The sister site legis.delaware.gov says "
            "\"All Rights Reserved\" on its Copyright page without mentioning the Code. The Notice names LexisNexis "
            "as co-preparer and makes no copyright claim",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt is a 404 with no Crawl-delay; the project default spacing is used, no 429 seen in "
               "the 13 requests of the 2026-12-02 check",
    terms_url=BASE,
    warning="Delaware Code text from delcode.delaware.gov. " + NOTICE + " " + UNSTATED + " This source has no word "
            "search.",
    official=True)

_TITLE = r"[1-9][0-9]?"
_UNIT = r"(?:[0-9]{1,4}(?:[A-Za-z]|_[0-9]{1,2})?|[A-Za-z])"
_ID = re.compile(rf"({_TITLE})(?:/({_UNIT})(?:/({_UNIT}))?)?")
_SECTION = re.compile(r"[0-9]{1,5}[A-Z]{0,2}(?:-[0-9]{1,5}[A-Z]{0,2})*")
_CHAP_HREF = re.compile(r"/c([0-9]+(?:[A-Za-z]|_[0-9]{1,2})?)/index\.html$")
_SUB_HREF = re.compile(r"/sc([0-9]+[A-Za-z]?)/index\.html$")
_HEAD_NUM = re.compile(r"§+\s*([0-9A-Za-z-]+?)\.(?:\s|$)")

_CACHE: dict[str, tuple[float, str]] = {}


# --------------------------------------------------------------------------- inputs
def _unit(s: str) -> str:
    return re.sub(r"^0+(?=[0-9A-Za-z])", "", s).upper()


def _base(c: str) -> str:
    """A chapter number without its folder's "_N" tail (c012_1 is chapter 12; its pages may say only "12")."""
    return re.sub(r"_[0-9]+$", "", c)


def _id(id_: str) -> tuple[str, ...]:
    m = _ID.fullmatch((id_ or "").strip())
    if not m:
        raise BadRequest("A Delaware Code id is a title such as 8, a chapter such as 8/1 or a subchapter such as 8/1/1 "
                         f"(as the table of contents shows them); got {id_!r}.")
    return tuple(_unit(x) for x in m.groups() if x is not None)


def _section(label: str, title: str) -> tuple[str, str]:
    """(section number, subsection part asked for or '') after taking off a citation prefix."""
    s = _http.clean(label)
    m = re.match(r"(?i)^(\d{1,2})\s*Del\.?\s*(?:Code|C\.?)\s*", s)
    if m:
        if _unit(m[1]) != title:
            raise BadRequest(f"The citation names title {m[1]}, not title {title} (the id given).")
        s = s[m.end():]
    s = re.sub(r"(?i)^(section|sec\.?|§+)\s*", "", s).strip()
    sub = ""
    m = re.search(r"((?:\s*\([0-9A-Za-z]{1,4}\))+)$", s)
    if m:
        sub, s = _http.clean(m[1]).replace(" ", ""), s[:m.start()].strip()
    s = s.rstrip(".").upper()
    if _SECTION.fullmatch(s):
        return s, sub
    raise BadRequest("A Delaware Code provision is a section number such as 102, 10101 or 2-301 "
                     f"(got {label!r}). Other shapes were not seen on the site and are not guessed.")


def _key(num: str) -> tuple:
    """Order of section numbers: digits as numbers, letters after; used only to say before, after or inside a page."""
    return tuple((int(d), "") if d else (-1, w) for d, w in re.findall(r"([0-9]+)|([A-Za-z]+)", num))


# --------------------------------------------------------------------------- fetching
class _Run:
    """Counts the network requests of one lookup (cached pages are free)."""

    def __init__(self):
        self.fetched = 0

    async def page(self, url: str, what: str, marker: str):
        now = time.monotonic()
        hit = _CACHE.get(url)
        if hit and now - hit[0] < CACHE_SECONDS:
            return lhtml.fromstring(hit[1])
        if self.fetched >= MAX_FETCHES:
            raise SourceError(f"The section could not be located within {MAX_FETCHES} requests to the Delaware Code "
                              "site, so the search stopped. Give the chapter or subchapter in the id (8/1 or 8/1/1) "
                              "to read it directly.", "limit")
        self.fetched += 1
        try:
            r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
        except SourceError:
            raise
        except Exception as e:
            raise SourceError(f"The Delaware Code site could not be reached for {what} ({type(e).__name__}); "
                              "try again shortly", "network") from None
        if r.status_code == 404:
            raise NotFound(f"{what} was not found on the Delaware Code site (HTTP 404). Check {url}")
        if r.status_code != 200:
            raise SourceError(f"The Delaware Code site failed for {what} (HTTP {r.status_code})", r.status_code)
        try:
            doc = lhtml.fromstring(r.text)
        except Exception:
            raise SourceError(f"The Delaware Code page for {what} could not be read (empty or not a web page); "
                              f"open {url}", 200) from None
        if not doc.xpath(marker):
            raise SourceError(f"The Delaware Code page for {what} is in a layout this adapter does not know; "
                              f"open {url}", 200)
        if len(_CACHE) >= CACHE_PAGES:
            _CACHE.pop(min(_CACHE, key=lambda u: _CACHE[u][0]))
        _CACHE[url] = (now, r.text)
        return doc


_LINKS = "//div[@class='title-links']//a[@href]"
_LISTED = "//ul[contains(@class,'chaptersections')]"


def _links(doc, url: str, pat, folder: str) -> list[tuple[str, str, str]]:
    """(folder number, absolute url, link text) of each link of a list page; it must stay under `folder`."""
    out = []
    for a in doc.xpath(_LINKS):
        href = urljoin(url, a.get("href").strip())
        m = pat.search(href)
        if not m or not href.startswith(folder) or ".." in href:
            raise SourceError(f"The Delaware Code page {url} linked somewhere unexpected ({a.get('href')!r}); "
                              "nothing is returned.", 200)
        out.append((_unit(m[1]), href, _http.clean(_http.text(a))))
    return out


def _crumb(doc) -> str:
    el = doc.xpath("//span[contains(concat(' ', normalize-space(@class), ' '), ' breadcrumb ')]")
    return _http.clean(_http.text(el[0])) if el else ""


async def _title_page(run: _Run, t: str):
    url = f"{BASE}title{t}/index.html"
    doc = await run.page(url, f"Delaware Code title {t}", _LINKS)
    m = re.match(r"Title\s+([0-9]+)\b", _crumb(doc))
    if not m or _unit(m[1]) != t:
        raise SourceError(f"The Delaware Code page for title {t} showed {_crumb(doc) or 'no title heading'} instead; "
                          f"nothing is returned. Open {url}", 200)
    name = doc.xpath("//h2")
    chapters = _links(doc, url, _CHAP_HREF, f"{BASE}title{t}/")
    if not chapters:
        raise SourceError(f"The Delaware Code page for title {t} lists no chapters this adapter knows; open {url}", 200)
    return url, _http.clean(_http.text(name[0])) if name else "", chapters


async def _chapter_page(run: _Run, t: str, c: str, url: str):
    """('subs', url, name, [(n, url, text)]) or ('sections', url, name, doc)."""
    doc = await run.page(url, f"Delaware Code chapter {t}/{c}", f"{_LINKS}|//div[@id='CodeBody']")
    name = doc.xpath("//h2")
    name = _http.clean(_http.text(name[0])) if name else ""
    if doc.xpath("//div[@id='CodeBody']"):      # this shape has no name above the list: take it from the heading
        h3 = [h for h in doc.xpath("//div[@id='TitleHead']/h3") if _chapter_head_re.match(_http.text(h))]
        if not name and len(h3) == 1:
            name = re.sub(r"(?i)^(?:CHAPTER|ARTICLE)\s+\S+?\.\s*", "", _http.text(h3[0]))
        return "sections", url, name, doc
    m = re.search(r"(?:Chapter|Article)\s+([0-9A-Za-z]+)\b", _crumb(doc))
    if not m or _base(_unit(m[1])) != _base(c):
        raise SourceError(f"The Delaware Code page for chapter {t}/{c} showed {_crumb(doc) or 'no chapter heading'} "
                          f"instead; nothing is returned. Open {url}", 200)
    subs = _links(doc, url, _SUB_HREF, url.rsplit("/", 1)[0] + "/")
    if not subs:
        raise SourceError(f"The Delaware Code page for chapter {t}/{c} lists no subchapters and no sections this "
                          f"adapter knows; open {url}", 200)
    return "subs", url, name, subs


_chapter_head_re = re.compile(r"(?i)(?:CHAPTER|ARTICLE)\s+([0-9A-Za-z_]+)\b")


def _chapter_head(doc):
    """The match of the h3 of #TitleHead that names the chapter or article: a part of an article has other h3s before it
    ("Commerce and Trade", "Uniform Commercial Code"); exactly one h3 may name a chapter, else None."""
    found = [m for h in doc.xpath("//div[@id='TitleHead']/h3")
             if (m := _chapter_head_re.match(_http.text(h)))]
    return found[0] if len(found) == 1 else None


def _guard(doc, t: str, c: str, url: str) -> None:
    """A section page must be of the title and chapter asked for (its TitleHead says so)."""
    h1 = doc.xpath("//div[@id='TitleHead']/h1")
    mt = re.match(r"(?i)TITLE\s+([0-9]+)\b", _http.text(h1[0])) if h1 else None
    mc = _chapter_head(doc)
    if not mt or _unit(mt[1]) != t or not mc or _base(_unit(mc[1])) != _base(c):
        raise SourceError(f"The Delaware Code page {url} showed another title or chapter than {t}/{c}; "
                          f"nothing is returned.", 200)


def _listed(doc, url: str) -> list[str]:
    ids = [_http.clean(a.get("href", "")).lstrip("#").upper() for a in doc.xpath(f"{_LISTED}//a[@href]")]
    if not ids or not all(_SECTION.fullmatch(i) for i in ids):
        raise SourceError(f"The Delaware Code page {url} has no section list in a layout this adapter knows; "
                          "open it.", 200)
    return ids


def _where(ids: list[str], num: str) -> str:
    """'in' (listed), 'below' or 'above' the page's range, or 'gap' (inside the range, not listed)."""
    if num in ids:
        return "in"
    k = _key(num)
    if k < min(map(_key, ids)):
        return "below"
    return "above" if k > max(map(_key, ids)) else "gap"


async def _in_sections(run: _Run, t: str, c: str, url: str, what: str, num: str, doc=None):
    doc = doc if doc is not None else await run.page(url, what, f"//div[@id='CodeBody']|{_LISTED}")
    _guard(doc, t, c, url)
    return doc, _where(_listed(doc, url), num)


async def _probe_chapter(run: _Run, t: str, c: str, curl: str, num: str, sub: str | None):
    """('in', url, doc) / ('below'|'above'|'gap', None, None) for the chapter, or for the subchapter `sub` if given."""
    kind, url, _, data = await _chapter_page(run, t, c, curl)
    if kind == "sections":
        if sub is not None:
            raise NotFound(f"Delaware Code chapter {t}/{c} has no subchapters; its sections are on {url}")
        doc, w = await _in_sections(run, t, c, url, f"chapter {t}/{c}", num, data)
        return w, url, doc
    if sub is not None:
        hit = next(((u, tx) for n, u, tx in data if n == sub), None)
        if not hit:
            raise NotFound(f"Delaware Code chapter {t}/{c} has no subchapter {sub} in its list. Check {url}")
        doc, w = await _in_sections(run, t, c, hit[0], f"subchapter {t}/{c}/{sub}", num)
        return w, hit[0], doc
    lo, hi = 0, len(data) - 1                    # halve the subchapter list; the sections are in numeric order
    while lo <= hi:
        mid = (lo + hi) // 2
        doc, w = await _in_sections(run, t, c, data[mid][1], f"subchapter {t}/{c}/{data[mid][0]}", num)
        if w in ("in", "gap"):
            return w, data[mid][1], doc
        lo, hi = (lo, mid - 1) if w == "below" else (mid + 1, hi)
    # no page holds it: before the first subchapter, after the last, or between two
    return ("below" if hi < 0 else "above" if lo >= len(data) else "gap"), None, None


async def _locate(run: _Run, t: str, num: str, c: str | None, sub: str | None):
    """(page url, parsed page, chapter number) of the page that holds section `num`, or NotFound / SourceError."""
    turl, _, chapters = await _title_page(run, t)
    if c is not None:
        pos = next((i for i, ch in enumerate(chapters) if ch[0] == c), None)
        if pos is None:
            raise NotFound(f"Delaware Code title {t} has no chapter {c} in its list. Check {turl}")
        w, url, doc = await _probe_chapter(run, t, c, chapters[pos][1], num, sub)
        if w == "in":
            return url, doc, c
        raise NotFound(f"Delaware Code section {t} Del. C. § {num} is not in {'subchapter ' + t + '/' + c + '/' + sub if sub else 'chapter ' + t + '/' + c}"
                       f" (its section numbers do not include it). Check the number or leave the chapter out of the id.")
    lead = _key(num)[0][0]
    want = lead if "-" in num else lead // 100        # the chapter number the numbering points to
    # Title 6 lists the UCC articles ("Article 2A. Leases", folder c002a) apart from chapters whose number can be the
    # same (Article 12 is c012, Chapter 12 is c012_1): a hyphenated number is in an article, a plain one is not.
    art = [ch for ch in chapters if ch[2].lower().startswith("article")]
    chapters = ([ch for ch in chapters if ch not in art] if "-" not in num else art) or chapters
    nums = [(int(re.match(r"[0-9]+", ch[0])[0]), i) for i, ch in enumerate(chapters) if ch[0][0].isdigit()]
    if not nums:
        raise NotFound(f"Delaware Code section {t} Del. C. § {num} was not found: title {t} lists no chapter it "
                       f"could be in. Check the number at {turl}")
    pos = min(nums, key=lambda p: (abs(p[0] - want), p[0] > want))[1]
    if "-" in num:                  # a UCC article is a chapter of its own, lettered ones too (2A-101 is in chapter 2A)
        pos = next((i for i, ch in enumerate(chapters) if ch[0] == _unit(num.split("-")[0])), pos)
    seen: set[int] = set()
    while pos not in seen:
        seen.add(pos)
        ch = chapters[pos]
        w, url, doc = await _probe_chapter(run, t, ch[0], ch[1], num, None)
        if w == "in":
            return url, doc, ch[0]
        if w == "gap":
            break
        pos += -1 if w == "below" else 1
        if not 0 <= pos < len(chapters):
            break
    raise NotFound(f"Delaware Code section {t} Del. C. § {num} was not found: the site's section lists of title {t} "
                   f"do not include it. Check the number at {turl}")


# --------------------------------------------------------------------------- provision
def _note(extra: str = "") -> str:
    return (extra + " " if extra else "") + NOTICE + " " + NO_DATE + " " + UNSTATED + \
        " The history lines and the links to the session laws are left out; read them at the link."


def _titles(doc) -> str:
    head = doc.xpath("//div[@id='TitleHead']")[0]
    parts = [_http.clean(_http.text(e)) for e in head.xpath("./h1|./h4[1]|./h3|./h4[2]")]
    return ", ".join(["Delaware Code", *[p for p in parts if p]])


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ident = _id(id)
    t = ident[0]
    num, sub = _section(provision, t)
    run = _Run()
    url, doc, c = await _locate(run, t, num, ident[1] if len(ident) > 1 else None,
                                ident[2] if len(ident) > 2 else None)
    heads = doc.xpath(f"//div[@class='SectionHead' and translate(@id,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')='{num}']")
    if not heads:
        raise NotFound(f"Delaware Code section {t} Del. C. § {num} is in the page's section list but its text is not "
                       f"on the page. Check {url}")
    if len(heads) > 1 or heads[0].getparent().get("class") != "Section":
        raise SourceError(f"The Delaware Code page for section {num} is in a layout this adapter does not know; "
                          f"open {url}", 200)
    head = _http.clean(_http.text(heads[0]))
    m = _HEAD_NUM.match(head)
    if not m or m[1].upper() != num:
        raise SourceError(f"The Delaware Code page for section {num} showed {m[1] if m else 'no section number'} "
                          f"instead; nothing is returned. Open {url}#{num}", 200)
    paras = [_http.text(p) for p in heads[0].getparent().xpath("./p")]
    text = "\n\n".join([f"**{head}**", *[p for p in paras if p]])
    extra = (f"You asked for {sub} of section {num}; the whole section is returned, read {sub} inside it." if sub else "")
    return Provision(law_id=t, law_title=_titles(doc), provision=num, text=text, url=f"{url}#{num}", as_of="",
                     note=_note(extra))


# --------------------------------------------------------------------------- toc
def _section_entries(doc, url: str) -> list[TocEntry]:
    out = []
    for h in doc.xpath("//div[@class='Section']/div[@class='SectionHead']"):
        head = _http.clean(_http.text(h))
        m = _HEAD_NUM.match(head)
        if not m or m[1].upper() != _http.clean(h.get("id", "")).upper():
            raise SourceError(f"The Delaware Code page {url} held a heading that does not match its id; "
                              "nothing is returned.", 200)
        out.append(TocEntry(head, 0, m[1].upper()))
    if not out:
        raise SourceError(f"The Delaware Code page {url} has no sections in a layout this adapter knows; open it", 200)
    return out


async def get_legislation_toc(id: str) -> Toc:
    ident = _id(id)
    t = ident[0]
    run = _Run()
    turl, tname, chapters = await _title_page(run, t)
    ids = "/".join(ident)
    if len(ident) == 1:
        entries = [TocEntry(f"{tx} [{t}/{n}]", 0, "") for n, _, tx in chapters]
        return Toc(id=ids, title=f"Delaware Code, Title {t}. {tname}", url=turl, entries=entries,
                   note=_note("Chapters of the title; the id of each is in brackets, use it to list its subchapters "
                              "or sections."))
    c = ident[1]
    curl = next((u for n, u, _ in chapters if n == c), None)
    if curl is None:
        raise NotFound(f"Delaware Code title {t} has no chapter {c} in its list. Check {turl}")
    kind, url, name, data = await _chapter_page(run, t, c, curl)
    if len(ident) == 2:
        if kind == "subs":
            entries = [TocEntry(f"{tx} [{t}/{c}/{n}]", 0, "") for n, _, tx in data]
            what = "Subchapters of the chapter; the id of each is in brackets, use it to list its sections."
        else:
            _guard(data, t, c, url)
            entries, what = _section_entries(data, url), "Sections of the chapter; read one with get_legislation_provision."
        return Toc(id=ids, title=f"Delaware Code, Title {t}, Chapter {c}. {name}", url=url, entries=entries, note=_note(what))
    if kind != "subs":
        raise NotFound(f"Delaware Code chapter {t}/{c} has no subchapters; its sections are on {url}")
    hit = next(((u, tx) for n, u, tx in data if n == ident[2]), None)
    if not hit:
        raise NotFound(f"Delaware Code chapter {t}/{c} has no subchapter {ident[2]} in its list. Check {url}")
    doc = await run.page(hit[0], f"subchapter {ids}", f"//div[@id='CodeBody']|{_LISTED}")
    _guard(doc, t, c, hit[0])
    return Toc(id=ids, title=f"Delaware Code, Title {t}, Chapter {c}. {name}, {hit[1]}", url=hit[0],
               entries=_section_entries(doc, hit[0]), note=_note("Sections of the subchapter; read one with get_legislation_provision."))
