"""Minnesota Statutes, live from the Revisor of Statutes (www.revisor.mn.gov).

Checked 2026-12-01 (12 requests to the Revisor; the saved pages are the evidence):
  * robots.txt (https://www.revisor.mn.gov/robots.txt): "User-agent: *" with Disallow: /alpha/, /beta/,
    /search/doc_result.php, /bills/status_results.php, /rules/status/result. No Crawl-delay, nothing about AI.
    /statutes/ is not disallowed. The word-search results page (/search/doc_result.php) IS disallowed, so this
    module has no search; it is left out and disclosed, never faked.
  * Terms: no terms-of-use page was found anywhere on revisor.mn.gov (footers link only to accessibility, an FAQ on
    www.leg.mn.gov and contact). The one copyright statement is in the Preface of the 2026 Minnesota Statutes
    (https://www.revisor.mn.gov/statutes/2026/document/misc/Preface/, page ii): the Revisor "is not claiming
    copyright to this publication or prior publications of Minnesota Statutes and Laws of Minnesota". Nothing
    read speaks to automated access, commercial use or AI use, so those stay None. www.leg.mn.gov timed out and
    was not read: unverified.
  * /statutes/info ("Official Versions of Minnesota Statutes"): two versions are official, the printed and bound
    edition and the online authenticated PDFs. The HTML section page is therefore NOT the official version.
  * Pages (GET, no key):
      one section   https://www.revisor.mn.gov/statutes/cite/<section>    e.g. 609.02, 1.0431
      chapter list  https://www.revisor.mn.gov/statutes/cite/<chapter>    (a "Table of Sections")
    A live section is <div class="section"> with <h1 class="shn">609.02 DEFINITIONS.</h1>, subdivisions in
    <div class="subd"> and text in <p>. The history lines are <div class="history">, left out here. A repealed
    section answers HTTP 200 with only <div class="sr"><b>5.31</b> MS 2024 [Repealed, ...]</div>. A section that
    does not exist answers HTTP 404 with "Statute could not be found." Page heading: "2026 Minnesota Statutes";
    the page gives no edition date, so as_of stays empty.
  * Id shapes accepted are only those seen: a chapter is 1 to 3 digits and up to two capital letters (1, 609,
    2A, 103A); a section is chapter, a dot and digits (609.02, 1.0431, 103A.01). Dashes and other forms were
    not seen and are refused.
"""
from __future__ import annotations

import re

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "www.revisor.mn.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
BASE = f"https://{HOST}/statutes/cite/"
MAX_BYTES = 5 * 2**20

OFFICIAL_NOTE = ("This is the web text of the Revisor's site, not the official version. According to the Revisor's "
                 "page https://www.revisor.mn.gov/statutes/info, only two versions are official: the printed and "
                 "bound paper edition, and the online authenticated PDFs of chapters or sections.")

SOURCE = Source(
    "Minnesota Statutes (Office of the Revisor of Statutes)", f"https://{HOST}/statutes/",
    covers=("legislation",),
    licence="The Revisor states it is not claiming copyright in Minnesota Statutes (Preface to the 2026 Minnesota "
            "Statutes, page ii: https://www.revisor.mn.gov/statutes/2026/document/misc/Preface/). No terms-of-use "
            "page was found on the site, and nothing read speaks to automated access, commercial use or AI use",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt has no Crawl-delay; the project default spacing is used, no 429 seen in the "
               "12 requests of the 2026-12 check",
    terms_url=f"https://{HOST}/statutes/2026/document/misc/Preface/",
    warning="This is the web text of the Revisor's site, not the official version: only the printed edition and the "
            "authenticated PDFs are official, as the Revisor says at https://www.revisor.mn.gov/statutes/info. This source has no word "
            "search (the site's results page is closed to automated readers by robots.txt).",
    official=True)

_CH = r"[0-9]{1,3}[A-Z]{0,2}"
_CHAPTER = re.compile(_CH)
_SECTION = re.compile(rf"({_CH})\.([0-9]{{1,6}})")
_SUBD = re.compile(r"(?i)[\s,;]*(?:subd\.?|subdivision)\s*([0-9]{1,3}[a-z]?)(?:\s*\([^)]*\))*$")
_PARENS = re.compile(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$")
_NOT_FOUND = "could not be found"


def _chapter(id_: str) -> str:
    s = _http.clean(id_).upper()
    if not _CHAPTER.fullmatch(s):
        raise BadRequest(f"A Minnesota law id is a chapter number such as 609, 13 or 103A (got {id_!r}).")
    return s


def _section(label: str) -> tuple[str, str]:
    """(section number, subdivision asked for or ''), after taking off a citation prefix."""
    s = _http.clean(label)
    s = re.sub(r"(?i)^(minn(?:esota)?\.?\s*stat(?:utes|s)?\.?|m\.?s\.?a?\.?)\s+", "", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§)\s*", "", s).strip()
    sub = ""
    m = _SUBD.search(s)
    if m:
        sub, s = m[1], s[:m.start()].strip()
    else:
        m = _PARENS.search(s)
        if m:
            s = s[:m.start()].strip()
    s = s.upper()
    if _SECTION.fullmatch(s):
        return s, sub
    if _CHAPTER.fullmatch(s):
        raise BadRequest(f"'{s}' is a chapter, not a section. A provision is a section number such as {s}.01; for the "
                         f"list of the chapter's sections use get_legislation_toc with the id {s}.")
    raise BadRequest(f"A Minnesota provision is a section number such as 609.02 or 1.0431 (got {label!r}). "
                     "Other shapes were not seen on the site and are not guessed.")


async def _page(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Revisor's site could not be reached for {what} ({type(e).__name__}); try again shortly",
                          "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: the Revisor's site says it could not be found. Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Revisor's site failed for {what} (HTTP {r.status_code})", r.status_code)
    return r


def _parse(r, what: str, url: str):
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The Revisor's page for {what} could not be read (empty or not a web page); "
                          f"open {url}", r.status_code) from None


def _body(doc):
    found = doc.xpath("//div[@id='xtend' and contains(concat(' ', normalize-space(@class), ' '), ' statute ')]")
    return found[0] if found else None


def _edition(doc) -> str:
    m = re.search(r"\b(\d{4}) Minnesota Statutes\b", " ".join(_http.text(h) for h in doc.xpath("//h1")))
    return m[1] if m else ""


def _note(doc, extra: str = "") -> str:
    year = _edition(doc)
    ed = (f"The {year} Minnesota Statutes, the edition the page shows; the page gives no edition date. " if year
          else "The edition the page shows now; the page gives no edition date. ")
    return (extra + " " if extra else "") + ed + OFFICIAL_NOTE + \
        " The history lines (source notes) are left out; read them at the link."


def _children_text(el) -> list[str]:
    out: list[str] = []
    for c in el:
        if not isinstance(c.tag, str) or c.tag in ("h1", "a"):
            continue
        if c.tag == "div" and "subd" in (c.get("class") or "").split():
            head = c.xpath("./h2")
            line = _http.text(head[0]) if head else ""
            out.append(f"**{line}**" if line else "")
            for d in c:
                if isinstance(d.tag, str) and d.tag not in ("h2", "a") and _http.text(d):
                    out.append(_http.text(d))
        elif _http.text(c):
            out.append(_http.text(c))
    return [x for x in out if x]


def _section_text(sec) -> str:
    h = _http.text(sec.xpath("./h1")[0])
    return "\n\n".join([f"**{h}**", *_children_text(sec)])


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ch = _chapter(id)
    num, sub = _section(provision)
    if num.split(".")[0] != ch:
        raise BadRequest(f"Section {num} is in chapter {num.split('.')[0]}, not chapter {ch}. "
                         f"Use id {num.split('.')[0]} for it, or a section of chapter {ch}.")
    url = BASE + num
    r = await _page(url, f"section {num}")
    doc = _parse(r, f"section {num}", url)
    body = _body(doc)
    if body is None:
        if _NOT_FOUND in _http.text(doc).lower():
            raise NotFound(f"Minnesota Statutes section {num} was not found on the Revisor's site. Check {url}")
        raise SourceError(f"The Revisor's page for section {num} is in a layout this adapter does not know; "
                          f"open {url} to read it", r.status_code)
    secs = body.xpath("./div[@class='section']")
    subnote = ""
    if sub:
        have = {m[1].lower() for h in body.xpath(".//div[contains(concat(' ', normalize-space(@class), ' '), ' subd ')]/h2")
                if (m := re.match(r"(?i)\s*(?:subd\.?|subdivision)\s*([0-9]{1,3}[a-z]?)\b", _http.text(h)))}
        subnote = (f"You asked for subdivision {sub} of section {num}; the whole section is returned, read the "
                   f"subdivision inside it." if sub.lower() in have else
                   f"The page has no subdivision {sub} of section {num}; the whole section is returned.")
    
    gone = body.xpath("./div[@class='sr']")
    if len(secs) == 1 and not gone:
        sec = secs[0]
        heads = sec.xpath("./h1")
        shown = _http.text(heads[0]).split(" ", 1)[0] if heads else ""
        if shown != num:
            raise SourceError(f"The Revisor's page for section {num} showed {shown or 'no section number'} instead; "
                              f"nothing is returned. Open {url}", r.status_code)
        return Provision(law_id=ch, law_title=f"Minnesota Statutes chapter {ch}", provision=num,
                         text=_section_text(sec), url=url, as_of="", note=_note(doc, subnote))
    if len(gone) == 1 and not secs:
        bold = gone[0].xpath("./b")
        shown = _http.text(bold[0]) if bold else ""
        if shown != num:
            raise SourceError(f"The Revisor's page for section {num} showed {shown or 'no section number'} instead; "
                              f"nothing is returned. Open {url}", r.status_code)
        rest = _http.clean(_http.text(gone[0])[len(shown):])
        if "repealed" in rest.lower():
            text = f"**{num} Repealed.**\n\n{rest}"
            how = "The Revisor's page says this section is Repealed."
        else:
            text = f"**{num}** (marked on the page as no longer in the statutes)\n\n{rest}"
            how = "The Revisor's page marks this section as no longer in the statutes; its note is in the text."
        return Provision(law_id=ch, law_title=f"Minnesota Statutes chapter {ch}", provision=num, text=text,
                         url=url, as_of="", note=_note(doc, " ".join(x for x in (how, subnote) if x)))
    raise SourceError(f"The Revisor's page for section {num} is in a layout this adapter does not know; "
                      f"open {url} to read it", r.status_code)


async def get_legislation_toc(id: str) -> Toc:
    ch = _chapter(id)
    url = BASE + ch
    r = await _page(url, f"chapter {ch}")
    doc = _parse(r, f"chapter {ch}", url)
    body = _body(doc)
    if body is None:
        if _NOT_FOUND in _http.text(doc).lower():
            raise NotFound(f"Minnesota Statutes chapter {ch} was not found on the Revisor's site. Check {url}")
        raise SourceError(f"The Revisor's page for chapter {ch} is in a layout this adapter does not know; "
                          f"open {url}", r.status_code)
    heads = body.xpath(".//h2[@class='chapter_title']")
    title = _http.text(heads[0]) if heads else ""
    if not re.match(rf"CHAPTER {re.escape(ch)}\.", title):
        raise SourceError(f"The Revisor's page for chapter {ch} showed {title or 'no chapter heading'} instead; "
                          f"nothing is returned. Open {url}", r.status_code)
    rows = body.xpath(".//table//tbody/tr")
    entries: list[TocEntry] = []
    for tr in rows:
        cells = tr.xpath("./td")
        if not cells:
            continue
        link = cells[0].xpath(".//a/@href")
        label = _http.text(cells[0])
        note = _http.text(cells[1]) if len(cells) > 1 else ""
        if not link:
            if label or note:
                entries.append(TocEntry(_http.clean(f"{label} {note}"), 0, ""))
            continue
        m = re.fullmatch(r"/statutes/cite/(" + _CH + r"\.[0-9]{1,6})", link[0])
        if not m or m[1] != label or label.split(".")[0] != ch:
            raise SourceError(f"The Revisor's page for chapter {ch} held a row for {label or '?'} that does not match "
                              f"its link; nothing is returned. Open {url}", r.status_code)
        entries.append(TocEntry(_http.clean(f"{label} {note}"), 0, label))
    if not entries:
        raise SourceError(f"The Revisor's page for chapter {ch} has no table of sections in a layout this adapter "
                          f"knows; open {url}", r.status_code)
    return Toc(id=ch, title=f"Minnesota Statutes, {title}", url=url, entries=entries,
               note=_note(doc, "Sections marked Repealed or Renumbered are listed as the page shows them."))
