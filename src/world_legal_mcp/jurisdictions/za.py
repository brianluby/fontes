"""South African Acts, live from the South African Government website (gov.za, run by the GCIS), with
Lexifina's record behind it for what gov.za does not give.

Verified 2026-12-03 (about 15 requests):
  * robots.txt of www.gov.za: `User-agent: *`, Disallow only /search/, /admin/, /user/..., /core/, /profiles/,
    /media/oembed, /node/add/ ... (no crawl delay, no AI rule). /search is NOT used here. What is used is
    /document?search_query=...&field_gcisdoc_doctype=542&page=N (the site's own "Documents" search form,
    doctype 542 = Acts; 30 rows a page, 0-based `page`; "No Results" text when empty) and the act's page
    /documents/<slug>, which holds the act number ("13 of 2024"), a summary and one or more PDF attachments.
  * The act text is the Government Gazette PDF of the Act AS ENACTED (text layer; not consolidated). An
    amending Act holds only its amendments. Gazettes may print more than one language and the text layer
    may interleave languages (the first lines are not always English), with a table of contents, margin
    line numbers and page headers, so provisions cannot be told apart reliably: no table of contents or provision lookup is built for these ids. Old Acts are the
    gazette copy of their time.
  * Ids are the page's own path after /documents/ ("acts/expropriation-act-13-2024-english-sepedi-24-jan-2025",
    "sectional-titles-amendment-act-6"): the site has no cleaner identifier.
  * Terms (https://www.gov.za/terms-and-conditions-use-0, read 2026-12-03): "Users may view, copy, download to
    a local drive, print and distribute the content of this website, or any part thereof only for
    non-commercial informational or reference purposes." Commercial use needs the web manager's prior written
    permission (electronic@gcis.gov.za). The site is provided 'as is'. Not an AI/TDM opt-out.

Lexifina: ids that start "south-africa/" are Lexifina's (consolidated provisions); the filter source=lexifina
searches it, and a gov.za search with no hits falls back to it.
"""
from __future__ import annotations

import re
import unicodedata
from html import unescape
from urllib.parse import urlsplit

from lxml import html as lxml_html

from .. import _http, lexifina
from ..base import BadRequest, Jurisdiction, NotFound, Source, SourceError
from ..models import LawHit, LawText, Results
from ._lexifina_data import COUNTRIES
from .lexifina_countries import _Lexifina, source_for

HOST = "www.gov.za"
SITE = f"https://{HOST}"
TERMS_URL = f"{SITE}/terms-and-conditions-use-0"
QUOTE = ('"Users may view, copy, download to a local drive, print and distribute the content of this website, '
         'or any part thereof only for non-commercial informational or reference purposes."')
COMMERCIAL = ("Any reproduction and/or copy of the content or portion thereof for commercial purposes must include "
              "this copyright notice in its entirety: \u00a9 GCIS2018: ALL RIGHTS RESERVED.")
NOT_LICENSED = "By accessing data on this website the user is not licensed or authorised."
TERMS_NOTE = (f"gov.za terms ({TERMS_URL}): {QUOTE} {COMMERCIAL} {NOT_LICENSED}")
KIND = ("This is the Act as enacted (Government Gazette), not consolidated with later amendments; an amending Act "
        "holds only its amendments. source=lexifina gives Lexifina's consolidated record, which is unofficial "
        "(Lexifina is not the official publisher).")
ACTS = "542"          # gov.za document type "Acts"
_ROWS = 30            # rows per page of the document search
_ID = re.compile(r"[a-z0-9][a-z0-9_-]*(/[a-z0-9][a-z0-9_-]*){0,3}")
_texts: dict = {}     # id -> (title, number, pdf url, text)

OFFICIAL = Source(
    "South African Government (gov.za, Government Communication and Information System)", SITE,
    covers=("legislation",),
    licence=f"gov.za terms of use: {QUOTE} {COMMERCIAL} {NOT_LICENSED} Commercial use needs prior written "
            "permission from the gov.za web manager; no AI or text-mining rule is stated",
    commercial_use=False, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt states no crawl delay; 1 s spacing here, no 429 seen in about 15 requests (2026-12)",
    terms_url=TERMS_URL,
    warning=f"gov.za's terms of use say: {QUOTE} {COMMERCIAL} {NOT_LICENSED} {KIND}",
    probe={"legislation_query": "expropriation",
           "law_id": "acts/expropriation-act-13-2024-english-sepedi-24-jan-2025"})
_LEX = source_for(COUNTRIES["za"])


def _is_lexifina(id: str) -> bool:
    return (id or "").strip().startswith("south-africa/")


def _id(id: str) -> str:
    """The gov.za page path after /documents/, from an id or a gov.za /documents/ URL."""
    s = (id or "").strip()
    if s.lower().startswith("http"):
        u = urlsplit(s)
        if (u.hostname or "").lower() != HOST or not u.path.startswith("/documents/"):
            raise BadRequest("give an id from search_legislation, or a https://www.gov.za/documents/... page.")
        s = u.path[len("/documents/"):]
    s = s.strip("/").lower()
    if not _ID.fullmatch(s):
        raise BadRequest("id is a gov.za act page path from search_legislation, e.g. "
                         "'acts/expropriation-act-13-2024-english-sepedi-24-jan-2025'.")
    return s


def _txt(el) -> str:
    return _http.clean(el.text_content()) if el is not None else ""


def _rows(page_html: str) -> list[LawHit]:
    root = lxml_html.fromstring(page_html)
    hits = []
    for tr in root.xpath('//table//tbody/tr'):
        a = tr.xpath('.//a[starts-with(@href, "/documents/")]')
        if not a:
            continue
        href = a[0].get("href").split("?")[0].split("#")[0]
        pid = href[len("/documents/"):].strip("/")
        if not _ID.fullmatch(pid):
            continue
        head = [_txt(d) for d in tr.xpath('.//div[contains(@class, "gazette-result")]')]
        number = next((re.sub(r"^Act\s+", "", h) for h in head if re.match(r"Act\s+\d+\s+of\s+\d{4}$", h)), "")
        gaz = [h for h in head if h and not re.match(r"Act\s+\d+\s+of\s+\d{4}$", h) and not h.startswith("|")]
        dt = tr.xpath('.//time/@datetime')
        hits.append(LawHit(
            id=pid, title=_txt(a[0]), type="Act", number=number, date=_http.iso_date(dt[0][:10]) if dt else "",
            status="", snippet="Gazette " + "; ".join(gaz) if gaz else "", url=f"{SITE}{href}", has_toc=False))
    return hits


async def _page(query: str, idx: int) -> list[LawHit]:
    r = await _http.get(f"{SITE}/document", params={"search_query": query, "field_gcisdoc_doctype": ACTS,
                                                    "page": idx})
    if r.status_code != 200:
        raise SourceError(f"gov.za search failed (HTTP {r.status_code})", r.status_code)
    return _rows(r.text)


_PAGE_HEAD = re.compile(r"(?i)^(\d+\s+)?(no\.\s*\d+\s+)?(government gazette|staatskoerant)\b|gazette is also available|"
                        r"^aids helpline|^\d+\s+no\.\s*\d+\s+government gazette|^(vol|no)\.\s*\d+")
_RUNNING = re.compile(r"(?i)^act no\.?\s*\d+\s+of\s+\d{4}\s+.+act,\s+\d{4}$")


def _clean(raw: str) -> str:
    """Gazette PDF text as markdown paragraphs: ligatures folded, page headers, page numbers and margin
    line numbers dropped, hard-wrapped lines joined."""
    lines = [ln for ln in unicodedata.normalize("NFKC", raw).splitlines()
             if ln.strip() and not re.fullmatch(r"\d{1,3}", ln.strip()) and not _PAGE_HEAD.search(ln.strip())
             and not _RUNNING.match(ln.strip())]
    paras: list[str] = []
    for ln in lines:
        ln = ln.strip()
        if paras and not re.search(r"[.;:—’”]$", paras[-1]) and not re.match(
                r"(\([a-z0-9]{1,5}\)|\d{1,3}[A-Z]{0,2}\.\s|CHAPTER\b|SCHEDULE\b|[A-Z][A-Z ,]{8,}$)", ln):
            paras[-1] += " " + ln
        else:
            paras.append(ln)
    return "\n\n".join(paras)


async def _act(pid: str) -> tuple[str, str, str, str, str]:
    """(title, act number, pdf url, text, note) of one gov.za act page."""
    if pid in _texts:
        return _texts[pid]
    r = await _http.get(f"{SITE}/documents/{pid}")
    if r.status_code == 404:
        raise NotFound(f"no gov.za act page '{pid}'; use an id from search_legislation.")
    if r.status_code != 200:
        raise SourceError(f"gov.za act page failed (HTTP {r.status_code})", r.status_code)
    root = lxml_html.fromstring(r.text)
    title = _txt(root.find(".//h1"))
    number = _txt(next(iter(root.xpath('//div[contains(@class, "field--name-field-gcisdoc-act-number")]')), None))
    pdfs = [h for h in root.xpath('//div[contains(@class, "field--name-field-gcisdoc-files")]//a/@href')
            if h.lower().split("?")[0].endswith(".pdf")]
    if not title or not pdfs:
        raise SourceError(f"gov.za page '{pid}' has no act PDF; open {SITE}/documents/{pid} to check.")
    pdf = pdfs[0] if pdfs[0].startswith("http") else SITE + pdfs[0]
    if urlsplit(pdf).hostname != HOST:
        raise SourceError("the act's PDF is not on www.gov.za; Fontes does not follow it.")
    f = await _http.get(pdf)
    if f.status_code != 200:
        raise SourceError(f"gov.za PDF failed (HTTP {f.status_code})", f.status_code)
    try:
        raw = _http.pdf_text(f.content)
    except Exception as e:   # unreadable PDF
        raise SourceError(f"the gov.za PDF could not be read ({type(e).__name__}); open it at {pdf}") from None
    if not raw.strip():
        raise SourceError(f"the gov.za PDF has no text layer (a scan); Fontes does not use OCR. Open it at {pdf}")
    note = ("The text was extracted from the Gazette PDF: some words may be broken and a Gazette may interleave "
            "languages (the first lines of the text may be in another language). ")
    if len(pdfs) > 1:
        note += f"The page has {len(pdfs)} PDF files; the first is read. "
    return _http.lru_put(_texts, pid, (unescape(title), number, pdf, _clean(raw), note), 8)


class SouthAfrica(_Lexifina):
    code = "za"
    name = COUNTRIES["za"]["name"]
    aliases = ("south-africa", "south africa", "rsa")
    _slug = COUNTRIES["za"]["slug"]
    _coverage = COUNTRIES["za"]["coverage"]
    languages = ("en",)
    via_lexifina = False            # gov.za answers first, so the server does not tag the whole adapter as Lexifina's
    lexifina_legislation = False    # read live; Lexifina's own ids still work (see _is_lexifina)
    sources = (OFFICIAL, _LEX)
    min_interval = {HOST: 1.0}
    legislation_filters = {"source": "gov.za (default: the Government Gazette copy of the Act as enacted, live) "
                                     "or lexifina (consolidated provisions from Lexifina's record, not the "
                                     "official publisher)"}
    gaps = ("Case law: not covered",
            "Consolidated current text: gov.za gives each Act as enacted in the Gazette; Lexifina's record has "
            "consolidated provisions (not the official publisher; filter source=lexifina)",
            "Table of contents and single provisions of gov.za Acts: the Gazette PDFs may print more than one language "
            "and the text layer may interleave them, so they cannot be split reliably")
    samples = {"legislation_query": "expropriation", "law_id": "south-africa/national/acts/act/2013/4",
               "provision": "section-001"}

    @property
    def notes(self) -> str:
        return ("Live from the South African Government website (gov.za): each Act as published in the Government "
                "Gazette (as enacted, not consolidated), search by keyword; ids are gov.za page paths. "
                + ("Consolidated provisions: filter source=lexifina (Lexifina's record, not the official publisher). "
                   if lexifina.enabled() else "")
                + f"Terms: {QUOTE}")

    def supports(self, method: str) -> bool:
        return Jurisdiction.supports(self, method)

    def _lex_ok(self) -> None:
        if not lexifina.enabled():
            raise SourceError(lexifina.OFF)

    async def search_legislation(self, query, *, limit, page, filters):
        if not (query or "").strip():
            raise BadRequest("give search words, e.g. 'expropriation'.")
        src = str(filters.get("source") or "gov.za").strip().lower()
        if src not in ("gov.za", "govza", "lexifina"):
            raise BadRequest("source must be 'gov.za' or 'lexifina'.")
        if src == "lexifina":
            self._lex_ok()
            return await super().search_legislation(query, limit=limit, page=page, filters={})
        start = (page - 1) * limit
        first, off = start // _ROWS, start % _ROWS
        rows = await _page(query.strip()[:128], first)
        total = first * _ROWS + len(rows) if len(rows) < _ROWS else None
        if len(rows) == _ROWS and off + limit > _ROWS:
            more = await _page(query.strip()[:128], first + 1)
            rows += more
            total = (first + 1) * _ROWS + len(more) if len(more) < _ROWS else None
        hits = rows[off:off + limit]
        note = (f"gov.za's own keyword search over Acts, in its order. {KIND} {TERMS_NOTE}")
        if not hits and page == 1 and lexifina.enabled():
            res = await super().search_legislation(query, limit=limit, page=page, filters={})
            res.note = f"gov.za found no Act for these words; these are Lexifina's record instead. {res.note} {TERMS_NOTE}"
            return res
        return Results(items=hits, total=total, note=note)

    async def get_legislation_toc(self, id):
        if _is_lexifina(id):
            self._lex_ok()
            return await super().get_legislation_toc(id)
        raise BadRequest("gov.za Acts are Gazette PDFs and a Gazette may interleave languages, so Fontes cannot list their "
                         "provisions reliably; use get_legislation_text for the whole Act, or search with "
                         "source=lexifina for an id with provisions. " + KIND + " " + TERMS_NOTE)

    async def get_legislation_provision(self, id, provision):
        if _is_lexifina(id):
            self._lex_ok()
            return await super().get_legislation_provision(id, provision)
        raise BadRequest("gov.za Acts are Gazette PDFs and a Gazette may interleave languages, so Fontes cannot pick out one "
                         "provision reliably; use get_legislation_text for the whole Act, or search with "
                         "source=lexifina for an id with provisions. " + KIND + " " + TERMS_NOTE)

    async def get_legislation_text(self, id):
        if _is_lexifina(id):
            self._lex_ok()
            return await super().get_legislation_text(id)
        pid = _id(id)
        title, number, pdf, text, note = await _act(pid)
        return LawText(id=pid, title=title, text=text, url=f"{SITE}/documents/{pid}", as_of="",
                       metadata={k: v for k, v in (("Act", number), ("Gazette PDF", pdf)) if v},
                       note=f"{note}{KIND} {TERMS_NOTE}")
