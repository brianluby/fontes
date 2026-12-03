"""New Zealand case law from OpenLaw NZ's GraphQL API (https://api.openlaw.nz/graphql).

OpenLaw NZ is a charity, not the official publisher. Needs your own key (env WLM_NZ_OPENLAW_KEY;
OpenLaw asks users to get a key and accept its terms, although the API answered without one on
2026-12-01, so nothing here runs without it). The key goes only to api.openlaw.nz over https, in the
header x-api-key, with redirects off; it is never put in a URL, an error, a log or an answer.

What the API can do (probed 2026-12-01, see the evidence in the janitor scratchpad): no keyword search.
Only lookups: a neutral citation (caseCitation / caseCitations), and an Act title with a section
(legislation(title:) > legislationToCases(condition:{section:})). Every query string below is one
that was run there, with only the quoted values changed. Nothing is stored or cached.
"""
from __future__ import annotations

import datetime
import json
import os
import re
from urllib.parse import quote

import httpx

from . import _http
from .base import BadRequest, NotFound, SourceError
from .models import Decision, DecisionHit, Results

ENV = "WLM_NZ_OPENLAW_KEY"
HOST = "api.openlaw.nz"
URL = f"https://{HOST}/graphql"
SITE = "https://www.openlaw.nz"
MAX_HITS = 25                      # per page, whatever `limit` says
MAX_RELATED = 15                   # cited / citing cases listed in the metadata

NOTICE = (
    "Unofficial: this is OpenLaw NZ (a charity), not the official publisher of these judgments. Its copy "
    "ends in January 2024 (District Court ACC appeals: August 2019): the newest decisions found were dated "
    "17 January 2024 (High Court), 20 December 2023 (Supreme Court and Court of Appeal) and 21 August 2019 "
    "(District Court ACC appeals), as checked on 1 December 2026, so later decisions are missing. The text "
    "was extracted automatically from PDFs and may contain errors: check the official judgment. OpenLaw's "
    "own pages limit its database and API to non-commercial use unless it agrees otherwise. WARNING, "
    "not legal advice: judgments change after a copy is made. As given to us on 1 December 2026 from the "
    "Ministry of Justice's Judicial Decisions Online page (Fontes doesn't read that page), suppressed decisions "
    "are not published and criminal judgments are reviewed annually under the Criminal Records (Clean Slate) "
    "Act 2004, so a January 2024 "
    "copy may still hold a judgment that has since been withdrawn or restricted. Check current restrictions "
    "and suppression orders before relying on or repeating anything here.")
INVALID = "OpenLaw marks this record isValid=false and doesn't document what that means"
NO_SEARCH = (
    "OpenLaw's API has no keyword search, so Fontes cannot search New Zealand case law by words. "
    "What works: (1) a neutral citation, e.g. '[2020] NZSC 122'; (2) an Act with a section, written as "
    "the Act's exact title and the section exactly as OpenLaw lists it, e.g. 'Care of Children Act 2004 "
    "s 48' ('48' and '48(1)' are different sections there). ")

# Courts and tribunals OpenLaw lists, from its `courts` query (2026-12-01): id -> name; neutral-citation codes.
_COURTS = {
    "accident-compensation-appeal-authority": "Accident Compensation Appeal Authority",
    "broadcasting-standards-authority": "Broadcasting Standards Authority",
    "commerce-commission": "Commerce Commission", "copyright-tribunal": "Copyright Tribunal",
    "court-of-appeal": "Court of Appeal", "customs-appeal-authority": "Customs Appeal Authority",
    "deportation-review-tribunal": "Deportation Review Tribunal", "district-court": "District Court",
    "employment-court": "Employment Court", "environment-court": "Environment Court",
    "family-court": "Family Court", "high-court": "High Court",
    "human-rights-review-tribunal": "Human Rights Review Tribunal",
    "immigration-advisers-complaints-and-disciplinary-tribunal":
        "Immigration Advisers Complaints and Disciplinary Tribunal",
    "immigration-and-protection-tribunal": "Immigration and Protection Tribunal",
    "international-education-appeal-authority": "International Education Appeal Authority",
    "land-valuation-tribunal": "Land Valuation Tribunal",
    "lawyers-and-conveyancers-disciplinary-tribunal": "Lawyers and Conveyancers Disciplinary Tribunal",
    "legal-aid-tribunal": "Legal Aid Tribunal",
    "licensing-authority-of-secondhand-dealers-and-pawnbrokers":
        "Licensing Authority of Secondhand Dealers and Pawnbrokers",
    "liquor-licensing-authority": "Liquor Licensing Authority",
    "motor-vehicle-disputes-tribunal": "Motor Vehicle Disputes Tribunal",
    "new-zealand-review-authority": "New Zealand Review Authority",
    "private-security-personnel-licensing-authority": "Private Security Personnel Licensing Authority",
    "privy-council": "Privy Council",
    "real-estate-agents-disciplinary-tribunal": "Real Estate Agents Disciplinary Tribunal",
    "social-security-appeal-authority": "Social Security Appeal Authority",
    "student-allowance-appeal-authority": "Student Allowance Appeal Authority",
    "supreme-court": "Supreme Court", "taxation-review-authority": "Taxation Review Authority",
    "youth-court": "Youth Court"}
_CODES = {"NZSC", "NZCA", "NZHC", "NZACC"}   # the ones shown to work against the API (NZACC: live test 2026-12)
_COVERED = "NZSC (Supreme Court), NZCA (Court of Appeal), NZHC (High Court), NZACC (District Court ACC appeals)"

_BY_UPPER = {c.upper(): c for c in _CODES}
_CITE = re.compile(r"\[(\d{4})\]\s*(NZ[A-Za-z]+)\s*(\d{1,6})", re.I)
_SLUG = re.compile(r"(\d{4})(NZ[A-Za-z]+)(\d{1,6})", re.I)
_PAGE_ID = re.compile(r"[A-Za-z0-9-]{1,120}")
_TITLE = re.compile(r'[^"\\\x00-\x1f]{3,200}')
_SECTION = re.compile(r"[A-Za-z0-9().\-/]{1,30}")
_BY_ACT = (re.compile(r"(?P<t>.+?)[,\s]+(?:s|ss|sec|section)\.?\s*(?P<s>\d[\w().\-/]*)", re.I),
           re.compile(r"(?:s|ss|sec|section)\.?\s*(?P<s>\d[\w().\-/]*)\s+of\s+(?:the\s+)?(?P<t>.+)", re.I))
PREFIX = "nzol:"


def key() -> str:
    return os.environ.get(ENV, "").strip()


# --------------------------------------------------------------------------- #
# The only network door
# --------------------------------------------------------------------------- #
def _scrub(s: str) -> str:
    k = key()
    return s.replace(k, "[key]") if k else s


def _redact(o):
    """The key's value, if a server echoes it anywhere in what it returns."""
    k = key()
    if isinstance(o, str):
        return o.replace(k, "[key]") if k and k in o else o
    if isinstance(o, list):
        return [_redact(x) for x in o]
    if isinstance(o, dict):
        return {a: _redact(v) for a, v in o.items()}
    return o


def _need(data: dict, name: str):
    """data[name]; a reply without it is a failure of the source, never 'no case'."""
    if name not in data:
        raise SourceError("OpenLaw NZ answered without the part Fontes asked for; nothing is shown.")
    return data[name]


_SHAPE = SourceError("OpenLaw NZ answered in a shape Fontes does not understand; nothing is shown.")


async def _query(q: str) -> dict:
    k = key()
    if not k:
        raise SourceError(f"New Zealand case law needs your own OpenLaw key (env {ENV}): get one at "
                          f"{SITE}/api-key and accept OpenLaw's terms.", 401)
    if not re.fullmatch(r"[A-Za-z0-9._~+/=-]+", k):   # never echoed: it may be the secret itself
        raise SourceError(f"The value in {ENV} is not a valid OpenLaw key: it must hold only letters, digits "
                          "and . _ ~ + / = - (no spaces or other characters). Check how it was pasted.", 401)
    err = ""
    try:
        r = await _http.post(URL, json={"query": q, "variables": {}}, headers={"x-api-key": k},
                             follow_redirects=False)
    except httpx.HTTPError as e:
        err = type(e).__name__
    if err:   # raised outside the except block, so no __context__ keeps the original error
        raise SourceError(f"OpenLaw NZ could not be reached ({err}); try again shortly", "network")
    s = r.status_code
    if s in (401, 403):
        raise SourceError(f"OpenLaw NZ refused the key in {ENV}: it is missing, wrong or revoked. "
                          f"Check it, or get one at {SITE}/api-key.", s)
    if s == 429:
        raise SourceError("OpenLaw NZ is rate-limiting this key or address; wait a minute and try again.", 429)
    if 300 <= s < 400:
        raise SourceError("OpenLaw NZ redirected the request; Fontes does not follow redirects with your "
                          "key.", s)
    if s == 400:
        raise SourceError("OpenLaw NZ rejected the query; this is a bug in Fontes, please "
                          "report it with report_bug.", 400)
    if s != 200:
        raise SourceError("OpenLaw NZ request failed", s)
    j, bad = None, False
    try:
        j = r.json()
    except ValueError:
        bad = True
    if bad:
        raise SourceError("OpenLaw NZ did not answer JSON", s)
    if not isinstance(j, dict) or j.get("errors") or not isinstance(j.get("data"), dict):
        raise SourceError("OpenLaw NZ answered with an error instead of data", s)
    return _redact(j["data"])


# --------------------------------------------------------------------------- #
# Small pure helpers
# --------------------------------------------------------------------------- #
def parse_citation(s: str, *, strict: bool = False) -> tuple[str, str] | None:
    """('[2020] NZSC 122', '2020NZSC122') for a neutral citation or its slug; None otherwise."""
    s = _http.clean(s)
    m = _CITE.fullmatch(s) or _SLUG.fullmatch(s)
    code = _BY_UPPER.get(m[2].upper()) if m else None
    if not code:
        if strict and m and not m[2].upper().startswith(("NZLR", "NZFLR", "NZAR", "NZRMA")):
            raise BadRequest(f"Only these New Zealand neutral citations are read: {_COVERED}. "
                             f"{m[2]} is not covered (OpenLaw may hold it, but it was not tested).")
        return None
    return f"[{m[1]}] {code} {int(m[3])}", f"{m[1]}{code}{int(m[3])}"


def parse_id(id: str) -> tuple[str, str]:
    i = _http.clean(id)
    got = parse_citation(i[len(PREFIX):] if i.lower().startswith(PREFIX) else i, strict=True)
    if not got:
        raise BadRequest("id is a New Zealand neutral citation, e.g. '[2020] NZSC 122', or the id a search "
                         "gave ('nzol:2020NZSC122'). Law-report citations ([2021] NZFLR 270) and court file "
                         "numbers are not neutral citations and cannot be opened here.")
    return got


def _date(raw) -> tuple[str, str]:
    """(ISO date or '', a remark). Impossible dates (e.g. 2107) are unknown, never sorted first."""
    if not raw:
        return "", ""
    if not isinstance(raw, str):
        raise TypeError("date")
    s = raw[:10]
    try:
        d = datetime.date.fromisoformat(s)
    except ValueError:
        return "", f"OpenLaw gives the decision date as {str(raw)[:30]!r}, which is not a date; shown as unknown."
    if d.year < 1800 or s > _http.today():
        return "", f"OpenLaw gives the decision date as {s}, which is impossible; shown as unknown."
    return s, ""


def _court(cid) -> str:
    cid = str(cid or "")
    return _COURTS.get(cid) or cid.replace("-", " ").title()


def _page_url(slug: str) -> str:
    return f"{SITE}/case/{quote(slug)}" if _PAGE_ID.fullmatch(slug or "") else ""


def _cites(case: dict) -> list:
    cs = case.get("caseCitations") or []
    if not isinstance(cs, list) or not all(isinstance(c, dict) and isinstance(c.get("citation") or "", str)
                                           and isinstance(c.get("id") or "", str) for c in cs):
        raise TypeError("caseCitations")
    return cs


def _neutral(case: dict) -> tuple[str, str] | None:
    """(citation, slug) of the case's neutral citation, if OpenLaw lists one whose id agrees."""
    for c in _cites(case):
        got = parse_citation(c.get("citation") or "")
        if got and got[1] == c.get("id"):
            return got
    return None


def _flags(case: dict) -> list[str]:
    return [INVALID] if case.get("isValid") is False else []


def _hit(case: dict, got: tuple[str, str], extra: str = "") -> DecisionHit:
    date, why = _date(case.get("caseDate"))
    snip = [extra, *_flags(case), why, "date unknown" if not date and not why else ""]
    return DecisionHit(
        id=PREFIX + got[1], title=_http.clean(case.get("caseName")) or got[0],
        court=_http.clean((case.get("court") or {}).get("name")) or _court(case.get("courtId")),
        date=date, case_number=got[0], url=_page_url(got[1]), snippet="; ".join(x for x in snip if x))


def _sort(hits: list[DecisionHit]) -> list[DecisionHit]:
    """Newest first; unknown dates last. Done here: the API's own order is not used."""
    known = sorted((h for h in hits if h.date), key=lambda h: h.case_number)
    known.sort(key=lambda h: h.date, reverse=True)
    return known + sorted((h for h in hits if not h.date), key=lambda h: h.case_number)


def _clean_text(t: str) -> str:
    if t is not None and not isinstance(t, str):
        raise TypeError("caseText")
    t = (t or "").replace("\r\n", "\n").replace("\r", "\n").replace("\x00", "")
    return re.sub(r"\n{3,}", "\n\n", "\n".join(l.rstrip() for l in t.split("\n"))).strip()


# --------------------------------------------------------------------------- #
# The tested queries
# --------------------------------------------------------------------------- #
def _q_citation(cite: str) -> str:
    return ('{ caseCitations(condition:{citation:%s}){ id citation year caseId case{ id caseName caseDate '
            'courtId isValid } } }' % json.dumps(cite))


def _q_section(title: str, section: str) -> str:
    return ('{ a: legislation(title:%s){ id title legislationToCases(condition:{section:%s}){ caseId count '
            'section extractionConfidence case{ id caseName caseDate isValid courtId court{name} '
            'caseCitations{citation id} } } } }' % (json.dumps(title), json.dumps(section)))


def _q_case(slug: str) -> str:
    return ('{ ca:caseCitation(id:%s){ id caseId case{ id caseName caseDate courtId isValid conversionEngine '
            'parsersVersion lastModified courtFilingNumber caseText pdf{pdfProvider pdfUrl} '
            'caseCitations{id citation} } } }' % json.dumps(slug))


def _q_related(slug: str) -> str:
    return ('{ sc: caseCitation(id:%s){ id citation case{ id caseName caseDate isValid courtId\n'
            '  out: casesCitedsByCaseOrigin(orderBy:CITATION_COUNT_DESC){ citationCount caseCited '
            'caseByCaseCited{ caseName caseDate isValid courtId caseCitations{citation id} } }\n'
            '  inn: casesCitedsByCaseCited(orderBy:CITATION_COUNT_DESC){ citationCount caseOrigin '
            'caseByCaseOrigin{ caseName caseDate isValid courtId caseCitations{citation id} } } } } }'
            % json.dumps(slug))


# --------------------------------------------------------------------------- #
# search_caselaw
# --------------------------------------------------------------------------- #
def _no_search(query: str) -> BadRequest:
    words = _http.clean(query)
    link = f"{SITE}/search?q={quote(words)}" if words else f"{SITE}/"
    return BadRequest(NO_SEARCH + f"To search by words yourself, open {link} in a browser.")


def _by_act(query: str) -> tuple[str, str] | None:
    q = _http.clean(query)
    for rx in _BY_ACT:
        if m := rx.fullmatch(q):
            return _http.clean(m["t"]), m["s"].strip()
    return None


async def search(query: str, *, limit: int, page: int) -> Results:
    try:
        return await _search(query, limit=limit, page=page)
    except (AttributeError, TypeError, KeyError, ValueError):
        pass
    raise _SHAPE


async def _search(query: str, *, limit: int, page: int) -> Results:
    q = _http.clean(query)
    if cite := parse_citation(q, strict=True) if q.startswith("[") or _SLUG.fullmatch(q) else None:
        data = await _query(_q_citation(cite[0]))
        rows = _need(data, "caseCitations") or []
        hits = []
        for r in rows:
            case = r.get("case") or {}
            if r.get("citation") == cite[0] and r.get("id") == cite[1] and case:
                hits.append(_hit(case, cite))
        note = NOTICE
        if not hits:
            note = f"No case with the citation {cite[0]} in OpenLaw's copy (that is not a finding that none exists). " + note
        if page > 1:
            return Results(items=[], total=len(hits), note="No more results: a citation matches one case, "
                           "shown on page 1. " + note)
        return Results(items=hits[:max(1, limit)], total=len(hits), note=note)
    act = _by_act(q)
    if not act:
        raise _no_search(query)
    title, section = act
    if not _TITLE.fullmatch(title) or not _SECTION.fullmatch(section):
        raise BadRequest("Give the Act's exact title and a plain section, e.g. 'Care of Children Act 2004 s 48'.")
    data = await _query(_q_section(title, section))
    leg = _need(data, "a")
    if not leg:
        raise NotFound(f"OpenLaw has no Act titled exactly {title!r} (capitals and year as in the Act, e.g. "
                       "'Care of Children Act 2004'); it matches whole titles only, with no partial or "
                       "case-insensitive search.")
    seen, hits, no_cite = set(), [], 0
    for r in leg.get("legislationToCases") or []:
        case = r.get("case") or {}
        if r.get("caseId") in seen or not case:
            continue
        seen.add(r.get("caseId"))
        got = _neutral(case)
        if not got:
            no_cite += 1
            continue
        hits.append(_hit(case, got, f"cites s {section} of the {title}" +
                         (f" ({r['count']}x)" if r.get("count") else "")))
    hits = _sort(hits)
    seen_n = len(seen)
    start = (max(1, page) - 1) * min(limit, MAX_HITS)
    shown = hits[start:start + min(limit, MAX_HITS)]
    n = len(hits)
    note = (f"OpenLaw links {seen_n} cases to section {section!r} of the {title}; {n} "
            f"decision{'' if n == 1 else 's'} can be opened here, {len(shown)} shown on this page"
            + (f". {no_cite} of the {seen_n} cases have no citation that can be opened here (no neutral citation, a court "
               f"outside {_COVERED}, or only a file or court number), so they are not listed" if no_cite else "")
            + f". At most {MAX_HITS} are shown per page, newest first (unknown dates last). The links between "
              "cases and sections were made automatically from the PDFs and may be wrong or incomplete; "
              f"section text must match exactly ('48' and '48(1)' are different). {NOTICE}")
    return Results(items=shown, total=len(hits), note=note, incomplete=False)


# --------------------------------------------------------------------------- #
# get_decision
# --------------------------------------------------------------------------- #
def _related(rows, ref: str) -> str:
    out = []
    for r in rows or []:
        c = r.get(ref) or {}
        got = _neutral(c)
        out.append(got[0] if got else _http.clean(c.get("caseName")))
    out = [x for x in dict.fromkeys(out) if x]
    more = f" (+{len(out) - MAX_RELATED} more)" if len(out) > MAX_RELATED else ""
    return "; ".join(out[:MAX_RELATED]) + more


async def get(id: str) -> Decision:
    try:
        return await _get(id)
    except (AttributeError, TypeError, KeyError, ValueError):
        pass
    raise _SHAPE


async def _related_meta(slug: str) -> tuple[dict, str]:
    """(metadata, note). A reply that is not well formed for this case is 'could not be read', never 'none'."""
    why = ""
    try:
        sc = _need(await _query(_q_related(slug)), "sc")
        rc = sc["case"]
        if sc.get("id") != slug or not isinstance(rc.get("out"), list) or not isinstance(rc.get("inn"), list):
            raise TypeError("related")
        out, inn = _related(rc["out"], "caseByCaseCited"), _related(rc["inn"], "caseByCaseOrigin")
    except SourceError as e:
        why = f" (HTTP {e.status})" if isinstance(e.status, int) and e.status != 200 else ""
    except (AttributeError, TypeError, KeyError, ValueError):
        pass
    else:
        meta = {}
        if out:
            meta["Cases cited (automatic, may be incomplete)"] = out
        if inn:
            meta["Later cases citing it (automatic, may be incomplete)"] = inn
        return meta, ("The lists of cited and citing cases are made automatically by OpenLaw and may be "
                      "incomplete" + ("." if meta else "; OpenLaw lists none for this case."))
    return {}, (f"The lists of cited and citing cases could not be read this time{why}: they are missing "
                "from this answer, not empty. Ask again to retry.")


async def _get(id: str) -> Decision:
    cite, slug = parse_id(id)
    ca = _need(await _query(_q_case(slug)), "ca")
    if not ca:
        raise NotFound(f"OpenLaw's copy has no case with the neutral citation {cite}. That is not a finding that "
                       f"the case does not exist. {NOTICE}")
    case = ca.get("case") or {}
    cites = _cites(case)
    if ca.get("id") != slug or not any(c.get("id") == slug and c.get("citation") == cite for c in cites):
        raise NotFound(f"OpenLaw answered with a different case than {cite}; nothing is shown.")
    date, why = _date(case.get("caseDate"))
    text = _clean_text(case.get("caseText"))
    pdf = (case.get("pdf") or {}).get("pdfUrl") or ""
    meta = {"Neutral citation": cite}
    if others := [c["citation"] for c in cites if c.get("id") != slug and c.get("citation")
                  and not str(c["citation"]).startswith("openlaw-")]:
        meta["Other citations"] = "; ".join(others[:10])
    if pdf.startswith("https://"):
        meta["PDF (link as given by OpenLaw)"] = pdf
    if case.get("lastModified"):
        meta["OpenLaw record last modified"] = str(case["lastModified"])[:10]
    if case.get("conversionEngine"):
        meta["Text extraction"] = f"{case['conversionEngine']} {case.get('parsersVersion') or ''}".strip()
    rel_meta, rel_note = await _related_meta(slug)
    meta.update(rel_meta)
    notes = [*_flags(case), why]
    if re.search(r"NOTE:\s", text[:800]):
        notes.append("The judgment begins with a NOTE (a publication or suppression notice); it is kept in the text.")
    if not text:
        notes.append("OpenLaw holds no text for this case.")
    notes += [rel_note, NOTICE]
    return Decision(id=PREFIX + slug, title=_http.clean(case.get("caseName")) or cite, text=text,
                    url=_page_url(slug), court=_court(case.get("courtId")), date=date,
                    case_number=_http.clean(case.get("courtFilingNumber")) or cite, metadata=meta,
                    note=" ".join(n for n in notes if n))
