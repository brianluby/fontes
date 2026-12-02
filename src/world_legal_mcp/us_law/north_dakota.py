"""North Dakota Century Code, live from the North Dakota Legislative Branch website (ndlegis.gov).

Checked 2026-12-02 (9 requests to ndlegis.gov; the saved pages and the chapter 12.1-16 PDF are the evidence):
  * robots.txt (https://ndlegis.gov/robots.txt): "User-agent: *" with Disallow lines for /core/, /profiles/, /admin/,
    /search/, /user/ and similar. Nothing on /cencode/ or /api/, no Crawl-delay, no AI rules. The site's search is under
    /search/, so this module has no search.
  * Terms: no terms or reuse page was found, but every saved page (disclaimer, title page, API page) ends with the
    footer "Copyright (c) <year> North Dakota Legislative Council" (the year is filled in by JavaScript): a copyright
    claim exists and no licence or reuse terms go with it. https://ndlegis.gov/disclaimer says "We do not warrant the
    accuracy, reliability, or timeliness of any information available from this site" and that anyone relying on the
    site does so at their own risk. It says nothing about official status, reuse, automated access or AI use: licence
    not stated, commercial_use and ai_use stay None. SOURCE.official is a plain bool (base.Source) with no "unknown"
    value, so it stays True (no "unofficial" notice is printed) and the note says plainly that the site does not
    say whether the text is official; the publisher is the North Dakota Legislative Council.
  * The documented API (https://ndlegis.gov/legislative-api-documentation, no key) serves the Century Code only as one
    70 MB file, /api/data/century_code.json. It is not used: it is far over the 5 MB limit of this project and a
    single section does not need it.
  * Pages (GET, no key):
      title page   /cencode/t12-1.html   lists the chapters of title 12.1 in table rows: a link with the chapter number
                   as its text and an href such as t12-1c16.pdf, a "12.1-16 Sections" link (t12-1c16.html, a section
                   index; not used) or the text "NA" for a repealed chapter, and the chapter name. A decimal chapter
                   such as 12.1-19.1 has the file t12-1c19-1.pdf: the file name is therefore taken from the title
                   page link and never computed.
      one chapter  /cencode/t12-1c16.pdf  one PDF per chapter holding all its sections
    A chapter file that does not exist answers HTTP 404 with an HTML page (seen for t12-1c99.pdf).
  * Reading the PDF: _http.pdf_text gives clean lines without indents. The first lines are "CHAPTER 12.1-16" and the
    chapter name ("HOMICIDE"). A section starts with a line "12.1-16-01. Murder." (a heading that does not end with a
    full stop continues on the next line), the body follows up to the next heading, and each page ends with a line
    "Page No. N", which may fall in the middle of a section. The PDF text carries no edition date and no history or
    source line was seen in the one chapter read. The text has no marker that tells a heading from a body line that starts
    with a section number (a cross-reference at the start of a line looks the same), so the parser fails closed:
    a line with a number of this chapter starts a section only if its number is higher than the previous one and
    the line before it ends in . ; : or ). A lower or repeated number (dual-version sections, out of order), a
    line before it that does not end that way, a caption that has no full stop within 3 lines, or a wrapped
    caption with no body make the whole chapter a SourceError ("not in a layout this adapter knows") and nothing
    is returned. Numbers of other chapters are body text. Bodies of real sections of 12.1-16 pass this check.
  * Not seen, so not guessed: the PDF of a repealed chapter (the title page lists one, with a PDF link and no sections
    link), repealed or reserved single sections (a body of only "Repealed" is returned as read), history lines in other
    chapters, and section numbers with letters.
"""
from __future__ import annotations

import re
import time

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "ndlegis.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
BASE = f"https://{HOST}"
MAX_BYTES = 5 * 2**20
_TTL = 3600.0

NOTE = ("North Dakota Century Code from the North Dakota Legislative Branch website (ndlegis.gov); the publisher is "
        "the North Dakota Legislative Council, whose copyright line the site's pages show (\"Copyright (c) "
        "<year> North Dakota Legislative Council\"). The site's disclaimer (https://ndlegis.gov/disclaimer) says: "
        "\"We do not warrant the accuracy, reliability, or timeliness of any information available from this site\". "
        "The site does not say whether this text is official; the publisher is the North Dakota Legislative Council. "
        "The PDF states no edition date. The site states no reuse terms for the text.")

SOURCE = Source(
    "North Dakota Century Code (North Dakota Legislative Branch website)", f"{BASE}/cencode/", covers=("legislation",),
    licence="Not stated: the site gives no reuse terms, and its pages carry the line \"Copyright (c) <year> North "
            "Dakota Legislative Council\". Its disclaimer says it does not warrant the accuracy, reliability or "
            "timeliness of the information and does not say whether the text is official",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt has no Crawl-delay; the project default spacing is used, no 429 seen in the "
               "9 requests of the 2026-12 check",
    terms_url=f"{BASE}/disclaimer",
    warning="The North Dakota Legislative Branch website says it does not warrant the accuracy, reliability or "
            "timeliness of its information and does not say whether the Century Code text is official; the publisher "
            "is the North Dakota Legislative Council, whose copyright line the pages carry. The PDF states no "
            "edition date and the site gives no reuse terms. This source has no word search.",
    official=True)

_N = r"\d+(?:\.\d+)?"
_TITLE = re.compile(_N)
_CHAPTER = re.compile(rf"({_N})-({_N})")
_SECTION = re.compile(rf"({_N})-({_N})-({_N})")
_HEADING = re.compile(rf"^({_N}-{_N}-{_N})\.(?:\s+(.*))?$")
_PAGE = re.compile(r"^Page No\. \d+$")
_HREF = re.compile(r"^t\d+(?:-\d+)?c\d+(?:-\d+)?\.pdf$")
_CACHE: dict[str, tuple[float, object]] = {}


# --------------------------------------------------------------------------- inputs
def _chapter(id_: str) -> str:
    s = _http.clean(id_)
    s = re.sub(r"(?i)^(?:chapter|ch\.?)\s*", "", s)
    if not _CHAPTER.fullmatch(s):
        raise BadRequest(f"A North Dakota Century Code law id is a chapter such as 12.1-16 or 12.1-19.1, or a title "
                         f"such as 12.1 for the list of its chapters (got {id_!r}).")
    return s


def _section(label: str) -> str:
    s = _http.clean(label)
    s = re.sub(r"(?i)^(north\s+dakota\s+century\s+code|n\.?\s?d\.?\s+cent\.?\s+code|n\.?d\.?c\.?c\.?)\s+", "", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip()
    s = re.sub(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$", "", s)
    if _SECTION.fullmatch(s):
        return s
    if _CHAPTER.fullmatch(s):
        raise BadRequest(f"'{s}' is a chapter, not a section. A provision is a section number such as {s}-01; for "
                         f"the list of the chapter's sections use get_legislation_toc with the id {s}.")
    raise BadRequest(f"A North Dakota Century Code provision is a section number such as 12.1-16-01 or 12.1-32-09.1 "
                     f"(got {label!r}). Other shapes were not seen on the site and are not guessed.")


def _key(num: str) -> tuple:
    return tuple(tuple(int(x) for x in part.split(".")) for part in num.split("-"))


# --------------------------------------------------------------------------- fetching
async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The North Dakota Legislative Branch site could not be reached for {what} "
                          f"({type(e).__name__}); try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: the North Dakota Legislative Branch site says it could not be found (HTTP 404). "
                       f"Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The North Dakota Legislative Branch site failed for {what} (HTTP {r.status_code})",
                          r.status_code)
    return r


async def _title_page(title: str) -> tuple[str, list[tuple[str, str, str]]]:
    """(url, [(chapter, pdf file name, chapter name)]) from the title page, kept for an hour."""
    url = f"{BASE}/cencode/t{title.replace('.', '-')}.html"
    hit = _CACHE.get(url)
    if hit and time.monotonic() - hit[0] < _TTL:
        return url, hit[1]
    r = await _get(url, f"title {title}")
    try:
        doc = lhtml.fromstring(r.text)
    except Exception:
        doc = None
    rows: list[tuple[str, str, str]] = []
    if doc is not None and f"Title {title}" in _http.text(doc):
        for tr in doc.xpath("//tr[td]"):
            tds = tr.xpath("./td")
            a = tds[0].xpath(".//a")
            if len(tds) < 3 or not a:
                continue
            ch, href = _http.clean(_http.text(a[0])), a[0].get("href") or ""
            if _CHAPTER.fullmatch(ch) and ch.split("-")[0] == title:
                if not _HREF.fullmatch(href):
                    raise SourceError(f"The North Dakota Legislative Branch page for title {title} has a link for "
                                      f"chapter {ch} in a shape this adapter does not know ({href}); nothing is "
                                      f"returned. Open {url}", r.status_code)
                rows.append((ch, href, _http.clean(_http.text(tds[2]))))
    if not rows:
        raise SourceError(f"The North Dakota Legislative Branch page for title {title} has no chapter list in a layout "
                          f"this adapter knows; nothing is returned. Open {url}", r.status_code)
    _CACHE[url] = (time.monotonic(), rows)
    return url, rows


async def _chapter_pdf(ch: str):
    """(pdf url, response, chapter name from the title page)."""
    _, rows = await _title_page(ch.split("-")[0])
    for c, href, name in rows:
        if c == ch:
            url = f"{BASE}/cencode/{href}"
            return url, await _get(url, f"chapter {ch}"), name
    raise NotFound(f"Chapter {ch} is not in the list of chapters of title {ch.split('-')[0]} on the North Dakota "
                   f"Legislative Branch site. Use get_legislation_toc with id {ch.split('-')[0]} for the list.")


# --------------------------------------------------------------------------- the PDF text
def _parse(text: str, ch: str) -> tuple[str, list[tuple[str, str, list[str]]]]:
    """(chapter name from the PDF, [(section number, caption, body lines)]) in PDF order."""
    lines = [ln for ln in text.splitlines() if ln.strip() and not _PAGE.match(ln.strip())]
    if not lines or lines[0].strip() != f"CHAPTER {ch}":
        raise ValueError("chapter line")
    secs: list[tuple[str, str, list[str]]] = []
    name: list[str] = []
    wrapped_ids: set[str] = set()
    i = 1
    while i < len(lines):
        ln = lines[i].strip()
        m = _HEADING.match(ln)
        if m and m[1].startswith(ch + "-"):
            # The text has no marker that tells a heading from a body line that starts with a section number, so
            # any doubt fails the whole chapter instead of guessing: an id that is not higher than the previous
            # one (dual-version sections, out-of-order lines), or a line before it that does not end a sentence.
            if secs and _key(m[1]) <= _key(secs[-1][0]):
                raise ValueError("order")
            if secs and not lines[i - 1].rstrip().endswith((".", ";", ":", ")")):
                raise ValueError("unmarked heading")
            cap, i = (m[2] or "").strip(), i + 1
            wrapped = False
            for _ in range(3):
                if cap.endswith(".") or i >= len(lines) or _HEADING.match(lines[i].strip()):
                    break
                cap, i, wrapped = f"{cap} {lines[i].strip()}".strip(), i + 1, True
            if not cap.endswith("."):
                raise ValueError("caption")
            secs.append((m[1], cap, []))
            if wrapped:
                wrapped_ids.add(m[1])
            continue
        (secs[-1][2] if secs else name).append(ln)
        i += 1
    if not secs:
        raise ValueError("no sections")
    if any(not body and n in wrapped_ids for n, _, body in secs):
        raise ValueError("caption took the body")      # a caption with no full stop may have swallowed the text
    return " ".join(name), secs


def _read(r, url: str, ch: str):
    odd = SourceError(f"The North Dakota Legislative Branch PDF for chapter {ch} is not in a layout this adapter "
                      f"knows (or has no text layer); nothing is returned. Open {url}", r.status_code)
    if not r.content.startswith(b"%PDF"):
        raise odd
    try:
        return _parse(_http.pdf_text(r.content), ch)
    except Exception:
        raise odd from None


def _note(r=None, extra: str = "") -> str:
    lm = r.headers.get("last-modified") if r is not None else None
    return ((extra + " " if extra else "") + NOTE +
            (f" The site's Last-Modified header for the PDF reads {lm}; that is the file's date, not an edition date."
             if lm else ""))


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ch = _chapter(id)
    num = _section(provision)
    if "-".join(num.split("-")[:2]) != ch:
        other = "-".join(num.split("-")[:2])
        raise BadRequest(f"Section {num} is in chapter {other}, not chapter {ch}. Use id {other} for it, or a "
                         f"section of chapter {ch}.")
    url, r, _ = await _chapter_pdf(ch)
    chname, secs = _read(r, url, ch)
    for n, cap, body in secs:
        if n == num:
            break
    else:
        raise NotFound(f"Section {num} is not in chapter {ch} of the North Dakota Century Code as the site shows it. "
                       f"Use get_legislation_toc with id {ch} for the list of its sections.")
    how = ""
    sub = re.search(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}\s*$", provision)
    if sub:
        how = (f"The whole section {num} is returned; the subsection asked for, {sub[0].strip()}, was not isolated. ")
    text = f"**{num} {cap}**" + ("\n\n" + "\n".join(body) if body else "")
    return Provision(law_id=ch, law_title=f"North Dakota Century Code chapter {ch}" + (f" - {chname}" if chname else ""),
                     provision=num, text=text, url=url, as_of="",
                     note=_note(r, how + "The lines follow the PDF's own line breaks. A section whose text is only "
                                "\"Repealed\" or similar is shown as the site has it."))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    s = _http.clean(id)
    s = re.sub(r"(?i)^(?:title|tit\.?)\s*", "", s)
    if _TITLE.fullmatch(s):
        url, rows = await _title_page(s)
        return Toc(id=s, title=f"North Dakota Century Code, Title {s}", url=url,
                   entries=[TocEntry(f"{c} {n}".strip(), 0, "") for c, _, n in rows],
                   note=_note(None, "Chapters of the title as the site lists them; use a chapter number as the "
                              "law id to list its sections. A chapter marked [Repealed] is listed as the site "
                              "shows it."))
    ch = _chapter(id)
    url, r, _ = await _chapter_pdf(ch)
    chname, secs = _read(r, url, ch)
    return Toc(id=ch, title=f"North Dakota Century Code, Chapter {ch}" + (f" - {chname}" if chname else ""), url=url,
               entries=[TocEntry(f"{n} {c}", 0, n) for n, c, _ in secs], note=_note(r))
