"""Maine Revised Statutes, live from the Maine Legislature's statutes pages (legislature.maine.gov/statutes).

Checked 2026-12-02 (7 requests for the shape, 7 before for the terms; the saved pages are the only evidence used here):
  * robots.txt (https://legislature.maine.gov/robots.txt, HTTP 200) disallows only /bills/default_ps.asp,
    /bills/search_ps.asp, /LawMakerWeb and their /legis/ twins, for every agent. /statutes/ is not disallowed. No
    Crawl-delay, nothing about bots or AI. The project's default spacing applies (no spacing of our own).
  * Terms: the page "Maine Law & Disclaimer" (https://legislature.maine.gov/ros/LawsOfMaine/App/views/help.html) says,
    word for word: "All copyrights and other rights to statutory text are reserved by the State of Maine." and "It is
    a version that has not been officially certified by the Secretary of State. Refer to the Maine Revised Statutes
    Annotated and supplements for certified text." No sentence forbids automated access, bots or scraping and none
    grants a licence. The project owner decided to build despite the reservation; both sentences are quoted in
    SOURCE.warning and in the note of every answer. Commercial and AI use: not stated (None).
  * Static pages under https://legislature.maine.gov/statutes/ (a web page: robots.txt decides, and allows it):
      homepage.html                                      the list of titles
      <title>/title<title>ch0sec0.html                   the chapters (and parts) of a title
      <title>/title<title>ch<chapter>sec0.html           the sections of a chapter
      <title>/title<title>sec<section>.html              one section
    The title folder and file name keep the letter of a title such as 17-A (17-A/title17-Asec201.html, seen), and a
    section keeps its own letter (title17-Asec207-A.html, listed on the chapter page; its page was not fetched).
  * A section page: div.MRSSection holds h3.heading_section ("§201. Murder"), then the text as div.mrs-text blocks
    (subsections with span.headnote "1. ", lettered paragraphs with span.letpara_id "A."), inline span.bhistory
    amendment notes, and div.qhistory "SECTION HISTORY" (kept). A repealed section is HTTP 200 with the heading and a
    div.headnote_blip "(REPEALED)", no text and the history. The page names its title, part and chapter in
    div.heading_structure ("Title 17-A: MAINE CRIMINAL CODE", "Chapter 9: ...").
  * A missing section is HTTP 404 with IIS's "404 - File or directory not found." page (title1sec99999.html).
  * Edition: the footer line "Data for this page extracted on 10/05/2026 17:28:28." is given as as_of (read as
    month/day/year: the disclaimer says the text is current through October 1, 2026) and quoted in the note.
  * Search: the site's search is a form POST (/statutes/search.asp), not a documented API; it is not used, so
    search_legislation is left out. get_legislation_text is left out too.
  * Requests per lookup: a provision costs 1, a table of contents costs 1.

Ids: "titles" (the list of titles), a title such as "1" or "17-A", or a chapter "17-A/9" (title/chapter, as the table of
contents shows them). A provision is a section number such as "201" or "207-A" (a leading section sign and a trailing or
leading "17-A MRSA" are accepted); its page must show that section and, for a chapter id, that chapter.
"""
from __future__ import annotations

import re

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "legislature.maine.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
BASE = f"https://{HOST}/statutes/"
MAX_BYTES = 2 * 2**20

RESERVATION = "All copyrights and other rights to statutory text are reserved by the State of Maine."
UNCERTIFIED = ("It is a version that has not been officially certified by the Secretary of State. Refer to the Maine "
               "Revised Statutes Annotated and supplements for certified text.")
_NOTE = (f"This is the Maine Legislature's web text, not certified text. The site's disclaimer says: \"{UNCERTIFIED}\" "
         f"It also says: \"{RESERVATION}\"")

SOURCE = Source(
    "Maine Revised Statutes, web version (Maine Legislature)", f"https://{HOST}/statutes/", covers=("legislation",),
    licence=RESERVATION + " (no licence is granted; the site's disclaimer page, quoted word for word)",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="not stated; robots.txt has no Crawl-delay, the project default spacing is used (2026-12)",
    terms_url=f"https://{HOST}/ros/LawsOfMaine/App/views/help.html",
    warning=f"Not certified text. The site says: \"{UNCERTIFIED}\" It also says: \"{RESERVATION}\"",
    official=True)

_TITLE = re.compile(r"[0-9]{1,2}(?:-[A-Z])?")
_CHAPTER = re.compile(r"[0-9]{1,3}(?:-[A-Z]{1,2})?")
_SECTION = re.compile(r"[0-9]{1,5}(?:-[0-9A-Z]{1,6}){0,3}")


# --------------------------------------------------------------------------- inputs
def _id(id_: str) -> tuple[str, str]:
    """('titles', ''), (title, '') or (title, chapter)."""
    s = (id_ or "").strip().upper().replace(" ", "")
    if s == "TITLES":
        return "titles", ""
    t, slash, c = s.partition("/")
    if not _TITLE.fullmatch(t) or (slash and not _CHAPTER.fullmatch(c)):
        raise BadRequest("A Maine Revised Statutes id is \"titles\", a title such as 1 or 17-A, or a chapter such as "
                         f"17-A/9 (title/chapter, as the table of contents shows them); got {id_!r}.")
    return t, c


def _section(label: str, title: str) -> str:
    s = _http.clean(label).upper()
    m = re.fullmatch(r"(?:([0-9]{1,2}(?:-[A-Z])?)\s*M\.?\s?R\.?\s?S\.?\s?A\.?\s*)?(?:SECTION|SEC\.?|§+)?\s*(\S+?)\.?", s)
    if not m or not _SECTION.fullmatch(m[2]):
        raise BadRequest("A Maine Revised Statutes provision is a section number such as 201 or 207-A "
                         f"(\"17-A MRSA 201\" and \"§201\" are accepted); got {label!r}.")
    if m[1] and m[1] != title:
        raise BadRequest(f"{label!r} names title {m[1]}, but the id is title {title}. Use the id {m[1]} for it.")
    return m[2]


# --------------------------------------------------------------------------- fetching
async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Maine Legislature's site could not be reached for {what} ({type(e).__name__}); "
                          "try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: not found on the Maine Legislature's site (HTTP 404)")
    if r.status_code != 200:
        raise SourceError(f"The Maine Legislature's site failed for {what} (HTTP {r.status_code}); nothing was "
                          f"retried. Open {url}", r.status_code)
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The Maine Legislature's page for {what} could not be read; open {url}", 200) from None


def _unexpected(url: str, what: str) -> SourceError:
    return SourceError(f"The Maine Legislature's page for {what} is not in the shape this adapter knows; nothing is "
                       f"returned. Open {url}", 200)


def _cls(name: str) -> str:
    return f"contains(concat(' ', normalize-space(@class), ' '), ' {name} ')"


def _first(doc, xpath: str) -> str:
    el = doc.xpath(xpath)
    return _http.clean(_http.text(el[0])) if el else ""


def _as_of(doc) -> tuple[str, str]:
    """(ISO date, the page's own line) from 'Data for this page extracted on 10/05/2026 17:28:28.'"""
    line = _first(doc, f"//div[{_cls('docinfo')}]")
    m = re.search(r"extracted on (\d{2})/(\d{2})/(\d{4})", line)
    if not m or not (1 <= int(m[1]) <= 12 and 1 <= int(m[2]) <= 31):
        return "", line
    return f"{m[3]}-{m[1]}-{m[2]}", line


def _note(doc, extra: str = "") -> tuple[str, str]:
    iso, line = _as_of(doc)
    ed = (f"The site's own line: \"{line}\" " if line else "The site gives no extraction date. ")
    return iso, f"{extra}{ed}{_NOTE}".strip()


# --------------------------------------------------------------------------- provision
def _body(sec) -> str:
    """The text blocks in page order, then the SECTION HISTORY block."""
    out = []
    blocks = sec.xpath(f".//div[{_cls('mrs-text')}] | .//span[{_cls('bhistory')}][not(ancestor::div[{_cls('mrs-text')}])]")
    for b in blocks:
        t = _http.clean(_http.text(b))
        if t:
            out.append(t)
    blip = _first(sec, f".//div[{_cls('headnote_blip')}]")
    if blip:
        out.insert(0, blip)
    hist = sec.xpath(f".//div[{_cls('qhistory')}]")
    if hist:
        h = _http.clean(_http.text(hist[0]))
        if h:
            out.append(h)
    return "\n\n".join(out)


async def get_legislation_provision(id: str, provision: str) -> Provision:
    title, chapter = _id(id)
    if title == "titles":
        raise BadRequest("The id \"titles\" is the list of titles; use a title such as 17-A (or 17-A/9) with a section.")
    sec = _section(provision, title)
    url = f"{BASE}{title}/title{title}sec{sec}.html"
    what = f"Title {title} section {sec}"
    doc = await _get(url, what)
    box = doc.xpath(f"//div[{_cls('MRSSection')}]")
    if not box:
        raise _unexpected(url, what)
    head = _first(box[0], f".//h3[{_cls('heading_section')}]")
    m = re.match(r"§\s*(\S+?)\.\s+(.+)", head)
    t = re.match(r"Title\s+(\S+?):", _first(doc, f"//div[{_cls('MRSTitle')}][{_cls('toc')}]"))
    if not m or m[1].upper() != sec or not t or t[1].upper() != title:
        raise SourceError(f"The Maine Legislature's page for {what} showed {head or 'no heading'} instead; nothing is "
                          f"returned. Open {url}", 200)
    ch = re.match(r"Chapter\s+(\S+?):", _first(doc, f"//div[{_cls('MRSChapter')}][{_cls('toc')}]"))
    if chapter and (not ch or ch[1].upper() != chapter):
        raise BadRequest(f"Section {sec} of title {title} is in chapter {ch[1] if ch else '?'}, not chapter {chapter}. "
                         f"Use the id {title}/{ch[1] if ch else ''} or {title}.")
    body = _body(box[0])
    repealed = bool(box[0].xpath(f".//div[{_cls('headnote_blip')}][contains(., 'REPEALED')]"))
    if not body or (not repealed and not box[0].xpath(f".//div[{_cls('mrs-text')}]")):
        raise _unexpected(url, what)
    law_title = ", ".join(["Maine Revised Statutes"] + [
        _first(doc, f"//div[{_cls(c)}][{_cls('toc')}]") for c in ("MRSTitle", "MRSPart", "MRSChapter")
        if _first(doc, f"//div[{_cls(c)}][{_cls('toc')}]")])
    iso, note = _note(doc, "The site marks this section as repealed; the page's own words are shown. "
                      if repealed else "")
    return Provision(law_id=title, law_title=law_title, provision=sec, text=f"**{head}**\n\n{body}", url=url,
                     as_of=iso, note=note)


# --------------------------------------------------------------------------- toc
def _link(href: str, pattern: str, url: str) -> str:
    """The file name of an index link; it must be a plain name of the expected form in the same folder."""
    name = (href or "").removeprefix("./")
    if not re.fullmatch(pattern, name):
        raise SourceError(f"The Maine Legislature's page {url} linked somewhere unexpected ({href!r}); nothing is "
                          "returned.", 200)
    return name


async def get_legislation_toc(id: str) -> Toc:
    title, chapter = _id(id)
    entries: list[TocEntry] = []
    if title == "titles":
        url = f"{BASE}homepage.html"
        doc = await _get(url, "the list of titles")
        for a in doc.xpath(f"//ul[{_cls('title_list')}]//a[@href]"):
            m = re.fullmatch(r"([0-9]{1,2}(?:-[A-Z])?)/title\1ch0sec0\.html", a.get("href") or "")
            if not m:
                raise SourceError(f"The Maine Legislature's page {url} linked somewhere unexpected "
                                  f"({a.get('href')!r}); nothing is returned.", 200)
            entries.append(TocEntry(f"{_http.clean(_http.text(a))} [{m[1]}]", 0, ""))
        what, tid, ttl = "Titles; the id of each title is in brackets, use it to list its chapters.", "titles", "Maine Revised Statutes, list of titles"
    elif not chapter:
        url = f"{BASE}{title}/title{title}ch0sec0.html"
        doc = await _get(url, f"title {title}")
        ttl = _first(doc, f"//div[{_cls('title_heading')}]")
        if not ttl.upper().startswith(f"TITLE {title}:"):
            raise _unexpected(url, f"title {title}")
        for el in doc.xpath(f"//h2[{_cls('heading_part')}] | //div[{_cls('MRSChapter_toclist')}]"):
            if el.tag == "h2":
                entries.append(TocEntry(_http.clean(_http.text(el)), 0, ""))
                continue
            a = el.xpath(".//a[@href]")
            if not a:
                continue
            name = _link(a[0].get("href"), rf"title{re.escape(title)}ch({_CHAPTER.pattern})sec0\.html", url)
            num = re.fullmatch(rf"title{re.escape(title)}ch(.+)sec0\.html", name)[1]
            entries.append(TocEntry(f"{_http.clean(_http.text(el))} [{title}/{num}]", 1, ""))
        what, tid, ttl = ("Parts and chapters of the title; the id of each chapter is in brackets, use it to list its "
                          "sections.", title, f"Maine Revised Statutes, {ttl}")
    else:
        url = f"{BASE}{title}/title{title}ch{chapter}sec0.html"
        doc = await _get(url, f"title {title} chapter {chapter}")
        ttl = _first(doc, f"//div[{_cls('ch_heading')}]")
        if not ttl.upper().startswith(f"TITLE {title}, CHAPTER {chapter}:"):
            raise _unexpected(url, f"title {title} chapter {chapter}")
        for el in doc.xpath(f"//div[{_cls('MRSSection_toclist')}]"):
            a = el.xpath(".//a[@href]")
            if not a:
                continue
            name = _link(a[0].get("href"), rf"title{re.escape(title)}sec({_SECTION.pattern})\.html", url)
            num = re.fullmatch(rf"title{re.escape(title)}sec(.+)\.html", name)[1]
            entries.append(TocEntry(_http.clean(_http.text(el)), 0, num))
        what, tid, ttl = "Sections of the chapter; read one with get_legislation_provision.", f"{title}/{chapter}", f"Maine Revised Statutes, {ttl}"
    if not entries:
        raise SourceError(f"The Maine Legislature's page {url} listed nothing this adapter knows; open it", 200)
    _, note = _note(doc, what + " ")
    return Toc(id=tid, title=ttl, url=url, entries=entries, note=note)
