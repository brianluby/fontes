"""Maryland Code (statutes), live from the Maryland General Assembly (mgaleg.maryland.gov).

Checked 2026-12-02 (12 requests to mgaleg.maryland.gov; the saved pages are the evidence):
  * robots.txt (https://mgaleg.maryland.gov/robots.txt) answers HTTP 404, so there is no robots file: no Disallow and
    no Crawl-delay. The project default spacing is used.
  * Terms: no terms-of-use, disclaimer or copyright page was found. The footer links only Contact Us, Visit, About the
    General Assembly, Accessibility and the Privacy Notice (which speaks only of data collected about visitors).
    The page https://mgaleg.maryland.gov/mgawebsite/Laws/About says: "This page accesses the Code of Maryland
    (Statutes) ... as compiled and maintained by the Department of Legislative Services", that "the "official"
    compilation of the laws (Chapters) enacted at each session of the General Assembly is published by the State as
    the "Laws of Maryland", commonly referred to as the "Session Laws"", and that the Code "is accepted as
    "evidence" of the law in all State courts ... However, in the event of a conflict between the Code and the
    Session Laws, the Session Laws prevail." Nothing read speaks to automated access, commercial use or AI use, so
    those stay None. The footer pages Contact, Visit, About the General Assembly and Accessibility were not read.
  * Kinds of URL used:
      https://mgaleg.maryland.gov/mgawebsite/Laws/StatuteText?article=<code>&section=<section>
          a normal web page: the Statutes page opens it, and the site's own share buttons carry this exact URL.
      https://mgaleg.maryland.gov/mgawebsite/api/Laws/GetSections?articleCode=<code>&enactments=false
          an undocumented JSON endpoint behind the site (the Statutes page's own JavaScript calls it to fill its
          Sections drop-down); no public API documentation was seen. Robots and terms are silent, so it is used for
          the table of contents only.
  * The article list (code and name) is the drop-down of https://mgaleg.maryland.gov/mgawebsite/Laws/Statutes as
    saved on 2026-12-02 (ARTICLES below). Codes: g + two letters for the 35 code articles (gcr = Criminal Law,
    gcl = Commercial Law), c0 and c1..c20 for the Constitution (c0 = Declaration of Rights).
  * A section page: <div id="StatuteText"> with a first line "Article - Criminal Law", then "§3–202." (with an
    en dash) and the text, paragraphs separated by two <br>. There is no section title on the page; the
    Previous/Next buttons are left out. The page shows no edition date and no history lines. The site's Statutes
    page says its default view is "statutes in effect as of January 1st of this year" (the "No" choice to
    "Include enactments of the last session"). The section page URL carries no such option, so which view it shows
    was not tested; the TOC asks for enactments=false, the "No" choice.
  * A section that does not exist answers HTTP 200 with <label>File Not Found</label> in the same div. Repealed and
    reserved sections are not on the site at all (the section list skips them, e.g. Criminal Law 2-202), so a
    repealed section reads as File Not Found and this module cannot tell it from one that never existed.
  * Id shapes seen: Criminal Law 1-101, 3-101.1, 14-104; Health - General 7-12A-01, 7.5-5A-03.2; Declaration of Rights 1.
"""
from __future__ import annotations

import json
import re

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "mgaleg.maryland.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
BASE = f"https://{HOST}/mgawebsite/Laws/StatuteText"
LIST = f"https://{HOST}/mgawebsite/api/Laws/GetSections"
MAX_BYTES = 5 * 2**20

ARTICLES = {
    'gag': 'Agriculture',
    'gab': 'Alcoholic Beverages and Cannabis',
    'gbo': 'Business Occupations and Professions',
    'gbr': 'Business Regulation',
    'gcl': 'Commercial Law',
    'gca': 'Corporations and Associations',
    'gcs': 'Correctional Services',
    'gcj': 'Courts and Judicial Proceedings',
    'gcr': 'Criminal Law',
    'gcp': 'Criminal Procedure',
    'gec': 'Economic Development',
    'ged': 'Education',
    'gel': 'Election Law',
    'gen': 'Environment',
    'get': 'Estates and Trusts',
    'gfl': 'Family Law',
    'gfi': 'Financial Institutions',
    'ggp': 'General Provisions',
    'ghg': 'Health - General',
    'gho': 'Health Occupations',
    'ghs': 'Housing and Community Development',
    'ghu': 'Human Services',
    'gin': 'Insurance',
    'gle': 'Labor and Employment',
    'glu': 'Land Use',
    'glg': 'Local Government',
    'gnr': 'Natural Resources',
    'gps': 'Public Safety',
    'gpu': 'Public Utilities',
    'grp': 'Real Property',
    'gsf': 'State Finance and Procurement',
    'gsg': 'State Government',
    'gsp': 'State Personnel and Pensions',
    'gtg': 'Tax - General',
    'gtp': 'Tax - Property',
    'gtr': 'Transportation',
    'c0': 'Declaration of Rights',
    'c1': 'I - Elective Franchise',
    'c2': 'II - Executive Department',
    'c3': 'III - Legislative Department',
    'c4': 'IV - Judiciary Department',
    'c5': "V - Attorney-General and State's Attorneys",
    'c6': 'VI - Treasury Department',
    'c7': 'VII - Sundry Officers',
    'c8': 'VIII - Education',
    'c9': 'IX - Militia and Military Affairs',
    'c11': 'XI - City of Baltimore',
    'c11a': 'XI-A - Local Legislation',
    'c11b': 'XI-B - City of Baltimore - Land Development and Redevelopment',
    'c11c': 'XI-C - Off-Street Parking',
    'c11d': 'XI-D - Port Development',
    'c11e': 'XI-E - Municipal Corporations',
    'c11f': 'XI-F - Home Rule for Code Counties',
    'c11g': 'XI-G - City of Balt. - Resid. Rehab. & Comm. Financing Loans',
    'c11h': 'XI-H - City of Baltimore - Residential Financing Loans.',
    'c11i': 'XI-I - City of Baltimore - Industrial Financing Loans.',
    'c12': 'XII - Public Works',
    'c13': 'XIII - New Counties',
    'c14': 'XIV - Amendments to the Constitution',
    'c15': 'XV - Miscellaneous',
    'c16': 'XVI - The Referendum',
    'c17': 'XVII - Quadrennial Elections',
    'c18': 'XVIII - Provisions of Limited Duration',
    'c19': 'XIX - Video Lottery Terminals',
    'c20': 'XX - Cannabis',
}

OFFICIAL_NOTE = ("This is the Code of Maryland as compiled by the Department of Legislative Services, not the "
                 "official law. According to https://mgaleg.maryland.gov/mgawebsite/Laws/About the official laws "
                 "are the Session Laws (Laws of Maryland); the Code is accepted as evidence of the law in State "
                 "courts, and the Session Laws prevail if they conflict with it.")

SOURCE = Source(
    "Code of Maryland (Maryland General Assembly, Department of Legislative Services)",
    f"https://{HOST}/mgawebsite/Laws/Statutes",
    covers=("legislation",),
    licence="No terms-of-use, disclaimer or copyright page was found on mgaleg.maryland.gov, and robots.txt does "
            "not exist (HTTP 404). Nothing read speaks to automated access, commercial use or AI use",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; no robots.txt, so no Crawl-delay; the project default spacing is used, no 429 seen in the "
               "12 requests of the 2026-12 check",
    terms_url=f"https://{HOST}/mgawebsite/Laws/About",
    warning="This is the Code of Maryland as compiled by the Department of Legislative Services, not the official "
            "law: the official laws are the Session Laws (Laws of Maryland), the Code is accepted as evidence of "
            "the law in State courts, and the Session Laws prevail if they conflict (Laws page of the site, About). "
            "Repealed sections are not on the site, so they read as not found. The pages carry no section titles "
            "and no edition date, and this source has no word search.",
    official=True)

_CODE_SECTION = re.compile(r"[0-9]{1,3}(?:\.[0-9]{1,2})?-(?:[0-9]{1,3}[A-Z]-)?[0-9]{1,4}(?:\.[0-9]{1,3})?")
_CONST_SECTION = re.compile(r"[0-9]{1,3}")
_PARENS = re.compile(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$")
_DASHES = str.maketrans({"‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "−": "-"})


def _article(id_: str) -> str:
    s = _http.clean(id_).lower()
    if s not in ARTICLES:
        raise BadRequest(f"A Maryland law id is an article code such as gcr (Criminal Law), gcl (Commercial Law) or "
                         f"c0 (Declaration of Rights); got {id_!r}. Codes: "
                         + ", ".join(f"{k} {v}" for k, v in ARTICLES.items()))
    return s


def _section(article: str, label: str) -> tuple[str, str]:
    """(section number, subsection asked for or ''), after taking off a citation prefix."""
    s = _http.clean(label).translate(_DASHES)
    s = re.sub(r"(?i)^(md\.?\s*code(?:\s*ann\.?)?,?\s*[A-Za-z&.' -]*?\s+(?=§|[0-9]))", "", s) \
        if re.match(r"(?i)md\.?\s*code", s) else s
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§)\s*", "", s).strip()
    sub = ""
    m = _PARENS.search(s)
    if m:
        sub, s = m[0].strip(), s[:m.start()].strip()
    s = s.upper()
    pat = _CONST_SECTION if article.startswith("c") else _CODE_SECTION
    if pat.fullmatch(s):
        return s, sub
    shape = "a number such as 1" if article.startswith("c") else "a number such as 3-202, 3-101.1 or 7-12A-01"
    raise BadRequest(f"A Maryland provision in {ARTICLES[article]} is {shape} (got {label!r}). "
                     "Other shapes were not seen on the site and are not guessed.")


async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The General Assembly's site could not be reached for {what} ({type(e).__name__}); "
                          "try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: the General Assembly's site says it could not be found. Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The General Assembly's site failed for {what} (HTTP {r.status_code})", r.status_code)
    return r


def _note(extra: str = "") -> str:
    return ((extra + " " if extra else "")
            + "The page shows no edition date; the site's default view is the statutes in effect as of January 1st "
              "of this year. " + OFFICIAL_NOTE + " The page has no section title and no history line.")


def _paragraphs(box) -> list[str]:
    for row in box.xpath(".//div[contains(concat(' ', normalize-space(@class), ' '), ' row ')]"):
        _drop_keep_tail(row)
    for br in box.xpath(".//br"):
        br.tail = "\n" + (br.tail or "")
    raw = box.text_content()
    return [p for p in (_http.clean(x) for x in raw.split("\n")) if p]


def _drop_keep_tail(el) -> None:
    parent = el.getparent()
    tail = el.tail or ""
    prev = el.getprevious()
    if prev is not None:
        prev.tail = (prev.tail or "") + tail
    else:
        parent.text = (parent.text or "") + tail
    parent.remove(el)


def _box(r, what: str, url: str):
    try:
        doc = lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The General Assembly's page for {what} could not be read (empty or not a web page); "
                          f"open {url}", r.status_code) from None
    boxes = doc.xpath("//div[@id='StatuteText']")
    if len(boxes) != 1:
        raise SourceError(f"The General Assembly's page for {what} is in a layout this adapter does not know; "
                          f"open {url} to read it", r.status_code)
    return boxes[0]


def _article_ok(line: str, article: str) -> bool:
    name = ARTICLES[article]
    if not line.startswith("Article - "):
        return False
    shown = line[len("Article - "):].strip()
    return shown == name if article.startswith("g") else shown.endswith(name)


async def get_legislation_provision(id: str, provision: str) -> Provision:
    art = _article(id)
    num, sub = _section(art, provision)
    url = f"{BASE}?article={art}&section={num}"
    what = f"{ARTICLES[art]} section {num}"
    r = await _get(url, what)
    box = _box(r, what, url)
    if _http.text(box) == "File Not Found":
        raise NotFound(f"Maryland Code, {ARTICLES[art]} Article, section {num} was not found on the General "
                       f"Assembly's site (repealed sections are not on the site either). Check {url}")
    paras = _paragraphs(box)
    if len(paras) < 3 or not _article_ok(paras[0], art):
        raise SourceError(f"The General Assembly's page for {what} showed "
                          f"{paras[0] if paras else 'nothing'} instead of the {ARTICLES[art]} article; nothing is "
                          f"returned. Open {url}", r.status_code)
    m = re.fullmatch(r"§\s*(.+?)\.?", paras[1].translate(_DASHES))
    if not m or m[1].upper() != num:
        raise SourceError(f"The General Assembly's page for {what} showed {paras[1][:40]!r} instead; nothing is "
                          f"returned. Open {url}", r.status_code)
    body = paras[2:]
    subnote = (f"You asked for {sub} of section {num}; the whole section is returned, read {sub} inside it."
               if sub else "")
    text = "\n\n".join([f"**§{num}.**", *body])
    return Provision(law_id=art, law_title=f"Maryland Code, {ARTICLES[art]} Article", provision=num, text=text,
                     url=url, as_of="", note=_note(subnote))


async def get_legislation_toc(id: str) -> Toc:
    art = _article(id)
    url = f"{LIST}?articleCode={art}&enactments=false"
    what = f"the section list of {ARTICLES[art]}"
    r = await _get(url, what)
    try:
        rows = json.loads(r.text)
        nums = [str(x["DisplayText"]).strip() for x in rows]
    except Exception:
        raise SourceError(f"The General Assembly's list for {what} is not in the shape this adapter knows; "
                          f"nothing is returned. Open https://{HOST}/mgawebsite/Laws/Statutes", r.status_code) from None
    pat = _CONST_SECTION if art.startswith("c") else _CODE_SECTION
    if not nums or any(not pat.fullmatch(n) for n in nums):
        raise SourceError(f"The General Assembly's list for {what} was empty or held a section number in a shape "
                          f"not seen before; nothing is returned. Open https://{HOST}/mgawebsite/Laws/Statutes",
                          r.status_code)
    entries = [TocEntry(f"§{n}", 0, n) for n in nums]
    return Toc(id=art, title=f"Maryland Code, {ARTICLES[art]} Article", url=f"https://{HOST}/mgawebsite/Laws/Statutes",
               entries=entries,
               note=_note("Only section numbers are listed: the site gives no section titles. Repealed sections "
                          "are not listed."))
