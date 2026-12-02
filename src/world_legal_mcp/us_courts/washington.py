"""Washington Supreme Court and Court of Appeals slip opinions, read from the courts' own site (www.courts.wa.gov).

What was checked (2026-12-01 and 2026-12-02):
  * robots.txt: the "User-agent: *" group disallows only a few other paths (/_mm/, /content/Briefs/ and the
    like). /opinions/ is not among them and no Crawl-delay is set, so the project's default spacing applies.
  * The only terms-like page is the "Privacy and Disclaimer Notices" (https://www.courts.wa.gov/?fa=home.notice).
    It says nothing about copying or automated access; it says the State does not warrant the accuracy,
    reliability or timeliness of the information ("you do so at your own risk") and that the public may read or
    download the information on the site. No copyright or terms-of-use page was found. Nothing here claims
    permission beyond those words. The separate LexisNexis site that the court links for published opinions is
    never requested.
  * The opinions page says: the site holds slip opinions filed after 2013-02-22; a slip opinion is not
    necessarily the final text and can be changed by later court orders; superseded ones are marked with a red
    asterisk and a cover sheet.

Sources (all on one host, no key):
  * the 14-day list   /opinions/index.cfm?fa=opinions.recent
  * the RSS feeds     rssSCOpinionsFeed.cfm and the Division I, II and III feeds (published and unpublished)
  * the PDFs          the link the list or feed gives for each opinion (read from the link, never built)
The court's keyword search was not usable by a plain client, so there is no keyword search: search_caselaw only
matches case names and docket numbers in the list and the feeds.

Ids (the part after "us-court/washington/"): the file id the court uses for the opinion, for example
"1045794" (docket 104,579-4 without commas and hyphen). A docket such as "104,579-4" or "60033-1-II" is accepted
too, but only when it is found in the list or a feed. When the list holds two different PDFs under one id, the
PDF file name picks one ("1045794@<file name>").
The PDF's own header must show the same docket, otherwise nothing is returned.
"""
from __future__ import annotations

import re
import time
from urllib.parse import quote, unquote, urljoin, urlsplit

from lxml import etree
from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.courts.wa.gov"
HOSTS = [HOST]
BASE = f"https://{HOST}"
LIST_URL = f"{BASE}/opinions/index.cfm?fa=opinions.recent"
PAGE = f"{BASE}/opinions/"
FEEDS = [f"{BASE}/opinions/{n}" for n in (
    "rssSCOpinionsFeed.cfm", "rssDivIOpinionsFeed.cfm", "rssDivIUnpublishedOpinionsFeed.cfm",
    "rssDivIIOpinionsFeed.cfm", "rssDivIIUnpublishedOpinionsFeed.cfm",
    "rssDivIIIOpinionsFeed.cfm", "rssDivIIIUnpublishedOpinionsFeed.cfm")]
MIN_INTERVAL: dict[str, float] = {}   # the site states no crawl delay: the project default spacing applies
_TTL = 600.0
_MAX_PDF = 5 * 2**20
_NOTICE = f"{BASE}/?fa=home.notice"

SOURCE = Source(
    name="Washington Courts: Supreme Court and Court of Appeals slip opinions",
    url=PAGE,
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt sets no Crawl-delay and the site states no limit; the project's default spacing "
                "between requests applies (checked 2026-12)"),
    terms_url=_NOTICE,
    commercial_use=None,
    warning=("Slip opinions, as posted by the courts: a slip opinion is not necessarily the courts' final text "
             "and later court orders can change it (superseded ones carry a red asterisk and a cover sheet on "
             "the court's page, and should not be cited). Only opinions filed in about the last 14 days that "
             "the court's list and RSS feeds show can be reached here; older opinions are out of reach and "
             "there is no keyword search of opinion text. The State's notice warrants no accuracy, reliability "
             "or timeliness ('at your own risk'); it names no terms on copying or automated reading, and no "
             "terms-of-use page was found."),
    official=True,
)

_ID_NUM = re.compile(r"^\d{5,8}$")
_ID_DOCKET = re.compile(r"^(?:no\.?\s*)?(\d{1,3}(?:,\d{3})+|\d{2,6})-(\d)(?:-(I{1,3}))?$", re.I)
_ID = re.compile(r"^\s*([^@]+?)\s*(?:@\s*(.+?)(?:\.pdf)?)?\s*$", re.I)
_DOCKET_IN_PDF = re.compile(r"\b(\d{1,3}(?:,\d{3})+|\d{5,6})-(\d)\b")
_DATE = re.compile(r"([A-Za-z]{3})[A-Za-z]*\.?\s+(\d{1,2}),\s*(\d{4})")
_MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
_FILE_ID = re.compile(r"filename=(\d+)[A-Za-z]*\b")

_cache: dict[str, tuple[float, object]] = {}


def _date_iso(s: str) -> str:
    m = _DATE.search(s or "")
    mo = _MONTHS.get(m.group(1).lower()) if m else None
    return f"{int(m.group(3)):04d}-{mo:02d}-{int(m.group(2)):02d}" if m and mo else ""


def _pdf_url(href: str) -> str | None:
    """The PDF link as the court gives it (it can hold spaces), restricted to /opinions/pdf/ on this host."""
    u = urlsplit(urljoin(BASE + "/opinions/", (href or "").strip()))
    if u.hostname != HOST or not u.path.lower().startswith("/opinions/pdf/") or not u.path.lower().endswith(".pdf"):
        return None
    return f"{BASE}{quote(unquote(u.path), safe='/')}"


def _stem(url: str) -> str:
    return unquote(url.rsplit("/", 1)[1])[:-4]


def _digits(docket: str) -> str:
    return re.sub(r"\D", "", docket)


def _court(division: str) -> str:
    return f"Washington Court of Appeals, Division {division}" if division else "Washington Supreme Court"


def _item(fid: str, docket: str, title: str, date: str, url: str, division: str, status: str, contains: str) -> dict:
    return {"fid": fid, "docket": docket, "name": title, "date": date, "url": url, "stem": _stem(url),
            "division": division, "status": status, "contains": contains}


def _parse_list(data: bytes) -> list[dict]:
    try:
        root = lhtml.fromstring(data)
    except (etree.ParserError, etree.XMLSyntaxError, ValueError) as e:
        raise SourceError(f"Washington opinions list: not readable ({e})", "format") from e
    items, level, status = [], "", ""
    for el in root.xpath("//h3 | //strong[not(ancestor::table)] | //table[contains(@class,'listTable')]"):
        if el.tag == "h3":
            level = "S" if "Supreme" in el.text_content() else ("C" if "Appeals" in el.text_content() else "")
            status = ""
        elif el.tag == "strong":
            t = _http.clean(el.text_content())
            if "Unpublished" in t:
                status = "Unpublished"
            elif "Published in Part" in t:
                status = "Published in part"
            elif "Published" in t:
                status = "Published"
        else:
            for tr in el.xpath(".//tr[td and not(td[contains(@class,'columnHeading')])]"):
                tds = tr.xpath("./td")
                a = tr.xpath(".//a[contains(@href,'showOpinion')]")
                pdf = tr.xpath(".//a[contains(@href,'/pdf/')]")
                m = _FILE_ID.search(a[0].get("href", "")) if a else None
                url = _pdf_url(pdf[0].get("href")) if pdf else None
                if not (m and url and len(tds) >= 4):
                    continue   # a row without a file id and a PDF link is not addressable
                docket = _http.clean(a[0].text_content()).replace(",", "")
                division = _http.clean(tds[2].text_content()) if level == "C" and len(tds) >= 5 else ""
                items.append(_item(m.group(1), docket, _http.clean(tds[-2].text_content()),
                                   _date_iso(tds[0].text_content()), url, division, status,
                                   _http.clean(tds[-1].text_content())))
    if not items:
        raise SourceError("Washington opinions list: no opinions found in it", "format")
    return items


def _parse_feed(data: bytes) -> list[dict]:
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    try:
        root = etree.fromstring(data, parser)
    except etree.XMLSyntaxError as e:
        raise SourceError(f"Washington feed: not readable ({e})", "format") from e
    chan = _http.clean(root.findtext("channel/title") or "")
    dm = re.search(r"Division (I{1,3})\b", chan)
    division = dm.group(1) if dm else ""
    status = "Unpublished" if "Unpublished" in chan else ("Published" if division else "")
    items = []
    for it in root.iter("item"):
        m = _FILE_ID.search(it.findtext("link") or "")
        pm = re.search(r'href="([^"]+)"', it.findtext("description") or "")
        url = _pdf_url(pm.group(1)) if pm else None
        title = _http.clean(it.findtext("title") or "")
        if not (m and url and " -- " in title):
            continue
        date = ""
        pub = re.search(r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})", it.findtext("pubDate") or "")
        if pub and pub.group(2).lower() in _MONTHS:
            date = f"{pub.group(3)}-{_MONTHS[pub.group(2).lower()]:02d}-{int(pub.group(1)):02d}"
        # the docket in a feed title can be mangled (10457-4 for 104579-4): not used, the PDF header gives it
        items.append(_item(m.group(1), "", title.split(" -- ", 1)[1], date, url, division, status, ""))
    return items


async def _list() -> list[dict]:
    hit = _cache.get("list")
    if hit and time.monotonic() - hit[0] < _TTL:
        return hit[1]
    r = await _http.get_or_raise(LIST_URL, "Washington opinions list", max_bytes=3 * 2**20)
    items = _parse_list(r.content)
    _cache["list"] = (time.monotonic(), items)
    return items


async def _feeds() -> tuple[list[dict], list[str]]:
    hit = _cache.get("feeds")
    if hit and time.monotonic() - hit[0] < _TTL:
        return hit[1]
    items, failed = [], []
    for u in FEEDS:
        try:
            r = await _http.get_or_raise(u, "Washington opinions feed", max_bytes=2 * 2**20)
            items += _parse_feed(r.content)
        except (NotFound, SourceError):
            failed.append(u.rsplit("/", 1)[1])
    out = (items, failed)
    _cache["feeds"] = (time.monotonic(), out)
    return out


def _merge(listed: list[dict], fed: list[dict]) -> list[dict]:
    """The list wins; a feed item is added only when its file id and PDF are not already there."""
    seen = {(i["fid"], i["url"]) for i in listed}
    out = list(listed)
    for i in fed:
        if (i["fid"], i["url"]) not in seen:
            seen.add((i["fid"], i["url"]))
            out.append(i)
    return out


def _dups(items: list[dict]) -> set[str]:
    seen, dup = {}, set()
    for i in items:
        if seen.setdefault(i["fid"], i["url"]) != i["url"]:
            dup.add(i["fid"])
    return dup


def _hit_id(i: dict, dups: set[str]) -> str:
    return f"{i['fid']}@{i['stem']}" if i["fid"] in dups else i["fid"]


def _shown_docket(i: dict) -> str:
    return f"{i['docket']}-{i['division']}" if i["docket"] and i["division"] else i["docket"]


_STATUS = ("Slip opinions: a slip opinion is not necessarily the courts' final text and later court orders "
           "can change it (superseded ones carry a red asterisk and a cover sheet on the court's page). "
           "The State disclaims the accuracy, reliability and timeliness of the information on its site.")


def _note(items: list[dict], failed: list[str], feeds_read: bool) -> str:
    dates = sorted(i["date"] for i in items if i["date"])
    span = f" ({dates[0]} to {dates[-1]})" if dates else ""
    src = "the court's 14-day list and its RSS feeds" if feeds_read else "the court's 14-day list"
    n = (f"{_STATUS} Only opinions in {src} can be reached, {len(items)} items{span}; older opinions are out "
         f"of reach here and there is no keyword search of opinion text. One PDF can hold the majority opinion "
         f"together with concurring and dissenting opinions (and sometimes orders).")
    if failed:
        n += " These feeds could not be read this time: " + ", ".join(failed) + "."
    return n


def _norm_id(raw: str) -> tuple[str, str, str]:
    """(file id digits, division or '', PDF stem or '') from a user id; BadRequest when not a Washington id."""
    m = _ID.match(raw or "")
    if not m:
        raise BadRequest(_BAD)
    body, stem = m.group(1).strip(), (m.group(2) or "").strip()
    if _ID_NUM.match(body):
        return body, "", stem
    d = _ID_DOCKET.match(body)
    if d:
        return _digits(d.group(1)) + d.group(2), (d.group(3) or "").upper(), stem
    raise BadRequest(_BAD)


_BAD = ("Washington ids look like 1045794 (the court's file id) or the docket, such as 104,579-4 or "
        "60033-1-II. Only opinions in the court's 14-day list and RSS feeds can be read; search by case name "
        "or docket number to find the id.")


async def get_decision(id: str) -> Decision:
    fid, div, stem = _norm_id(id)

    def pick(items):
        f = [i for i in items if i["fid"] == fid]
        if div:
            f = [i for i in f if i["division"] == div]
        return f

    items = await _list()
    found = pick(items)
    failed: list[str] = []
    if not found:
        fed, failed = await _feeds()
        items = _merge(items, fed)
        found = pick(items)
    if not found:
        more = " These feeds could not be read: " + ", ".join(failed) + "." if failed else ""
        raise NotFound(f"Washington: {id.strip()} is not in the court's 14-day opinion list or RSS feeds; "
                       f"older opinions are not reachable here.{more}")
    if stem:
        found = [i for i in found if i["stem"] == stem]
        if not found:
            raise NotFound(f"Washington: no {fid} with PDF {stem} in the court's list or feeds.")
    elif len({i["url"] for i in found}) > 1:
        opts = ", ".join(f"{i['name']} ({_hit_id(i, {fid})})" for i in found)
        raise BadRequest(f"Washington: the list holds {fid} under more than one PDF; pick one by id: {opts}.")
    i = found[0]
    r = await _http.get_or_raise(i["url"], "Washington opinion PDF", max_bytes=_MAX_PDF)
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:
        raise SourceError(f"Washington opinion PDF could not be read ({type(e).__name__}); open {i['url']} "
                          f"directly.", "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {i['url']} directly.", "format")
    head = text[:3500]
    seen = [_digits(a) + b for a, b in _DOCKET_IN_PDF.findall(head)]
    if fid not in seen:
        raise SourceError(f"The court's list gives this PDF as {i['fid']} but the PDF's own header does not show "
                          f"that docket; nothing is returned. Open {i['url']} to check.", "mismatch")
    shown = ""
    for a, b in _DOCKET_IN_PDF.findall(head):
        if _digits(a) + b == fid:
            mm = re.search(re.escape(a) + "-" + b + r"(?:-(I{1,3}))?\b", head)
            shown = f"{a}-{b}" + (f"-{mm.group(1)}" if mm and mm.group(1) else "")
            break
    shown = shown.replace(",", "") or _shown_docket(i)
    contains = f" The court lists the file as: {i['contains']}." if i["contains"] else ""
    note = (f"{_STATUS} {i['status'] + ' opinion. ' if i['status'] else ''}The PDF can hold the majority opinion "
            f"together with concurring and dissenting opinions (and sometimes orders); read all of it.{contains} "
            f"Date is the filing date the court's list or feed gives.")
    meta = {"Source file": i["url"], "Division": i["division"] or "Supreme Court",
            "Text status": "Slip opinion from the court's site; later court orders can change it"}
    if i["status"]:
        meta["Publication status"] = i["status"]
    return Decision(id=_hit_id(i, _dups(items)), title=i["name"], text=text, url=i["url"], court=_court(i["division"]),
                    date=i["date"], case_number=shown, metadata=meta, note=note)


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    listed = await _list()
    fed, failed = await _feeds()
    items = _merge(listed, fed)
    dups = _dups(items)

    def fold(s: str) -> str:
        return _http.fold_ascii_ws(s.replace(",", ""))

    words = [_digits(w.split("-")[0]) + w.split("-")[1] if re.fullmatch(r"\d{2,6}-\d(?:-i{1,3})?", w) else w
             for w in fold(query).split()]
    hay = [(i, fold(f"{i['name']} {_shown_docket(i)} {i['fid']}")) for i in items]
    hits = [i for i, h in hay if all(w in h for w in words)]
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=_hit_id(i, dups), title=i["name"], court=_court(i["division"]), date=i["date"],
                       case_number=_shown_docket(i), url=i["url"]) for i in hits[start:start + limit]]
    note = (_note(items, failed, True) + " This matches case names and docket numbers only, not the text of the "
            "opinions; a feed item has no docket in the search until its PDF is opened.")
    if not hits:
        note += (" Nothing matched in the listing. This is NOT a finding that no opinion deals with the "
                 "subject: only case names and docket numbers were searched, not the text of opinions, and "
                 "only the court's 14-day list and feeds.")
    return Results(items=out, total=len(hits), incomplete=True, note=note)
