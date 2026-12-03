"""Oregon Revised Statutes (ORS), live from the Oregon Legislature's website (www.oregonlegislature.gov). UNOFFICIAL.

Checked 2026-12-03 (9 requests to www.oregonlegislature.gov through _http, 1 s apart; the saved pages are the evidence):
  * robots.txt (https://www.oregonlegislature.gov/robots.txt) says "User-agent: *" and disallows only /_layouts/,
    /_vti_bin/ and /_catalogs/. /bills_laws/ors/ is not disallowed. It states no Crawl-delay. Spacing here is 1 s (a
    chapter page is 0.3 to 1.4 MB).
  * Terms: NONE WERE FOUND. The two pages that speak of the text were read: the ORS page
    https://www.oregonlegislature.gov/bills_laws/Pages/ORS.aspx ("Disclaimer: The text appearing in this database was
    produced from material provided by the Legislative Counsel Committee of the Oregon Legislative Assembly. The official
    text is the printed published copy of the Oregon Revised Statutes. The text in the database is not the official text
    of Oregon law. ...") and the site's Disclaimer page https://www.oregonlegislature.gov/Pages/Disclaimer.aspx
    ("Information on the Oregon Legislature's website is made available as a public service. It does not constitute or
    represent an official record of the Oregon Legislature. ..."). Both are about accuracy only. Neither page, nor
    robots.txt, says anything about automated access, copying, reuse, commercial use or AI use, and no copyright notice or
    licence was found (searched the words copyright, terms of use, licence, reuse, automated, permission on both pages).
    So the licence is "not stated", commercial_use and ai_use are None, and this module does not claim permission.
  * Official or not: the ORS page says the text "is not the official text of Oregon law" and "The official text is the
    printed published copy of the Oregon Revised Statutes", so SOURCE.official is False and every answer says so.
  * Currency: the page carries "2025 EDITION"; the ORS page says the 2025 Edition "does not include changes to the law
    enacted during the 2025 special session or the 2026 regular session". A chapter touched by those sessions carries a
    notice between the chapter heading and "2025 EDITION"; it is quoted in the answer's note. as_of stays empty.
  * Pages (ordinary web pages, no key, no form): ONLY whole chapters exist, Word-exported HTML:
        https://www.oregonlegislature.gov/bills_laws/ors/ors163.html        (chapter number zero padded to 3 digits)
        https://www.oregonlegislature.gov/bills_laws/ors/ors646A.html       (a letter stays upper case)
    Sizes seen: ch 1 355 KB, 163 546 KB, 164 345 KB, 646A 1.3 MB. One call reads ONE chapter; the section is cut out of it
    here; nothing is written to disk (a two-entry in-memory cache of parsed chapters, 10 minutes, so a table of
    contents and a section of the same chapter cost one request).
  * Shape. Encoding: the page says <meta ... charset=windows-1252> and the HTTP header names no charset, so the bytes
    are decoded with the meta charset (curly quotes and section signs are right; httpx's own guess is not used). One
    <div class="WordSection1"> holds only <p> children (span, b, a, u inside). Paragraph text has hard line breaks from
    the Word export: whitespace is collapsed. Order: "Chapter 163 — Offenses Against Persons", optional notices, "2025
    EDITION", two caps names, then a table of contents (headings in caps or "(Title Case)", and one "163.005 Catchline"
    row per section that is not repealed), then the same first row again where the BODY begins, then sections. A body
    section starts with a paragraph "163.005 Criminal homicide. (1) ..." whose first <b> is "163.005 Criminal
    homicide." (the number and catchline); a repealed one reads "163.010 [Amended by ...; repealed by ...]" with the bold on
    the number only. The text runs over the next paragraphs up to the next section. The history "[1971 c.743 §87]" ends the
    section's own text; "Note:" paragraphs (and the "Sec. 7. ..." paragraphs a note quotes) follow it and are KEPT, since
    they say, for example, that a section was enacted but not made part of the ORS. Section HEADINGS between sections
    (caps, or a capitalised "(Title Case)") follow a history or note paragraph and end the section; so does the line of
    underscores that closes the chapter. A paragraph inside a section that looks like a number ("646A.075. (1) ..." in a
    quoted note) is not a start: a start must be "<number><space>" and a LARGER number than the section being read.
  * Fails closed (SourceError, nothing returned): no WordSection1, a child of it that is not a <p>, an element inside
    the section's paragraphs other than span, b, a, u, i, em, strong, a body that cannot be found, the number found twice
    as a section start, a chapter page that names another chapter. 404 is NotFound (a missing chapter answers HTTP 404).
  * Not verified: letter chapters with fewer than three digits (padding assumed to be three, like ors001.html); chapters
    above 1.4 MB other than the limit below; tables inside a chapter (none seen: fail closed); what a 2026 amended
    chapter looks like beyond 646A and 1 (the notice is read as the paragraphs between the chapter heading and the
    "EDITION" line).
  * Search: the site has a search page, not used. A title-level contents list needs the ORS page's chapter index, which is
    built by script and is not in the saved HTML, so get_legislation_toc takes a chapter only.

Ids: a chapter "163" or "646A". A provision is a section number "163.005" ("ORS 163.005", "§ 163.005", "Section 163.005"
too); its chapter must be the id's chapter.
"""
from __future__ import annotations

import re
import time

import httpx
from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "www.oregonlegislature.gov"
MIN_INTERVAL = {HOST: 1.0}
BASE = f"https://{HOST}/bills_laws/ors/"
MAX_BYTES = 8 * 2**20
CACHE_SIZE = 2
CACHE_SECONDS = 600

INDEX_URL = f"https://{HOST}/bills_laws/Pages/ORS.aspx"
TERMS_URL = f"https://{HOST}/Pages/Disclaimer.aspx"
NOT_OFFICIAL = ("The text in the database is not the official text of Oregon law. Although efforts have been made to "
                "match the database text to the official legal text, substantive errors or differences may remain. "
                "Users should verify the legal accuracy of all legal text against official sources of Oregon law.")
OFFICIAL_IS = "The official text is the printed published copy of the Oregon Revised Statutes."
EDITION = ("The 2025 Edition does not include changes to the law enacted during the 2025 special session or the 2026 "
           "regular session of the Eighty-third Legislative Assembly.")
SITE_DISCLAIMER = ("Information on the Oregon Legislature’s website is made available as a public service. It does not "
                   "constitute or represent an official record of the Oregon Legislature.")
NO_TERMS = ("No terms of use, licence, copyright notice or rule about automated access, reuse, commercial use or AI use "
            "were found on the Oregon Legislature's ORS page, its Disclaimer page or its robots.txt (which disallows only "
            "/_layouts/, /_vti_bin/ and /_catalogs/), so no permission is claimed.")
NOTE = (f"Unofficial copy: the Oregon Legislature's ORS page says \"{OFFICIAL_IS} {NOT_OFFICIAL}\" ({INDEX_URL}). "
        f"\"{EDITION}\" Its Disclaimer page says \"{SITE_DISCLAIMER}\" ({TERMS_URL}). {NO_TERMS}")

SOURCE = Source(
    "Oregon Revised Statutes (Oregon Legislature website, unofficial)", INDEX_URL,
    covers=("legislation",), official=False,
    licence="Not stated: no terms of use, licence or copyright notice were found; the ORS page says \"The text in the "
            "database is not the official text of Oregon law\" and the Disclaimer page covers accuracy only",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="robots.txt states no Crawl-delay and disallows only /_layouts/, /_vti_bin/, /_catalogs/; spacing here is "
               "1 s; no 429 seen in 9 requests (2026-12)",
    terms_url=TERMS_URL,
    warning=NOTE + " Check the official printed ORS before relying on a section. This source has no word search.")

_CHAPTER = re.compile(r"0*[1-9][0-9]{0,2}[A-Z]?")
_NUM = r"[0-9]{3,5}[A-Za-z]?"
_PROV = re.compile(rf"(?i)(?:ors|or\.?\s*rev\.?\s*stat\.?|§+|sections?|sec\.?|\s)*([0-9]{{1,3}}[A-Za-z]?)\.({_NUM})")
_EDITION_LINE = re.compile(r"[0-9]{4} EDITION")
_INLINE = {"span", "b", "a", "u", "i", "em", "strong"}
_CACHE: dict[str, tuple[float, list[tuple[str, str]]]] = {}


# --------------------------------------------------------------------------- inputs
def _chapter(id_: str) -> str:
    s = _http.clean(id_)
    s = re.sub(r"(?i)^(?:chapter|ch\.?)\s*", "", s).upper()
    if not _CHAPTER.fullmatch(s):
        raise BadRequest("An Oregon Revised Statutes law id is a chapter number such as 163 or 646A (the number before "
                         f"the dot of the citation ORS 163.005); got {id_!r}.")
    m = re.fullmatch(r"0*([0-9]+)([A-Z]?)", s)
    return f"{int(m[1])}{m[2]}"


def _section(label: str, ch: str) -> str:
    """The section number as the site writes it ("163.005"); the chapter in the label must be the id's chapter."""
    m = _PROV.fullmatch(_http.clean(label))
    if not m:
        raise BadRequest("An Oregon Revised Statutes provision is a section number such as 163.005 or 646A.075 (with or "
                         f"without ORS or §); got {label!r}.")
    if _chapter(m[1]) != ch:
        raise BadRequest(f"Section {m[1].upper()}.{m[2]} is in chapter {m[1].upper()}, not chapter {ch}. Use id "
                         f"{_chapter(m[1])} for it, or a section of chapter {ch}.")
    return f"{ch}.{m[2].upper()}"


def _key(num: str) -> tuple[int, str]:
    m = re.fullmatch(rf"[0-9]{{1,3}}[A-Za-z]?\.([0-9]{{3,5}})([A-Za-z]?)", num)
    return int(m[1]), m[2].upper()


# --------------------------------------------------------------------------- fetching
def _decode(content: bytes) -> str:
    m = re.search(rb"charset\s*=\s*\"?([A-Za-z0-9_-]+)", content[:4000], re.I)
    enc = (m[1].decode("ascii") if m else "windows-1252")
    try:
        return content.decode(enc, errors="replace")
    except LookupError:
        raise SourceError(f"The Oregon page names a character set this adapter does not know ({enc!r}); nothing is "
                          "returned.", 200) from None


def _para(p) -> tuple[str, str]:
    """(text, bold head) of one <p>; text starting with \\0 marks a layout this adapter does not read."""
    for el in p.iterdescendants():
        if isinstance(el.tag, str) and el.tag not in _INLINE:
            return "\0" + el.tag, ""
    head = ""
    for b in p.iterdescendants("b"):
        head = _http.clean(b.text_content())
        break
    return _http.clean(p.text_content()), head


def _read(r, what: str, url: str) -> list[tuple[str, str]]:
    try:
        doc = lhtml.fromstring(_decode(r.content))
        wraps = doc.xpath("//div[@class='WordSection1']")
    except Exception:
        raise SourceError(f"The Oregon page for {what} could not be read; nothing is returned. Open {url}", 200) from None
    if len(wraps) != 1:
        raise SourceError(f"The Oregon page for {what} is not in the shape this adapter reads (no single chapter body); "
                          f"nothing is returned. Open {url}", 200)
    out = []
    for el in wraps[0]:
        if not isinstance(el.tag, str):
            continue
        out.append(_para(el) if el.tag == "p" else ("\0" + el.tag, ""))
    return [x for x in out if x[0]]


async def _chapter_paras(ch: str) -> tuple[list[tuple[str, str]], str]:
    digits = re.match(r"[0-9]+", ch)[0]
    url = f"{BASE}ors{int(digits):03d}{ch[len(digits):]}.html"
    hit = _CACHE.get(url)
    if hit and time.monotonic() - hit[0] < CACHE_SECONDS:
        return hit[1], url
    what = f"chapter {ch}"
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except (httpx.HTTPError, OSError) as e:
        raise SourceError(f"The Oregon Legislature's site could not be reached for {what} ({type(e).__name__}); try "
                          "again shortly", "network") from None
    if (r.url.host or "").lower() != HOST:
        raise SourceError(f"The Oregon Legislature's site sent {what} to another host; nothing is returned. Open {url}",
                          r.status_code)
    if r.status_code == 404:
        raise NotFound(f"{what}: the Oregon Legislature's site has no ORS chapter {ch} page (HTTP 404). Check {url} and "
                       f"the chapter list at {INDEX_URL}")
    if r.status_code != 200:
        raise SourceError(f"The Oregon Legislature's site failed for {what} (HTTP {r.status_code}); nothing is returned. "
                          f"Open {url}", r.status_code)
    paras = _read(r, what, url)
    return _http.lru_put(_CACHE, url, (time.monotonic(), paras), CACHE_SIZE)[1], url


# --------------------------------------------------------------------------- chapter layout
def _start(text: str, ch: str):
    return re.match(rf"{ch}\.({_NUM})(?=\s|$)", text)


def _layout(paras, ch: str, what: str, url: str):
    """(chapter title, index of the heading, index where the body starts, [(number, index)] of body sections)."""
    odd = SourceError(f"The Oregon page for {what} is not in the shape this adapter reads; nothing is returned. "
                      f"Open {url}", 200)
    starts = [i for i, (t, _) in enumerate(paras) if _start(t, ch)]
    if not starts:
        raise odd
    first = paras[starts[0]][0].split()[0]
    again = [i for i in starts if paras[i][0].split()[0] == first]
    if len(again) < 2:
        raise odd
    body0 = again[1]
    title, hi = "", 0
    for i, (t, _) in enumerate(paras[:starts[0]]):
        m = re.fullmatch(rf"Chapter {ch} [—–-] (.+)", t)
        if m:
            title, hi = m[1], i
            break
    if not title:
        raise SourceError(f"The Oregon page for {what} does not name chapter {ch} in its heading; nothing is returned. "
                          f"Open {url}", 200)
    secs, last = [], None
    for i in starts:
        if i < body0:
            continue
        num = paras[i][0].split()[0]
        if last is None or _key(num) > _key(last):
            secs.append((num, i))
            last = num
    return title, hi, body0, secs


def _is_heading(t: str) -> bool:
    return ((t.isupper() and len(t) <= 120) or re.fullmatch(r"\([A-Z][^()]{0,130}\)", t) is not None
            or re.fullmatch(r"_{5,}", t) is not None)


def _edition_note(paras, hi: int) -> str:
    """The notices between the chapter heading and the EDITION line, verbatim."""
    out = []
    for t, _ in paras[hi + 1:hi + 12]:
        if _EDITION_LINE.fullmatch(t):
            break
        out.append(t)
    return " ".join(f"The chapter page carries this notice: \"{t}\"" for t in out)


def _note(paras, hi: int, extra: str = "") -> str:
    return " ".join(x for x in (extra, _edition_note(paras, hi), NOTE) if x)


# --------------------------------------------------------------------------- provision
async def get_legislation_provision(id: str, provision: str) -> Provision:
    ch = _chapter(id)
    num = _section(provision, ch)
    paras, url = await _chapter_paras(ch)
    what = f"section {num}"
    title, hi, _, secs = _layout(paras, ch, f"chapter {ch}", url)
    hits = [i for n, i in secs if n.upper() == num.upper()]
    if not hits:
        raise NotFound(f"{what}: the 2025 Edition of ORS chapter {ch} has no section {num} (checked the whole chapter "
                       f"page, {url}). {EDITION} It may have been added, renumbered or repealed since, or never existed.")
    if len(hits) > 1:
        raise SourceError(f"The Oregon page for chapter {ch} starts section {num} twice; nothing is returned. Open {url}", 200)
    a = hits[0]
    end = next((i for _, i in secs if i > a), len(paras))
    body: list[tuple[str, str]] = []
    after_history = in_note = False       # the history "[...]" or a Note has been read: a heading may follow
    for t, head in paras[a:end]:
        if body and after_history and _is_heading(t):
            break
        if t.startswith("\0"):
            raise SourceError(f"The Oregon page for {what} holds markup this adapter does not read ({t[1:]}); nothing is "
                              f"returned. Open {url}", 200)
        body.append((t, head))
        in_note = in_note or t.startswith("Note")          # a note's paragraphs (and the Sec. ones it quotes) stay
        after_history = in_note or t.endswith("]")
    first, head = body[0]
    if head and first.startswith(head) and re.match(rf"{re.escape(num)}(?=\s|$)", head, re.I):
        lines = [f"**{head}**"] + ([first[len(head):].strip()] if first[len(head):].strip() else [])
    else:
        lines = [first]
    lines += [t for t, _ in body[1:]]
    extra = ("The page's own text says repealed, renumbered or amended (its words are shown)."
             if re.match(rf"{re.escape(num)}\s*\[", first, re.I) else "")
    return Provision(law_id=ch, law_title=f"Oregon Revised Statutes, Chapter {ch}: {title} (2025 Edition)",
                     provision=num, text="\n\n".join(lines), url=url, as_of="", note=_note(paras, hi, extra))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    ch = _chapter(id)
    paras, url = await _chapter_paras(ch)
    title, hi, body0, _ = _layout(paras, ch, f"chapter {ch}", url)
    start = next((i for i, (t, _) in enumerate(paras[:body0]) if _EDITION_LINE.fullmatch(t)), None)
    if start is None:
        raise SourceError(f"The Oregon page for chapter {ch} has no EDITION line before its contents; nothing is "
                          f"returned. Open {url}", 200)
    entries: list[TocEntry] = []
    skipped = 0
    for t, _ in paras[start + 1:body0]:
        m = _start(t, ch)
        if m:
            entries.append(TocEntry(t, 1, t.split()[0]))
        elif skipped < 2 and not entries:
            skipped += 1          # the chapter's and the title's own names in caps
        elif not re.fullmatch(r"_{5,}", t):
            entries.append(TocEntry(t, 0, ""))
    if not any(e.provision for e in entries):
        raise SourceError(f"The Oregon page {url} listed no sections this adapter knows; open it", 200)
    return Toc(id=ch, title=f"Oregon Revised Statutes, Chapter {ch}: {title} (2025 Edition)", url=url, entries=entries,
               note=_note(paras, hi, "Sections that are not repealed, with headings; read one with "
                                     "get_legislation_provision (a repealed section can be read too)."))
