"""South Dakota Codified Laws, live from the Legislature's own site (sdlegislature.gov).

Checked 2026-12-02 (13 requests to sdlegislature.gov; the saved pages are the only evidence used here):
  * robots.txt (https://sdlegislature.gov/robots.txt, HTTP 200) for "User-agent: *" disallows only /Edge-logo.svg,
    /Firefox-logo., /chrome-logo.svg, /Unsupported.js, /pdfviewer and /PDFViewer, and lists the sitemaps
    https://sdlegislature.gov/Statutes.xml, /Rules.xml and /api/Documents/Index/Sitemap.xml. No Crawl-delay.
    /api/Statutes/ is not disallowed, so the project default spacing applies.
  * Terms: the site is a Vue single page app; its footer links "Contact Us | Disclaimer" (route /Disclaimer, the
    text sits in https://sdlegislature.gov/js/chunk-10b1f980.2d435154.js). The Disclaimer says: "The internet
    version of the South Dakota Codified Laws is made available as a public service. Online resources may be
    vulnerable to unauthorized changes or redirection. Any person who relies on any information obtained from this
    web site does so at that person's own risk. In the case of inconsistencies resulting from omissions or other
    errors, the current printed version of the Code will prevail." No terms-of-use page, copyright notice or word on
    automated access, commercial use or AI use was found (only the two script files were searched, not every
    route), so licence, commercial_use and ai_use stay unknown.
  * The pages https://sdlegislature.gov/Statutes/<id> are an empty JavaScript shell. The text is read from the
    site's own data endpoint, which the shell itself calls (fetch("/api/Statutes/Statute/" + id)). That endpoint is
    UNDOCUMENTED, so robots.txt and the Disclaimer above bind (Amendment 10): robots allows it and the Disclaimer
    does not forbid reading it.
        https://sdlegislature.gov/api/Statutes/Statute/<id>   JSON for one title ("22"), chapter ("22-18") or
            section ("22-18-1"): Statute, Type ("Title", "Chapter", "Section"), CatchLine, Html (the page body).
        https://sdlegislature.gov/api/Statutes/Title         JSON list of the 71 titles (not used: the title page
            carries its own chapter list).
  * A section's Html is <p> paragraphs: the first is "22-18-1. Catchline.", then the text, then "Source:" (the
    history line, kept). A chapter's Html opens with "CHAPTER 22-18", the catchline, then one <p> per section
    ("22-18-1" and the catchline, separated by four non-breaking spaces; a repealed range is one line such as
    "22-18-7 to 22-18-25. Repealed by SL 1976, ch 158, § 18-5"), and then the whole chapter text. A title's Html
    opens with "TITLE 22", the catchline, "Chapter", then one <p> per chapter ("01" and its name).
  * A missing number answers HTTP 404 with an empty body. A repealed section has a page: HTTP 200, Type "Section",
    text such as "22-5-9. Repealed." (single) or "22-18-7 to 22-18-25. Repealed by ..." (the range is held under its
    first number). The JSON field Repealed was false for both, so it is not used. Numbers inside a range other than
    the first (22-18-8) were not requested: unverified.
  * Edition: neither the section data nor the page names an edition or a date; /api/Statutes/LastStatuesEffectiveDate
    answered "2026-12-01T00:00:00-06:00" but what the site means by it is not stated, so as_of stays empty.
  * The web text is NOT the official version: the printed Code prevails (Disclaimer above).
  * Search: the site's statute search is a Google custom search box (GoogleSearchStatute in the site script), not a
    keyless API this module can use, so search_legislation is left out and disclosed. get_legislation_text is left
    out too (a whole chapter or title is far too long for one answer).
  * Requests per lookup: 1 for a provision, 1 for a chapter or title contents.
    A title contents page is large (title 22 is 0.65 MB); the largest titles were not measured: over MAX_BYTES the
    answer is a SourceError, never a cut-off list.

Ids: a title "22" or "23A", or a chapter "22-18" or "22-24A". A provision is a section number such as "22-18-1" or
"22-18-1.1" (a leading section sign, "SDCL" and "South Dakota Codified Laws" are accepted) and must lie inside the id.
"""
from __future__ import annotations

import re

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "sdlegislature.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
API = f"https://{HOST}/api/Statutes/Statute/"
PAGE = f"https://{HOST}/Statutes/"
MAX_BYTES = 5 * 2**20

DISCLAIMER = ("The internet version of the South Dakota Codified Laws is made available as a public service. Online "
              "resources may be vulnerable to unauthorized changes or redirection. Any person who relies on any "
              "information obtained from this web site does so at that person's own risk. In the case of "
              "inconsistencies resulting from omissions or other errors, the current printed version of the Code "
              "will prevail.")
_PRINT = ("This is the Legislature's web text, not the official printed version, which prevails "
          f"(the site's Disclaimer: \"{DISCLAIMER}\").")

SOURCE = Source(
    "South Dakota Codified Laws, web version (South Dakota Legislature)", f"https://{HOST}/Statutes", covers=("legislation",),
    licence="Not stated: no terms of use or copyright notice was found on the site. Its Disclaimer says the internet "
            "version is a public service, reliance is at the reader's own risk, and the printed Code prevails.",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt has no Crawl-delay, the project default spacing is used, no 429 seen in the 13 requests of 2026-12",
    terms_url=f"https://{HOST}/Disclaimer",
    warning="Web text of the South Dakota Codified Laws, not the official printed version, which prevails. The site's "
            f"Disclaimer: \"{DISCLAIMER}\" This source has no word search.",
    official=True)

_T = r"[1-9][0-9]{0,2}[A-Z]?"
_S = r"[1-9][0-9]{0,3}[A-Z]?(?:\.[0-9]{1,3}){0,2}"
_ID = re.compile(rf"({_T})(?:-({_T}))?")
_SECTION = re.compile(rf"({_T})-({_T})-({_S})")
_CITE_LINE = re.compile(rf"({_T}-{_T}-{_S})\s{{2,}}(.+)", re.S)
_TITLE_LINE = re.compile(rf"0?({_T})\s{{2,}}(.+)", re.S)


# --------------------------------------------------------------------------- inputs
def _id(id_: str) -> tuple[str, ...]:
    m = _ID.fullmatch(_http.clean(id_).upper())
    if not m:
        raise BadRequest("A South Dakota Codified Laws id is a title such as 22 or 23A, or a chapter such as 22-18 "
                         f"(as the table of contents shows them); got {id_!r}.")
    return tuple(x for x in m.groups() if x is not None)


def _section(label: str) -> tuple[str, str, str]:
    s = _http.clean(label)
    s = re.sub(r"(?i)^(south dakota codified laws|sdcl|section|sec\.?|§+)\s*", "", s)
    s = re.sub(r"(?i)^(sdcl|§+)\s*", "", s).strip().upper()
    m = _SECTION.fullmatch(s)
    if not m:
        raise BadRequest("A South Dakota Codified Laws provision is a section number such as 22-18-1 or 22-18-1.1 "
                         f"(title, chapter, section); got {label!r}.")
    return m[1], m[2], m[3]


# --------------------------------------------------------------------------- fetching
def _blocked(url: str, status) -> SourceError:
    return SourceError(f"The South Dakota Legislature's site did not give the page and may have blocked automated "
                       f"access (HTTP {status} or a page without the expected content). Nothing was retried and "
                       f"nothing is returned. Open {url} in a browser.", status)


async def _get(ident: str, what: str) -> tuple[dict, str]:
    """(JSON record, human page URL) of one title, chapter or section, or NotFound (HTTP 404) or SourceError."""
    url, human = API + ident, PAGE + ident
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The South Dakota Legislature's site could not be reached for {what} ({type(e).__name__}); "
                          "try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: not found on the South Dakota Legislature's site (HTTP 404). Check {human}")
    if r.status_code in (401, 403):
        raise _blocked(human, r.status_code)
    if r.status_code != 200:
        raise SourceError(f"The South Dakota Legislature's site failed for {what} (HTTP {r.status_code})", r.status_code)
    try:
        d = r.json()
    except Exception:
        raise _blocked(human, 200) from None
    if not isinstance(d, dict) or not isinstance(d.get("Html"), str) or not isinstance(d.get("Statute"), str):
        raise _blocked(human, 200)
    return d, human


def _paras(d: dict) -> list[str]:
    """The page body's <p> paragraphs, one string each (non-breaking spaces kept as plain spaces, not collapsed)."""
    try:
        doc = lhtml.fromstring(d["Html"])
    except Exception:
        raise SourceError("The South Dakota Legislature's page body could not be read", 200) from None
    out = [p.text_content().replace("\xa0", " ") for p in doc.xpath("//body//p")]
    if not any(x.strip() for x in out):      # a repealed range is bare text in the body, without a <p>
        body = doc.xpath("//body")
        out = [body[0].text_content().replace("\xa0", " ")] if body else []
    return out


def _wrong(what: str, shown: str, human: str) -> SourceError:
    return SourceError(f"The South Dakota Legislature's page for {what} showed {shown or 'another number'} instead; "
                       f"nothing is returned. Open {human}", 200)


def _note(extra: str = "") -> str:
    return (f"{extra}The site gives no edition or date. {_PRINT}").strip()


# --------------------------------------------------------------------------- provision
async def get_legislation_provision(id: str, provision: str) -> Provision:
    ident = _id(id)
    t, c, s = _section(provision)
    num = f"{t}-{c}-{s}"
    if ident != (t, c)[:len(ident)]:
        raise BadRequest(f"Section {num} is not inside id {id.strip()}. Use the id {t} (or {t}-{c}) for it.")
    d, human = await _get(num, f"section {num}")
    paras = _paras(d)
    first = paras[0].strip() if paras else ""
    if (d["Statute"] != num or d.get("Type") != "Section"
            or not re.match(rf"{re.escape(num)}\.?\s", first + " ")):
        raise _wrong(f"section {num}", first[:40] or d["Statute"], human)
    body = [_http.clean(p) for p in paras]
    body = [p for p in body if p]
    body[0] = f"**{body[0]}**"
    gone = bool(re.search(r"\b(Repealed|Transferred)\b", body[0]))
    return Provision(
        law_id=t, law_title=f"South Dakota Codified Laws, Title {t}, Chapter {t}-{c}", provision=num,
        text="\n\n".join(body), url=human, as_of="",
        note=_note("The site marks this number as repealed or transferred; the page's own words are shown. "
                   if gone else ""))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    ident = _id(id)
    ids = "-".join(ident)
    d, human = await _get(ids, f"{'chapter' if len(ident) == 2 else 'title'} {ids}")
    paras = _paras(d)
    kind = "Chapter" if len(ident) == 2 else "Title"
    if d["Statute"] != ids or d.get("Type") != kind:
        raise _wrong(f"{kind.lower()} {ids}", d["Statute"], human)
    head = f"CHAPTER {ids}" if kind == "Chapter" else f"TITLE {ident[0]}"
    if not paras or paras[0].strip() != head:
        raise _wrong(f"{kind.lower()} {ids}", paras[0].strip() if paras else "", human)
    entries: list[TocEntry] = []
    if kind == "Chapter":
        for p in paras[1:]:
            m = _CITE_LINE.fullmatch(p.strip())
            if m:
                entries.append(TocEntry(_http.clean(m[2]), 0, m[1]))
            elif entries:
                break               # the list is over, the chapter text follows
        what = "Sections of the chapter; read one with get_legislation_provision."
        title = f"South Dakota Codified Laws, Chapter {ids} {_http.clean(d.get('CatchLine'))}".strip()
    else:
        for p in paras[1:]:
            m = _TITLE_LINE.fullmatch(p.strip())
            if m:
                entries.append(TocEntry(f"{_http.clean(m[2])} [{ident[0]}-{m[1]}]", 0, ""))
            elif entries:
                break               # the next heading ("CHAPTER 22-1") is the first chapter's own contents
        what = "Chapters of the title; the id of each chapter is in brackets, use it to list its sections."
        title = f"South Dakota Codified Laws, Title {ident[0]} {_http.clean(d.get('CatchLine'))}".strip()
    if not entries:
        raise SourceError(f"The South Dakota Legislature's page {human} listed nothing this adapter knows; open it", 200)
    return Toc(id=ids, title=title, url=human, entries=entries, note=_note(what + " "))
