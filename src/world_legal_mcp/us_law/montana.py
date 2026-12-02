"""Montana Code Annotated, live from the Montana Legislature's MCA site (mca.legmt.gov).

Checked 2026-12-01 (14 requests to mca.legmt.gov; the saved pages are the only evidence used here):
  * robots.txt (https://mca.legmt.gov/robots.txt) answers HTTP 404 (the site's generic 404 page): no rules, no
    Crawl-delay. Nothing in the site stops automated reading, but nothing allows it either: no terms of use
    page was found. The only text about reliance is the footer disclaimer of every page, kept in SOURCE.warning:
    "The Internet version of the Montana Code Annotated is provided as a research tool to users of the Code. In
    case of inconsistencies resulting from omissions or other errors, the printed version will prevail."
    No copyright notice or statement on reuse was found, so licence, commercial_use and ai_use stay unknown.
    The default spacing of _http is kept (0.25 s would be too fast for a site with bot protection, so 1 s here).
  * Every page carries an F5 "/TSPD/" script. It never challenged the checking requests. If the site ever does
    (HTTP 403, or a page without the expected content), this module raises SourceError and does not retry.
  * Static pages under https://mca.legmt.gov/bills/mca/ :
      title_NNNN/chapters_index.html                                      the chapters of a title
      title_NNNN/chapter_NNNN/parts_index.html                            the parts of a chapter
      title_NNNN/chapter_NNNN/part_NNNN/sections_index.html               the sections of a part
      title_NNNN/chapter_NNNN/part_NNNN/section_NNNN/TTTT-CCCC-PPPP-SSSS.html   one section
    The folder numbers are ten times the printed number. Only the title folder is computed here (it is the
    first, and a wrong one is a plain 404). Every chapter, part and section page is found by reading the index
    page above it and following the link whose printed number matches; no URL below the title is built by
    arithmetic.
  * A citation 1-13-101 is title 1, chapter 13, part 1, section 101: the part is the section number divided by
    100 (101 is part 1). That rule rests on one citation only (1-13-101, and 1-1-101 to 1-1-110); if a part's
    number differs from it the part is not found in the index and the answer is NotFound, never a wrong text.
  * A section page holds div.section-doc with div.section-content (the text, its first paragraph opens with
    span.citation and the catchline) and, after it, div.history-doc (the history line, left out here).
  * A missing page is HTTP 404 with the site's generic 404 page. A repealed section has a page (HTTP 200) that
    says "Repealed". Numbers listed as "reserved" (one number, or "1-13-106 through 1-13-110 reserved") are
    answered from the index line itself: no page is fetched for them (the pages of reserved numbers were never
    seen).
  * Edition: pages say "Montana Code Annotated 2025" and give no date; as_of stays empty.
  * Search: the site's search is a JavaScript app on archive.legmt.gov; there is no keyless GET search, so
    search_legislation is left out. get_legislation_text is left out too (a whole chapter is many pages).
  * Requests per lookup: a provision costs 4 (title chapters, chapter parts, part sections, the section), 3 if the
    number is reserved; index pages are kept in memory for an hour, so a second section of the same part costs 1.
    A table of contents costs 1 (title), 2 (chapter) or 3 (part). The list of titles is not offered: its page
    was not saved, so its layout is unknown.

Ids: a title "1", a chapter "1-13" or a part "1-13-1" (as the table of contents shows them). A provision is a
section number such as "1-13-101" (a leading section sign and a trailing "MCA" are accepted) and must lie inside
the id.
"""
from __future__ import annotations

import re
import time
from urllib.parse import urljoin

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "mca.legmt.gov"
MIN_INTERVAL = {HOST: 1.0}
BASE = f"https://{HOST}/bills/mca/"
MAX_BYTES = 2 * 2**20
CACHE_SECONDS = 3600

DISCLAIMER = ("The Internet version of the Montana Code Annotated is provided as a research tool to users of the "
              "Code. In case of inconsistencies resulting from omissions or other errors, the printed version will "
              "prevail.")
_PRINT = ("This is the legislature's web text, not the official printed version: the printed version prevails "
          f"(the site's disclaimer: \"{DISCLAIMER}\").")

SOURCE = Source(
    "Montana Code Annotated, web version (Montana Legislature)", f"https://{HOST}/", covers=("legislation",),
    licence="Not stated: no terms of use, copyright notice or statement on reuse was found on the site. Its footer "
            "disclaimer says the Internet version is a research tool and the printed version prevails.",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt is a 404 with no Crawl-delay, 1 s spacing here, no 429 seen in 14 requests (2026-12)",
    terms_url=f"{BASE}help.html",
    warning="Web text of the Montana Code Annotated, not the official printed version, which prevails. The site's "
            f"disclaimer: \"{DISCLAIMER}\"",
    official=True)

_NUM = r"(?:0|[1-9][0-9]{0,2})"
_SECTION = re.compile(rf"({_NUM})-({_NUM})-([1-9][0-9]{{0,4}})")
_ID = re.compile(rf"({_NUM})(?:-({_NUM})(?:-({_NUM}))?)?")
_RESERVED = re.compile(r"(?:through\s+(\S+)\s+)?reserved", re.I)

_CACHE: dict[str, tuple[float, str]] = {}


# --------------------------------------------------------------------------- inputs
def _id(id_: str) -> tuple[int, ...]:
    m = _ID.fullmatch((id_ or "").strip())
    if not m:
        raise BadRequest("A Montana Code id is a title such as 1, a chapter such as 1-13, or a part such as 1-13-1 "
                         f"(as the table of contents shows them); got {id_!r}.")
    return tuple(int(x) for x in m.groups() if x is not None)


def _section(label: str) -> tuple[int, int, int]:
    s = _http.clean(label)
    s = re.sub(r"(?i)^(section|sec\.?|§+)\s*", "", s)
    s = re.sub(r"(?i)\s*MCA\.?$", "", s).strip()
    m = _SECTION.fullmatch(s)
    if not m:
        raise BadRequest("A Montana Code Annotated provision is a section number such as 1-13-101 or 45-5-102 "
                         f"(title, chapter, section); got {label!r}.")
    return int(m[1]), int(m[2]), int(m[3])


def _inside(ident: tuple[int, ...], sec: tuple[int, int, int]) -> bool:
    return ident == sec[:len(ident)] if len(ident) < 3 else ident == (sec[0], sec[1], sec[2] // 100)


# --------------------------------------------------------------------------- fetching
def _blocked(url: str, status) -> SourceError:
    return SourceError(f"The Montana Legislature's site did not give the page and appears to have blocked automated "
                       f"access (it uses bot protection; HTTP {status} or a page without the expected content). "
                       f"Nothing was retried and nothing is returned. Open {url} in a browser.", status)


async def _get(url: str, what: str, marker: str):
    """Parsed page, or NotFound (HTTP 404), or SourceError. `marker` is an xpath that every genuine page has."""
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Montana Legislature's site could not be reached for {what} ({type(e).__name__}); "
                          "try again shortly", "network") from None
    if r.status_code == 403:
        raise _blocked(url, 403)
    if r.status_code == 404:
        raise NotFound(f"{what}: not found on the Montana Legislature's site (HTTP 404)")
    if r.status_code != 200:
        raise SourceError(f"The Montana Legislature's site failed for {what} (HTTP {r.status_code})", r.status_code)
    try:
        doc = lhtml.fromstring(r.text)
    except Exception:
        raise _blocked(url, 200) from None
    if not doc.xpath(marker):
        raise _blocked(url, 200)
    return doc, r.text


async def _index(url: str, what: str, container: str):
    now = time.monotonic()
    hit = _CACHE.get(url)
    if hit and now - hit[0] < CACHE_SECONDS:
        return lhtml.fromstring(hit[1])
    doc, text = await _get(url, what, f"//div[contains(@class,'{container}')]//ul")
    _CACHE[url] = (now, text)
    return doc


def _head(doc, cls: str, pattern: str, expected: int, url: str, what: str) -> str:
    """Heading text of an index page; its number must be the one asked for."""
    el = doc.xpath(f"//*[contains(concat(' ', normalize-space(@class), ' '), ' {cls} ')]")
    h = _http.clean(_http.text(el[0])) if el else ""
    m = re.match(pattern, h, re.I)
    if not m or int(m[1]) != expected:
        raise SourceError(f"The Montana Legislature's page for {what} showed {h or 'no heading'} instead; nothing is "
                          f"returned. Open {url}", 200)
    return h


def _items(doc, container: str) -> list[dict]:
    """The lines of an index page: a link (href, text, cite) or a plain reserved line (text)."""
    out = []
    for li in doc.xpath(f"//div[contains(@class,'{container}')]//li"):
        a = li.xpath(".//a[@href]")
        text = _http.clean(_http.text(li))
        if a:
            cite = li.xpath(".//span[contains(@class,'citation')]")
            c = _http.clean(_http.text(cite[0])) if cite else ""
            out.append({"href": a[0].get("href"), "text": text, "cite": c,
                        "rest": _http.clean(text[len(c):]) if c and text.startswith(c) else text})
        elif text:
            out.append({"href": "", "text": text, "cite": "", "rest": text})
    return out


def _link(base: str, item: dict) -> str:
    """Absolute URL of an index link; it must stay under the index page's own folder on this host."""
    url = urljoin(base, item["href"])
    folder = base.rsplit("/", 1)[0] + "/"
    if not url.startswith(folder) or not url.endswith(".html") or ".." in url:
        raise SourceError(f"The Montana Legislature's index page {base} linked somewhere unexpected "
                          f"({item['href']!r}); nothing is returned.", 200)
    return url


def _unit(items: list[dict], word: str, n: int) -> tuple[str, dict | None]:
    """('link', item) for 'CHAPTER 13. ...' / 'Part 1. ...', ('reserved', item) for 'CHAPTERS 7 THROUGH 10 RESERVED', else ('', None)."""
    for it in items:
        m = re.match(rf"{word}\s+([0-9]+)\b", it["text"], re.I)
        if it["href"] and m and int(m[1]) == n:
            return "link", it
    for it in items:
        m = re.match(rf"{word}S?\s+([0-9]+)(?:\s+through\s+([0-9]+))?\s+reserved", it["text"], re.I)
        if not it["href"] and m and int(m[1]) <= n <= int(m[2] or m[1]):
            return "reserved", it
    return "", None


def _chapters_url(t: int) -> str:
    return f"{BASE}title_{t * 10:04d}/chapters_index.html"


async def _chapters(t: int):
    url = _chapters_url(t)
    doc = await _index(url, f"title {t}", "chapter-toc-content")
    head = _head(doc, "chapter-title-title", r"TITLE\s+([0-9]+)\.", t, url, f"title {t}")
    return doc, url, head


async def _parts(t: int, c: int):
    cdoc, curl, _ = await _chapters(t)
    kind, it = _unit(_items(cdoc, "chapter-toc-content"), "CHAPTER", c)
    if not it:
        raise NotFound(f"Montana Code Annotated title {t} has no chapter {c} in the chapter list on the site. "
                       f"Check {curl}")
    if kind == "reserved":
        raise NotFound(f"Montana Code Annotated title {t}: the site lists chapter {c} as reserved ({it['text']}); "
                       f"it holds no sections. See {curl}")
    url = _link(curl, it)
    doc = await _index(url, f"chapter {t}-{c}", "part-toc-content")
    head = _head(doc, "part-chapter-title", r"CHAPTER\s+([0-9]+)\.", c, url, f"chapter {t}-{c}")
    return doc, url, head


async def _sections(t: int, c: int, p: int):
    pdoc, purl, _ = await _parts(t, c)
    kind, it = _unit(_items(pdoc, "part-toc-content"), "Part", p)
    if not it:
        raise NotFound(f"Montana Code Annotated chapter {t}-{c} has no part {p} in the part list on the site. "
                       f"Check {purl}")
    if kind == "reserved":
        raise NotFound(f"Montana Code Annotated chapter {t}-{c}: the site lists part {p} as reserved ({it['text']}); "
                       f"it holds no sections. See {purl}")
    url = _link(purl, it)
    doc = await _index(url, f"part {t}-{c}-{p}", "section-toc-content")
    head = _head(doc, "section-part-title", r"Part\s+([0-9]+)\.", p, url, f"part {t}-{c}-{p}")
    return doc, url, head


def _edition(doc) -> str:
    m = re.search(r"Montana Code Annotated (\d{4})", _http.text(doc))
    return m[1] if m else ""


def _note(doc, extra: str = "") -> str:
    y = _edition(doc)
    ed = (f"The Montana Code Annotated {y}, as the site shows it now; the site gives no edition date. " if y else
          "The edition the site shows now; the site gives no edition date. ")
    return f"{extra}{ed}{_PRINT}".strip()


def _cite_num(cite: str) -> tuple[int, int, int] | None:
    m = _SECTION.fullmatch(cite)
    return (int(m[1]), int(m[2]), int(m[3])) if m else None


def _find_section(items: list[dict], sec: tuple[int, int, int]) -> dict | None:
    for it in items:
        if it["href"] and _cite_num(it["cite"]) == sec:
            return it
    for it in items:      # a range line: "1-13-106 through 1-13-110 reserved"
        m = _RESERVED.fullmatch(it["rest"]) if it["href"] else None
        a, b = _cite_num(it["cite"]), _cite_num(m[1] or "") if m else None
        if a and b and a[:2] == b[:2] == sec[:2] and a[2] <= sec[2] <= b[2]:
            return it
    return None


# --------------------------------------------------------------------------- provision
def _titles(doc, box: str) -> str:
    """Title, chapter and part headings of a page, as 'Montana Code Annotated, TITLE 1. ..., CHAPTER 1. ..., Part 1. ...'."""
    parts = []
    for cls in ("section-title-title", "section-chapter-title", "section-part-title"):
        el = doc.xpath(f"//div[contains(@class,'{box}')]//*[contains(@class,'{cls}')]")
        if el and _http.clean(_http.text(el[0])):
            parts.append(_http.clean(_http.text(el[0])))
    return ", ".join(["Montana Code Annotated", *parts])


def _body(content) -> str:
    """The section's own paragraphs: the catchline in bold, then the text. The history block is outside it."""
    out = []
    for c in content.xpath("./node()[self::* or self::text()]"):
        if isinstance(c, str):      # text sitting directly in the box, outside any element
            if _http.clean(c):
                out.append(_http.clean(c))
            continue
        t = _http.clean(_http.text(c))
        if not t:
            continue
        cl = c.xpath(".//span[contains(@class,'catchline')]")
        head = _http.clean(_http.text(cl[0])) if cl else ""
        if head and t.startswith(head):
            t = f"**{head}**" + (" " + t[len(head):].strip() if t[len(head):].strip() else "")
        out.append(t)
    return "\n\n".join(out)


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ident = _id(id)
    sec = _section(provision)
    num = f"{sec[0]}-{sec[1]}-{sec[2]}"
    if not _inside(ident, sec):
        raise BadRequest(f"Section {num} is not inside id {id.strip()}. Use the id {sec[0]} (or {sec[0]}-{sec[1]}, "
                         f"or {sec[0]}-{sec[1]}-{sec[2] // 100}) for it.")
    ddoc, durl, _ = await _sections(sec[0], sec[1], sec[2] // 100)
    it = _find_section(_items(ddoc, "section-toc-content"), sec)
    if it is None:
        raise NotFound(f"Montana Code Annotated section {num} is not listed in its part on the site. Check {durl}")
    if _RESERVED.fullmatch(it["rest"]):
        return Provision(law_id=str(sec[0]), law_title=_titles(ddoc, "section-index-header"), provision=num, text=it["text"], url=durl, as_of="",
                         note=_note(ddoc, f"The part's contents page lists {num} under \"{it['text']}\": the code "
                                          "holds no text for a reserved number, and no section page was fetched. "))
    url = _link(durl, it)
    doc, _ = await _get(url, f"section {num}", "//div[@class='section-doc']/div[contains(@class,'section-content')]")
    sd = doc.xpath("//div[@class='section-doc']")[0]
    content = sd.xpath("./div[contains(@class,'section-content')]")[0]
    cite = content.xpath(".//span[contains(@class,'citation')]")
    got = _http.clean(_http.text(cite[0])) if cite else ""
    stem = url.rsplit("/", 1)[-1].removesuffix(".html")
    if got != num or (sd.get("id") or "") != f"mca_{stem}":
        raise SourceError(f"The Montana Legislature's page for section {num} showed {got or 'another section'} "
                          f"instead; nothing is returned. Open {url}", 200)
    text = _body(content)
    if not text:
        raise SourceError(f"The Montana Legislature's page for section {num} held no text; open {url}", 200)
    repealed = bool(re.search(r"\d\.\s*Repealed\.", text))
    return Provision(law_id=str(sec[0]), law_title=_titles(doc, "section-header"),
                     provision=num, text=text, url=url, as_of="",
                     note=_note(doc, "The site marks this section as repealed; the page's own words are shown. "
                                     "The history line is left out. " if repealed else "The history line is left out. "))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    ident = _id(id)
    t = ident[0]
    ids = "-".join(str(x) for x in ident)
    if len(ident) == 1:
        doc, url, head = await _chapters(t)
        box, word, nextid = "chapter-toc-content", "CHAPTER", lambda n: f"{t}-{n}"
        what = "Chapters of the title; the id of each chapter is in brackets, use it to list its parts."
    elif len(ident) == 2:
        doc, url, head = await _parts(t, ident[1])
        box, word, nextid = "part-toc-content", "Part", lambda n: f"{t}-{ident[1]}-{n}"
        what = "Parts of the chapter; the id of each part is in brackets, use it to list its sections."
    else:
        doc, url, head = await _sections(*ident)
        box, word, nextid = "section-toc-content", "", None
        what = "Sections of the part; read one with get_legislation_provision."
    entries: list[TocEntry] = []
    for it in _items(doc, box):
        if word:
            m = re.match(rf"{word}\s+([0-9]+)\b", it["text"], re.I)
            hint = f" [{nextid(int(m[1]))}]" if it["href"] and m else ""
            entries.append(TocEntry(it["text"] + hint, 0, ""))
        else:
            num = _cite_num(it["cite"])
            entries.append(TocEntry(it["text"], 0, f"{num[0]}-{num[1]}-{num[2]}" if num else ""))
    if not entries:
        raise SourceError(f"The Montana Legislature's page {url} listed nothing this adapter knows; open it", 200)
    return Toc(id=ids, title=f"Montana Code Annotated, {head}", url=url, entries=entries, note=_note(doc, what + " "))
