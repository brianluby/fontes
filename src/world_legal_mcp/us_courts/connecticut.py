"""Connecticut Supreme and Appellate Court advance-release opinions, from the Judicial Branch site (www.jud.ct.gov).

Source and what was checked (2026-12-02):
  * robots.txt on www.jud.ct.gov: the "*" block disallows a few unrelated paths (none under
    /external/supapp/ except one old Appellate PDF, 70ap350.pdf). Named AI crawlers (GPTBot, ClaudeBot,
    anthropic-ai, PerplexityBot, CCBot and others) get "Disallow: /". Our User-Agent ("Fontes/...") is
    not named, so the "*" block applies to it.
  * Terms of use https://www.jud.ct.gov/terms.htm: "This Website was designed to be accessed by the
    average user to manually perform individual inquiries or searches for information. This Website was
    not designed to be subjected to high volume automated searches such as data mining, web mining, web
    harvesting, bulk extractions and/or any other similar conduct." Bulk data needs the Judicial Branch's
    authorization (https://jud.ct.gov/publicdata/). The maintainer decided that one opinion fetched per
    user request is not that conduct. So this module reads per request only: it keeps no copy of any list
    page or opinion between calls, a search reads at most two list pages (one per court for one year),
    a get_decision reads one list page (two for a bare docket number) and one PDF, and it waits 2 s
    between requests.
  * Lists: https://www.jud.ct.gov/external/supapp/archiveAROsup<YY>.htm (Supreme) and ...archiveAROap<YY>.htm
    (Appellate), one page per year, entries grouped under "Published in the (Connecticut) Law Journal
    of <date>", each a link to a PDF with the docket number (SC21169, AC48345) and the case name.
  * Each PDF has a text layer. Its first lines carry the court's own docket in brackets, "(SC 21169)",
    and "officially released <date>"; that header must show the requested docket or nothing is returned.
  * Layout (checked on one Supreme and one Appellate PDF, see tests/fixtures/us_ct_layout.txt): the court's
    copyright notice, the case caption and docket, the judges, "Argued ... officially released ...", then
    the syllabus (Appellate) and "Procedural History", the counsel lines, and a line that reads only
    "Opinion" followed by the opinion ("PER CURIAM." or "WESTBROOK, J."). The notice says the syllabus and
    procedural history are copyrighted by the Secretary of the State, so they are never returned: the text
    starts at the line after "Opinion". The docket is checked on the whole header before anything is cut.
    If no such line is found, no text is returned, only the metadata and the PDF link.
  * Only advance-release opinions of the year pages are reachable here. The archive pages list the
    opinions the court posts; the Connecticut Reports and Appellate Reports text is the official one.

Ids (the part after "us-court/connecticut/"):
  "2026-SC21169"   year of the list page plus the court's docket number (also "2026-SC-21169", "2026 SC 21169")
  "SC21169"        a bare docket number: the current year's list is tried, then the year before
For a joint entry the court lists several dockets ("AC48812, AC48835"): the first one is the id and any
of them finds it. Separate opinions (concurrence, dissent), orders and appendices are listed in the
metadata of their opinion, not returned as opinions of their own.
"""
from __future__ import annotations

import datetime
import html
import re

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.jud.ct.gov"
HOSTS = [HOST]
BASE = f"https://{HOST}/external/supapp/"
MIN_INTERVAL = {HOST: 2.0}
COURTS = {"supreme": ("SC", "Supreme Court of Connecticut", "archiveAROsup"),
          "appellate": ("AC", "Appellate Court of Connecticut", "archiveAROap")}
COURT = "Connecticut Supreme Court and Appellate Court"
_MAX_PDF = 5 * 2**20
_MAX_LIST = 3 * 2**20
_FIRST_YEAR = 2000

TERMS_URL = "https://www.jud.ct.gov/terms.htm"
SOURCE = Source(
    name="Connecticut Judicial Branch: Supreme and Appellate Court advance release opinions",
    url="https://www.jud.ct.gov/external/supapp/aro.htm",
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt sets no Crawl-delay; its '*' block does not cover these pages. We wait 2 s "
                "between requests and keep nothing between calls (our own choice, 2026-12)"),
    terms_url=TERMS_URL,
    commercial_use=None,
    warning=("The Judicial Branch's terms (www.jud.ct.gov/terms.htm) say: \"This Website was not designed to "
             "be subjected to high volume automated searches such as data mining, web mining, web harvesting, "
             "bulk extractions and/or any other similar conduct.\" Requests here are made one at a time on "
             "behalf of a user: a search reads one or two list pages, an opinion one list page and one PDF; "
             "nothing is stored between calls. Advance-release opinions are subject to modification and "
             "technical correction; the Connecticut Reports and Appellate Reports are authoritative. The "
             "court's notice on each PDF says the syllabus and procedural history that appear in the Law "
             "Journal and the official reports are copyrighted by the Secretary of the State and may not be "
             "reproduced or distributed without written permission of the Commission on Official Legal "
             "Publications, so they are left out: the text starts where the opinion itself begins, and if "
             "that point cannot be found only the link to the PDF is given. Search matches case names and docket numbers on the current year's lists (or the "
             "year you filter), not the text of opinions."),
    official=True,
)

_DOCKET = re.compile(r"^(SC|AC)\s*(\d{4,6})$", re.I)
_ID = re.compile(r"^\s*(?:(\d{4})\s*[-\s/]\s*)?(SC|AC)[\s-]*(\d{4,6})\s*$", re.I)
_HEAD = re.compile(r"Published in the (?:Connecticut )?Law Journal of ([A-Za-z]+ \d{1,2}, \d{4}):", re.I)
_LINK = re.compile(r'<a\s+href="(Cases/[^"]+\.pdf)"[^>]*>\s*([^<]*?)\s*</a>\s*-\s*([^<]*)', re.I)
_OPINION = re.compile(r"^Opinion[ \t]*$", re.M)
_OPINION_WITHIN = 12000       # the opinion starts within the first pages; later "Opinion" lines are not trusted
_RELEASED = re.compile(r"officially\s+released\s+([A-Z][a-z]+)\s+(\d{1,2}),\s+(\d{4})")


def _year() -> int:
    return datetime.date.today().year


def _list_url(court: str, year: int) -> str:
    return f"{BASE}{COURTS[court][2]}{year % 100:02d}.htm"


def _iso(s: str) -> str:
    try:
        return datetime.datetime.strptime(re.sub(r"\s+", " ", s).strip(), "%B %d, %Y").date().isoformat()
    except ValueError:
        return ""


def _parse_list(page: str, court: str, year: int) -> list[dict]:
    """Opinions of one list page: main entries only, with the separate opinions attached."""
    prefix = COURTS[court][0]
    events = sorted([(m.start(), "h", m) for m in _HEAD.finditer(page)] +
                    [(m.start(), "l", m) for m in _LINK.finditer(page)], key=lambda e: e[0])
    date, rows, extras = "", {}, {}
    for _, kind, m in events:
        if kind == "h":
            date = _iso(m.group(1))
            continue
        url, label, name = BASE + m.group(1), html.unescape(_http.clean(m.group(2))), html.unescape(_http.clean(m.group(3)))
        parts = [p.strip() for p in label.split(",")]
        if all(_DOCKET.match(p) for p in parts):
            dockets = [f"{_DOCKET.match(p).group(1).upper()}{_DOCKET.match(p).group(2)}" for p in parts]
            if dockets[0] in rows and rows[dockets[0]]["url"] != url:
                rows[dockets[0]]["dup"] = True
                continue
            rows[dockets[0]] = {"id": f"{year}-{dockets[0]}", "dockets": dockets, "name": name, "url": url,
                                "date": date, "court": court, "year": year, "extras": [], "dup": False}
        else:
            m2 = re.match(rf"^({prefix}\d{{4,6}})\s+(.+)$", label)
            if m2:
                extras.setdefault(m2.group(1), []).append((m2.group(2).strip(), url))
    for r in rows.values():
        for d in r["dockets"]:
            r["extras"] += extras.get(d, [])
    return list(rows.values())


async def _list(court: str, year: int) -> list[dict]:
    url = _list_url(court, year)
    r = await _http.get(url, max_bytes=_MAX_LIST)
    if r.status_code == 404:
        raise NotFound(f"Connecticut: the court has no {COURTS[court][1]} opinion list for {year} ({url}).")
    if r.status_code != 200:
        raise SourceError(_http.error("Connecticut Judicial Branch", "the opinion list could not be read",
                                      r.status_code, f"Open {url} directly."), r.status_code)
    items = _parse_list(r.content.decode("utf-8", "replace"), court, year)
    if not items:
        raise SourceError(f"Connecticut: no opinions found on {url}; the page layout may have changed.", "format")
    return items


def _key(d: str) -> str:
    return re.sub(r"\s+", "", d).upper()


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Connecticut ids look like 2026-SC21169 (year of the court's list plus the docket "
                         "number; SC = Supreme Court, AC = Appellate Court). A bare SC21169 tries this year's "
                         "list, then last year's.")
    pre = m.group(2).upper()
    docket = f"{pre}{m.group(3)}"
    court = "supreme" if pre == "SC" else "appellate"
    now = _year()
    years = [int(m.group(1))] if m.group(1) else [now, now - 1]
    if years[0] < _FIRST_YEAR or years[0] > now:
        raise NotFound(f"Connecticut: there is no list for {years[0]}.")
    hit = None
    for y in years:
        try:
            items = await _list(court, y)
        except NotFound:
            continue
        hit = next((i for i in items if docket in i["dockets"]), None)
        if hit:
            break
    if not hit:
        raise NotFound(f"Connecticut: {docket} is not on the court's advance-release list for "
                       f"{' or '.join(str(y) for y in years)}.")
    if hit["dup"]:
        raise BadRequest(f"Connecticut: the list shows {docket} with more than one PDF; open "
                         f"{_list_url(court, hit['year'])} to choose.")
    r = await _http.get(hit["url"], max_bytes=_MAX_PDF)
    if r.status_code == 404:
        raise NotFound(f"Connecticut: the list names {hit['url']} for {docket} but the court has no such file.")
    if r.status_code != 200:
        raise SourceError(_http.error("Connecticut Judicial Branch", "the opinion PDF could not be read",
                                      r.status_code, f"Open {hit['url']} directly."), r.status_code)
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:
        raise SourceError(f"Connecticut opinion PDF could not be read ({type(e).__name__}); open "
                          f"{hit['url']} directly.", "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {hit['url']} directly.", "format")
    head = text[:3500]
    shown = {_key(d) for d in re.findall(r"\b((?:SC|AC)\s*\d{4,6})\b", head)}
    if not shown & set(hit["dockets"]):
        raise SourceError(f"The court's list gives {docket} for this PDF but the PDF's own header does not show "
                          f"that docket number; nothing is returned. Open {hit['url']} to check.", "mismatch")
    date, note = hit["date"], "Date is the Law Journal date on the court's list."
    rm = _RELEASED.search(head)
    if rm:
        d = _iso(f"{rm.group(1)} {rm.group(2)}, {rm.group(3)}")
        if d:
            date, note = d, "Date is the 'officially released' date printed in the opinion."
    cut = _OPINION.search(text, 0, _OPINION_WITHIN)
    if cut:
        body = text[cut.end():].strip()
    else:
        body = ""
    meta = {"Docket": ", ".join(hit["dockets"]), "Court list": _list_url(court, hit["year"]),
            "Source file": hit["url"],
            "Text status": "Advance-release opinion from the court's site; the Connecticut Reports and "
                           "Appellate Reports are authoritative"}
    for label, url in hit["extras"]:
        meta[label] = url
    if body:
        omitted = "The syllabus and procedural history that precede the opinion are left out (see the warning)."
    else:
        body = f"Syllabus boundary not found; read the opinion at {hit['url']}"
        omitted = ("The line where the opinion begins could not be found in this PDF, so no text is returned "
                   "(the syllabus and procedural history are copyrighted); read the opinion at the link.")
    return Decision(
        id=hit["id"], title=hit["name"], text=body, url=hit["url"], court=COURTS[court][1], date=date,
        case_number=", ".join(hit["dockets"]), metadata=meta,
        note=("Advance-release opinion as posted by the court, subject to modification and technical correction; "
              "the Connecticut Reports and Appellate Reports are authoritative. The syllabus and procedural "
              "history are copyrighted by the Secretary of the State, so they are not reproduced here. "
              + omitted + " " + note))


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    f = filters or {}
    year = f.get("year") or f.get("date_from", "")[:4] or _year()
    try:
        year = int(year)
    except (TypeError, ValueError):
        raise BadRequest("Connecticut: the year filter must be a four-digit year.") from None
    if year < _FIRST_YEAR or year > _year():
        raise BadRequest(f"Connecticut: the court's lists run from {_FIRST_YEAR} to {_year()}.")
    want = str(f.get("court") or "").lower()
    if want and want not in COURTS:
        raise BadRequest("Connecticut: court must be 'supreme' or 'appellate'.")
    courts = [want] if want else list(COURTS)
    items: list[dict] = []
    for c in courts:
        items += await _list(c, year)
    words = _http.fold_ascii_ws(query).split()
    hits = [i for i in items
            if all(w in _http.fold_ascii_ws(f"{i['name']} {' '.join(i['dockets'])}") for w in words)]
    hits.sort(key=lambda i: i["date"], reverse=True)
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=i["id"], title=i["name"], court=COURTS[i["court"]][1], date=i["date"],
                       case_number=", ".join(i["dockets"]), url=i["url"]) for i in hits[start:start + limit]]
    note = (f"Advance-release opinions of the Connecticut {' and '.join(c.title() for c in courts)} Court list "
            f"for {year}, read live from the court's own list page. This matches case names and docket numbers "
            f"only, not the text of opinions; pass filters year and court to look elsewhere.")
    if not hits:
        note += (" Nothing matched. This is NOT a finding that no opinion deals with the subject: only case "
                 "names and docket numbers on that year's list were searched.")
    return Results(items=out, total=len(hits), incomplete=True, note=note)
