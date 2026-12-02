"""Iowa Code, live from the Iowa Legislature's website (www.legis.iowa.gov).

Checked 2026-12-02 (14 requests to www.legis.iowa.gov; the saved pages and PDFs are the evidence):
  * robots.txt (https://www.legis.iowa.gov/robots.txt): "User-agent: *" with Disallow: /chambers/ and a Sitemap line.
    No Crawl-delay, nothing about AI. /law/ and /docs/code/ are not disallowed.
  * Terms: https://www.legis.iowa.gov/law/disclaimer says all information is provided "as is", points to "the official
    version of the information in print, DVD, or Internet publications" for anything that may affect legal rights, and
    says the site "contains official editions of legal publications produced as copies in a PDF format" and also
    "unofficial editions" in PDF and other formats. Its restrictions (prior written authorisation) are only for
    pictures and videos. The page https://www.legis.iowa.gov/law/officialAndUnofficialEditions lists the Iowa Code
    from the 2014 edition as an official electronic publication and says a version is not official unless the
    Legislative Services Agency designated it so. No page states reuse terms for the text, nothing speaks to
    automated access, commercial use or AI use: licence not stated, commercial_use and ai_use stay None.
  * Pages (GET, no key):
      default edition   /law/iowaCode                                     heading "Iowa Code - 2026" (the year read here)
      chapters of a title /law/iowaCode/chapters?title=I&year=2026       (not used: the title of a chapter is not known)
      sections of a chapter /law/iowaCode/sections?codeChapter=1&year=2026  heading div "Chapter 1 - <NAME>", then a
          table#iacList whose rows read "§1.1 - State boundaries." with a link /docs/code/2026/1.1.pdf
      one section       /docs/code/2026/<section>.pdf   (a PDF; there is no HTML view of a single section)
    A section that does not exist answers HTTP 404 with an HTML page ("could not be found"). A chapter that is
    reserved is listed as "Chapter 6 - RESERVED"; its PDF is 200 with only the words "CHAPTER 6 RESERVED".
  * Reading the PDF: _http.pdf_text returns one word per line, with some words split ("S O VEREIGNTY", "ST A TE", "W ed").
    Lines are joined with spaces. Each page has a running header "<page> <CHAPTER NAME>, §<section>" and a footer
    "<weekday> <date> <time> <year> Iowa Code <edition>, Section <section> (n, n)"; both are cut, and the footer's
    section number must be the one asked for. The history is a bracket "[C51, §1; R60, §1; ...]" followed by notes
    ("2009 Acts, ch 41, §1", "Referred to in §1.2"); the bracket and what follows it are left out.
  * Not seen, so not guessed: how a repealed single section looks (it is probably a 404 like any missing number), how a
    section that runs over several pages looks (each page is expected to carry the same header and footer), and the
    answer for a chapter number that does not exist in the chapter listing. The site's search was not tested and is
    not used, so this module has no search.
"""
from __future__ import annotations

import re
import time

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "www.legis.iowa.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
BASE = f"https://{HOST}"
MAX_BYTES = 5 * 2**20
_YEAR_TTL = 3600.0

OFFICIAL_NOTE = ("The Iowa Legislature's website says it contains official editions of legal publications as PDF "
                 "copies and also unofficial editions (https://www.legis.iowa.gov/law/disclaimer). Its page "
                 "https://www.legis.iowa.gov/law/officialAndUnofficialEditions says an electronic or print version of an "
                 "edition designated as official by the Legislative Services Agency is the official and authoritative "
                 "version, and that a version not so designated is not official. Check that page and the print edition "
                 "for the official version.")

SOURCE = Source(
    "Iowa Code (Iowa Legislature website)", f"{BASE}/law/iowaCode", covers=("legislation",),
    licence="Not stated: the site gives no reuse terms for the text. Its disclaimer says the information is provided "
            "\"as is\", names the print, DVD or Internet publications that are official, and puts its only use "
            "restrictions on pictures and videos",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt has no Crawl-delay; the project default spacing is used, no 429 seen in the "
               "14 requests of the 2026-12 check",
    terms_url=f"{BASE}/law/disclaimer",
    warning="The Iowa Legislature's website says it holds official PDF editions of the Iowa Code and also unofficial "
            "editions; check the PDF or the print edition for the official version. The site gives no reuse terms. "
            "This source has no word search.",
    official=True)

_CH = r"[0-9]{1,3}[A-Z]{0,2}"
_CHAPTER = re.compile(_CH)
_SECTION = re.compile(rf"({_CH})\.([0-9]{{1,5}}[A-Z]{{0,2}})")
_YEAR_H2 = re.compile(r"Iowa Code\s*-\s*(\d{4})")
_FOOTER = re.compile(r"\s*[A-Z] ?[a-z]{2}\s+[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}\s+\d{4}\s+Iowa Code\s+(\d{4}),\s+"
                     r"Section\s+(\S+)\s+\(\d+,\s*\d+\)\s*$")
_HEADER = re.compile(r"^\d+\s+[^§]{1,250}?§\s?(\S+)\s+")
_HISTORY = re.compile(r"\[\s*(?:[A-Z]{1,3}\s?\d{1,4}\b|\d{4}\s+Acts)")
_ABBR = {"dept.", "inc.", "co.", "no.", "st.", "u.s.", "etc.", "vs.", "mr.", "mrs.", "ms.", "dr."}
_GONE = re.compile(r"repeal|reserved|strick|renumber|transferred", re.I)
_CACHE: dict[str, tuple[float, str]] = {}


# --------------------------------------------------------------------------- inputs
def _chapter(id_: str) -> str:
    s = _http.clean(id_).upper()
    s = re.sub(r"^(?:CHAPTER|CH\.?)\s*", "", s)
    if not _CHAPTER.fullmatch(s):
        raise BadRequest(f"An Iowa Code law id is a chapter number such as 1, 714 or 2A (got {id_!r}).")
    return s


def _section(label: str) -> str:
    s = _http.clean(label)
    s = re.sub(r"(?i)^(iowa\s+code|i\.?c\.?a\.?)\s+", "", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip()
    s = re.sub(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$", "", s).upper()
    if _SECTION.fullmatch(s):
        return s
    if _CHAPTER.fullmatch(s):
        raise BadRequest(f"'{s}' is a chapter, not a section. A provision is a section number such as {s}.1; for the "
                         f"list of the chapter's sections use get_legislation_toc with the id {s}.")
    raise BadRequest(f"An Iowa Code provision is a section number such as 1.1, 714.16 or 2.12B (got {label!r}). "
                     "Other shapes were not seen on the site and are not guessed.")


# --------------------------------------------------------------------------- fetching
async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Iowa Legislature's site could not be reached for {what} ({type(e).__name__}); "
                          "try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: the Iowa Legislature's site says it could not be found (HTTP 404). Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Iowa Legislature's site failed for {what} (HTTP {r.status_code})", r.status_code)
    return r


def _html(r, what: str, url: str):
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The Iowa Legislature's page for {what} could not be read (empty or not a web page); "
                          f"open {url}", r.status_code) from None


async def _year() -> str:
    """The edition the site shows now, from its Iowa Code index page (kept for an hour)."""
    hit = _CACHE.get("year")
    if hit and time.monotonic() - hit[0] < _YEAR_TTL:
        return hit[1]
    url = f"{BASE}/law/iowaCode"
    r = await _get(url, "the Iowa Code edition")
    m = _YEAR_H2.search(_http.text(_html(r, "the Iowa Code edition", url)))
    if not m:
        raise SourceError(f"The Iowa Legislature's Iowa Code page does not show which edition it holds; open {url}",
                          r.status_code)
    _CACHE["year"] = (time.monotonic(), m[1])
    return m[1]


def _note(year: str, extra: str = "") -> str:
    return ((extra + " " if extra else "") + f"Iowa Code, {year} edition, from the Iowa Legislature website "
            f"(www.legis.iowa.gov); the page gives no later date. " + OFFICIAL_NOTE +
            " The site states no reuse terms for the text.")


# --------------------------------------------------------------------------- the PDF text
def _page_text(page: str, num: str, first: bool) -> tuple[str, str]:
    """(words of one page without running header and footer, edition year from its footer)."""
    s = " ".join(page.split())
    f = _FOOTER.search(s)
    if not f or f[2] != num:
        raise ValueError("footer")
    s = s[:f.start()]
    h = _HEADER.match(s)
    if not h or (first and h[1] != num):
        raise ValueError("header")
    return s[h.end():], f[1]


def _split_heading(text: str, num: str) -> tuple[str, str]:
    if not text.startswith(num + " "):
        raise ValueError("number")
    toks = text[len(num) + 1:].split(" ")
    for i, t in enumerate(toks):
        if t.endswith(".") and t.lower() not in _ABBR and not re.fullmatch(r"(?:[A-Za-z]\.)+", t):
            return " ".join(toks[:i + 1]), " ".join(toks[i + 1:])
    raise ValueError("caption")


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ch = _chapter(id)
    num = _section(provision)
    if num.split(".")[0] != ch:
        raise BadRequest(f"Section {num} is in chapter {num.split('.')[0]}, not chapter {ch}. "
                         f"Use id {num.split('.')[0]} for it, or a section of chapter {ch}.")
    year = await _year()
    url = f"{BASE}/docs/code/{year}/{num}.pdf"
    r = await _get(url, f"section {num}")
    odd = SourceError(f"The Iowa Legislature's PDF for section {num} is not in a layout this adapter knows (or has no "
                      f"text layer); nothing is returned. Open {url}", r.status_code)
    if not r.content.startswith(b"%PDF"):
        raise odd
    try:
        pages = [p for p in _http.pdf_text(r.content).split("\n\n") if p.strip()]
        if not pages:
            raise ValueError("empty")
        parts, years = [], set()
        for i, p in enumerate(pages):
            body, y = _page_text(p, num, i == 0)
            parts.append(body)
            years.add(y)
        text = " ".join(parts)
        if len(years) != 1:
            raise ValueError("edition")
        hits = list(_HISTORY.finditer(text))
        if hits:
            text = text[:hits[-1].start()].rstrip()
            cut = "The history bracket and the notes after it (later Acts, cross-references) are left out. "
        else:
            cut = ("The history was not found in the PDF text, so the text is kept as read and may end with the "
                   "history or notes. ")
        caption, body = _split_heading(text, num)
    except Exception:
        raise odd from None
    if not body.strip():
        if not _GONE.search(caption):
            raise odd
        how = "The heading says the section is no longer in force; only the heading is shown. "
    else:
        how = ""
    sub = re.search(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}\s*$", provision)
    if sub:
        how += (f"The whole section {num} is returned; the subsection asked for ({sub[0].strip()}) was not "
                "isolated. ")
    return Provision(law_id=ch, law_title=f"Iowa Code chapter {ch}", provision=num,
                     text=f"**{num} {caption}**" + (f"\n\n{body}" if body.strip() else ""), url=url, as_of="",
                     note=_note(years.pop(), how + cut + "The text is read from the PDF as one run of words: "
                                "paragraph breaks and indents are not kept, so read the numbering inside the text. Some words may show "
                                "a stray space after a capital letter (for example 'W hen') because the PDF text layer "
                                "splits them; the text is not repaired."))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    ch = _chapter(id)
    year = await _year()
    url = f"{BASE}/law/iowaCode/sections?codeChapter={ch}&year={year}"
    r = await _get(url, f"chapter {ch}")
    doc = _html(r, f"chapter {ch}", url)
    heads = [_http.clean(h) for h in doc.xpath("//section//div[starts-with(normalize-space(text()[1]), 'Chapter ')]"
                                               "/text()[1]")]
    m = re.fullmatch(rf"Chapter {re.escape(ch)} - (.+)", heads[0]) if heads else None
    if not m:
        raise SourceError(f"The Iowa Legislature's page for chapter {ch} showed {heads[0] if heads else 'no chapter heading'} "
                          f"instead; nothing is returned. Open {url}", r.status_code)
    name = m[1].strip()
    entries: list[TocEntry] = []
    bare = 0
    for tr in doc.xpath("//table[@id='iacList']//tbody/tr"):
        cells = tr.xpath("./td")
        if not cells:
            continue
        label = _http.clean(_http.text(cells[0]))
        rm = re.fullmatch(r"§\s*(\S+)(?:\s+-\s+(.*))?", label)
        links = cells[1].xpath(".//a/@href") if len(cells) > 1 else []
        if not rm or links != [f"/docs/code/{year}/{rm[1]}.pdf"] or rm[1].split(".")[0] != ch:
            raise SourceError(f"The Iowa Legislature's page for chapter {ch} held a row ({label or '?'}) that does not "
                              f"match its link; nothing is returned. Open {url}", r.status_code)
        bare += not rm[2]
        entries.append(TocEntry(f"{rm[1]} {rm[2]}" if rm[2] else rm[1], 0, rm[1]))
    if not entries:
        if name.upper() != "RESERVED":
            raise SourceError(f"The Iowa Legislature's page for chapter {ch} has no table of sections in a layout this "
                              f"adapter knows; open {url}", r.status_code)
        entries.append(TocEntry(f"Chapter {ch} - RESERVED", 0, ""))
    return Toc(id=ch, title=f"Iowa Code, Chapter {ch} - {name}", url=url, entries=entries,
               note=_note(year, "A chapter marked RESERVED holds no sections." +
                          (" Some rows have no caption on the site; they show the section number only." if bare else "")))
