"""South Carolina Code of Laws, live from the General Assembly's site (www.scstatehouse.gov, Legislative Services Agency).

Checked 2026-12-02 (8 requests for the terms and first shape, 7 more for the shapes below; the saved pages and the
request log are the evidence):
  * robots.txt (https://www.scstatehouse.gov/robots.txt): "User-Agent:*" with Disallow: /images/ /jpeg/ /gif/
    /dashboard/ /sys/ /query /votehistory /pdfvotehistory.php. No Crawl-delay. /code/ is not disallowed. The site's
    word search lives under /query, which robots.txt disallows (information, not applied). This module has no
    search because none was built: the code never requests /query. It is left out and disclosed, never faked. The pages used here (/code/tTTcCCC.php) are ordinary web pages, not an API.
  * Terms, two statements, both quoted word for word in SOURCE:
      Disclaimer (https://www.scstatehouse.gov/disclaimer.php): "This information is intended for personal, not
      commercial, uses."
      Code index page (https://www.scstatehouse.gov/code/statmast.php): "The South Carolina Code, consisting only of
      Code text, numbering, history, and Effect of Amendment, Editor's, and Code Commissioner's notes may be copied
      from this website at the reader's expense and effort without need for permission."
    Nothing read forbids or mentions bots, scraping or automated access. Whether the first sentence reaches this
    tool is not settled by its words, so commercial_use stays None. Only the Code text and its history line are
    returned here; the Editor's notes and the comments some chapters carry (for example "Copyright 2026 SOUTH
    CAROLINA SENATE ... Reporters' Comments" in chapter 36-2A) are left out.
  * The page is not the official version. The index page says: "this version of the South Carolina Code is not
    official ... Only the current published volumes of the South Carolina Code of Laws Annotated and any pertinent
    acts and joint resolutions contain the official version."
  * Currency: the index page says "The South Carolina Code on the General Assembly's website is now current
    through the 2026 Session of the General Assembly." A chapter page gives no date of its own, so as_of stays empty.
  * Pages (GET, no key):
      a chapter (the whole of it in one page)  https://www.scstatehouse.gov/code/t15c003.php  (title 15, chapter 3)
      the chapters of a title                  https://www.scstatehouse.gov/code/title15.php   (not fetched here)
    The chapter number is zero-padded to three digits, the title to two; a letter stays a capital letter after the
    digits (t36c002A, section ids 36-2A-101). A section is a line "SECTION 15-3-30. Heading" followed by its text and
    a line "HISTORY: ...". There is no page for one section: the chapter page is fetched and the section cut out.
  * A chapter that does not exist (t15c999.php) answers HTTP 404. A section that does not exist inside an existing
    chapter simply has no such heading line in the chapter page (read as not found). A repealed section reads
    "SECTION 38-47-10. Repealed." followed by a HISTORY line; a wholly repealed chapter reads
    "SECTIONS 36-6-101 to 36-6-111. Repealed by 2001 Act No. 67, SECTION 14, eff July 1, 2001." and lists no
    separate sections; a section inside such a range is answered from that line.
"""
from __future__ import annotations

import html as _html
import re

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "www.scstatehouse.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
BASE = f"https://{HOST}/code/"
INDEX_URL = BASE + "statmast.php"
DISCLAIMER_URL = f"https://{HOST}/disclaimer.php"
MAX_BYTES = 5 * 2**20

NOT_OFFICIAL = ("this version of the South Carolina Code is not official ... Only the current published volumes of the "
                "South Carolina Code of Laws Annotated and any pertinent acts and joint resolutions contain the "
                "official version.")
COMMERCIAL = "This information is intended for personal, not commercial, uses."
COPYING = ("The South Carolina Code, consisting only of Code text, numbering, history, and Effect of Amendment, "
           "Editor's, and Code Commissioner's notes may be copied from this website at the reader's expense and "
           "effort without need for permission.")
CURRENT = ("The South Carolina Code on the General Assembly's website is now current through the 2026 Session of the "
           "General Assembly.")

SOURCE = Source(
    "South Carolina Code of Laws (General Assembly, Legislative Services Agency)", f"https://{HOST}/code/statmast.php",
    covers=("legislation",),
    licence=f'Disclaimer ({DISCLAIMER_URL}): "{COMMERCIAL}" '
            f'Code index page ({INDEX_URL}): "{COPYING}" '
            "Whether the first sentence reaches a tool that reads one section on request is not settled by its words",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt has no Crawl-delay; the project default spacing is used",
    terms_url=DISCLAIMER_URL,
    warning=f'This is the web text of the General Assembly\'s site, not the official version. The site says '
            f'({INDEX_URL}): "{NOT_OFFICIAL}" The site\'s disclaimer ({DISCLAIMER_URL}) says: "{COMMERCIAL}" '
            "This source has no word search: the site's search is under /query, which robots.txt disallows (information, not applied); no search was built, so the code never requests /query. "
            "Only the Code text and its history line are returned, not the Editor's notes or comments.",
    official=True)

_TITLE = r"[0-9]{1,2}"
_CHAP = r"[0-9]{1,3}[A-Z]?"
_SECN = r"[0-9]{1,5}[A-Z]?"
_CH_ID = re.compile(rf"({_TITLE})-({_CHAP})")
_SEC_ID = re.compile(rf"({_TITLE})-({_CHAP})-({_SECN})")
_HEAD = re.compile(rf"SECTION\s+(({_TITLE})-({_CHAP})-({_SECN}))\.\s*(.*)")
_RANGE = re.compile(rf"SECTIONS\s+({_TITLE}-{_CHAP}-{_SECN})\s+to\s+({_TITLE}-{_CHAP}-{_SECN})\.\s*(.*)")
_PREFIX = re.compile(r"(?i)^(s\.?\s*c\.?\s*code(?:\s*ann\.?)?|code of laws)\s+")
_LEAD = re.compile(r"(?i)^(section|sec\.?|s\.|ss\.|§)\s*")
_PARENS = re.compile(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$")
_FOOTER = "South Carolina Legislative Services Agency"


def _fix_dashes(s: str) -> str:
    return re.sub(r"[‐-―−]", "-", s)


def _chapter(id_: str) -> tuple[str, str, str]:
    """(title, chapter, canonical id) from an id such as 15-3 or 36-2A."""
    s = _fix_dashes(_http.clean(id_)).upper()
    s = _LEAD.sub("", _PREFIX.sub("", s)).strip()
    m = _CH_ID.fullmatch(s)
    if not m:
        raise BadRequest(f"A South Carolina law id is a title and chapter such as 15-3 or 36-2A (got {id_!r}). "
                         "Other shapes were not seen on the site and are not guessed.")
    return str(int(m[1])), m[2].lstrip("0") or "0", f"{int(m[1])}-{m[2].lstrip('0') or '0'}"


def _section(label: str) -> tuple[str, str, str, str]:
    """(title, chapter, section number, canonical label) after taking off a citation prefix and subsections."""
    s = _fix_dashes(_http.clean(label))
    s = _LEAD.sub("", _PREFIX.sub("", s)).strip()
    s = _PARENS.sub("", s).strip().upper()
    m = _SEC_ID.fullmatch(s)
    if m:
        return str(int(m[1])), m[2].lstrip("0") or "0", m[3].lstrip("0") or "0", \
            f"{int(m[1])}-{m[2].lstrip('0') or '0'}-{m[3].lstrip('0') or '0'}"
    if _CH_ID.fullmatch(s):
        raise BadRequest(f"'{s}' is a chapter, not a section. A provision is a section number such as {s}-10; for "
                         f"the list of the chapter's sections use get_legislation_toc with the id {s}.")
    raise BadRequest(f"A South Carolina provision is a section number such as 15-3-30 or 36-2A-101 (got {label!r}). "
                     "Other shapes were not seen on the site and are not guessed.")


def _page_id(title: str, chapter: str) -> str:
    m = re.fullmatch(r"([0-9]+)([A-Z]?)", chapter)
    return f"t{int(title):02d}c{int(m[1]):03d}{m[2]}"


def _lines(raw: str) -> list[str]:
    s = re.sub(r"(?is)<(script|style).*?</\1>", "", raw)
    s = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</tr>|</h[1-6]>", "\n", s)
    s = _html.unescape(re.sub(r"<[^>]+>", "", s)).replace("\xa0", " ")
    return [x for x in (re.sub(r"[ \t]+", " ", ln).strip() for ln in s.split("\n")) if x]


async def _page(title: str, chapter: str, what: str):
    url = f"{BASE}{_page_id(title, chapter)}.php"
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The South Carolina General Assembly's site could not be reached for {what} "
                          f"({type(e).__name__}); try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: the General Assembly's site says there is no such chapter. Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The General Assembly's site failed for {what} (HTTP {r.status_code})", r.status_code)
    return r, url


def _body(r, title: str, chapter: str, what: str, url: str) -> tuple[list[str], str]:
    """The lines of the chapter page after its title and chapter heading, and the chapter's own title."""
    lines = _lines(r.text)
    start = next((i for i, ln in enumerate(lines)
                  if re.fullmatch(r"Title \d{1,2} - .+", ln) and not ln.startswith(("South Carolina", "Search"))), None)
    if start is None or start + 2 >= len(lines):
        raise SourceError(f"The General Assembly's page for {what} is in a layout this adapter does not know; "
                          f"open {url} to read it", r.status_code)
    shown_title = re.fullmatch(r"Title (\d{1,2}) - .+", lines[start])[1]
    m = re.fullmatch(r"CHAPTER ([0-9]{1,3}[A-Z]?)", lines[start + 1])
    if str(int(shown_title)) != title or not m or (m[1].lstrip("0") or "0") != chapter:
        raise SourceError(f"The General Assembly's page for {what} showed {lines[start]} / {lines[start + 1]} "
                          f"instead; nothing is returned. Open {url}", r.status_code)
    end = next((i for i in range(start, len(lines)) if lines[i].startswith(_FOOTER)), len(lines))
    return lines[start + 2:end], lines[start + 2]


def _note(extra: str = "") -> str:
    return ((extra + " " if extra else "") +
            f'This is the General Assembly\'s web text, not the official version (the site says: "{NOT_OFFICIAL}"). '
            f'The Code index page ({INDEX_URL}) says: "{CURRENT}" The chapter page itself shows no date. '
            "Only the Code text and its history line are given; Editor's notes and comments are left out.")


_NOTE = re.compile(r"(?i)(editor's notes?|effect of amendments?|code commissioner's notes?|reporters?'s? comments?|"
                   r"official comments?|ali comments?|uniform law comments?|comments?\b|former section\b|copyright\b|\u00a9)")


def _sections(body: list[str]) -> list[tuple[str, str, list[str], bool]]:
    """(id, heading text, lines, closed) for each SECTION heading line. The lines run to the HISTORY line (kept), or to
    the first note or comment line (left out), or to the next heading. closed is False only when none of those ended
    the section, so where it stops is not known. A problem in one section never reaches another."""
    heads = [i for i, ln in enumerate(body) if _HEAD.fullmatch(ln)]
    out = []
    for n, i in enumerate(heads):
        m = _HEAD.fullmatch(body[i])
        last = n + 1 == len(heads)
        stop = len(body) if last else heads[n + 1]
        chunk, closed = body[i + 1:stop], not last
        for j, ln in enumerate(chunk):
            if ln.startswith("HISTORY:"):
                chunk, closed = chunk[:j + 1], True
                break
            if _NOTE.match(ln):
                hist = next((x for x in chunk[j:] if x.startswith("HISTORY:")), None)
                chunk, closed = chunk[:j] + ([hist] if hist else []), True
                break
        out.append((m[1], m[5], chunk, closed))
    return out


def _key(sec: str) -> tuple[str, str, int, str]:
    t, c, n = sec.split("-")
    c = c.lstrip("0") or "0"
    m = re.fullmatch(r"([0-9]+)([A-Z]?)", n)
    return (str(int(t)), c, int(m[1]), m[2])


def _in_range(sec: str, lo: str, hi: str) -> bool:
    a, b, c = _key(sec), _key(lo), _key(hi)
    return a[:2] == b[:2] == c[:2] and b[2:] <= a[2:] <= c[2:]


async def get_legislation_provision(id: str, provision: str) -> Provision:
    t, c, cid = _chapter(id)
    st, sc, sn, num = _section(provision)
    if (st, sc) != (t, c):
        raise BadRequest(f"Section {num} is in chapter {st}-{sc}, not chapter {cid}. "
                         f"Use id {st}-{sc} for it, or a section of chapter {cid}.")
    what = f"section {num}"
    r, url = await _page(t, c, what)
    body, _ = _body(r, t, c, what, url)
    for sid, heading, chunk, closed in _sections(body):
        if _key(sid) != _key(num):
            continue
        if not closed and not heading.lower().startswith("repealed"):
            raise SourceError(f"The General Assembly's page for {what} has no history line or note after it, so where "
                              f"the section ends is not known; nothing is returned. Open {url}", r.status_code)
        txt = "\n\n".join([f"**SECTION {sid}. {heading}**".replace(". **", ".**"), *chunk])
        gone = heading.lower().startswith("repealed")
        return Provision(law_id=cid, law_title=f"South Carolina Code of Laws, Title {t}, Chapter {c}", provision=sid,
                         text=txt, url=url, as_of="",
                         note=_note("The page marks this section as Repealed." if gone else ""))
    for ln in body:
        m = _RANGE.fullmatch(ln)
        if m and _in_range(num, m[1], m[2]):
            return Provision(law_id=cid, law_title=f"South Carolina Code of Laws, Title {t}, Chapter {c}",
                             provision=num, text=f"**SECTION {num}**\n\n{ln}", url=url, as_of="",
                             note=_note(f"The chapter page lists sections {m[1]} to {m[2]} together as one line and "
                                        "does not show this section on its own; the line is given."))
    raise NotFound(f"South Carolina Code section {num} was not found in chapter {cid} on the General Assembly's "
                   f"site. Check {url}")


async def get_legislation_toc(id: str) -> Toc:
    t, c, cid = _chapter(id)
    what = f"chapter {cid}"
    r, url = await _page(t, c, what)
    body, name = _body(r, t, c, what, url)
    entries: list[TocEntry] = []
    for sid, heading, _, _ in _sections(body):
        if _key(sid)[:2] != (t, c):
            raise SourceError(f"The General Assembly's page for {what} held section {sid}, which is not in it; "
                              f"nothing is returned. Open {url}", r.status_code)
        entries.append(TocEntry(_http.clean(f"{sid} {heading}"), 0, sid))
    for ln in body:
        if _RANGE.fullmatch(ln):
            entries.append(TocEntry(_http.clean(ln), 0, ""))
    if not entries:
        raise SourceError(f"The General Assembly's page for {what} has no sections in a layout this adapter knows; "
                          f"open {url}", r.status_code)
    return Toc(id=cid, title=f"South Carolina Code of Laws, Title {t}, Chapter {c}: {name}", url=url, entries=entries,
               note=_note("Articles and parts of the chapter are not listed; the sections are in page order."))
