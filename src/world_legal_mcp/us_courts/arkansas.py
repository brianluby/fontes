"""Arkansas Supreme Court and Court of Appeals opinions, read from the courts' own opinions site (opinions.arcourts.gov).

Source and what was checked (2026-12-03):
  * robots.txt on opinions.arcourts.gov: "User-agent: BUbiNG / Disallow: /" (one named crawler) and, for
    "User-agent: *", four disallowed paths: /icm/icm/en/item/120620/index.do, /icm/icm/en/120620/1/document.do,
    /icm/icm/en/item/111322/index.do, /icm/icm/en/111322/1/document.do. No Crawl-delay. The paths used here
    (/ark/supremecourt/..., /ark/courtofappeals/..., /ark/en/a/s/index.do) are not disallowed. robots.txt on
    www.arcourts.gov disallows /search/ and admin paths only.
  * Terms: the only terms page is https://www.arcourts.gov/policies (linked "Policies" in the footer of every
    page). It says "The Arkansas Judiciary web site does not warrant the accuracy, reliability or timeliness
    of any information published on the Arkansas Judiciary website" and "Any person or entity that relies on
    any information obtained from this system does so at their own risk." Its "Acceptable Use and Linking
    Policy" says "You may not capture Arkansas Judiciary web site pages within frames or present Arkansas
    Judiciary content as your own." It says nothing about automated access, copying or re-use of opinions.
  * The site is a Lexum "Norma/Decisia" site. It documents no API; the item pages, the PDFs and the
    site's own search form (GET /ark/en/a/s/index.do?cont=...) are what a visitor uses. This module makes
    one such request per user request, no caching, no sweeps.
  * The pages load a DataDome script (js.datadome.co). Nothing here works around it: any non-200 answer is
    returned as an error.

Ids (the part after "us-court/arkansas/"): "sc-293739" (Supreme Court) or "ca-524821" (Court of Appeals):
the court and the site's own item number (the number in .../item/524821/index.do). get_decision reads the item
page (title, date, neutral citation, docket) and the PDF, and returns the opinion only when the PDF's own
first lines show the item's neutral citation (or, for opinions without one, its docket number).
Search is the site's full-text search over opinions of both courts (25 results per site page).
"""
from __future__ import annotations

import re
import datetime
from urllib.parse import urlencode

from lxml import html as lh

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "opinions.arcourts.gov"
HOSTS = [HOST]
BASE = f"https://{HOST}"
MIN_INTERVAL = {HOST: 1.0}
COURTS = {"sc": ("supremecourt", "Arkansas Supreme Court", "Supreme Court"),
          "ca": ("courtofappeals", "Arkansas Court of Appeals", "Court of Appeals")}
_PAGE = 25
_MAX_PDF = 5 * 2**20
_MAX_PAGE = 2 * 2**20
_MAX_ITEM = 5 * 2**20
_POLICIES = "https://www.arcourts.gov/policies"

SOURCE = Source(
    name="Arkansas Judiciary: Supreme Court and Court of Appeals opinions",
    url=f"{BASE}/ark/en/nav.do",
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt on opinions.arcourts.gov sets no Crawl-delay and does not disallow the opinion "
                "paths used here; we wait 1 s between requests (our own choice, checked 2026-12)"),
    terms_url=_POLICIES,
    commercial_use=None,
    warning=("Opinions as posted by the courts (PDF). The court's policies page says: \"The Arkansas Judiciary "
             "web site does not warrant the accuracy, reliability or timeliness of any information published "
             "on the Arkansas Judiciary website\" and \"Any person or entity that relies on any information "
             "obtained from this system does so at their own risk.\" It also says: \"You may not capture "
             "Arkansas Judiciary web site pages within frames or present Arkansas Judiciary content as your "
             "own.\" It says nothing about automated access or copying; the site publishes no API, so each "
             "request here reads one search page or one opinion, nothing is stored. Syllabus lists and "
             "opinions that are not in the court's list are not returned. Not yet tested live by Fontes; the site was "
             "checked by hand on 2026-12-03."),
    official=True,
)

_ID = re.compile(r"^\s*(sc|ca)-(\d{1,9})\s*$", re.I)


def _norm(s: str) -> str:
    return re.sub(r"[\s.]+", "", s or "").lower()


def _iso(s: str) -> str:
    m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*$", s or "")
    if not m:
        return ""
    try:
        return datetime.date(int(m[3]), int(m[1]), int(m[2])).isoformat()
    except ValueError:
        return ""


def _doc_url(slug: str, item: str) -> str:
    return f"{BASE}/ark/{slug}/en/{item}/1/document.do"


def _txt(el) -> str:
    return _http.clean(el.text_content()) if el is not None else ""


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Arkansas ids look like sc-293739 (Supreme Court) or ca-524821 (Court of Appeals): "
                         "the court and the opinion's item number on opinions.arcourts.gov.")
    key, item = m[1].lower(), str(int(m[2]))
    slug, court, court_word = COURTS[key]
    r = await _http.get_or_raise(f"{BASE}/ark/{slug}/en/item/{item}/index.do?iframe=true",
                                 "Arkansas opinion page", max_bytes=_MAX_ITEM)
    root = lh.fromstring(r.content)
    title = _txt(root.find(".//h3[@class='title']"))
    meta = {}
    for tr in root.iter("tr"):
        lab, val = tr.find("td[@class='label']"), tr.find("td[@class='metadata']")
        if lab is not None and val is not None:
            meta[_txt(lab)] = _txt(val)
    if not title and not meta:   # the site answers an unknown item with a 200 page that has no opinion in it
        raise NotFound(f"Arkansas: the courts' site has no opinion with item number {item} (it answered with a "
                       "page that shows no opinion).")
    if not title or "Court" not in meta:
        raise SourceError("Arkansas opinion page: title or court not found in it.", "format")
    if court_word.lower() not in meta["Court"].lower():
        raise SourceError(f"Arkansas: item {item} is listed under {meta['Court']}, not the {court_word}; "
                          "nothing is returned.", "mismatch")
    neutral, docket = meta.get("Neutral Citation", ""), meta.get("Docket Number", "")
    url = _doc_url(slug, item)
    p = await _http.get_or_raise(url, "Arkansas opinion PDF", max_bytes=_MAX_PDF)
    try:
        text = _http.pdf_text(p.content)
    except Exception as e:
        raise SourceError(f"Arkansas opinion PDF could not be read ({type(e).__name__}); open {url} directly.",
                          "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {url} directly.", "format")
    head = _norm(text[:1500])
    proof = neutral or docket
    if not proof or not re.search(re.escape(_norm(proof)) + r"(?!\d)", head):
        raise SourceError(f"The court's page for item {item} says {proof or 'nothing to check against'} but the "
                          f"PDF's own first lines do not show it; nothing is returned. Open {url} to check.",
                          "mismatch")
    info = {"Neutral citation": neutral, "Docket number": docket, "Author": meta.get("Author", ""),
            "Opinion type": meta.get("Opinion Type", ""), "Disposition": meta.get("Disposition", ""),
            "Term": meta.get("Term", ""), "County": meta.get("County", ""),
            "Text status": "Opinion PDF as posted on the court's site"}
    return Decision(id=f"{key}-{item}", title=title, text=text, url=url, court=court, date=_iso(meta.get("Date", "")),
                    case_number=docket, metadata={k: v for k, v in info.items() if v},
                    note="Opinion as posted on the court's site (PDF); the court does not warrant its accuracy.")


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    q = _http.clean(query)
    if not q:
        raise BadRequest("Arkansas: give search words, for example a case name or a phrase.")
    params = {"cont": q, "iframe": "true"}
    if page > 1:
        params["page"] = str(page)
    r = await _http.get_or_raise(f"{BASE}/ark/en/a/s/index.do?{urlencode(params)}", "Arkansas search",
                                 max_bytes=_MAX_PAGE)
    root = lh.fromstring(r.content)
    h2 = " ".join(_txt(x) for x in root.iter("h2"))
    tm = re.search(r"([\d,]+)\s+result", h2)
    total = int(tm[1].replace(",", "")) if tm else 0
    out = []
    for li in root.iter("li"):
        a = li.find(".//span[@class='title']/a")
        href = a.get("href", "") if a is not None else ""
        im = re.match(r"/ark/(supremecourt|courtofappeals)/en/item/(\d+)/index\.do", href)
        if not im:
            continue
        key = "sc" if im[1] == "supremecourt" else "ca"
        cite = li.find(".//span[@class='citation']")
        rep = li.find(".//span[@class='report-citation']")
        snip = li.find(".//p[@class='snippet']")
        out.append(DecisionHit(
            id=f"{key}-{im[2]}", title=_txt(a), court=COURTS[key][1],
            date=_iso(_txt(li.find(".//span[@class='publicationDate']"))),
            case_number=_txt(cite) or _txt(rep),
            snippet=re.sub(r"\s*\[\.\.\.\]\s*", " ... ", _txt(snip)).strip(),
            url=_doc_url(im[1], im[2])))
    if not out and total:
        raise SourceError("Arkansas search page: results are announced but could not be read.", "format")
    note = (f"Full-text search of the opinions of the Arkansas Supreme Court and Court of Appeals on the courts' "
            f"own site, {_PAGE} results per site page (page {max(page, 1)}); results are as the site ranks "
            f"them, and the site's own search syntax (quotes, AND, OR) applies. The site also lists syllabus "
            f"pages and older opinions with report citations only.")
    return Results(items=out[:limit], total=total, note=note)
