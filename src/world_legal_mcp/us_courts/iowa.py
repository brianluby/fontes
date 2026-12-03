"""Iowa Supreme Court and Court of Appeals opinions, read from the court's own site (www.iowacourts.gov).

Source and what was checked (2026-12-02):
  * robots.txt on www.iowacourts.gov: "User-agent: *" with "Content-Signal: search=yes,ai-train=no,
    use=reference" and "Allow: /"; named crawlers (ClaudeBot, GPTBot, ...) are disallowed; the last
    group is "User-agent: *" with "Crawl-delay: 30" and an empty "Disallow:". We wait 30 s between
    requests to this host. Nothing here trains a model: opinions are fetched on request, shown to the
    person asking, and not stored.
  * No terms-of-use page was found. The footer links a Privacy Policy (it says the Online Court Records
    are the public portions of the official docket; nothing on automated access) and says
    "(c) 2026 Iowa Judicial Branch. All Rights Reserved."
  * The site has its own keyword search (/search?q=...), keyless, 10 results a page. It matches the case
    pages (title, summary), not the full text of the PDFs. Case pages exist per docket number and court:
    /iowa-courts/supreme-court/supreme-court-opinions/case/24-1568 and
    /iowa-courts/court-of-appeals/court-of-appeals-court-opinions/case/22-1671. Each links the opinion
    PDF (/courtcases/<n>/embed/SupremeCourtOpinion or .../CourtAppealsOpinion). An unknown docket gives
    a real HTTP 404.

Ids (the part after "us-court/iowa/"):
  "supreme-24-1568"   Iowa Supreme Court opinion in docket 24-1568
  "appeals-22-1671"   Iowa Court of Appeals opinion in docket 22-1671
The docket number is the court's own; the court prefix is needed because one docket number can have both
a Court of Appeals and a Supreme Court opinion. The PDF's own header must show the same docket number and
the same court, otherwise nothing is returned.
"""
from __future__ import annotations

import re
from urllib.parse import quote_plus, urlsplit

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.iowacourts.gov"
HOSTS = [HOST]
BASE = f"https://{HOST}"
MIN_INTERVAL = {HOST: 30.0}
COURT_SUPREME = "Iowa Supreme Court"
COURT_APPEALS = "Iowa Court of Appeals"
_MAX_PDF = 5 * 2**20

_KINDS = {
    "supreme": {"court": COURT_SUPREME, "page": "/iowa-courts/supreme-court/supreme-court-opinions/case/",
                "pdf": "SupremeCourtOpinion", "head": r"supreme\s+court\s+of\s+iowa|iowa\s+supreme\s+court"},
    "appeals": {"court": COURT_APPEALS,
                "page": "/iowa-courts/court-of-appeals/court-of-appeals-court-opinions/case/",
                "pdf": "CourtAppealsOpinion", "head": r"court\s+of\s+appeals\s+of\s+iowa|iowa\s+court\s+of\s+appeals"},
}

SOURCE = Source(
    name="Iowa Judicial Branch: Supreme Court and Court of Appeals opinions",
    url=f"{BASE}/iowa-courts/supreme-court/supreme-court-opinions/",
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt sets Crawl-delay: 30 for all robots; we wait 30 s between requests (read "
                "2026-12-02), so a search plus one opinion takes about a minute"),
    terms_url=f"{BASE}/privacy-policy/",
    commercial_use=None,
    warning=("Opinions as posted by the Iowa Judicial Branch (PDF); the court's site says nothing on "
             "whether they are the official text. Supreme Court and Court of Appeals only. No terms-of-use "
             "page was found: the footer says All Rights Reserved and the privacy policy says nothing "
             "about automated access. robots.txt allows crawling with a 30 second delay and a content "
             "signal of search=yes, ai-train=no, use=reference, and the court expressly reserves its "
             "rights. That signal is not permission for other uses. This server only fetches an opinion "
             "when you ask and stores nothing; the maintainer should decide whether that fits the "
             "court's reservation. The search matches case names and the court's summaries, not the full text. Each "
             "request takes 30 seconds."),
    official=True,
    ai_use=None,   # the AI opt-out is only in robots.txt (content signal ai-train=no): noted in the warning, not applied
)

_ID = re.compile(r"^\s*(supreme|appeals)[\s:/_-]*(\d{2})\s*[-\u2013]\s*(\d{4})\s*$", re.I)
_DOCKET = re.compile(r"(\d{2})\s*[-\u2010-\u2015]\s*(\d{4})")
_PATH = re.compile(r"/(supreme-court-opinions|court-of-appeals-court-opinions)/case/(\d{2}-\d{4})$")
_KIND_OF = {"supreme-court-opinions": "supreme", "court-of-appeals-court-opinions": "appeals"}


def _norm(s: str) -> str:
    return re.sub(r"[\u2010-\u2015]", "-", s)


def _tree(data: bytes):
    try:
        return lhtml.fromstring(data)
    except Exception as e:
        raise SourceError(f"Iowa page not readable ({type(e).__name__})", "format") from e


def _parse_case(data: bytes, kind: str, docket: str) -> dict:
    """The case page: title, publication date and PDF link of this court's opinion, checked against the docket."""
    t = _tree(data)
    title = _http.clean(" ".join(t.xpath("//title/text()")))
    if f"Case No. {docket}" not in _norm(title):
        raise SourceError(f"Iowa case page does not show docket {docket} (title: {title[:80]}); nothing is "
                          f"returned.", "mismatch")
    heads = [_http.clean(h.text_content()) for h in t.xpath("//div[contains(@class,'case-details-section-wrapper')]//h2")]
    name = next((h for h in heads if h and h not in ("Supreme Court", "Court of Appeals", "Other Information")), "")
    want = _KINDS[kind]["pdf"]
    links = [a for a in t.xpath("//a[@href]") if a.get("href", "").endswith(f"/embed/{want}")]
    if not links:
        raise NotFound(f"Iowa: docket {docket} has a page on the court's site but no {_KINDS[kind]['court']} "
                       f"opinion PDF on it.")
    a = links[0]
    href = a.get("href")
    if not re.fullmatch(r"/courtcases/\d+/embed/" + want, href):
        raise SourceError("Iowa case page: unexpected opinion link; nothing is returned.", "format")
    # The "Date Published" and "Opinion Number" fields sit in the same block as the link.
    block = a.getparent()
    date = number = ""
    for _ in range(4):
        if block is None:
            break
        txt = _http.clean(block.text_content())
        m = re.search(r"Opinion Number:\s*(\S+)\s*Date Published:\s*([A-Za-z]{3,9} \d{1,2}, \d{4})", txt)
        if m:
            number, date = m.group(1), _date(m.group(2))
            break
        block = block.getparent()
    if number and _norm(number) != docket:
        raise SourceError(f"Iowa case page: opinion number {number} differs from docket {docket}; nothing is "
                          f"returned.", "mismatch")
    return {"title": name, "date": date, "url": BASE + href}


_MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct",
                                        "nov", "dec"), 1)}


def _date(s: str) -> str:
    m = re.match(r"([A-Za-z]{3})[a-z]*\s+(\d{1,2}),\s*(\d{4})", s or "")
    if not m or m.group(1).lower() not in _MONTHS:
        return ""
    return f"{m.group(3)}-{_MONTHS[m.group(1).lower()]:02d}-{int(m.group(2)):02d}"


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Iowa ids look like supreme-24-1568 (Supreme Court) or appeals-22-1671 (Court of "
                         "Appeals): the court, then the docket number from the court's site.")
    kind, docket = m.group(1).lower(), f"{m.group(2)}-{m.group(3)}"
    k = _KINDS[kind]
    page_url = BASE + k["page"] + docket
    r = await _http.get_or_raise(page_url, f"Iowa {k['court']} docket {docket}", max_bytes=2 * 2**20)
    info = _parse_case(r.content, kind, docket)
    p = await _http.get_or_raise(info["url"], "Iowa opinion PDF", max_bytes=_MAX_PDF)
    try:
        text = _http.pdf_text(p.content)
    except Exception as e:
        raise SourceError(f"Iowa opinion PDF could not be read ({type(e).__name__}); open {info['url']} "
                          f"directly.", "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {info['url']} directly.", "format")
    head = _norm(text[:1500])
    nums = {f"{a}-{b}" for a, b in _DOCKET.findall(re.sub(r"(?i)\bNo\.?\s*", "", "\n".join(
        ln for ln in head.splitlines() if re.match(r"\s*(No\.|Nos\.)", ln, re.I))))}
    if docket not in nums or not re.search(k["head"], head, re.I):
        raise SourceError(f"The PDF behind {kind}-{docket} does not show that docket number and court in its "
                          f"own header; nothing is returned. Open {info['url']} to check.", "mismatch")
    note = ("Opinion as posted by the Iowa Judicial Branch (PDF). Date is the publication date on the court's "
            "case page.")
    return Decision(id=f"{kind}-{docket}", title=info["title"], text=text, url=info["url"], court=k["court"],
                    date=info["date"], case_number=docket,
                    metadata={"Docket": docket, "Case page": page_url, "Source file": info["url"]}, note=note)


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    q = _http.clean(query or "")
    if not q:
        raise BadRequest("Iowa search needs a query: words from a case name or the court's summary.")
    page = max(page, 1)
    r = await _http.get_or_raise(f"{BASE}/search?q={quote_plus(q)}&sortby=relevance&page={page}",
                                 "Iowa court search", max_bytes=2 * 2**20)
    t = _tree(r.content)
    seen, hits = set(), []
    for a in t.xpath("//div[contains(@class,'search-field-title')]//a[@href]"):
        pm = _PATH.search(urlsplit(a.get("href")).path)
        label = _http.clean(a.text_content())
        lm = re.match(r"Case No\.\s*(\d{2}-\d{4}):\s*(.*)$", _norm(label))
        if not pm or not lm or lm.group(1) != pm.group(2):
            continue   # not an opinion page (oral-argument schedule, summaries, briefs) or odd label
        kind = _KIND_OF[pm.group(1)]
        hid = f"{kind}-{pm.group(2)}"
        if hid in seen:
            continue
        seen.add(hid)
        hits.append(DecisionHit(id=hid, title=lm.group(2).strip(), court=_KINDS[kind]["court"], date="",
                                case_number=pm.group(2), url=BASE + urlsplit(a.get("href")).path))
    note = ("Hits are the Iowa Judicial Branch's own site search (title and summary of Supreme Court and "
            f"Court of Appeals opinion pages, page {page} of the site's results; other kinds of pages are "
            "dropped, so a page can hold fewer than ten). It does not search the text of the opinions. The "
            "date is shown when you open the opinion. Ask for the next page for more.")
    if not hits:
        note += (" Nothing on this page matched. This is NOT a finding that no opinion deals with the "
                 "subject: only titles and summaries were searched.")
    return Results(items=hits[:limit], total=None, incomplete=True, note=note)
