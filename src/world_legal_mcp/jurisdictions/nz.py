"""New Zealand legislation, live from the Parliamentary Counsel Office (PCO): the New Zealand
Legislation API (search, versions) and the XML it links on legislation.govt.nz. Needs your own
free API key (env WLM_NZ_LEGISLATION_KEY). Without a key this adapter IS the Lexifina one it
replaces: every method, flag and note below falls through to it, so New Zealand does not go dark.

Verified 2026-11-30 (a real key, about 30 requests):
  * Docs: api.legislation.govt.nz/docs (OpenAPI). Key as header `X-Api-Key` or query `api_key`;
    only the header is used here. 401 {"error":"API key is required"} / {"error":"Invalid API key"}.
  * GET /v0/works/ (search_term, search_field title|content, legislation_type, legislation_status,
    page, per_page <= 100), GET /v0/works/{work_id}/versions/ (sort desc, newest first),
    GET /v0/versions/{version_id}/. They return metadata and links only: no text. An unknown work id
    answers 200 with an empty list. Ids: `act_public_2020_31`; version ids add `_en_2026-10-08`.
  * The XML link (www.legislation.govt.nz/act/public/2020/31/en/latest.xml) answers 200
    application/xml with the key in X-Api-Key; without it, a WAF challenge (202 with x-amzn-waf-action and an empty
    body, or 405 with a CAPTCHA page). That is not worked around: such an answer is reported as an error.
  * XML: root <act>/<regulation> with date.as.at ("nulldate" on regulations), <body> holding
    <part>/<subpart>/<prov> (label, heading, prov.body > subprov > para > text/label-para),
    <schedule.group> > <schedule>. Repealed provisions keep their number: Crimes Act 1961 has a live
    s 253 and a repealed s 253 (deletion-status="repealed"). Quoted wording of other Acts sits in
    <amend>, <instrument.amend>, <quote.in> or <skeleton.act>; it is never returned as the law's own.
  * Terms (legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/, read 2026-11-30): key
    personal to its holder (cl. 4-6), agency-published secondary legislation is a pilot and may be
    inaccurate (cl. 8), no copyright in legislation and free reproduction (cl. 10-12), 10,000
    requests per key per day and 2,000 per IP per 5 minutes (cl. 13-16).
  * robots.txt of www: Disallow /items/ and /*?. No www URL with a query string or under /items is requested.
  * Dated text (`date`): /v0/works/{id}/versions/ (per_page <= 100, paged on `total`) lists every version as
    {work}_en_{YYYY-MM-DD} (a second one the same day ends in a letter: the later letter is newer). The date
    is the version's as-at date, its first day; there is no end date, so a version lasts until the day before
    the next one. The newest version dated on or before the day is read from its own xml link. The list
    has no marker for the as-enacted text: it is the version whose XML has no ISO date.as.at (Crimes Act
    1961: 1961-11-01 as enacted, then nothing until 2007-09-03; regulations may carry "nulldate"). A day
    that falls on such a version is never answered with it: Not found, naming the next version.
"""
from __future__ import annotations

import datetime
import os
import re
import time
from collections import Counter
from urllib.parse import urlsplit

import httpx
from lxml import etree

from .. import _http, nz_cases
from ..base import BadRequest, Jurisdiction, NotFound, Source, SourceError, no_version
from ..models import LawHit, LawText, Provision, Results, Toc, TocEntry, Version
from ._lexifina_data import COUNTRIES
from .lexifina_countries import _Lexifina, source_for

ENV = "WLM_NZ_LEGISLATION_KEY"
API = "https://api.legislation.govt.nz"
WWW = "https://www.legislation.govt.nz"
_HOSTS = {"api.legislation.govt.nz", "www.legislation.govt.nz"}   # the only hosts that ever see the key
_ID = re.compile(r"(act|secondary-legislation)_[a-z-]+_~?\d{4}_~?[0-9A-Za-z-]+(_en_~?\d{4}-\d{2}-\d{2}[A-Z]*)?")
_QUOTED = {"amend", "instrument.amend", "quote.in", "skeleton.act", "skeletons"}   # other laws' wording
_SKIP = {"label", "notes", "history", "cf", "summary", "empowering-prov", "editorial-note"}
_AGENCY = ("Secondary legislation published by an agency comes from the PCO's pilot service and may be "
           "inaccurate or incomplete (API terms, clause 8); check the agency's own page.")
_docs: dict = {}      # id -> (monotonic time, (version record, XML root)); memory only
_DOC_TTL = 300

OFFICIAL = Source(
    "New Zealand Legislation (Parliamentary Counsel Office)", WWW, covers=("legislation",),
    licence="No copyright in New Zealand legislation (Copyright Act 1994 s 27; incorporated works "
            "excepted); the PCO asserts no compilation copyright; free to reproduce in any format if "
            "accurate and not misleading (API terms cl. 10-12)",
    commercial_use=True, ai_use=None,
    auth=f"free key: ask contact@pco.govt.nz for your own API key (env {ENV}); it is personal, never share it",
    rate_limit="documented: 10,000 requests/key/day (resets midnight NZ) and 2,000 per IP per 5 minutes "
               "(403 after); 1 s spacing here (API docs, 2026-11)",
    terms_url=f"{WWW}/learn-more/legislation-data/api-terms-of-use/",
    warning=_AGENCY + " Not legal advice.")
_LEX = source_for(COUNTRIES["nz"])
OPENLAW = Source(
    "OpenLaw NZ (unofficial; a charity)", "https://www.openlaw.nz/", covers=("caselaw",), official=False,
    licence="OpenLaw's page https://www.openlaw.nz/our-mission (read 2026-12-01) offers its database and API for "
            "non-commercial purposes, commercial use on request. API terms clause 3.6 (as read by the maintainer): no "
            "scraping, no databases or permanent copies, and no translating or derivative works without permission",
    commercial_use=False, ai_use=None,
    auth=f"your own key: get one at https://www.openlaw.nz/api-key and accept OpenLaw's terms (env {nz_cases.ENV})",
    rate_limit="unknown; 2 s spacing here, no 429 seen in the 40 requests probed (2026-12)",
    terms_url="https://s3-ap-southeast-2.amazonaws.com/assets.openlaw.nz/apiterms.pdf",
    warning="Not the official publisher; the copy ends in January 2024 (District Court ACC appeals: August "
            "2019); text extracted automatically from PDFs, so check the official judgment; check for "
            "suppression orders made after this copy. Details are in each answer's note.")


def _key() -> str:
    return os.environ.get(ENV, "").strip()


async def _get(url: str, params: dict | None = None) -> httpx.Response:
    """GET with the key in the X-Api-Key header, to the two PCO hosts only, over https, never followed
    to another URL, never with a query string on www. A firewall challenge or a bad key is an error."""
    u = urlsplit(url)
    host = (u.hostname or "").lower()
    if (u.scheme != "https" or host not in _HOSTS or (httpx.URL(url).host or "").lower() != host
            or u.username or u.password or u.port not in (None, 443) or "\\" in url
            or (host == "www.legislation.govt.nz" and (u.query or params or u.path.startswith("/items")))):
        raise SourceError("Fontes did not request that address: the New Zealand Legislation key is "
                          "only sent to https://api.legislation.govt.nz and https://www.legislation.govt.nz "
                          "pages without a query string.")
    if not re.fullmatch(r"[A-Za-z0-9._~+/=-]+", _key()):   # not echoed: it may be the secret itself
        raise SourceError(f"The value in {ENV} is not a valid API key: it must hold only letters, digits and "
                          ". _ ~ + / = - (no spaces or other characters). Check how it was pasted.", 401)
    try:
        r = await _http.get(url, params=params, headers={"X-Api-Key": _key()}, follow_redirects=False)
    except httpx.HTTPError as e:
        raise SourceError(f"New Zealand Legislation could not be reached ({type(e).__name__}); try again shortly",
                          "network") from None
    if r.headers.get("x-amzn-waf-action"):
        raise SourceError("The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge "
                          "or block instead of the data. Fontes does not solve challenges or change how it "
                          "identifies itself, and does not retry; open the official page in a browser instead.",
                          r.status_code)
    if r.status_code == 401:
        raise SourceError(f"New Zealand Legislation refused the API key in {ENV}: it is missing, wrong or "
                          "revoked. Check it, or ask contact@pco.govt.nz for a key.", 401)
    if r.status_code == 429:
        raise SourceError("New Zealand Legislation's daily limit for this key (10,000 requests) is reached; "
                          "it resets at midnight New Zealand time.", 429)
    if r.status_code == 403:
        raise SourceError("New Zealand Legislation refused the request (HTTP 403): this IP address may have "
                          "passed 2,000 requests in 5 minutes; try again in 5 minutes.", 403)
    if 300 <= r.status_code < 400:
        raise SourceError("New Zealand Legislation redirected the request; Fontes does not follow redirects "
                          "with your key.", r.status_code)
    if r.status_code != 200:
        raise SourceError(f"New Zealand Legislation request failed (HTTP {r.status_code})", r.status_code)
    return r


async def _api(path: str, params: dict | None = None) -> dict:
    r = await _get(f"{API}{path}", params)
    try:
        return r.json()
    except ValueError:
        raise SourceError("New Zealand Legislation did not answer JSON", r.status_code) from None


def _id(id) -> tuple[str, bool]:
    """(the id, True when it names one version)."""
    i = _http.clean(id)
    if not _ID.fullmatch(i):
        raise BadRequest("id is a New Zealand Legislation work id from search_legislation, e.g. "
                         "'act_public_2020_31' or 'secondary-legislation_pco-drafted_2020_194', or a version id "
                         "('act_public_2020_31_en_2026-10-08'). Bills and amendment papers are not read.")
    return i, "_en_" in i


def _agency(wid: str, rec: dict) -> bool:
    return "agency-drafted" in wid or rec.get("publisher") == "Agency"


def _fmt(rec: dict, kind: str) -> str:
    return next((f.get("url", "") for f in rec.get("formats") or [] if f.get("type") == kind), "")


def _vdate(version_id: str) -> str:
    m = re.search(r"_en_~?(\d{4}-\d{2}-\d{2})", version_id or "")
    return m[1] if m else ""


def _status(rec: dict) -> str:
    s = rec.get("act_status") or rec.get("instrument_status") or rec.get("legislation_status") or ""
    return s.replace("_", " ")


def _name(x) -> str:
    return etree.QName(x).localname if isinstance(x.tag, str) else ""


def _ws(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip()


def _inline(el) -> str:
    if el is None:
        return ""
    s = el.text or ""
    for c in el:
        if _name(c) and _name(c) not in _SKIP:
            s += f"**{_inline(c)}**" if _name(c) == "def-term" else _inline(c)
        s += c.tail or ""
    return s


def _blocks(el, out: list) -> None:
    """Markdown lines for the content of a container. Labels hold the hierarchy: (1), (a), (i)."""
    for c in el:
        t = _name(c)
        if not t or t in _SKIP:
            continue
        if t == "text":
            if s := _ws(_inline(c)):
                out.append(s)
        elif t in ("subprov", "label-para", "item"):
            lab = c.find("label")
            mark = _ws(_inline(lab)) if lab is not None and lab.get("denominator") != "no" else ""
            inner: list = []
            _blocks(c, inner)
            if mark:
                inner = [f"({mark}) {inner[0]}" if inner else f"({mark})", *inner[1:]]
            out += inner
        elif t in ("crosshead", "subprov.crosshead", "head3", "head4", "head5", "heading"):
            if s := _ws(_inline(c)):
                out.append(f"**{s}**")
        elif t in ("part", "subpart", "schedule"):
            kind = {"part": "Part", "subpart": "Subpart", "schedule": "Schedule"}[t]
            out.append(f"## {kind} {_ws(_inline(c.find('label')))} {_ws(_inline(c.find('heading')))}".replace("  ", " ").rstrip())
            _blocks(c, out)
        elif t == "prov":
            out += _prov(c)
        elif t == "table":
            out += _table(c)
        elif t in _QUOTED:
            inner = []
            _blocks(c, inner)
            out += [f"> {x}" for x in inner]
        else:
            _blocks(c, out)


def _cell(e) -> str:
    parts = [e.text or ""]
    for c in e:
        if _name(c) in ("para", "label-para", "subprov", "text", "table", "legtable"):
            inner: list = []
            _blocks([c], inner)
            parts.append(" ".join(inner))
        elif _name(c) and _name(c) not in _SKIP:
            parts.append(_inline(c))
        parts.append(c.tail or "")
    return _ws(" ".join(p for p in parts if p.strip())).replace("|", "/")


def _table(el) -> list:
    rows = [[_cell(e) for e in row.findall("entry")] for row in el.iter("row")]
    width = max((len(r) for r in rows), default=0)
    lines = ["| " + " | ".join(r + [""] * (width - len(r))) + " |" for r in rows]
    return ["\n".join(lines[:1] + ["|" + " --- |" * width] + lines[1:])] if lines else []


def _prov(p) -> list:
    """A section: heading line, then its wording (a repealed one: its repeal note)."""
    lab, head = _ws(_inline(p.find("label"))), _ws(_inline(p.find("heading")))
    out = [f"### {lab} {head}".rstrip()]
    body = p.find("prov.body")
    if body is not None:
        _blocks(body, out)
    if p.get("deletion-status"):
        out += [s for n in p.iter("history-note") if (s := _ws(_inline(n)))]
    return out


def _entries(root) -> list:
    """The law's own parts, sections and schedules, in order, as dicts; quoted wording of other laws is skipped."""
    out, body = [], root.find("body")
    if body is not None:
        for el in body.iter("part", "subpart", "prov", "crosshead"):
            anc = {_name(a) for a in el.iterancestors()}
            if not anc & _QUOTED and not (_name(el) == "crosshead" and "prov" in anc):
                out.append({"el": el, "level": sum(_name(a) in ("part", "subpart") for a in el.iterancestors())})
    for s in root.findall("schedule.group/schedule"):
        out.append({"el": s, "level": 0})
    live = Counter(_ws(_inline(e["el"].find("label"))) for e in out
                   if _name(e["el"]) == "prov" and not e["el"].get("deletion-status"))
    seen: Counter = Counter()
    for e in out:
        el, t = e["el"], _name(e["el"])
        lab, head = _ws(_inline(el.find("label"))), _ws(_inline(el.find("heading")))
        status = el.get("deletion-status", "")
        if t == "crosshead":
            key, e["title"] = "", _ws(_inline(el))
        elif t == "prov":
            key = f"{lab} ({status})" if status and live[lab] else lab
            e["title"] = f"{lab} {head}".rstrip() + (f" [{status}]" if status else "")
        else:
            key = f"Schedule {lab}" if t == "schedule" else ""
            e["title"] = f"{t.capitalize()} {lab} {head}".strip() + (f" [{status}]" if status else "")
        if key:
            seen[key] += 1
            e["key"] = key if seen[key] == 1 else f"{key} #{seen[key]}"
        else:
            e["key"] = ""
        e["label"], e["live_dups"] = lab, live[lab]
    return out


async def _doc(id: str):
    """(version record, XML root) of the newest version of a work, or of the version id given."""
    wid, is_ver = _id(id)
    hit = _docs.get(wid)
    if hit and time.monotonic() - hit[0] < _DOC_TTL:
        return hit[1]
    if is_ver:
        rec = await _api(f"/v0/versions/{wid}/")
    else:
        res = (await _api(f"/v0/works/{wid}/versions/", {"sort": "desc"})).get("results") or []
        if not res:
            raise NotFound(f"no New Zealand legislation with id {wid}; use an id from search_legislation.")
        rec = res[0]
    return await _read(wid, rec)


async def _read(wid: str, rec: dict):
    """Fetch and parse one version's XML; cached under `wid` (a work id, or a version id)."""
    work = rec.get("work_id") or wid
    xml = _fmt(rec, "xml")
    if _agency(work, rec) and urlsplit(xml).hostname != "www.legislation.govt.nz":
        links = ", ".join(f["url"] for f in rec.get("formats") or [] if f.get("url")) or "none given"
        raise SourceError(f"{rec.get('title', work)} is secondary legislation published by an agency on its own "
                          f"site, which Fontes does not read. {_AGENCY} Links from the API: {links}.")
    if not xml:
        raise SourceError(f"{rec.get('title', work)}: the API gives no XML link for this version.")
    r = await _get(xml)
    if "xml" not in r.headers.get("content-type", ""):
        raise SourceError("New Zealand Legislation did not answer XML (a block page?)", r.status_code)
    try:
        root = etree.fromstring(r.content, etree.XMLParser(resolve_entities=False, no_network=True))
    except etree.XMLSyntaxError:
        raise SourceError("New Zealand Legislation's XML could not be read", r.status_code) from None
    return _http.lru_put(_docs, wid, (time.monotonic(), (rec, root)), 3)[1]


async def _versions(wid: str) -> list:
    """Every version record of a work, newest first (a same-day second version, ending in a letter, first)."""
    out, seen, page = [], set(), 1
    while True:
        j = await _api(f"/v0/works/{wid}/versions/", {"sort": "desc", "per_page": 100, "page": page})
        res = j.get("results") or []
        out += [r for r in res if r.get("version_id") not in seen and not seen.add(r.get("version_id"))]
        if not res or len(out) >= (j.get("total") or 0):
            break
        page += 1
    return sorted((r for r in out if _vdate(r.get("version_id", ""))),
                  key=lambda r: (_vdate(r["version_id"]), r["version_id"]), reverse=True)


def _day_before(d: str) -> str:
    return (datetime.date.fromisoformat(d) - datetime.timedelta(days=1)).isoformat()


async def _dated(id: str, date: str):
    """(version record, XML root, Version) of the version in force on `date`, never an undated one."""
    wid, is_ver = _id(id)
    if is_ver:
        raise BadRequest("with `date` give the work id (e.g. 'act_public_1961_43'), not a version id.")
    vs = await _versions(wid)
    if not vs:
        raise NotFound(f"no New Zealand legislation with id {wid}; use an id from search_legislation.")
    i = next((k for k, r in enumerate(vs) if _vdate(r["version_id"]) <= date), None)
    if i is None:
        old = _vdate(vs[-1]["version_id"])
        no_version(date, "the oldest version", old, f"the source's versions of this law start on {old}")
    rec = vs[i]
    start = _vdate(rec["version_id"])
    newer = [_vdate(r["version_id"]) for r in vs[:i] if _vdate(r["version_id"]) > start]
    nxt = newer[-1] if newer else ""
    rec_id = rec["version_id"]
    hit = _docs.get(rec_id)
    rec, root = hit[1] if hit and time.monotonic() - hit[0] < _DOC_TTL else await _read(rec_id, rec)
    xd = root.get("date.as.at", "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", xd):
        no_version(date, "the next version" if nxt else "", nxt,
                   f"the source holds the text from {start} with no as-at date (the as-enacted text, or an "
                   "undated one), which it does not give for a later date"
                   + (f"; its next version is from {nxt}, and nothing in between" if nxt else ""))
    if xd > date:
        no_version(date, "the oldest version", xd, "the version found carries a later as-at date")
    today = _http.today()
    note = "" if xd == start else f"The version id says {start} but the XML says 'as at {xd}'; {xd} is shown."
    if date > today and not nxt:
        note = (note + " " if note else "") + (f"{date} is after today ({today}); this is the text in "
                                              "force today, and later amendments are not in it.")
    v = Version(id=rec_id, start=xd, end=_day_before(nxt) if nxt else "", label=f"As at {xd}",
                url=_fmt(rec, "html"), note=note, current=not nxt and xd <= today,
                kind="scheduled" if xd > today else "in_force", scope="instrument")
    return rec, root, v


def _meta(rec: dict, root) -> tuple[str, str, str]:
    """(title, as-at date, a note): the as-at date is the XML root's, checked against the version id."""
    title = rec.get("title") or _ws(_inline(root.find("cover/title"))) or rec.get("work_id", "")
    vd, xd = _vdate(rec.get("version_id", "")), root.get("date.as.at", "")
    notes = []
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", xd):
        at = xd
        if vd and vd != xd:
            notes.append(f"The XML says 'as at {xd}' but the version id says {vd}; {xd} is shown.")
    else:
        at = vd
        notes.append("This text carries no as-at date; the date shown is the version's, from its id.")
    if at > _http.today():
        notes.append(f"This version is dated {at}, in the future: it may not be in force yet.")
    if _agency(rec.get("work_id", ""), rec):
        notes.append(_AGENCY)
    return title, at, " ".join(notes)


class NewZealand(_Lexifina):
    code = "nz"
    name = COUNTRIES["nz"]["name"]
    aliases = ("new-zealand", "new zealand")
    _slug = COUNTRIES["nz"]["slug"]
    _coverage = COUNTRIES["nz"]["coverage"]
    min_interval = {"api.legislation.govt.nz": 1.0, "www.legislation.govt.nz": 1.0, nz_cases.HOST: 2.0}

    @property
    def languages(self):
        return ("en",) if _key() or nz_cases.key() else ()

    # The flags the server reads at call time, true to whichever source answers now.
    @property
    def via_lexifina(self) -> bool:
        return not _key() and not nz_cases.key()   # with only the OpenLaw key the case law is OpenLaw's

    @property
    def lexifina_legislation(self) -> bool:
        return not _key()

    @property
    def sources(self):
        return ((OFFICIAL,) if _key() else (_LEX,)) + ((OPENLAW,) if nz_cases.key() else ())

    @property
    def legislation_filters(self):
        if not _key():
            return {}
        return {"type": "act or secondary_legislation (default: both; Bills and amendment papers are not read)",
                "status": "in_force or not_in_force (default: both)",
                "search_in": "title (default) or content"}

    @property
    def gaps(self):
        g = self._gaps()
        if not nz_cases.key():
            return g
        return tuple(x for x in g if not x.startswith("Case law:")) + (
            "Case law: OpenLaw NZ (unofficial) by neutral citation or by Act and section only, no keyword "
            "search; its copy ends January 2024",)

    def _gaps(self):
        if not _key():
            return _Lexifina.gaps
        return ("Case law: not covered",
                "Bills and amendment papers: not read",
                "Agency-published secondary legislation: listed with its links; read only when its XML is "
                "on legislation.govt.nz, with a warning (the PCO's pilot service; it may be inaccurate "
                "or incomplete)",
                "Past versions before the PCO's first dated version (about 2007) and in the gap after the "
                "as-enacted text: not held; get_law_on_date and get_law_history read Lexifina's record "
                "(not the official publisher)")

    @property
    def dated_legislation(self) -> str:
        return ("every version the PCO lists, newest on or before the date, from its as-at date (about 2007 "
                "for most Acts; the as-enacted text has no as-at date and is never given for a later "
                "date); a date in a gap, or before the first version, gives Not found") if _key() else ""

    @property
    def samples(self):
        return ({"legislation_query": "Privacy Act 2020", "law_id": "act_public_2020_31", "provision": "13"}
                if _key() else {}) | ({"caselaw_query": "[2020] NZSC 122", "decision_id": "nzol:2020NZSC122"}
                                      if nz_cases.key() else {})

    @property
    def notes(self) -> str:
        return self._notes() + (" Case law: OpenLaw NZ (unofficial), with your own OpenLaw key (env "
                                f"{nz_cases.ENV}): a neutral citation, or an Act and section; no keyword search."
                                if nz_cases.key() else "")

    def _notes(self) -> str:
        if not _key():
            return _Lexifina.notes.fget(self)
        return ("Live from the Parliamentary Counsel Office (legislation.govt.nz) with your own API key. Ids are "
                "work ids ('act_public_2020_31'); provisions are section numbers ('13'), 'Schedule 1'.")

    def supports(self, method: str) -> bool:
        if method in ("search_caselaw", "get_decision"):
            return bool(nz_cases.key())
        return Jurisdiction.supports(self, method) if _key() else super().supports(method)

    async def search_caselaw(self, query, *, limit, page, filters):
        return await nz_cases.search(query, limit=limit, page=page)

    async def get_decision(self, id):
        return await nz_cases.get(id)

    async def search_legislation(self, query, *, limit, page, filters):
        if not _key():
            return await super().search_legislation(query, limit=limit, page=page, filters=filters)
        if not (query or "").strip():
            raise BadRequest("give search words, e.g. 'privacy'.")
        kinds = {"act": "act", "secondary_legislation": "secondary_legislation"}
        want = str(filters.get("type") or "").strip().lower()
        if want and want not in kinds:
            raise BadRequest("type must be 'act' or 'secondary_legislation'.")
        base = {"search_term": query, "search_field": str(filters.get("search_in") or "title").strip().lower()}
        if base["search_field"] not in ("title", "content"):
            raise BadRequest("search_in must be 'title' or 'content'.")
        if st := str(filters.get("status") or "").strip().lower():
            if st not in ("in_force", "not_in_force"):
                raise BadRequest("status must be 'in_force' or 'not_in_force'.")
            base["legislation_status"] = st

        async def rows(kind: str, start: int, n: int):
            """(items, total) of one legislation type, from offset `start`, at most n."""
            got, total, pg, skip = [], 0, start // 100 + 1, start % 100
            while n > 0:
                j = await _api("/v0/works/", {**base, "legislation_type": kind, "page": pg, "per_page": 100})
                total, res = j.get("total") or 0, j.get("results") or []
                got += res[skip:]
                skip, pg = 0, pg + 1
                if len(got) >= n or not res or (pg - 1) * 100 >= total:
                    break
            return got[:n], total

        start = (page - 1) * limit
        if want:
            items, total = await rows(want, start, limit)
        else:   # Acts first, then secondary legislation, as one list
            items, n_act = await rows("act", start, limit)
            more, n_sec = await rows("secondary_legislation", max(0, start - n_act), limit - len(items))
            items, total = items + more, n_act + n_sec
        hits, agency = [], False
        for w in items:
            v = w.get("latest_matching_version") or {}
            wid, ag = w.get("work_id", ""), _agency(w.get("work_id", ""), w)
            agency |= ag
            m = re.match(r"(act|secondary-legislation)_[a-z-]+_~?(\d{4})_~?(\w+)", wid)
            snip = [f"version {_vdate(v.get('version_id', ''))}" if _vdate(v.get("version_id", "")) else "",
                    "" if v.get("is_latest_version", True) else "an older version matches; the work has a newer one",
                    ", ".join(w.get("administering_agencies") or []), _AGENCY if ag else ""]
            hits.append(LawHit(
                id=wid, title=_http.clean(v.get("title")) or wid,
                type=(w.get("act_type") and f"{w['act_type']} act") or (w.get("instrument_type_group") or "").replace("_", " "),
                number="" if not m or ag else (f"{m[2]}/{m[3]}"),
                status=_status(w), url=_fmt(v, "html") or _fmt(v, "pdf"), has_toc=not ag,
                snippet="; ".join(x for x in snip if x)))
        note = ("Acts and secondary legislation; Bills and amendment papers are not searched. Searched in "
                f"{base['search_field']}s, newest version of each.")
        if not hits and base["search_field"] == "title":
            note += " Nothing in the titles: try the filter search_in='content'."
        return Results(items=hits, total=total, note=note + (" " + _AGENCY if agency else ""))

    async def get_legislation_toc(self, id, *, date=None):
        if not _key():
            return await super().get_legislation_toc(id)
        rec, root, ver = await _dated(id, date) if date else (*await _doc(id), None)
        title, at, note = _meta(rec, root)
        return Toc(id=rec.get("work_id") or _id(id)[0], title=title, url=_fmt(rec, "html"),
                   entries=[TocEntry(title=e["title"], level=e["level"], provision=e["key"]) for e in _entries(root)],
                   note=f"As at {at}. " + note, version=ver)

    async def get_legislation_provision(self, id, provision, *, date=None):
        if not _key():
            return await super().get_legislation_provision(id, provision)
        p = _ws(provision or "")
        if not p:
            raise BadRequest("give a section number from get_legislation_toc, e.g. '13', '7A' or 'Schedule 1'.")
        rec, root, ver = await _dated(id, date) if date else (*await _doc(id), None)
        title, at, note = _meta(rec, root)
        p = re.sub(r"(?i)^(schedule|sch)\.?\s*(?=\S)", "Schedule ", p)
        p = re.sub(r"(?i)^(section|sec|s|regulation|reg|r|clause|cl|rule|article|art)\.?\s*(?=\d)", "", p)
        entries = [e for e in _entries(root) if e["key"]]
        hit = next((e for e in entries if e["key"].lower() == p.lower()), None)
        if hit is None and (m := re.match(r"(\w+)\(", p)):    # "13(2)": the whole section
            hit = next((e for e in entries if e["key"].lower() == m[1].lower()), None)
            note += f" '{p}' is part of section {m[1]}; the whole section is shown."
        if hit is None:
            raise NotFound(f"no provision '{p}' in {rec.get('work_id') or id}; get_legislation_toc lists them.")
        if _name(hit["el"]) == "prov" and not hit["el"].get("deletion-status") and hit["live_dups"] and \
                any(e["label"] == hit["label"] and e["el"].get("deletion-status") for e in entries):
            note += (f" Section number {hit['label']} was used more than once in this law: this is the one not "
                     f"marked repealed; a repealed one is listed in the contents as '{hit['label']} (repealed)'.")
        if _name(hit["el"]) == "prov" and not hit["el"].get("deletion-status"):
            note += " The official page also shows the amendment history notes, which are left out here."
        if _name(hit["el"]) == "prov":
            lines = _prov(hit["el"])
        else:
            lines = [f"### {hit['title']}"]
            _blocks(hit["el"], lines)
        return Provision(law_id=rec.get("work_id") or id, law_title=title, provision=hit["key"],
                         text="\n\n".join(lines), url=_fmt(rec, "html"), as_of=at, note=_ws(note), version=ver)

    async def get_legislation_text(self, id, *, date=None):
        if not _key():
            return await super().get_legislation_text(id)
        rec, root, ver = await _dated(id, date) if date else (*await _doc(id), None)
        title, at, note = _meta(rec, root)
        lines: list = []
        if (front := root.find("front")) is not None:   # long title, preamble, enacting words
            _blocks(front, lines)
        for e in _entries(root):
            el = e["el"]
            if _name(el) == "prov":
                lines += _prov(el)
            elif _name(el) == "crosshead":
                lines.append(f"**{e['title']}**")
            else:
                lines.append(f"## {e['title']}")
                if _name(el) == "schedule":
                    _blocks(el, lines)
        return LawText(id=rec.get("work_id") or _id(id)[0], title=title, text="\n\n".join(lines),
                       url=_fmt(rec, "html"), as_of=at,
                       note=_ws(note + " Amendment history notes are left out; the official page shows them."),
                       version=ver)
