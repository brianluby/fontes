"""United States, states: statutes from Lexifina's record (not the official publishers) and opinions of the supreme and appellate courts of all 50 states
and DC from CourtListener (Free Law Project). NON-OFFICIAL source: there is no official
source that covers state case law; each state court posts its own opinions, mostly as PDFs.

Verified 2026-11-27:
  * CourtListener is run by Free Law Project, a 501(c)(3) non-profit. Its case-law coverage
    page says it holds "over nine million legal decisions drawn from over two thousand
    courts" (wiki.free.law/c/courtlistener/help/data-coverage/case-law).
  * The v4 REST API needs a token (401 without one). Each user creates a free account and
    uses their own token: the terms (wiki.free.law/c/terms/courtlistener/...) say "Do not
    share, resell, pool, or transfer your ... API tokens" and "do not present it in a way
    that suggests Free Law Project produced, endorsed, or verified an AI-generated analysis".
    So the token comes from WLM_US_COURTLISTENER_KEY and the adapter is off without it.
  * Free accounts: "5 requests per minute, 50 requests per hour, and 125 requests per day"
    (API overview, documented); a 6th request in a minute got 429 "Expected available in
    5 seconds". _http waits out one Retry-After.
  * Search (/api/rest/v4/search/?type=o) ignores page and page_size: 20 hits per call and a
    cursor in `next`. A court id includes its child courts (court=texapp returns the
    Fort Worth Court of Appeals, txctapp2), so _COURTS lists only top-level courts.
  * One opinion cluster (= one decision) holds one or more opinions (lead, concurrence,
    dissent). /opinions/?cluster=N returns them with html_with_citations or plain_text.
    The case name, court and docket come from a search on cluster_id:N (one call, not two).
  * robots.txt on www.courtlistener.com answers 403 to non-browser clients (CloudFront);
    the API is the documented route for software.
"""
from __future__ import annotations

import os
import re
from urllib.parse import parse_qs, urlparse

from .. import _http, lexifina, us_cite, us_courts, us_law
from ..base import BadRequest, Jurisdiction, NotFound, Source, SourceError, kind_of
from ..models import Decision, DecisionHit, LawHit, Provision, Results
from .lexifina_countries import _as_of, _Lexifina

ROOT = "https://www.courtlistener.com"
API = f"{ROOT}/api/rest/v4"
ENV = "WLM_US_COURTLISTENER_KEY"
_HITS = 20          # fixed hits per search call
_MAX_ROWS = 100     # limit x page: at most 5 search calls (the free tier allows 5 a minute)
_cursors: dict = {}

# State -> top-level CourtListener court ids: every state court CourtListener files as supreme
# (S) or appellate (SA). SA also holds a few others (Delaware Chancery and Superior Court,
# Massachusetts Superior Court, Appellate Tax Board...); child courts are included. From /api/rest/v4/courts/?jurisdiction=S and SA, 2026-11-27.
_COURTS = {
    "AL": "ala alactapp alacrimapp alacivapp", "AK": "alaska alaskactapp", "AZ": "ariz arizctapp",
    "AR": "ark arkctapp", "CA": "cal calctapp calappdeptsuper", "CO": "colo coloctapp",
    "CT": "conn connappct connsuperct", "DE": "del delch delorphct delsuperct", "DC": "dc",
    "FL": "fla fladistctapp", "GA": "ga gactapp", "HI": "haw hawapp", "ID": "idaho idahoctapp",
    "IL": "ill illappct", "IN": "ind indctapp", "IA": "iowa iowactapp", "KS": "kan kanctapp",
    "KY": "ky kyctapphigh kyctapp", "LA": "la lacterrapp lactapp", "ME": "me",
    "MD": "md mdctspecapp mdch",
    "MA": "mass massappct massdistctapp masssuperct massdistct masstaxbd",
    "MI": "mich michctapp michchanct", "MN": "minn minnctapp", "MS": "miss missctapp",
    "MO": "mo moctapp", "MT": "mont", "NE": "neb nebctapp", "NV": "nev nevapp", "NH": "nh",
    "NJ": "nj njsuperctappdiv njch", "NM": "nm nmctapp",
    "NY": "ny nychanct nyoytermct nyappdiv nyappterm nyhospcommn", "NC": "nc ncctapp ncsuperct",
    "ND": "nd ndctapp", "OH": "ohio ohioctapp", "OK": "okla oklacivapp oklacrimapp",
    "OR": "or orctapp", "PA": "pa pasuperct pacommwct", "RI": "ri risuperct", "SC": "sc scctapp",
    "SD": "sd", "TN": "tenn tennctapp tenncrimapp tennsuperct", "TX": "tex texcrimapp texapp texjpml",
    "UT": "utah utahctapp", "VT": "vt vtsuperct", "VA": "va vactapp", "WA": "wash washctapp",
    "WV": "wva wvactapp", "WI": "wis wisctapp", "WY": "wyo",
}
_NAMES = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA",
    "colorado": "CO", "connecticut": "CT", "delaware": "DE", "district of columbia": "DC",
    "florida": "FL", "georgia": "GA", "hawaii": "HI", "idaho": "ID", "illinois": "IL",
    "indiana": "IN", "iowa": "IA", "kansas": "KS", "kentucky": "KY", "louisiana": "LA",
    "maine": "ME", "maryland": "MD", "massachusetts": "MA", "michigan": "MI", "minnesota": "MN",
    "mississippi": "MS", "missouri": "MO", "montana": "MT", "nebraska": "NE", "nevada": "NV",
    "new hampshire": "NH", "new jersey": "NJ", "new mexico": "NM", "new york": "NY",
    "north carolina": "NC", "north dakota": "ND", "ohio": "OH", "oklahoma": "OK", "oregon": "OR",
    "pennsylvania": "PA", "rhode island": "RI", "south carolina": "SC", "south dakota": "SD",
    "tennessee": "TN", "texas": "TX", "utah": "UT", "vermont": "VT", "virginia": "VA",
    "washington": "WA", "west virginia": "WV", "wisconsin": "WI", "wyoming": "WY",
}
_TYPES = {"010combined": "Opinion", "015unamimous": "Unanimous opinion", "020lead": "Lead opinion",
          "025plurality": "Plurality opinion", "030concurrence": "Concurrence",
          "035concurrenceinpart": "Concurring in part", "040dissent": "Dissent",
          "050addendum": "Addendum", "060remittitur": "Remittitur", "070rehearing": "Rehearing",
          "080onthemerits": "On the merits", "090onmotiontostrike": "On motion to strike"}


def _key() -> str:
    return os.environ.get(ENV, "").strip()


def _state(v) -> str:
    s = re.sub(r"[\s-]+", " ", str(v or "")).strip()   # "new-york" is "New York"
    code = s.upper() if s.upper() in _COURTS else _NAMES.get(s.lower(), "")
    if not code:
        raise BadRequest("state must be a US state or DC, as a two-letter code or a name "
                         "(e.g. 'TX' or 'Texas').")
    return code


def _year(v, name: str) -> int | None:
    if v in (None, ""):
        return None
    if not re.fullmatch(r"\d{4}", str(v).strip()):
        raise BadRequest(f"{name} must be a year, YYYY.")
    return int(v)


async def _api(path: str, params: dict) -> dict:
    r = await _http.get(f"{API}/{path}", params=params, headers={"Authorization": f"Token {_key()}"})
    if r.status_code == 401:
        raise SourceError(f"CourtListener refused the token ({ENV}). Check it on your "
                          "CourtListener profile page.", 401)
    if r.status_code == 429:
        raise SourceError("CourtListener's limit for a free account is reached (5 requests a "
                          "minute, 50 an hour, 125 a day). Try again later.", 429)
    if r.status_code != 200:
        raise SourceError(f"CourtListener {path} request failed", r.status_code)
    try:
        return r.json()
    except ValueError:
        raise SourceError(f"CourtListener {path} did not answer JSON", r.status_code) from None


async def _page(params: dict, n: int) -> dict:
    """Search results page n (0-based, 20 hits each), following cursors from page 0 if needed."""
    key = tuple(sorted(params.items()))
    cursor = None
    if n:
        cursor = _cursors.get((key, n))
        if cursor is None:
            prev = await _page(params, n - 1)
            if not prev.get("next"):
                return {"count": prev.get("count"), "results": []}
            cursor = parse_qs(urlparse(prev["next"]).query).get("cursor", [""])[0]
    data = await _api("search/", {**params, **({"cursor": cursor} if cursor else {})})
    if data.get("next"):
        _http.lru_put(_cursors, (key, n + 1),
                      parse_qs(urlparse(data["next"]).query).get("cursor", [""])[0], 200)
    return data


def _hit(r: dict) -> DecisionHit:
    cites = ", ".join(r.get("citation") or [])
    return DecisionHit(
        id=str(r["cluster_id"]), title=_http.clean(r.get("caseName")) or str(r["cluster_id"]),
        court=_http.clean(r.get("court")), date=r.get("dateFiled") or "",
        case_number="; ".join(x for x in (_http.clean(r.get("docketNumber")), cites) if x),
        snippet=_http.clean(re.sub(r"<[^>]+>", "", " ".join(
            o.get("snippet") or "" for o in r.get("opinions") or [])))[:300],
        url=ROOT + (r.get("absolute_url") or f"/opinion/{r['cluster_id']}/"))


SOURCE = Source(
    "CourtListener (Free Law Project, a non-profit): opinions of state supreme and appellate courts",
    ROOT,
    covers=("caselaw",),
    licence="Court opinions are generally public domain (CourtListener terms); no licence stated "
            "for the database itself",
    commercial_use=None,
    ai_use=None,   # terms allow AI clients and agents with the user's own credentials; no opt-out
    auth=f"free key: your own CourtListener API token (env {ENV}); the terms forbid sharing it",
    rate_limit="documented: 5 requests/minute, 50/hour, 125/day per free account (API overview, "
               "2026-11); 429 with a few seconds' Retry-After on the 6th request in a minute "
               "(measured 2026-11-27)",
    terms_url="https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies",
    warning="CourtListener is a free collection of US case law (over nine million decisions, by "
            "Free Law Project's count), built by the non-profit Free Law Project from court "
            "websites and scanned reporters. It is not the courts' own publication, and Free Law "
            "Project does not produce, endorse or check your AI's analysis of it. Check the "
            "opinion against the court's copy (linked when CourtListener has one) before relying on it.",
    official=False,
    probe={"caselaw_query": "duty of care", "decision_id": "10348460",
           "filters": {"state": "TX"}},
)


LAW_SOURCE = Source(
    "Lexifina global law record (publishers: the state legislatures and code commissions)",
    lexifina.REPO, covers=("legislation",), official=False,
    licence="Lexifina's tools and tables CC0; the law text under each publisher's terms",
    warning=lexifina.CREDIT,
    rate_limit="60 calls/min and 10,000/day per address, one at a time (documented 2026-11-27)",
    terms_url="https://github.com/lexifina/global-law/blob/main/LICENSE.md")

class _StateLaw(_Lexifina):
    def __init__(self, slug: str):
        self._slug = f"united-states/{slug}"


_LAWS = {}      # state slug -> _StateLaw


def _law(slug: str) -> _StateLaw:
    if slug == "new-mexico":
        raise BadRequest("New Mexico's statutes are not in Lexifina's record; see nmonesource.com.")
    return _LAWS.setdefault(slug, _StateLaw(slug))


def _key_hint(slug: str) -> str:
    """For a state whose live text needs the user's own key and that key is not set: say so, on the record's answers."""
    m = us_law.LAW.get(slug)
    if m is None or getattr(m, "enabled", lambda: True)():
        return ""
    return (f"A free key from the {m.SOURCE.name} site, set as {m.ENV}, gives the live official text of "
            f"{slug.replace('-', ' ').title()} statutes.")


def _live_id_hint(slug: str, cite) -> str:
    """For a citation on a state whose live id carries its provision (New York) while the user's key is set: how to read
    the live text. Says what the module accepts and makes no request; the code is never guessed from the citation."""
    m = us_law.live(slug)
    if not cite or m is None or slug not in us_law.PROVISION_IN_ID:
        return ""
    return (f"Your {m.ENV} key is set, so the live official text of {slug.replace('-', ' ').title()} is available from "
            f"{m.SOURCE.name}. Read a section with get_legislation_provision, with the id {_LIVE_ID_FORM.format(slug=slug)}, "
            "where <code> is the law's three-letter code and <section> is the section number as the table of contents shows "
            f"it (for example us-live/{slug}/PEN/130.35). List a law's sections with get_legislation_toc with the id "
            f"us-live/{slug}/<code>. This tool has no list of the law codes, and none was guessed from your citation.")


_LIVE_ID_FORM = "us-live/{slug}/<code>/<section>"


def _note(slug: str, note: str = "") -> str:
    return " ".join(x for x in (us_cite.note(slug), _key_hint(slug), note) if x)


def _act(id) -> tuple[str, str]:
    """(act folder, state slug) of an id from search_legislation."""
    if not lexifina.enabled():
        raise BadRequest("Lexifina's record is off (WLM_LEXIFINA=0); only live ids 'us-live/<state>/...' work.")
    m = re.fullmatch(r"(united-states/([a-z-]+)/(?:acts|statutes)/[\w./-]+?)(?:\.md)?/?", str(id or "").strip())
    if not m or m[2] not in {n.replace(" ", "-") for n in _NAMES} or ".." in m[1]:
        raise BadRequest("id is a state act's path from search_legislation, e.g. 'united-states/texas/acts/penal-code'.")
    return m[1], m[2]


def _live(id) -> tuple[object, str, str] | None:
    """(module, slug, id inside the module) of a live id "us-live/<slug>/<id>", or None for any other id."""
    ref = str(id or "").strip()
    if not ref.startswith("us-live/"):
        return None
    m = re.fullmatch(r"us-live/([a-z-]+)/([\w./-]+)", ref)
    if not m or ".." in m[2]:
        raise BadRequest("a live id looks like 'us-live/florida/768', as returned by search_legislation.")
    mod = us_law.LAW.get(m[1])
    if mod is None:
        raise BadRequest(f"no live source for '{m[1]}'; live states: {', '.join(sorted(us_law.live())) or 'none'}.")
    return mod, m[1], m[2]


# words in a module's name or warning that say its text is a web copy, not the official version
_NOT_OFFICIAL = re.compile(
    r"web (?:copy|version|text)|unofficial|not (?:the |an |be )?(?:official|authoritative)|not intended to replace official"
    r"|(?:does|do) not say whether[^.]*official", re.I)


def _kind(mod) -> str:
    """'official', 'web copy' or 'unofficial': "official" only when the module says so and says nothing that makes its
    copy a web copy or unofficial (SOURCE.official has no 'unknown', so the warning is read too)."""
    src = mod.SOURCE
    if not src.official:
        return "unofficial"
    return "web copy" if _NOT_OFFICIAL.search(f"{src.name} {src.warning}") else "official"


def _court_head(court) -> str:
    """The label for a live court answer: 'Official' only when the court's SOURCE.official says so."""
    return ("Official" if court.SOURCE.official else "Unofficial") + " court site, read live"


def _official(mod, note: str = "") -> str:
    """Label for an answer read from the state's own site, by _kind."""
    src = mod.SOURCE
    kind = _kind(mod)
    if kind == "unofficial":
        head = f"Unofficial source, read live: {src.name} ({src.url})."
    elif kind == "web copy":
        head = f"Read live from the state's own site (web copy, not always the official version): {src.name} ({src.url})."
    else:
        head = f"Official source, read live: {src.name} ({src.url})."
    return " ".join(x for x in (head, note) if x)


async def _live_call(mod, fn: str, *a, **kw):
    f = getattr(mod, fn, None)
    if f is None:
        raise BadRequest(f"{mod.SOURCE.name} has no '{fn}'; this is not faked from the record.")
    return await f(*a, **kw)


def _chapter_only(slug: str, section: str) -> BadRequest:
    """The answer to a chapter number given where a section was needed (Florida: 1 to 1999)."""
    n = int(section)
    if 1 <= n <= 1999:
        return BadRequest(f"'{n}' is a chapter, not a section. Read the chapter with get_legislation_toc or "
                          f"get_legislation_text on the id 'us-live/{slug}/{n}', or search a section number such as {n}.81.")
    return BadRequest(f"'{n}' is a chapter number out of range (chapters run from 1 to 1999), and a chapter is not a "
                      "section anyway. Search a section number such as 768.81.")


def _record_hint(slug: str) -> str:
    return (f" Lexifina's record of {slug.replace('-', ' ').title()} is a separate, unofficial option: "
            f"search_legislation with the same words on a record id 'united-states/{slug}/acts/...'.")


_RECORD_TAG = "[Lexifina's record, not official] "


def _mark_record(items) -> None:
    """Prefix each Lexifina hit's title with the record tag, once."""
    for h in items:
        if not h.title.startswith(_RECORD_TAG):
            h.title = _RECORD_TAG + h.title


_REC = us_courts.LEXIFINA_STATE     # Lexifina's record of older state decisions (not official), or None


class UnitedStatesStates(Jurisdiction):
    code = "us-states"
    name = "United States (states)"
    languages = ("en",)
    aliases = ("us states", "us-state", "state courts")

    @property
    def sources(self):
        """Every source in play."""
        if "_narrowed" in self.__dict__:
            return self.__dict__["_narrowed"]
        return (SOURCE, LAW_SOURCE, *(m.SOURCE for m in us_law.live().values()), *us_courts.SOURCES,
                *([_REC.SOURCE] if _REC else []))

    @sources.setter
    def sources(self, value):         # server._scoped narrows a copy to the sources that answered
        self.__dict__["_narrowed"] = tuple(value)

    lexifina_legislation = True    # the statutes; the court opinions are CourtListener's
    via_lexifina = False
    legislation_filters = {"state": "required: a state or DC, two-letter code or name ('CA', 'New York')"}
    caselaw_filters = {
        "state": "a state or DC, two-letter code or name ('TX', 'New York'): its supreme court "
                 "and appellate courts. Default: all 50 states and DC",
        "court": "with Lexifina's record only: 'appellate' or 'other-courts'",
        "source": "'lexifina' asks for Lexifina's record of older decisions (not official; its end date is "
                  "in every answer; the state is then required). Default: the state's own court site if "
                  "Fontes reads one, else CourtListener with your key, else Lexifina's record",
        "year_from": "YYYY, filed on or after",
        "year_to": "YYYY, filed on or before",
    }
    min_interval = {"www.courtlistener.com": 1.0, **us_law.MIN_INTERVALS, **us_courts.MIN_INTERVALS,
                    **(_REC.MIN_INTERVAL if _REC else {})}
    gaps = (
        ("State statutes and codes: most states' come from Lexifina's record (not the official publisher), not "
         "live; the notes name the states read live from the state's own site (not always the official version). Not New Mexico; Arkansas, Hawaii, Mississippi and Rhode Island only in small part. "
         "A citation may find nothing there or in Maine and Vermont: search by words instead"),
        ("State trial courts: mostly not published online, so mostly not covered (a few are: "
         "e.g. Delaware Chancery and Superior Court, Massachusetts Superior Court)"),
        ("Free accounts allow 5 requests a minute and 125 a day: a search is 1 request, a "
         "decision 2"),
        "Federal courts: use jurisdiction 'us' (official sources: govinfo, supremecourt.gov)",
    )
    samples = {"caselaw_query": "duty of care", "decision_id": "10348460",
               "legislation_query": "murder", "law_id": "united-states/texas/acts/penal-code", "provision": "19.02",
               "legislation_filters": {"state": "TX"}}

    # Case law is off until the user's own token is set; statutes are off with WLM_LEXIFINA=0.
    def supports(self, method: str) -> bool:
        if kind_of(method) == "legislation":
            on = lexifina.enabled() or bool(us_law.live())
        else:
            on = bool(_key()) or bool(us_courts.COURTS) or (_REC is not None and lexifina.enabled())
        return on and super().supports(method)

    def sources_used(self, method, args, result):
        """The sources that answered this call, so the warnings name only those (None: all)."""
        search = method.startswith("search_")
        refs = [str(h.id) for h in result.items] if search else [str(args[0])]
        used = []
        live = None
        if search and "court site, read live" in result.note:   # the live court answered too, even if only record ids came back
            live = next((m for m in us_courts.COURTS.values() if m.SOURCE.name in result.note), None)
            if live is not None:
                used.append(live.SOURCE)
        record_off = "Lexifina's record of older decisions was NOT searched" in result.note
        for ref in refs or [""]:
            ref = ref.strip()
            if ref.startswith("us-live/"):
                mod = us_law.LAW.get(ref.split("/")[1])
            elif ref.startswith("us-court/"):
                mod = us_courts.COURTS.get(ref.split("/")[1])
            elif search and not refs and kind_of(method) == "legislation":
                mod = None      # no hits: search_legislation recorded which path answered (answered_by)
            elif search and not refs and "Lexifina's record" in result.note and any(
                    m.SOURCE.name in result.note for m in us_courts.COURTS.values()):   # live and record, no hits
                for m in (next(m for m in us_courts.COURTS.values() if m.SOURCE.name in result.note),
                          None if record_off else _REC):
                    if m is not None and m.SOURCE not in used:
                        used.append(m.SOURCE)
                continue
            elif ref.startswith("lexifina-court/") or (search and not refs and "Lexifina's record" in result.note):
                mod = _REC
            elif search and not refs:   # no hits: the label the answer carries says which source it read
                mod = next((m for m in (*us_law.LAW.values(), *us_courts.COURTS.values())
                            if m.SOURCE.name in result.note), None)
            else:
                mod = None
            src = mod.SOURCE if mod is not None else (
                (getattr(result, "answered_by", None) if search and not refs else None)
                or (LAW_SOURCE if kind_of(method) == "legislation" else SOURCE))
            if src not in used:
                used.append(src)
        return used

    async def search_legislation(self, query, *, limit, page, filters):
        """A citation naming several sections of a live state answers the first and says the others were not read."""
        code = _state(filters["state"]) if filters.get("state") else ""
        slug = next((n for n, c in _NAMES.items() if c == code), "").replace(" ", "-")
        several = us_cite.several(query or "", slug in us_law.CITE_LEAD) if us_law.live(slug) is not None and us_cite.parse(query or "", slug) else None
        if not several:
            return await self._search_legislation(query, limit=limit, page=page, filters=filters)
        first_query, first, others = several
        r = await self._search_legislation(first_query, limit=limit, page=page, filters=filters)
        r.note = (f"The citation names more than one section and only the first, {first}, was read. "
                  f"Not read: {', '.join(others)}. Search again for each of them. " + (r.note or "")).strip()
        return r

    async def _search_legislation(self, query, *, limit, page, filters):
        if not filters.get("state"):
            raise BadRequest("filters must name one state, e.g. {'state': 'CA'}.")
        if not (query or "").strip():
            raise BadRequest("give search words or a citation, e.g. 'noncompete' or 'Penal Code 19.02'.")
        code = _state(filters["state"])
        slug = next(n for n, c in _NAMES.items() if c == code).replace(" ", "-")
        cite = us_cite.parse(query, slug)
        live = us_law.live(slug)
        if live is not None and slug in us_law.CHAPTER_ONLY:       # a chapter number alone, with or without "section"
            m = re.fullmatch(r"(?:(?:section|sec|s)\.?\s*|§\s*)?(\d{1,4})\.?", query.strip(), flags=re.I)
            if m:
                raise _chapter_only(slug, m[1])
        if live is not None:
            live_res = await self._search_live(live, slug, query, cite, limit, page)
            if live_res is not None:
                live_res.answered_by = live.SOURCE
                return live_res
        other_code = bool(cite and live is not None and us_law.CITE_TO_ID.get(slug)
                          and not set(cite[1]) <= us_law.CITE_WORDS.get(slug, frozenset()))
        if not lexifina.enabled():
            state = slug.replace('-', ' ').title()
            if live is None or hasattr(live, "ENV"):      # no live source, or one that needs the user's own key (New York)
                raise BadRequest(f"no key-free live source for {state} and Lexifina's record is off (WLM_LEXIFINA=0).")
            src = live.SOURCE.name.split(' (')[0]
            if other_code:
                raise BadRequest(f"the citation names a code that {src}, the live source for {state}, does not hold, and "
                                 "Lexifina's record is off (WLM_LEXIFINA=0), so nothing answers it.")
            raise BadRequest(f"{src}, the live source for {state}, did not answer this search, and Lexifina's record is "
                             "off (WLM_LEXIFINA=0), so nothing else answers it.")
        law = _law(slug)
        other = ""
        if other_code:
            named = query[:max(query.rfind(cite[3]), 0)].strip(" \u00a7.,:;-") or " ".join(cite[1])
            other = ("No live lookup was made: the citation names the \"" + named + "\", which is not the code this "
                     f"source holds ({live.SOURCE.name.split(' (')[0]}), so nothing was looked up there for that number. "
                     "Search again with the state's own citation form, or with words from the section.")
        found = await us_cite.rows(*cite) if cite and page == 1 else []
        if found:
            many = "" if len(found) == 1 else (f"{len(found)} codes or titles have a section with that number: check which "
                                               "one was meant (add the code's name or title to the query). ")
            res = Results(items=[LawHit(id=r["path"].rsplit("/", 1)[0], title=r["heading"] or r["path"],
                                        snippet=f"provision: {r['path'].rsplit('/', 1)[-1].removesuffix('.md')}",
                                        url=lexifina.REPO) for r in found[:limit]],
                          total=None, note=_note(slug, " ".join(x for x in (other, many + "Matched by section number in Lexifina's record. "
                                                  + _live_id_hint(slug, cite)) if x)))
            res.answered_by = LAW_SOURCE
            return res
        r = await law.search_legislation(query, limit=limit, page=page, filters={})
        r.answered_by = LAW_SOURCE
        if cite:
            # the record may hold the section only inside its whole-chapter file ('562A.12' inside ch-562a): say so, and say
            # that the section itself was not found by its number
            head = re.split(r"[.:\-]", cite[3])[0].lower()
            chap = [h for h in r.items if head and str(h.id).rstrip("/").rsplit("/", 1)[-1].lower().split("-")[-1] == head]
            for h in chap:
                h.snippet = ("chapter containing this number may hold it; the section was not found by its number. Read the "
                             "chapter with get_legislation_text on this id and look for it there. " + h.snippet).strip()
            r.items = [*chap, *(h for h in r.items if h not in chap)]
        first = other
        if not other and cite and page == 1:       # the record was asked for the number (page 1) and holds no such section
            first = ("No section with that number was found in Lexifina's record; these only contain the words."
                     if slug in us_law.PROVISION_IN_ID else
                     "No section with that number was found; these only contain the words.")
        r.note = _note(slug, " ".join(x for x in (first, r.note, _live_id_hint(slug, cite)) if x))
        return r

    async def _live_read(self, mod, slug, fn, *a):
        """A live read: a failure is reported as one, never swapped for the record."""
        try:
            return await _live_call(mod, fn, *a)
        except SourceError as e:
            raise SourceError(f"{mod.SOURCE.name} failed: {str(e).rstrip().rstrip('.')}.{_record_hint(slug)}", getattr(e, "status", "")) from e

    async def _record_for_citation(self, slug, cite, room):
        """(hits, note) from Lexifina's record for the section a live citation named: labelled as the record, never
        official. A failure or no hit only adds a note; it never fails the live answer."""
        if not lexifina.enabled():
            return [], "Lexifina's record was not asked (WLM_LEXIFINA=0)."
        try:
            found = await us_cite.rows(cite[0], [], cite[2], cite[3])
        except (SourceError, NotFound, BadRequest):
            return [], "Lexifina's record could not be checked just now (it is a separate, unofficial source)."
        if not found:
            return [], "Lexifina's record has no hit for it (unofficial source)."
        listed = min(len(found), max(room, 0))
        many = ("" if len(found) == 1 else f"{len(found)} codes or titles in the record have a section with that number"
                + (". " if listed == len(found) else f"; {listed} {'is' if listed == 1 else 'are'} listed here and "
                   f"{len(found) - listed} {'is' if len(found) - listed == 1 else 'are'} hidden by the limit. "))
        hits = [LawHit(id=r["path"].rsplit("/", 1)[0], title=r["heading"] or r["path"], type="Lexifina's record, not official",
                       snippet=f"provision: {r['path'].rsplit('/', 1)[-1].removesuffix('.md')} "
                               "(Lexifina's record, not the official publisher)", url=lexifina.REPO)
                for r in found[:max(room, 0)]]
        return hits, (f"{many}The hits after the first are Lexifina's record, not official, and may lag the official "
                      "text." if hits else "Lexifina's record also holds it" + (f" ({len(found)} codes or titles)" if len(found) > 1 else "")
                      + ", not listed (limit reached).")

    async def _search_live(self, mod, slug, query, cite, limit, page):
        """Hits from the state's own site: the citation's section first, else its word search. None: not answered live."""
        to_id = us_law.CITE_TO_ID.get(slug)
        if cite and to_id and not set(cite[1]) <= us_law.CITE_WORDS.get(slug, frozenset()):
            return None        # another code's name ("Fla. Penal Code 782.04"): the record checks code names
        if cite and to_id:
            if page != 1:
                return Results(items=[], total=0, note=_official(mod, "A citation has one answer; there is no further page."))
            section = cite[3]
            if slug in us_law.CHAPTER_ONLY and section.isdigit() and len(section) <= 4:   # a chapter number, not a section
                raise _chapter_only(slug, section)
            chapter = to_id(section, cite[2]) if slug in us_law.CITE_LEAD else to_id(section)
            if not chapter:        # the citation names no usable title ("§ 2502" alone): the record checks it
                return None
            try:
                p = await mod.get_legislation_provision(chapter, section)
            except NotFound:
                return Results(items=[], total=0, note=_official(
                    mod, f"The cited section {section} was not found on the official site, so nothing is listed "
                         "(the site's word search is not run for a citation: it would return unrelated sections). "
                         "Check the number." + _record_hint(slug)))
            except SourceError as e:
                raise SourceError(f"{mod.SOURCE.name} failed: {str(e).rstrip().rstrip('.')}.{_record_hint(slug)}", getattr(e, "status", "")) from e
            if p is not None:
                hit = LawHit(id=f"us-live/{slug}/{chapter}", title=p.law_title, type=f"{_kind(mod)}, live",
                             snippet=f"provision: {p.provision}", url=p.url)
                rec_hits, rec_note = await self._record_for_citation(slug, cite, limit - 1)
                return Results(items=[hit, *rec_hits], total=1 + len(rec_hits), note=_official(
                    mod, "Matched by section number; read it with get_legislation_provision. " + rec_note))
        if getattr(mod, "search_legislation", None) is None or not (query or "").strip():
            return None
        try:
            r = await mod.search_legislation(query, limit=limit, page=page, filters={})
        except SourceError as e:
            raise SourceError(f"{mod.SOURCE.name} failed: {str(e).rstrip().rstrip('.')}.{_record_hint(slug)}", getattr(e, "status", "")) from e
        for h in r.items:
            h.id = f"us-live/{slug}/{h.id}"
            if h.number:
                h.snippet = f"provision: {h.number}. {h.snippet}".strip()
        r.note = _official(mod, r.note)
        return r

    async def get_legislation_toc(self, id):
        live = _live(id)
        if live:
            t = await self._live_read(live[0], live[1], "get_legislation_toc", live[2])
            t.id = f"us-live/{live[1]}/{t.id}"      # the id the "Read one" hint must give back
            t.note = _official(live[0], t.note)
            return t
        act, slug = _act(id)
        res = (await lexifina.call("list_provisions", path=act))["structuredContent"]
        total = (res.get("page") or {}).get("total") or 0
        t = await _law(slug).get_legislation_toc(act)
        if total > len(t.entries):
            t.note = (f"INCOMPLETE: lists the first {len(t.entries):,} of {total:,} sections. Read any section by its "
                      "number with get_legislation_provision, or use search_legislation. " + t.note)
        t.note = _note(slug, t.note)
        return t

    async def get_legislation_provision(self, id, provision):
        live = _live(id)
        if live:
            ident, _, at = live[2].partition("/") if live[1] in us_law.PROVISION_IN_ID else (live[2], "", "")
            # 'us-live/new-york/PEN/125.25' names its provision itself
            if at and (provision or "").strip() not in ("", at):
                raise BadRequest(f"the id already names the provision '{at}'; give the id 'us-live/{live[1]}/{ident}' "
                                 "with the provision, or the same provision twice.")
            p = await self._live_read(live[0], live[1], "get_legislation_provision", ident, at or provision)
            p.note = _official(live[0], p.note)
            return p
        act, slug = _act(id)
        p = re.sub(r"^(?:section|sec|s)(?:\.\s*|\s+)|^§+\s*", "", (provision or "").strip(), flags=re.I)
        if not re.fullmatch(r"[\w.:()-]+", p):
            raise BadRequest("give one section number or a label from get_legislation_toc, e.g. '19.02'.")
        _law(slug)
        path = ""
        try:
            res = await lexifina.call("read_law", path=f"{act}/{p}.md")
            path = f"{act}/{p}.md"
            if not res["structuredContent"].get("text"):   # a missing file is answered as a success without text
                raise NotFound(p)
        except (NotFound, BadRequest):
            found = await us_cite.rows(slug, [], [], p, act)
            if len(found) != 1:
                raise NotFound(f"no single section '{lexifina.esc(p)}' in {act}; "
                               + (f"candidates: {', '.join(r['path'] for r in found)}" if found
                                  else "get_legislation_toc lists its sections.")) from None
            path = found[0]["path"]
            res = await lexifina.call("read_law", path=path)
            if not res["structuredContent"].get("text"):
                raise NotFound(f"'{lexifina.esc(p)}' in {act} has no text in force today in Lexifina's record; "
                               "get_law_history shows its past.") from None
        s = res["structuredContent"]
        as_of, body = _as_of(s, lexifina.text(res))
        return Provision(law_id=act, law_title=s.get("act") or act, provision=path.rsplit("/", 1)[-1].removesuffix(".md"),
                         text=body, url=(s.get("cite") or {}).get("official_url") or lexifina.REPO,
                         as_of=as_of, note=_note(slug))

    async def get_legislation_text(self, id):
        live = _live(id)
        if live:
            t = await self._live_read(live[0], live[1], "get_legislation_text", live[2])
            t.note = _official(live[0], t.note)
            return t
        act, slug = _act(id)
        t = await _law(slug).get_legislation_text(act)
        t.note = _note(slug, t.note)
        return t

    @property
    def notes(self) -> str:
        law = ("Statutes of 49 states and DC: filter state is required; a citation works as the query ('Penal Code 19.02'). "
               "From Lexifina's record, not live from the states. " if lexifina.enabled() else
               "Statutes: off, WLM_LEXIFINA=0 turns off Lexifina. ")
        if us_law.live():
            law += ("Live from the state's own site, not always the official version: " + ", ".join(sorted(us_law.live())) + " (ids 'us-live/<state>/...'). ")
        if "new-york" in us_law.LAW:
            law += ("New York live text needs a free key from the NY Senate Open Legislation site, set as "
                    f"{us_law.LAW['new-york'].ENV} (ids 'us-live/new-york/<law id>' with the location id as the provision, "
                    "or 'us-live/new-york/<law id>/<location id>', e.g. PEN; no search and no citation lookup). Without "
                    "the key, and for New York citations and searches, "
                    + ("Lexifina's record answers. " if lexifina.enabled() else
                       "nothing answers while Lexifina's record is off (WLM_LEXIFINA=0). "))
        if us_courts.COURTS:
            law += ("Court opinions live from the court's own site: " + ", ".join(sorted(us_courts.COURTS)) + ". ")
        if not _key():
            return (law + f"CourtListener (other states' opinions): Inactive, need your own free CourtListener API "
                    f"token. Create an account at courtlistener.com and set {ENV} (see docs/KEYS.md).")
        return law + (
"Opinions of the supreme and appellate courts of all 50 states and DC, from "
                "CourtListener (Free Law Project, non-profit; not an official source). Filter "
                "state ('TX', 'New York') narrows a search to one state; ids are CourtListener "
                "cluster ids.")

    async def search_caselaw(self, query, *, limit, page, filters):
        if not (query or "").strip():
            raise BadRequest("give search words, e.g. 'duty of care'.")
        st = _state(filters["state"]) if filters.get("state") else ""
        slug = next((n.replace(" ", "-") for n, c in _NAMES.items() if c == st), "")
        court = us_courts.COURTS.get(slug)
        if court is not None:
            if getattr(court, "search_caselaw", None) is None:
                raise BadRequest(f"{court.SOURCE.name} has no search; read a decision by its id with get_decision.")
            live_filters = {k: v for k, v in filters.items() if k != "court"}   # the court filter is Lexifina's
            r = await court.search_caselaw(query, limit=limit, page=page, filters=live_filters)
            for h in r.items:
                if not str(h.id).startswith("us-court/"):
                    h.id = f"us-court/{slug}/{h.id}"
            r.note = f"{_court_head(court)}: {court.SOURCE.name} ({court.SOURCE.url}). " + r.note
            if r.incomplete:   # the court's site has no text search: Lexifina's older decisions are searched too
                await self._with_record(r, court, slug, query, limit, page, filters.get("court"))
            return r
        want = str(filters.get("source") or "").strip().lower()
        if want not in ("", "lexifina", "courtlistener"):
            raise BadRequest("filter source is 'lexifina' or 'courtlistener'.")
        if want == "lexifina" or (not _key() and want != "courtlistener"):
            if _REC is None or not lexifina.enabled():
                raise BadRequest("Lexifina's record of state decisions is off or missing; set " + ENV +
                                 " for CourtListener, or pick a state with a live court source "
                                 f"({', '.join(sorted(us_courts.COURTS)) or 'none yet'}).")
            if not st:
                raise BadRequest("Lexifina's record is searched one state at a time: give filters state.")
            f = {"state": slug}
            if filters.get("court"):
                f["court"] = filters["court"]
            r = await _REC.search_caselaw(query, limit=limit, page=page, filters=f)
            _mark_record(r.items)
            r.note = ("Lexifina's record of OLDER decisions (not the official publisher; see the end date below). "
                      + r.note)
            return r
        if not _key():
            raise BadRequest(f"set {ENV} for CourtListener.")
        y_from, y_to = (_year(filters.get(k), k) for k in ("year_from", "year_to"))
        if y_from and y_to and y_from > y_to:
            raise BadRequest(f"year_from ({y_from}) is after year_to ({y_to}).")
        if limit * page > _MAX_ROWS:
            raise BadRequest(f"this search reaches only the first {_MAX_ROWS} results (limit x page "
                             f"<= {_MAX_ROWS}); narrow the query or add year_from/year_to.")
        params = {"q": query, "type": "o",
                  "court": _COURTS[st] if st else " ".join(_COURTS.values())}
        if y_from:
            params["filed_after"] = f"{y_from}-01-01"
        if y_to:
            params["filed_before"] = f"{y_to}-12-31"
        start, end = (page - 1) * limit, page * limit
        first, last = start // _HITS, (end - 1) // _HITS
        rows, total = [], None
        for n in range(first, last + 1):
            data = await _page(params, n)
            total = data.get("count", total)
            rows += [(n * _HITS + i, r) for i, r in enumerate(data.get("results") or [])]
            if not data.get("next"):
                break
        hits = [_hit(r) for i, r in rows if start <= i < end and r.get("cluster_id")]
        return Results(items=hits, total=total, note=(
            f"{st or 'All states and DC'}: supreme and appellate courts, CourtListener relevance order. Free accounts "
            "allow 5 requests a minute and 125 a day."))

    async def _with_record(self, r, court, slug, query, limit, page, rec_court=None):
        """Add Lexifina's record of older decisions to a listing-only live answer (r), in place. The live hits stay
        first and official; the record's hits are marked in their titles; the note says what the record did."""
        who = court.SOURCE.name
        if _REC is None or not lexifina.enabled():
            r.note += (f" Lexifina's record of older decisions was NOT searched ({'switched off, WLM_LEXIFINA=0'
                       if _REC is not None else 'not available'}); {who} has no text search, so words inside "
                       "decisions were not searched at all.")
            return
        try:
            rf = {"state": slug, **({"court": rec_court} if rec_court else {})}
            rec = await _REC.search_caselaw(query, limit=limit, page=page, filters=rf)
        except Exception as e:   # disclosed, never swallowed; the live answer is still returned
            r.note += (f" Lexifina's record of older decisions was searched too but FAILED ({type(e).__name__}: {e}); "
                       f"it is a separate, unofficial source, so this answer holds only the part {who} can search.")
            return
        _mark_record(rec.items)
        n = len(rec.items)
        found = f"shows {n} on this page" if n else "found nothing"
        r.note += (f" Lexifina's record was searched too and {found}. "
                   + (f"Your court={rec_court} filter went to Lexifina's record only; {who} was searched "
                      "as usual and has no court filter. " if rec_court else "")
                   + ("The hits whose ids start with lexifina-court/ come from Lexifina's record, not the official publisher. "
                      if n else "Lexifina's record is not the official publisher. ")
                   + f"Ids starting with us-court/ come from {who}. Lexifina's record: {rec.note}")
        live_total = r.total
        r.items = list(r.items) + list(rec.items)
        if n:
            # Two sources in one list: no single total is true, so none is given; each count keeps its source.
            r.total = None
            # render's None-total header branch comes before its INCOMPLETE branch, so say it first in the note.
            others = [c for c in getattr(us_courts.LEXIFINA_STATE, "_CORPORA", {}).get(slug, ("?",))
                      if c != (rec_court or "main")]
            live_partial = bool(r.incomplete)
            rec_partial = bool(rec.incomplete) or bool(others)
            if live_partial and rec_partial:
                r.note = "INCOMPLETE: only part of each source was searched. " + r.note
            elif live_partial:
                r.note = (f"INCOMPLETE: only part of {who} was searched (its listing covers case names and "
                          "citations only). " + r.note)
            elif rec_partial:
                r.note = "INCOMPLETE: Lexifina's record searched one corpus only. " + r.note
            r.note += (f" No total is given for this mixed list; the two counts are separate: "
                       f"{who}: {'not counted' if live_total is None else f'{live_total:,} matched'}; "
                       f"Lexifina's corpus: {'not counted' if rec.total is None else f'{rec.total:,}'}.")
        elif rec.total is not None and "in this corpus contain" not in (rec.note or ""):
            r.note += (f" Lexifina's corpus holds {rec.total:,} decisions containing the phrase; that count is "
                       f"Lexifina's, not {who}'s, and it is not part of the total above.")
        # With no record items added, r.total stays the live (official) count.
        r.incomplete = r.incomplete or rec.incomplete

    async def get_decision(self, id):
        ref = _http.clean(id)
        lm = re.fullmatch(r"us-court/([a-z-]+)/(.+)", ref)
        if lm:
            court = us_courts.COURTS.get(lm[1])
            if court is None or getattr(court, "get_decision", None) is None:
                raise BadRequest(f"no live court source for '{lm[1]}'.")
            d = await court.get_decision(lm[2])
            d.metadata = {"Source": f"{_court_head(court)}: {court.SOURCE.name} ({court.SOURCE.url})",
                          **(d.metadata or {})}
            return d
        if ref.startswith("lexifina-court/"):
            if _REC is None or not lexifina.enabled():
                raise BadRequest("Lexifina's record of state decisions is off or missing (WLM_LEXIFINA=0).")
            return await _REC.get_decision(ref)
        if not _key():
            raise BadRequest("a CourtListener id needs your own key (" + ENV + "); live court ids look like "
                             "'us-court/illinois/<id>'.")
        m = re.fullmatch(r"(?:https?://(?:www\.)?courtlistener\.com)?/?(?:opinion/)?(\d{1,12})(?:/.*)?", ref)
        if not m:
            raise BadRequest("id is a CourtListener cluster id from search_caselaw, e.g. '10348460' "
                             "(or a courtlistener.com/opinion/... link).")
        cid = m[1]
        found = (await _api("search/", {"q": f"cluster_id:{cid}", "type": "o"})).get("results") or []
        if not found:
            raise NotFound(f"no CourtListener decision with cluster id {cid}.")
        hit = found[0]
        ops = (await _api("opinions/", {"cluster": cid, "fields": "id,type,author_str,per_curiam,"
                                        "html_with_citations,plain_text,download_url"})).get("results") or []
        parts, meta = [], {}
        for o in sorted(ops, key=lambda o: o.get("type") or "999"):   # lead, concurrences, dissents
            body = _http.html_to_md(o["html_with_citations"]) if o.get("html_with_citations") \
                else (o.get("plain_text") or "").strip()
            if not body:
                continue
            head = _TYPES.get(o.get("type"), "Opinion")
            if o.get("author_str"):
                head += f", {o['author_str']}"
            elif o.get("per_curiam"):
                head += ", per curiam"
            parts.append(f"## {head}\n\n{body}" if len(ops) > 1 else body)
            if o.get("download_url") and "Court's copy" not in meta:
                meta["Court's copy"] = o["download_url"]
        if not parts:
            raise SourceError(f"CourtListener has no opinion text for cluster {cid}.", 200)
        if hit.get("citation"):
            meta["Citations"] = ", ".join(hit["citation"])
        if hit.get("status"):
            meta["Status"] = hit["status"]
        if hit.get("judge"):
            meta["Judges"] = _http.clean(hit["judge"])
        h = _hit(hit)
        return Decision(id=cid, title=h.title, text="\n\n".join(parts), url=h.url, court=h.court,
                        date=h.date, case_number=_http.clean(hit.get("docketNumber")),
                        summary=_http.clean(hit.get("syllabus")), metadata=meta)
