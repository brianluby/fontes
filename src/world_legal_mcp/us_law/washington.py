"""Revised Code of Washington (RCW), live from the Legislature's file server (lawfilesext.leg.wa.gov). A web copy.

Checked 2026-12-02 (see tests/fixtures/us_law/wa_*.html, the saved pages, and the notes below):
  * Host rule. Only lawfilesext.leg.wa.gov is ever requested. The Legislature's other hosts (app.leg.wa.gov,
    apps.leg.wa.gov, wslwebservices.leg.wa.gov) answer robots.txt with "User-agent: * / Disallow: /" and are never
    fetched, not even for search or a table of contents: the pages here link to app.leg.wa.gov for every section and
    chapter, and those links are never followed (_get refuses any URL on another host). Every URL is built from the
    directory listings of lawfilesext itself.
  * robots.txt: https://lawfilesext.leg.wa.gov/robots.txt answers 404 (no file), so no rule and no Crawl-delay applies.
    The default spacing of the repo is kept (2 s here), no 429 seen.
  * Written terms, read 2026-12-02 at https://leg.wa.gov/disclaimer/. The sentence that matters, verbatim: "Any user
    intending to obtain the Revised Code of Washington or the Washington Administrative Code for the purpose of selling
    the same is advised to contact the Washington State Statute Law Committee, which claims copyright for both codes,
    at (360) 786-6777." The disclaimer also says the State does not warrant "the accuracy, reliability, or timeliness
    of any information in the Public Access System". Nothing read (disclaimer, privacy notice, state-laws pages, Code
    Reviser procedures) mentions automated access, scraping or a rate limit; the only stated restriction is on selling
    the codes. Reading one section on a user's request is not selling. Licence, commercial use and AI use are not
    stated, so they stay None. The Statute Law Committee's copyright claim is shown in every answer.
  * Official or not. The Legislature's help page (https://leg.wa.gov/state-laws-and-rules/state-laws-rcw/help-with-state-laws/,
    read 2026-12-02) says: "Our Code Reviser's Office and Statute Law Committee publish the Revised Code of Washington
    (RCW), the official version of our state laws." and "We update state laws once a year, usually by October 1." The
    files here are the Legislature's own web copy of the RCW, served by the publisher. As with West Virginia, SOURCE.official
    is True (a public body's own site, not a third party) and every answer says it is a web copy and that the printed or
    official version is the Code Reviser's and the Statute Law Committee's. This source says nowhere that the copy is
    "not official"; that sentence is not invented here.
  * Files (GET, no key, plain HTML, IIS directory listing is on, no challenge seen):
      https://lawfilesext.leg.wa.gov/Law/RCW/                              the title folders ("RCW  9A TITLE")
      .../<title folder>/                                                 the chapter folders and one sub-folder that
                                                                          holds the title's table of contents (.htm)
      .../<chapter folder>/RCW  9A. 36  CHAPTER.htm                       the chapter's table of contents
      .../<chapter folder>/RCW  9A. 36 .031.htm                           one section
    The padding of the names differs by title ("RCW%20%20%209A%20TITLE" for 9A, "RCW%20%20%201%20%20TITLE" for 1), so a
    folder is always taken from the listing above it (the root listing for a title, the title's listing for a chapter);
    the section file name is the chapter folder's own name with "%20%20CHAPTER" replaced by "%20.<number>.htm".
  * A section file has comment-delimited fields: Citations, CaptionsTitles, Text ... TextEnd, History, and (when there
    are any) Notes. Its links point at app.leg.wa.gov and are not used.
  * A missing section file answers HTTP 404 (IIS "File or directory not found"). Repealed, decodified and expired
    sections are not kept as files by the chapter listings seen (2.08, 9A.36), so they read as not found; the answer
    says it may be repealed, decodified, expired or never have existed. If a file does show such a status in its caption
    or first line, the answer says so.
  * No edition date is on any page (as_of is empty). Folder dates in the listings (7/12/2024, 8/20/2025, 10/22/2026) are
    the files' own modification times, not an edition, and are not shown.
  * Search: lawfilesext has no word search, so search_legislation is left out (the record answers word queries).
    get_legislation_text answers one section: a chapter is only a table of contents.

Ids: a title "9A" or "2", a chapter "9A.36" or "43.21C" (as get_legislation_toc shows them), or a section "9A.36.031".
A provision is a section number ("9A.36.031", "2.08.062"); a leading "RCW", "Wash. Rev. Code", "Revised Code of
Washington", a section sign and trailing sub-paragraphs "(1)(a)" are accepted (the sub-paragraphs are cut, the whole
section is returned, and the note says so) and the section must lie inside the id. Not supported: the Uniform
Commercial Code (Title 62A) numbers such as 62A.2-201, which do not have the title.chapter.section shape.

Requests per call: a section 3 (root listing, title listing, the section), a chapter table of contents 3, a title
table of contents 3. Nothing is kept between calls.
"""
from __future__ import annotations

import re
from urllib.parse import unquote, urlsplit

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import LawText, Provision, Toc, TocEntry

HOST = "lawfilesext.leg.wa.gov"
MIN_INTERVAL = {HOST: 2.0}
BASE = f"https://{HOST}"
ROOT = "/Law/RCW/"
MAX_BYTES = 5 * 2**20

TERMS_URL = "https://leg.wa.gov/disclaimer/"
COPYRIGHT_QUOTE = ("Any user intending to obtain the Revised Code of Washington or the Washington Administrative Code "
                   "for the purpose of selling the same is advised to contact the Washington State Statute Law "
                   "Committee, which claims copyright for both codes, at (360) 786-6777.")
HELP_URL = "https://leg.wa.gov/state-laws-and-rules/state-laws-rcw/help-with-state-laws/"
PUBLISHER_QUOTE = ("Our Code Reviser's Office and Statute Law Committee publish the Revised Code of Washington (RCW), "
                   "the official version of our state laws.")
UPDATE_QUOTE = "We update state laws once a year, usually by October 1."
OFFICIAL_NOTE = ("Washington Legislature web copy of the Revised Code of Washington; the printed or official version "
                 "is published by the Code Reviser's Office and the Statute Law Committee "
                 f"({HELP_URL}, read 2026-12-02: \"{PUBLISHER_QUOTE}\"). The page gives no edition date; the "
                 f"Legislature says \"{UPDATE_QUOTE}\" Copyright: the Legislature's disclaimer ({TERMS_URL}, read "
                 f"2026-12-02) says \"{COPYRIGHT_QUOTE}\"")

SOURCE = Source(
    "Revised Code of Washington, web copy (Washington State Legislature)", f"https://{HOST}/Law/RCW/",
    covers=("legislation",),
    licence="Not stated. The Legislature's disclaimer (" + TERMS_URL + ") says the Statute Law Committee "
            "\"claims copyright for both codes\" (RCW and WAC) and advises anyone who wants the code \"for the "
            "purpose of selling the same\" to contact it; it says nothing about automated access, reuse, commercial "
            "use or AI use",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="no limit stated; lawfilesext.leg.wa.gov has no robots.txt (404), so no Crawl-delay; 2 s spacing here, "
               "no 429 seen on 2026-12-02",
    terms_url=TERMS_URL,
    warning="Web copy of the Revised Code of Washington; the printed or official version is published by the Code "
            "Reviser's Office and the Statute Law Committee, and the page gives no edition date (the Legislature "
            f"says \"{UPDATE_QUOTE}\"). Disclaimer: \"{COPYRIGHT_QUOTE}\" This source has no word search.",
    official=True)

_T = r"[0-9]{1,2}[A-Za-z]{0,2}"
_C = r"[0-9]{1,3}[A-Za-z]{0,2}"
_S = r"[0-9]{3,5}"
_TITLE = re.compile(_T)
_CHAPTER = re.compile(rf"({_T})\.({_C})")
_SECTION = re.compile(rf"({_T})\.({_C})\.({_S})")
_PARENS = re.compile(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$")
_PREFIX = re.compile(r"(?i)^(?:rcw|revised\s+code\s+of\s+washington|wash(?:ington)?\.?\s+rev(?:ised|\.)?\s+code"
                     r"(?:\s+ann(?:otated|\.)?)?)\s*")
_STATUS = re.compile(r"(?i)^\W*(repealed|decodified|expired|recodified|reserved)")

_TITLE_DIR = re.compile(r"RCW\s+([0-9]+[A-Z]*)\s+TITLE", re.I)
_CHAPTER_DIR = re.compile(r"RCW\s+([0-9]+[A-Z]*)\s*\.\s*([0-9]+[A-Z]*)\s+CHAPTER", re.I)
_CITE = re.compile(r"[0-9]{1,2}[A-Za-z]{0,2}(?:\.[0-9A-Za-z]+)(?:\.[0-9]+|-[0-9A-Za-z]+)?")
_HREF = re.compile(r'HREF="([^"]+)"', re.I)


def _canon(*parts: str) -> str:
    return ".".join(p.upper() for p in parts)


def _ident(id_: str) -> tuple[str, ...]:
    """(title,), (title, chapter) or (title, chapter, section)."""
    s = _http.clean(id_)
    s = re.sub(r"(?i)^(?:rcw|title|tit\.?|chapter|ch\.?|§+)\s*", "", s).strip()
    s = re.sub(r"(?i)\s*rcw$", "", s).strip()
    for rx in (_TITLE, _CHAPTER, _SECTION):
        if rx.fullmatch(s):
            return tuple(p.upper() for p in s.split("."))
    raise BadRequest("A Revised Code of Washington id is a title such as 9A or 2, a chapter such as 9A.36 or 43.21C, or a "
                     f"section such as 9A.36.031 (as the table of contents shows them); got {id_!r}.")


def _section(label: str) -> tuple[tuple[str, str, str], bool]:
    """((title, chapter, section), sub-paragraphs were cut off) from a citation or section number."""
    s = _http.clean(label)
    s = _PREFIX.sub("", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip()
    cut = False
    m = _PARENS.search(s)
    if m:
        s, cut = s[:m.start()].strip(), True
    m = _SECTION.fullmatch(s)
    if m:
        return (m[1].upper(), m[2].upper(), m[3]), cut
    if _TITLE.fullmatch(s) or _CHAPTER.fullmatch(s):
        raise BadRequest(f"'{s}' is a title or a chapter, not a section. A provision is a section number such as "
                         "9A.36.031 or 2.08.062; for the list of sections use get_legislation_toc with the chapter id "
                         "such as 9A.36.")
    raise BadRequest(f"A Revised Code of Washington provision is a section number such as 9A.36.031 or 2.08.062 "
                     f"(title.chapter.section; Uniform Commercial Code numbers such as 62A.2-201 are not supported); "
                     f"got {label!r}.")


def _inside(ident: tuple[str, ...], sec: tuple[str, str, str]) -> bool:
    return ident == sec[:len(ident)]


def _name(href: str) -> str:
    """The last path segment of a listing link, decoded, with its padding squeezed to single spaces."""
    return re.sub(r"\s+", " ", unquote(href.rstrip("/").rsplit("/", 1)[-1])).strip()


async def _get(path: str, what: str) -> str:
    """One page of lawfilesext. Any other host is refused before a request is made."""
    url = BASE + path
    if urlsplit(url).hostname != HOST or not path.startswith(ROOT) or ".." in path:
        raise SourceError(f"Refused to request {url}: only {HOST} is read for the Revised Code of Washington", "")
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Washington Legislature's file server could not be reached for {what} "
                          f"({type(e).__name__}); try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: the Legislature's file server says it could not be found. Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Washington Legislature's file server failed for {what} (HTTP {r.status_code})",
                          r.status_code)
    if not r.text.strip():
        raise SourceError(f"The Legislature's page for {what} was empty; open {url}", r.status_code)
    return r.text


def _links(listing: str, parent: str) -> list[str]:
    """The paths the listing page links to inside `parent` (the parent-directory link and anything outside it left out)."""
    return [h for h in _HREF.findall(listing) if h.startswith(parent) and h != parent and ".." not in h]


async def _title_folder(title: str) -> str:
    listing = await _get(ROOT, "the list of titles")
    for h in _links(listing, ROOT):
        m = _TITLE_DIR.fullmatch(_name(h))
        if m and h.endswith("/") and m[1].upper() == title:
            return h
    raise NotFound(f"Title {title} was not found in the Revised Code of Washington on the Legislature's file server.")


async def _chapter_folder(title: str, chapter: str) -> str:
    """Path of the chapter's folder, from the title's own listing."""
    folder = await _title_folder(title)
    listing = await _get(folder, f"the chapters of title {title}")
    for h in _links(listing, folder):
        m = _CHAPTER_DIR.fullmatch(_name(h))
        if m and h.endswith("/") and (m[1].upper(), m[2].upper()) == (title, chapter):
            return h
    raise NotFound(f"Chapter {_canon(title, chapter)} was not found in the Revised Code of Washington on the "
                   "Legislature's file server.")


def _note(extra: str = "") -> str:
    return " ".join(x for x in (extra, OFFICIAL_NOTE) if x)


def _frag(html: str):
    return lhtml.fragment_fromstring(html, create_parent="div")


def _field(page: str, start: str, end: str) -> str | None:
    m = re.search(re.escape(start) + r"(.*?)" + re.escape(end), page, re.S)
    return m[1] if m else None


def _paragraphs(html: str) -> list[str]:
    root = _frag(html)
    out = [_http.text(c) for c in root if isinstance(c.tag, str) and c.tag != "h3"]
    out = [t for t in out if t]
    if not out and _http.text(root):
        out = [_http.text(root)]
    return out


async def _read_section(title: str, chapter: str, number: str):
    """(text, caption, status or "", url) of the section, only if the page is the one asked for."""
    cite = f"{title}.{chapter}.{number}"
    folder = await _chapter_folder(title, chapter)
    seg = folder.rstrip("/").rsplit("/", 1)[-1]
    if not seg.endswith("%20%20CHAPTER"):
        raise SourceError(f"The chapter folder of {cite} has a name this adapter does not know ({_name(folder)}); "
                          "nothing is returned", 200)
    path = f"{folder}{seg[:-len('%20%20CHAPTER')]}%20.{number}.htm"
    url = BASE + path
    try:
        page = await _get(path, f"section {cite}")
    except NotFound:
        raise NotFound(f"Revised Code of Washington section {cite} was not found on the Legislature's file server "
                       "(it may have been repealed, decodified or have expired, or never have existed). "
                       f"Check {BASE}{folder}") from None
    cit = _field(page, "<!-- field: Citations -->", "<!-- field: -->")
    cap = _field(page, "<!-- field: CaptionsTitles -->", "<!-- field: -->")
    body = _field(page, "<!-- field: Text -->", "<!-- TextEnd -->")
    if cit is None or cap is None or body is None:
        raise SourceError(f"The Legislature's page for section {cite} is not in a layout this adapter knows "
                          f"(no citation, caption or text fields); open {url}", 200)
    shown = re.sub(r"\s+", " ", _http.text(_frag(cit))).strip()
    if shown.upper() != f"RCW {cite}".upper():
        raise SourceError(f"The Legislature's page for section {cite} showed {shown or 'no citation'} instead; "
                          f"nothing is returned. Open {url}", 200)
    caption = _http.text(_frag(cap))
    paras = _paragraphs(body)
    parts = [f"**RCW {cite}. {caption}**" if caption else f"**RCW {cite}.**", *paras]
    hist = _field(page, "<!-- field: History -->", "<!-- field: -->")
    if hist is not None and _http.text(_frag(hist)):
        parts.append(f"**History:** [{_http.text(_frag(hist))}]")
    m = re.search(r"<!-- field: Notes -->(.*?)(?:<!-- field: -->|$)", page, re.S)
    if m:
        notes = _paragraphs(m[1])
        if notes and notes[0].upper().startswith("NOTES:"):  # the page's own label; ours replaces it
            notes[0] = notes[0][6:].strip()
        notes = [n for n in notes if n]
        if notes:
            parts.append("**Notes:** " + " ".join(notes))
    sm = _STATUS.match(caption) or (_STATUS.match(paras[0]) if paras else None)
    return "\n\n".join(parts), caption, sm[1].lower() if sm else "", url


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ident = _ident(id)
    sec, cut = _section(provision)
    if not _inside(ident, sec):
        raise BadRequest(f"Section {_canon(*sec)} is not inside '{'.'.join(ident)}'. Use the id {sec[0]} or "
                         f"{sec[0]}.{sec[1]} for it, or a section inside '{'.'.join(ident)}'.")
    text, caption, status, url = await _read_section(*sec)
    notes = []
    if status:
        notes.append(f"The page's own text marks this section as {status.capitalize()}.")
    if cut:
        notes.append("The sub-paragraphs you added were not looked for; the whole section is returned.")
    return Provision(law_id=".".join(ident), law_title=f"Revised Code of Washington, chapter {sec[0]}.{sec[1]} RCW",
                     provision=_canon(*sec), text=text, url=url, as_of="", note=_note(" ".join(notes)))


async def get_legislation_text(id: str) -> LawText:
    ident = _ident(id)
    if len(ident) < 3:
        raise BadRequest("The Washington file server has no page with a whole title or chapter, only tables of "
                         "contents. Read a chapter's sections with get_legislation_toc (id such as 9A.36), then each "
                         "one with get_legislation_provision or get_legislation_text with a section id such as "
                         "9A.36.031.")
    text, caption, status, url = await _read_section(*ident)
    return LawText(id=_canon(*ident), title=f"Revised Code of Washington, RCW {_canon(*ident)}: {caption}",
                   text=text, url=url, as_of="", metadata={"sections": "1"},
                   note=_note(f"The page's own text marks this section as {status.capitalize()}." if status else ""))


def _rows(page: str, what: str, url: str, want: str | None):
    """(cite, caption) of every table row whose first link is a citation; the links themselves are never followed."""
    doc = lhtml.fromstring(page)
    out = []
    for tr in doc.xpath("//table//tr"):
        tds = tr.xpath("./td")
        cells = [td for td in tds if td.xpath(".//a[contains(@href,'cite=')]") and _CITE.fullmatch(_http.text(td))]
        if not cells or len(tds) < 2:
            continue
        cite = _http.text(cells[0])
        caption = _http.text(tds[-1])
        if want is not None and not re.match(rf"{re.escape(want)}[.-]", cite, re.I):
            raise SourceError(f"The Legislature's page for {what} held a row ({cite}) outside it; nothing is returned. "
                              f"Open {url}", 200)
        out.append((cite, caption))
    return out


def _heading(page: str) -> tuple[str, str]:
    """(the citation line, the caption) at the top of a table-of-contents file."""
    cit = _field(page, "<!-- field: Citations -->", "<!-- field: -->")
    cap = _field(page, "<!-- field: CaptionsTitles -->", "<!-- field: -->")
    return (_http.text(_frag(cit)) if cit is not None else ""), (_http.text(_frag(cap)) if cap is not None else "")


async def get_legislation_toc(id: str) -> Toc:
    ident = _ident(id)
    if len(ident) == 3:
        raise BadRequest(f"'{_canon(*ident)}' is a section; read it with get_legislation_provision. A table of "
                         f"contents is for a title such as {ident[0]} or a chapter such as {ident[0]}.{ident[1]}.")
    title = ident[0]
    if len(ident) == 1:
        folder = await _title_folder(title)
        listing = await _get(folder, f"the chapters of title {title}")
        subs = [h for h in _links(listing, folder) if h.endswith("/") and (m := _TITLE_DIR.fullmatch(_name(h)))
                and m[1].upper() == title]
        if len(subs) != 1:
            raise SourceError(f"The Legislature's folder of title {title} has no table-of-contents folder this "
                              f"adapter knows; open {BASE}{folder}", 200)
        path = f"{subs[0]}{subs[0].rstrip('/').rsplit('/', 1)[-1]}.htm"
        what = f"title {title}"
    else:
        folder = await _chapter_folder(title, ident[1])
        path = f"{folder}{folder.rstrip('/').rsplit('/', 1)[-1]}.htm"
        what = f"chapter {_canon(*ident)}"
    url = BASE + path
    page = await _get(path, f"the table of contents of {what}")
    cit, caption = _heading(page)
    expect = re.compile(rf"(?:Title|Chapter)\s+{re.escape('.'.join(ident))}\s+RCW", re.I)
    if not expect.fullmatch(re.sub(r"\s+", " ", cit).strip()):
        raise SourceError(f"The Legislature's table of contents for {what} showed {cit or 'no heading'} instead; "
                          f"nothing is returned. Open {url}", 200)
    rows = _rows(page, what, url, ".".join(ident) if len(ident) == 2 else None)
    if not rows:
        raise SourceError(f"The Legislature's table of contents for {what} lists no {'chapters' if len(ident) == 1 else 'sections'} "
                          f"in a layout this adapter knows; open {url}", 200)
    entries = []
    for cite, cap in rows:
        if len(ident) == 1:
            entries.append(TocEntry(f"{cite} {cap} [{cite}]", 0, ""))
        else:
            entries.append(TocEntry(f"{cite} {cap}", 0, cite if _SECTION.fullmatch(cite) else ""))
    heading = "Title" if len(ident) == 1 else "Chapter"
    extra = ("Each chapter's id is shown in square brackets; list its sections with get_legislation_toc and that id."
             if len(ident) == 1 else "Sections no longer in the code (repealed, decodified, expired) are not listed.")
    return Toc(id=".".join(ident), title=f"Revised Code of Washington, {heading} {'.'.join(ident)} RCW: {caption}",
               url=url, entries=entries, note=_note(extra))
