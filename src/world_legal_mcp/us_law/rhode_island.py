"""Rhode Island General Laws, live from the General Assembly's statutes server (webserver.rilegislature.gov).

Checked 2026-12-03 (10 requests to webserver.rilegislature.gov, 2 to www.rilegislature.gov; the saved pages are the
evidence):
  * robots.txt: https://webserver.rilegislature.gov/robots.txt answers HTTP 404 (no robots file, so nothing is
    disallowed). The legislature's other host, https://www.rilegislature.gov/robots.txt, has "User-agent: *" and
    disallows only /Special/comdoc/*.pdf, /Special/comdoc/*/*.pdf, /senators/SenateComDocs/*.pdf and
    /senators/SenateComDocs/*/*.pdf ("Prevents search engines from indexing public testimony PDFs"); no Crawl-delay.
  * Terms: no terms, disclaimer or copyright page was found. The home page of www.rilegislature.gov links none, and
    the statutes pages (/Statutes/, a title index, a chapter index, section pages) carry no disclaimer, copyright
    line, edition date or "official version" statement. Nothing speaks to automated access, commercial use or AI
    use, so those stay None. The lead decided (2026-12-03) to build on "no restriction and no terms found",
    disclosed in the warning.
  * Pages (GET, no key; the server is not case sensitive about INDEX.HTM / INDEX.htm):
      all titles    https://webserver.rilegislature.gov/Statutes/
      one title     /Statutes/TITLE11/INDEX.HTM          ("Index of Chapters": 11-1, 11-9.1, ...)
      one chapter   /Statutes/TITLE11/11-23/INDEX.HTM    ("Index of Sections")
      one section   /Statutes/TITLE11/11-23/11-23-1.htm  (h3 "R.I. Gen. Laws § 11-23-1", then a div holding the bold
                    line "§ 11-23-1. Murder.", the text paragraphs and a "History of Section." block, left out here)
    Letter and dotted ids exist: TITLE6A, TITLE40.1, chapter 11-9.1, section 11-23-2.1. A repealed section answers
    HTTP 200 with the bold line "§ 11-23-5. [Repealed.]" and a history block saying "Repealed by P.L. 2019, ...". A
    section that does not exist answers HTTP 404 with an empty body.
  * No search: none was found, and none is guessed.
"""
from __future__ import annotations

import re

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "webserver.rilegislature.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
BASE = f"https://{HOST}/Statutes/"
MAX_BYTES = 5 * 2**20

OFFICIAL_NOTE = ("This is the text served by the Rhode Island General Assembly's own statutes server. The page is "
                 "not stated to be the official version, it gives no edition date, and no terms or disclaimer page "
                 "was found. The history lines (source notes) are left out, except for a repealed section; read them "
                 "at the link.")

SOURCE = Source(
    "Rhode Island General Laws (General Assembly statutes server)", BASE, covers=("legislation",),
    licence="No terms, disclaimer or copyright page was found on webserver.rilegislature.gov or www.rilegislature.gov "
            "(checked 2026-12-03). https://webserver.rilegislature.gov/robots.txt answers 404, so nothing is "
            "disallowed; https://www.rilegislature.gov/robots.txt disallows only testimony and committee-document "
            "PDFs under /Special/comdoc/ and /senators/SenateComDocs/, with no Crawl-delay. Nothing read speaks to "
            "automated access, commercial use or AI use",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; no robots file and no Crawl-delay; the project default spacing is used, no 429 seen in "
               "the 12 requests of the 2026-12 check",
    terms_url=BASE,
    warning="This is the text on the Rhode Island General Assembly's own statutes server. No terms page was found "
            "(no terms stated), the pages give no edition date, and the site is not stated to be the official "
            "version, so check the Assembly's current text before relying on it. This source has no word search.",
    official=False)

_TITLE = r"[0-9]{1,3}[A-Z]?(?:\.[0-9]{1,3})?"
_CHAP = r"[0-9]{1,3}(?:\.[0-9]{1,3})?"
_NUM = r"[0-9]{1,4}(?:\.[0-9]{1,3})?"
_TITLE_ID = re.compile(_TITLE)
_CHAPTER_ID = re.compile(rf"({_TITLE})-({_CHAP})")
_SECTION_ID = re.compile(rf"(({_TITLE})-({_CHAP}))-({_NUM})")
_PREFIX = re.compile(r"(?i)^(?:r\.?\s?i\.?\s*gen(?:eral)?\.?\s*laws(?:\s*ann\.?)?|rigl|g\.?l\.?)\s+")
_LEAD = re.compile(r"(?i)^(?:section|sec\.?|s\.|ss\.|§+)\s*")


def _id(id_: str) -> tuple[str, str]:
    """('title', title) or ('chapter', chapter id) from a law id."""
    s = _http.clean(id_).upper()
    if _TITLE_ID.fullmatch(s):
        return "title", s
    if _CHAPTER_ID.fullmatch(s):
        return "chapter", s
    raise BadRequest(f"A Rhode Island law id is a title number such as 11 or 6A, or a chapter such as 11-23 or 11-9.1 "
                     f"(got {id_!r}).")


def _section(label: str) -> str:
    s = _LEAD.sub("", _PREFIX.sub("", _http.clean(label))).strip().upper()
    if _SECTION_ID.fullmatch(s):
        return s
    if _CHAPTER_ID.fullmatch(s) or _TITLE_ID.fullmatch(s):
        raise BadRequest(f"'{s}' is a title or chapter, not a section. A provision is a section number such as "
                         f"11-23-1; for the list of sections use get_legislation_toc with the chapter id.")
    raise BadRequest(f"A Rhode Island provision is a section number such as 11-23-1 or 11-23-2.1 (got {label!r}). "
                     "Other shapes were not seen on the site and are not guessed.")


def _url_title(t: str) -> str:
    return f"{BASE}TITLE{t}/INDEX.HTM"


def _url_chapter(ch: str) -> str:
    return f"{BASE}TITLE{ch.split('-')[0]}/{ch}/INDEX.HTM"


def _url_section(num: str) -> str:
    ch = num.rsplit("-", 1)[0]
    return f"{BASE}TITLE{ch.split('-')[0]}/{ch}/{num}.htm"


async def _page(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Rhode Island legislature's server could not be reached for {what} "
                          f"({type(e).__name__}); try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: the Rhode Island legislature's server says it does not exist. Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Rhode Island legislature's server failed for {what} (HTTP {r.status_code})",
                          r.status_code)
    return r


def _parse(r, what: str, url: str):
    try:
        doc = lhtml.fromstring(r.text)
    except Exception:
        doc = None
    if doc is None or not isinstance(getattr(doc, "tag", None), str):
        raise SourceError(f"The Rhode Island page for {what} could not be read (empty or not a web page); open {url}",
                          r.status_code)
    return doc


def _t(el) -> str:
    return _http.clean(" ".join(el.itertext()))


def _unknown(what: str, url: str, status) -> SourceError:
    return SourceError(f"The Rhode Island page for {what} is in a layout this adapter does not know; open {url} "
                       f"to read it", status)


async def get_legislation_provision(id: str, provision: str) -> Provision:
    kind, ident = _id(id)
    num = _section(provision)
    ch = num.rsplit("-", 1)[0]
    if kind == "title":
        if num.split("-")[0] != ident:
            raise BadRequest(f"Section {num} is in title {num.split('-')[0]}, not title {ident}. "
                             f"Use id {ch} for it.")
        ident = ch
    if ch != ident:
        raise BadRequest(f"Section {num} is in chapter {ch}, not chapter {ident}. Use id {ch} for it, or a section "
                         f"of chapter {ident}.")
    url = _url_section(num)
    what = f"section {num}"
    r = await _page(url, what)
    doc = _parse(r, what, url)
    heads = doc.xpath("//h3")
    bolds = doc.xpath("//div/p/b")
    if len(heads) != 1 or not bolds:
        raise _unknown(what, url, r.status_code)
    shown = _t(heads[0])
    line = _t(bolds[0])
    m = re.match(rf"§ ({_SECTION_ID.pattern})\.", line)
    if shown != f"R.I. Gen. Laws § {num}" or not m or m[1] != num:
        raise SourceError(f"The Rhode Island page for section {num} showed {shown or line or 'no section'} instead; "
                          f"nothing is returned. Open {url}", r.status_code)
    box = bolds[0].getparent().getparent()
    repealed = "[repealed" in line.lower()
    parts = [f"**{line}**"]
    for c in box:
        if c is bolds[0].getparent() or not isinstance(c.tag, str):
            continue
        txt = _t(c)
        if txt and (repealed or not txt.startswith("History of Section")):
            parts.append(txt)
    how = "The page says this section is repealed; its history line, which says when, is kept in the text." if repealed else ""
    note = " ".join(x for x in (how, OFFICIAL_NOTE) if x)
    return Provision(law_id=ch, law_title=f"Rhode Island General Laws chapter {ch}", provision=num,
                     text="\n\n".join(parts), url=url, as_of="", note=note)


async def get_legislation_toc(id: str) -> Toc:
    kind, ident = _id(id)
    url = _url_title(ident) if kind == "title" else _url_chapter(ident)
    what = f"{kind} {ident}"
    r = await _page(url, what)
    doc = _parse(r, what, url)
    if kind == "title":
        heads = doc.xpath("//h1")
        title = _t(heads[0]) if heads else ""
        if not re.match(rf"Title {re.escape(ident)}(?!\S)", title):
            raise SourceError(f"The Rhode Island page for title {ident} showed {title or 'no title heading'} instead; "
                              f"nothing is returned. Open {url}", r.status_code)
        rows = doc.xpath("//p/a")
        entries = []
        for a in rows:
            label, href = _t(a), a.get("href", "")
            m = re.fullmatch(rf"Chapter ({_TITLE}-{_CHAP}) (.*)", label)
            if not m or href.upper() != f"{m[1]}/INDEX.HTM".upper() or m[1].split("-")[0] != ident:
                raise SourceError(f"The Rhode Island page for title {ident} held a row {label or '?'} that does not "
                                  f"match its link; nothing is returned. Open {url}", r.status_code)
            entries.append(TocEntry(label, 0, m[1]))
        extra = "Each entry's id is a chapter id: pass it to get_legislation_toc for that chapter's sections."
    else:
        heads = doc.xpath("//h2")
        chap = _t(heads[0]) if heads else ""
        if not re.match(rf"Chapter {re.escape(ident.split('-', 1)[1])}(?!\S)", chap):
            raise SourceError(f"The Rhode Island page for chapter {ident} showed {chap or 'no chapter heading'} "
                              f"instead; nothing is returned. Open {url}", r.status_code)
        entries = []
        for a in doc.xpath("//p/a"):
            label, href = _t(a), a.get("href", "")
            m = re.match(rf"§ ({_SECTION_ID.pattern})\.", label)
            if not m or href.upper() != f"{m[1]}.HTM" or m[1].rsplit("-", 1)[0] != ident:
                raise SourceError(f"The Rhode Island page for chapter {ident} held a row {label or '?'} that does "
                                  f"not match its link; nothing is returned. Open {url}", r.status_code)
            entries.append(TocEntry(label, 0, m[1]))
        extra = "Sections marked Repealed are listed as the page shows them."
        title = chap
    if not entries:
        raise SourceError(f"The Rhode Island page for {what} has no list in a layout this adapter knows; open {url}",
                          r.status_code)
    return Toc(id=ident, title=f"Rhode Island General Laws, {title}", url=url, entries=entries,
               note=f"{extra} {OFFICIAL_NOTE}")
