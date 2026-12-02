"""Utah Code, live from the Utah Legislature's code pages (le.utah.gov/xcode).

Checked 2026-12-02 (17 requests to le.utah.gov in two sessions; the saved pages are the only evidence used here):
  * robots.txt (https://le.utah.gov/robots.txt) gives every agent "Crawl-delay: 10" and disallows only /templates/,
    /includes/, /lfa/cobi/t3$t/, /lfa/dashboard_dev/, /lfa/devTest/, /DynaBill/svotes.jsp, /av/floorArchive.jsp,
    /av/committeeArchive.jsp and /av/redirect.jsp. /xcode/ is not disallowed. The 10 s delay is kept
    (MIN_INTERVAL below); a lookup costs 2 requests (a shell page and a content file), so it takes about 10 s.
  * Terms of Use, https://le.utah.gov/documents/disclaimer.htm (linked as "Terms of Use" in every page footer), part 2:
    "anyone may view, copy, or distribute information found on a legislative web site for personal use without
    owing an obligation to the Legislature. A person or entity may not use any part of the information on a legislative
    web site for commercial purposes or publish the information for commercial gain without proper attribution of
    source. The Legislature reserves the right to make changes to a legislative web site at any time, to elect to
    charge a fee for accessing or using information from legislative web sites, or to suspend or discontinue making
    information available." Part 4: "The Legislature makes no warranty that information on a legislative web site is
    free from copyright claims or other restrictions or limitations on free use or display." The page has no ban on
    bots, automated access, scraping or AI use. So commercial use is allowed with attribution; every answer here names
    the Utah Legislature as the source for that reason.
  * Official status: https://le.utah.gov/xcode/code.html loads /xcode/js/code.js, which writes into that page: "The
    Office of Legislative Research and General Counsel is the official publisher of the Utah Code. The code
    provisions available above constitute the current and official electronic record of the Utah Code. Other,
    unofficial, publications of the Utah Code, including annotated versions, are produced by third parties." (The
    sentence is in the script, not in the static HTML of code.html, so it shows in a browser only.) The same script
    adds to every code page: "Disclaimer: Printing should be done from the PDF version of this document and not
    straight from the browser as such may not display correctly."
  * Shape. A page such as https://le.utah.gov/xcode/Title78B/Chapter6/78B-6-S201.html is a SHELL: its <div id="viewbox">
    is empty and the browser fills it from a second, versioned file named in the shell's own script:
        var versionArr = [ ['C78B-6-S201_1800010118000101.html','Current Version','C78B-6-S201_1800010118000101'] ];
        var versionDefault="C78B-6-S201_1800010118000101";
    The text is in https://le.utah.gov/xcode/Title78B/Chapter6/C78B-6-S201_1800010118000101.html (<div id="secdiv">:
    a bold number, a bold heading, then the lines of the section, then its history). This module reads versionArr
    and versionDefault from the shell and then that file; it never builds the version token itself. A section needs no
    part page (shell + content file only). Same for a chapter (Title78B/Chapter6/78B-6.html, content
    C78B-6_<token>.html), a part (78B-6-P2.html, C78B-6-P2_<token>.html) and a title (Title78B/78B.html,
    C78B_<token>.html); their <table id="childtbl"> lists the next level with relative links.
  * A MISSING section: HTTP 200 with a shell whose versionArr is empty (78B-6-S101: chapter 6 has no part 1). A
    wrong chapter folder (Chapter99) or wrong title folder (Title99Z) is HTTP 404 with IIS's "404 - File or directory
    not found." page. Both are NotFound here. A shell whose versionArr is not found at all, a content file without
    <div id="secdiv">, or a number that differs from the one asked for is a SourceError.
  * Letters: the title listing links chapter 3a as Title78B/Chapter3A/78B-3a.html?v=... (folder upper case, file name
    lower case) and part 8a as 78B-6-P8a.html. Section shells of such chapters are built the same way; only chapter 6
    of title 78B was read as a section, so a 404 for a lettered chapter is reported as "not found; check the page".
  * Not seen: a repealed or reserved section (none of the part or chapter listings read shows one; the generic handling
    quotes the page's own heading if it says Repealed or Reserved), a section with more than one version (the module
    reads versionDefault and says which other versions the shell lists), the list of titles (code.html's own content
    file was not read, so no list of titles is offered).
  * Currency: the shell labels a version "Current Version" or "Effective to <date>"; there is no "last updated" date, so
    as_of stays empty. A page may carry "Affected by <section> on <date>" above the text (a later amendment); the note
    repeats it.
  * Search: /solrsearch.jsp is linked from the pages, robots.txt allows it, but it was not probed (request budget), so
    search_legislation is left out. get_legislation_text is left out too (a whole chapter is many files).

Ids: a title "78B" or a chapter "78B-6" (get_legislation_toc also takes a part "78B-6-2"; a title lists its chapters,
a chapter its parts, a part its sections). A provision is a section such as "78B-6-201" (a leading section sign,
"Section" or "Utah Code" are accepted) and must lie inside the title or chapter id.
"""
from __future__ import annotations

import re
import time

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "le.utah.gov"
MIN_INTERVAL = {HOST: 10.0}      # robots.txt: "Crawl-delay: 10" for every agent
BASE = f"https://{HOST}/xcode/"
MAX_BYTES = 2 * 2**20
CACHE_SECONDS = 3600

TERMS_URL = f"https://{HOST}/documents/disclaimer.htm"
TERMS_QUOTE = ("A person or entity may not use any part of the information on a legislative web site for commercial "
               "purposes or publish the information for commercial gain without proper attribution of source. The "
               "Legislature reserves the right to make changes to a legislative web site at any time, to elect to "
               "charge a fee for accessing or using information from legislative web sites, or to suspend or "
               "discontinue making information available.")
COPYRIGHT_QUOTE = ("The Legislature makes no warranty that information on a legislative web site is free from "
                   "copyright claims or other restrictions or limitations on free use or display.")
OFFICIAL_QUOTE = ("The Office of Legislative Research and General Counsel is the official publisher of the Utah Code. "
                  "The code provisions available above constitute the current and official electronic record of the "
                  "Utah Code.")
ATTRIBUTION = "Source: Utah Code, Office of Legislative Research and General Counsel, Utah Legislature (le.utah.gov)."

SOURCE = Source(
    "Utah Code (Utah Legislature, Office of Legislative Research and General Counsel)", f"{BASE}code.html",
    covers=("legislation",),
    licence="Utah Legislature Terms of Use: anyone may view, copy or distribute the information for personal use; "
            f"\"{TERMS_QUOTE}\" Also: \"{COPYRIGHT_QUOTE}\" Commercial use or publication for commercial gain needs "
            "proper attribution of the source (the Utah Legislature); a fee may be charged in future.",
    commercial_use=True, ai_use=None, auth="none",
    rate_limit="robots.txt Crawl-delay: 10 for all agents; 10 s between requests here; no 429 seen in 17 requests (2026-12)",
    terms_url=TERMS_URL,
    warning=f"{ATTRIBUTION} The Utah Legislature's site calls its code pages \"the current and official electronic "
            f"record of the Utah Code\" ({BASE}code.html). Terms: \"{TERMS_QUOTE}\" \"{COPYRIGHT_QUOTE}\" ({TERMS_URL})",
    official=True)

_TITLE = r"[0-9]{1,3}[A-Za-z]?"
_CHAP = r"[0-9]{1,3}[A-Za-z]?"
_NUM = r"[0-9]{1,5}(?:\.[0-9]{1,3})?"
_ID = re.compile(rf"({_TITLE})(?:-({_CHAP})(?:-({_CHAP}))?)?")
_SECTION = re.compile(rf"({_TITLE})-({_CHAP})-({_NUM})")
_ARR = re.compile(r"var\s+versionArr\s*=\s*\[(.*?)\]\s*;", re.S)
_ROW = re.compile(r"\[\s*'([^']*)'\s*,\s*'([^']*)'\s*,\s*'([^']*)'\s*\]")
_DEFAULT = re.compile(r"var\s+versionDefault\s*=\s*\"([^\"]*)\"")

_CACHE: dict[str, tuple[float, str]] = {}


# --------------------------------------------------------------------------- inputs
def _id(id_: str) -> tuple[str, ...]:
    m = _ID.fullmatch((id_ or "").strip())
    if not m:
        raise BadRequest("A Utah Code id is a title such as 78B, a chapter such as 78B-6, or (for the table of "
                         f"contents) a part such as 78B-6-2; got {id_!r}.")
    t, c, p = m.groups()
    return tuple(x for x in (t.upper(), c.lower() if c else None, p.lower() if p else None) if x is not None)


def _section(label: str) -> tuple[str, str, str]:
    s = _http.clean(label)
    s = re.sub(r"(?i)^(utah\s+code\s+)?(section\s+|sec\.?\s*|§+\s*)?", "", s).strip()
    m = _SECTION.fullmatch(s)
    if not m:
        raise BadRequest("A Utah Code provision is a section number such as 78B-6-201 or 76-5-102 "
                         f"(title, chapter, section); got {label!r}.")
    return m[1].upper(), m[2].lower(), m[3]


def _folder(t: str, c: str) -> str:
    return f"{BASE}Title{t}/Chapter{c.upper()}/"


def _shell_url(ident: tuple[str, ...], section: str = "") -> tuple[str, str]:
    """(shell URL, stem) of a title, chapter, part or section; the stem names the content file (C<stem>_<token>.html)."""
    t = ident[0]
    if section:
        stem = f"{t}-{ident[1]}-S{section}"
        return f"{_folder(t, ident[1])}{stem}.html", stem
    if len(ident) == 1:
        return f"{BASE}Title{t}/{t}.html", t
    if len(ident) == 2:
        stem = f"{t}-{ident[1]}"
        return f"{_folder(t, ident[1])}{stem}.html", stem
    stem = f"{t}-{ident[1]}-P{ident[2]}"
    return f"{_folder(t, ident[1])}{stem}.html", stem


# --------------------------------------------------------------------------- fetching
async def _fetch(url: str, what: str) -> str:
    """Body text of a 200; NotFound for a 404; SourceError for anything else."""
    hit = _CACHE.get(url)
    now = time.monotonic()
    if hit and now - hit[0] < CACHE_SECONDS:
        return hit[1]
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Utah Legislature's site could not be reached for {what} ({type(e).__name__}); "
                          "try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: not found on the Utah Legislature's site (HTTP 404). Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Utah Legislature's site failed for {what} (HTTP {r.status_code}); nothing is "
                          f"returned. Open {url}", r.status_code)
    _CACHE[url] = (now, r.text)
    return r.text


async def _page(ident: tuple[str, ...], what: str, section: str = ""):
    """(content document, shell URL, content URL, other version labels) of a title, chapter, part or section.

    Reads versionArr from the shell, picks versionDefault, then fetches that content file. Empty versionArr: NotFound."""
    shell, stem = _shell_url(ident, section)
    body = await _fetch(shell, what)
    m = _ARR.search(body)
    if not m:
        raise SourceError(f"The Utah Legislature's page for {what} has no versionArr in the shape this adapter "
                          f"reads; nothing is returned. Open {shell}", 200)
    rows = _ROW.findall(m[1])
    if not rows:
        if m[1].strip():
            raise SourceError(f"The Utah Legislature's page for {what} lists versions in a shape this adapter does "
                              f"not read; nothing is returned. Open {shell}", 200)
        raise NotFound(f"{what}: the Utah Legislature's site has no such page content (its page lists no version). "
                       f"Check {shell}")
    d = _DEFAULT.search(body)
    default = d[1] if d else ""
    chosen = next((r for r in rows if r[2] == default), None)
    if chosen is None:
        raise SourceError(f"The Utah Legislature's page for {what} lists {len(rows)} version(s) but none is its "
                          f"default; nothing is returned. Open {shell}", 200)
    file_ = chosen[0]
    if not re.fullmatch(rf"C{re.escape(stem)}_[0-9]{{16}}\.html", file_):
        raise SourceError(f"The Utah Legislature's page for {what} points to a file ({file_!r}) that is not this "
                          f"page's own; nothing is returned. Open {shell}", 200)
    url = shell.rsplit("/", 1)[0] + "/" + file_
    text = await _fetch(url, what)
    try:
        doc = lhtml.fromstring(text)
    except Exception:
        raise SourceError(f"The Utah Legislature's file for {what} could not be read; open {url}", 200) from None
    if not doc.xpath("//div[@id='content']"):
        raise SourceError(f"The Utah Legislature's file for {what} has no content block; open {url}", 200)
    others = [f"{r[1]} ({r[2]})" for r in rows if r[2] != default]
    return doc, shell, url, others


def _heading(doc) -> str:
    el = doc.xpath("//div[@id='content']/h3[contains(@class,'heading')]")
    return _http.clean(_http.text(el[0])) if el else ""


def _names(doc) -> list[str]:
    """'Title 78B Judicial Code', 'Chapter 6 Particular Proceedings', ... from the page's parent table."""
    out = []
    for tr in doc.xpath("//table[@id='parenttbl']/tr | //table[@id='parenttbl']/tbody/tr"):
        tds = tr.xpath("./td")
        if len(tds) == 2:
            out.append(_http.clean(f"{_http.text(tds[0])} {_http.text(tds[1])}"))
    return out[1:]      # the first row is "Index | Utah Code"


def _affected(doc) -> str:
    el = doc.xpath("//div[@id='content']/b/i")
    t = _http.clean(_http.text(el[0])) if el else ""
    return t if t.startswith("Affected by") else ""


def _note(doc, others: list[str], extra: str = "") -> str:
    parts = [ATTRIBUTION, extra.strip()]
    a = _affected(doc)
    if a:
        parts.append(f"The page says: \"{a}\" (the page's own notice; the text below it is what the page shows).")
    if others:
        parts.append("The site lists other versions of this page too (" + "; ".join(others) + "); the default "
                     "(current) one is shown.")
    parts.append("The Utah Legislature's site calls its code pages \"the current and official electronic record of "
                 f"the Utah Code\" ({BASE}code.html). The page gives no edition date.")
    return " ".join(p for p in parts if p)


# --------------------------------------------------------------------------- provision
def _lines(div) -> list[str]:
    for el in div.iter():           # source line breaks and the &nbsp; indents are not line breaks; <br> is
        el.text = re.sub(r"\s+", " ", el.text) if isinstance(el.text, str) else el.text
        el.tail = re.sub(r"\s+", " ", el.tail) if isinstance(el.tail, str) else el.tail
    for br in div.xpath(".//br"):
        br.tail = "\n" + (br.tail or "")
    raw = div.text_content().replace("\xa0", " ")
    return [re.sub(r"[ \t\r\f\v]+", " ", ln).strip() for ln in raw.split("\n") if ln.strip()]


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ident = _id(id)
    t, c, n = _section(provision)
    num = f"{t}-{c}-{n}"
    if len(ident) > 2:
        raise BadRequest(f"A provision is looked up by its title or chapter id; use {t}-{c} for section {num}.")
    if ident[0] != t or (len(ident) == 2 and ident[1] != c):
        raise BadRequest(f"Section {num} is not inside id {id.strip()}. Use the id {t} (or {t}-{c}) for it.")
    doc, shell, url, others = await _page((t, c), f"section {num}", n)
    div = doc.xpath("//div[@id='content']//div[@id='secdiv']")
    if len(div) != 1:
        raise SourceError(f"The Utah Legislature's file for section {num} has no section text block; nothing is "
                          f"returned. Open {url}", 200)
    sd = div[0]
    bolds = [_http.clean(_http.text(b)) for b in sd.xpath("./b")]
    if len(bolds) < 2 or bolds[0].rstrip(".").strip().upper() != num.upper():
        raise SourceError(f"The Utah Legislature's page for section {num} showed {bolds[0] if bolds else 'no number'}"
                          f" instead; nothing is returned. Open {url}", 200)
    lines = _lines(sd)
    head = f"{bolds[0]} {bolds[1]}".strip()
    first = _http.clean(lines[0]) if lines else ""
    if first != head:
        raise SourceError(f"The Utah Legislature's page for section {num} did not start with its number and "
                          f"heading; nothing is returned. Open {url}", 200)
    text = "\n\n".join([f"**{head}**", *lines[1:]])
    flag = re.search(r"\b(repealed|reserved)\b", bolds[1], re.I)
    extra = (f"The page's own heading says \"{bolds[1]}\"; its words are shown. " if flag else "") + (
        "The history lines at the end of the section are the page's own and are kept. ")
    names = _names(doc)
    law_title = ", ".join(["Utah Code", *names[:-1]]) if len(names) > 1 else "Utah Code"
    return Provision(law_id=f"{t}-{c}", law_title=law_title, provision=num, text=text, url=url, as_of="",
                     note=_note(doc, others, extra))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    ident = _id(id)
    ids = "-".join(ident)
    heads = {1: "Title {0}", 2: "Title {0} Chapter {1}", 3: "Title {0} Chapter {1} Part {2}"}
    doc, shell, url, others = await _page(ident, f"Utah Code {ids}")
    want = heads[len(ident)].format(*ident)
    got = _heading(doc)
    if got.lower() != want.lower():
        raise SourceError(f"The Utah Legislature's page for {ids} showed {got or 'no heading'} instead of {want}; "
                          f"nothing is returned. Open {url}", 200)
    entries: list[TocEntry] = []
    for tr in doc.xpath("//table[@id='childtbl']/tr | //table[@id='childtbl']/tbody/tr"):
        tds = tr.xpath("./td")
        a = tds[0].xpath(".//a") if tds else []
        if len(tds) != 2 or not a:
            continue
        label, name = _http.clean(_http.text(a[0])), _http.clean(_http.text(tds[1]))
        m = re.fullmatch(r"(Chapter|Part|Section)\s+(\S+)", label)
        if not m:
            raise SourceError(f"The Utah Legislature's list for {ids} has a row this adapter does not read "
                              f"({label!r}); nothing is returned. Open {url}", 200)
        kind, n = m[1], m[2]
        if kind == "Section":
            entries.append(TocEntry(f"{label} {name}".strip(), 0, f"{ident[0]}-{ident[1]}-{n}"))
        elif kind == "Chapter":
            entries.append(TocEntry(f"{label} {name} [{ident[0]}-{n.lower()}]".strip(), 0, ""))
        else:
            entries.append(TocEntry(f"{label} {name} [{ident[0]}-{ident[1]}-{n.lower()}]".strip(), 0, ""))
    if not entries:
        raise SourceError(f"The Utah Legislature's page {url} listed nothing this adapter knows; open it", 200)
    names = _names(doc)
    what = {1: "Chapters of the title; the id of each chapter is in brackets, use it to list its parts.",
            2: "Parts of the chapter; the id of each part is in brackets, use it to list its sections.",
            3: "Sections of the part; read one with get_legislation_provision."}[len(ident)]
    title = ", ".join(["Utah Code", *names]) if names else f"Utah Code, {want}"
    return Toc(id=ids, title=title, url=url, entries=entries, note=_note(doc, others, what))
