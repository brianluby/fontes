"""Older US state court decisions, read from Lexifina's record (not the official publisher).

Lexifina (github.com/lexifina/global-law) keeps one case-law corpus per group of state courts
(united-states/<state>/caselaw, <state>-appellate, <state>-other-courts; New York has three
appellate corpora by period). The decisions are the Caselaw Access Project's scans of the printed
reporters (Harvard Law School Library, CC0); that archive is closed, so each corpus stops at the
date of its newest decision. Fontes reads that date from the record on every call
(list_jurisdictions, field last_change_in_record) and puts it in the answer. It is not the
record's other date, "record_to", which is only the day Lexifina last checked the archive.

Probed 2026-12-01 (only Illinois was read): search_law with kind="judgments" and a corpus as
jurisdiction searches that one corpus only (a state name does not reach its "-appellate" corpus);
it pages by matching text lines, not by decisions, and gives titles for a few hits only; read_law
answers a decision's path with its text and a front matter block, and answers a missing path
without an error (no text, no last change).

Id: "lexifina-court/<corpus>/<court folder>/<year>/<file name>", for example
"lexifina-court/illinois/illinois-supreme-court/2007/226-Ill-2d-515". Live ids are
"us-court/<slug>/..." and CourtListener's are numbers, so the three cannot be mixed up.

Off with WLM_LEXIFINA=0. Calls are Lexifina's hosted MCP server (lexifina.py), one at a time.
"""
from __future__ import annotations

import re

from .. import _http, lexifina
from ..base import BadRequest, NotFound, Source
from ..models import Decision, DecisionHit, Results

HOST = lexifina.HOST
MIN_INTERVAL = {HOST: 1.0}
PREFIX = "lexifina-court/"

# State -> the suffixes of its caselaw corpora, from Lexifina's listing read 2026-11-30 (an earlier
# reading: the corpus names are fixed here, but each corpus's name and dates are read at call time).
# "main" is the corpus named for the state itself. Territories, tribal and federal courts are left out.
_CORPORA = {
    "alabama": ("appellate", "main"), "alaska": ("appellate", "main"), "arizona": ("appellate", "main"),
    "arkansas": ("appellate", "main"), "california": ("appellate", "other-courts", "main"),
    "colorado": ("appellate", "main"), "connecticut": ("appellate", "other-courts", "main"),
    "delaware": ("other-courts", "main"), "district-of-columbia": ("appellate", "other-courts", "main"),
    "florida": ("appellate", "other-courts", "main"), "georgia": ("appellate", "main"),
    "hawaii": ("appellate", "main"), "idaho": ("appellate", "main"),
    "illinois": ("appellate", "other-courts", "main"), "indiana": ("appellate", "other-courts", "main"),
    "iowa": ("appellate", "main"), "kansas": ("appellate", "main"), "kentucky": ("appellate", "main"),
    "louisiana": ("appellate", "main"), "maine": ("main",), "maryland": ("appellate", "other-courts", "main"),
    "massachusetts": ("appellate", "other-courts", "main"), "michigan": ("appellate", "main"),
    "minnesota": ("appellate", "main"), "mississippi": ("appellate", "main"),
    "missouri": ("appellate", "main"), "montana": ("main",), "nebraska": ("appellate", "main"),
    "nevada": ("main",), "new-hampshire": ("other-courts", "main"),
    "new-jersey": ("appellate", "other-courts", "main"), "new-mexico": ("appellate", "main"),
    "new-york": ("appellate-1714-1933", "appellate-1934-1991", "appellate-1992-2018", "other-courts", "main"),
    "north-carolina": ("appellate", "other-courts", "main"), "north-dakota": ("main",),
    "ohio": ("appellate", "other-courts", "main"), "oklahoma": ("appellate", "main"),
    "oregon": ("appellate", "other-courts", "main"), "pennsylvania": ("appellate", "other-courts", "main"),
    "rhode-island": ("other-courts", "main"), "south-carolina": ("appellate", "other-courts", "main"),
    "south-dakota": ("main",), "tennessee": ("appellate", "other-courts", "main"),
    "texas": ("appellate", "main"), "utah": ("appellate", "main"), "vermont": ("main",),
    "virginia": ("appellate", "other-courts", "main"), "washington": ("appellate", "main"),
    "west-virginia": ("other-courts", "main"), "wisconsin": ("appellate", "main"), "wyoming": ("main",),
}


def _corpus(state: str, court: str) -> str:
    return state if court == "main" else f"{state}-{court}"


_ALL = {_corpus(s, c): (s, c) for s, cs in _CORPORA.items() for c in cs}

SOURCE = Source(
    name="Lexifina record of older US state court decisions (Caselaw Access Project scans)",
    url=lexifina.REPO, covers=("caselaw",), official=False,
    licence=("Decisions: Caselaw Access Project (Harvard Law School Library), CC0 1.0; court opinions "
             "are not copyrightable. Lexifina's tools and tables CC0."),
    rate_limit=("60 calls a minute and 10,000 a day per address, one at a time (Lexifina's hosted MCP "
                "documentation, read 2026-11-27); Lexifina's own tool answers mention a lower public limit of "
                "10 a minute and 100 a day. Fontes waits 1 s between calls and does not retry after a 429 "
                "limit answer."),
    terms_url="https://github.com/lexifina/global-law/blob/main/LICENSE.md",
    warning=("From Lexifina's record, NOT the official publisher and not the courts' own text. Each corpus "
             "stops at the date of its newest decision (the 'last_change_in_record' Lexifina gives, read "
             "at every call and shown in the answer); nothing later is in it. The text is a scan of the "
             "printed reporter, without headnotes. Check a decision against the court's own text or the "
             "reporter before relying on it. Search finds the words you type as ONE exact phrase, "
             "not as separate words, so keep it to a short phrase: a long query that returns nothing is "
             "not a finding that no decision deals with the subject."),
    probe={"filters": {"state": "illinois"}},
)

_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
_PATH = re.compile(r"united-states/(?P<corpus>[a-z0-9-]+)/caselaw/decisions/(?P<court>[a-z0-9-]+)/"
                   r"(?P<year>\d{4})/(?P<stem>[A-Za-z0-9][A-Za-z0-9._-]*)\.md")
_ID = re.compile(r"(?P<corpus>[a-z0-9-]+)/(?P<court>[a-z0-9-]+)/(?P<year>\d{4})/(?P<stem>[A-Za-z0-9][A-Za-z0-9._-]*)")
_FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
_WINDOW = 40        # most matching lines one search call reads (search_law pages by line)
_PARTS = 5          # read_law calls for one decision
_PART = 100000


_WHO = "Lexifina's record of older state court decisions (not the official publisher)"
_LOWER = {"of", "and", "the", "for", "in", "on", "to", "at", "a", "an"}
_UPPER = {"us": "US", "dc": "DC", "u": "U", "s": "S"}


def court_name(folder: str) -> str:
    """A readable court label from Lexifina's court folder name, and nothing more: hyphens become
    spaces, each word is capitalised, "of", "and", "the" and similar small words stay lower case
    (except as the first word), and "us"/"dc" are upper case. No word is added, dropped or
    translated, so "supreme-court-of-texas" gives "Supreme Court of Texas" and an unknown folder
    gives its own words. Search results carry no court name; get_decision gives the court's name
    from the decision's own front matter, which wins over this label there."""
    words = [w for w in re.split(r"-+", folder.strip().lower()) if w]
    return " ".join(_UPPER.get(w) or (w if w in _LOWER and i else w.capitalize())
                    for i, w in enumerate(words))


def _need_enabled() -> None:
    if not lexifina.enabled():
        raise BadRequest(lexifina.OFF)


def _state(filters: dict | None) -> tuple[str, str]:
    f = filters or {}
    raw = str(f.get("state") or "").strip().lower().replace("_", "-")
    state = re.sub(r"\s+", "-", raw)
    if state not in _CORPORA:
        raise BadRequest(f"{_WHO}: filters must name one state or DC by its full name, e.g. "
                         "{'state': 'illinois'} or 'new-york' or 'district-of-columbia'. Abbreviations are "
                         "not read here, and no corpus is held for anything else.")
    court = str(f.get("court") or "main").strip().lower()
    if court not in _CORPORA[state]:
        raise BadRequest(f"{_WHO}: court for {state} is one of: {', '.join(_CORPORA[state])} ('main' is the "
                         f"corpus named for the state itself); that court is not held.")
    return state, court


async def _info(corpus: str) -> dict:
    """Name and dates of one corpus, as Lexifina's listing gives them now. 'end' is the date of the
    newest decision in the record ('' when the listing does not give a date)."""
    res = await lexifina.call("list_jurisdictions", jurisdiction=f"united-states/{corpus}")
    for c in (res.get("structuredContent") or {}).get("corpora", []):
        if c.get("path") == f"united-states/{corpus}/caselaw":
            end = c.get("last_change_in_record") or ""
            start = c.get("record_starts") or ""
            checked = c.get("complete_to") or ""
            return {"name": lexifina.esc(str(c.get("name") or "")), "count": c.get("provision_files"),
                    "start": start if _DAY.fullmatch(start) else "",
                    "end": end if _DAY.fullmatch(end) else "",
                    "checked": checked if _DAY.fullmatch(checked) else ""}
    return {"name": "", "count": None, "start": "", "end": "", "checked": ""}


def _notice(corpus: str, info: dict) -> str:
    """The sentence every answer carries: whose record this is, and where it ends (as read now)."""
    what = info["name"] or f"the corpus {corpus}"
    if info["end"]:
        span = (f"from {info['start']} " if info["start"] else "") + f"to {info['end']}"
        end = (f"The newest decision in this corpus is dated {info['end']} (the record covers {span}); "
               f"Lexifina's record holds nothing decided later.")
        if info["checked"]:
            end += (f" Lexifina last checked it complete against its source on {info['checked']}, "
                    "which is not the date of the newest decision.")
    else:
        end = ("Lexifina's listing did not give the date of this corpus's newest decision when it was read, "
               "so how far it reaches is NOT known; later decisions may be missing.")
    return (f"From Lexifina's record ({what}), not the official publisher and not the court's own text: "
            f"Caselaw Access Project scans of printed reporters. {end} "
            "Check a decision against the court's own text before relying on it.")


def _scope(state: str, court: str, info: dict) -> str:
    """Which one corpus a search read, and how to read another. Without a court filter the corpus is
    "main", the one named for the state itself (see _corpus); its name is the one Lexifina's listing
    gives now (it differs by state: a supreme court, or a court of last resort and other courts), and
    when the listing gives none the sentence says only "the main (highest) court corpus"."""
    others = [c for c in _CORPORA[state] if c != court]
    label = court_name(state)
    if state == "district-of-columbia":
        label = "the " + label
    name = re.sub(r"^Case law: United States, ", "", info["name"])
    if court == "main":
        what = name or "the main (highest) court corpus"
        if name and " other court" in name:   # a listing name for a group of courts: one corpus
            head = f"Lexifina's record: only Lexifina's main corpus for {label} was searched ({name})"
        else:
            head = f"Lexifina's record: only {what} was searched"
        if others:
            return (f"{head}; the other Lexifina corpora for {label} ({', '.join(others)}) were not. "
                    + _offer(others))
        return f"{head}; Fontes knows of no other Lexifina corpus for {label}, so there is no court filter to offer."
    what = f"the corpus '{court}'" + (f" ({name})" if name else "")
    return (f"Lexifina's record: only {what} of {label} was searched; the other corpora ({', '.join(others)}) were "
            "not. " + _offer(others))


def _offer(others: list[str]) -> str:
    return "Use the filter " + " or ".join(f"court={c}" for c in others) + " to search one of them (one per call)."


def _id(m: re.Match) -> str:
    return f"{PREFIX}{m['corpus']}/{m['court']}/{m['year']}/{m['stem']}"


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    _need_enabled()
    if not (query or "").strip():
        raise BadRequest("give search words, e.g. 'res ipsa loquitur'.")
    state, court = _state(filters)
    corpus = _corpus(state, court)
    words = len(_http.clean(query).replace('"', " ").split())
    w = max(1, min(int(limit), _WINDOW))
    res = await lexifina.call("search_law", query=query, jurisdiction=f"united-states/{corpus}",
                              kind="judgments", max_results=w, offset=(page - 1) * w)
    s = res.get("structuredContent") or {}
    titles = {m.get("path"): m for m in s.get("matches") or []}
    items, seen, skipped = [], set(), 0
    for r in s.get("results") or []:
        p = r.get("path") or ""
        if p in seen:
            continue
        seen.add(p)
        m = _PATH.fullmatch(p)
        if not m or m["corpus"] != corpus:
            skipped += 1
            continue
        t = titles.get(p) or {}
        items.append(DecisionHit(
            id=_id(m), court=court_name(m["court"]),
            title=lexifina.esc(t.get("title") or f"{m['stem']} (file name; get_decision gives the case name)"),
            snippet=lexifina.esc(str(r.get("text") or "")[:300]),
            url=t.get("official_url") or "", has_text=True))
    info = await _info(corpus)
    exact = s.get("matched_by") == "index" and isinstance(s.get("provision_count"), int)
    note = _notice(corpus, info)
    note += (" " + _scope(state, court, info) + f" Page {page} reads matching text lines {(page - 1) * w + 1} to "
             f"{page * w} of the record's list, so a decision can appear on two pages and a page can hold fewer "
             "decisions than the limit.")
    if exact:
        n, what = s["provision_count"], "phrase" if words > 1 else "word"
        note += (f" {n:,} decision in this corpus contains the {what}." if n == 1
                 else f" {n:,} decisions in this corpus contain the {what}.")
    if skipped:
        note += f" {skipped} hit(s) left out because their path was not in the expected form."
    partial = bool(s.get("case_law_read_in_part") or s.get("case_law_unread_for_time"))
    if partial:
        note += " Lexifina read only part of the corpus within its time limit, so this list may be incomplete."
    if words > 1:
        said = (f"Lexifina searched your {words} words as ONE exact phrase of whole words, in that order, "
                "not as separate words: a decision is found only if it holds the whole phrase. ")
        if not items:
            said += ("Nothing was found for that phrase. This is NOT a finding that no decision in this "
                     "corpus deals with the subject; search a shorter phrase of two or three words, or one "
                     "word. ")
        note = said + note
    elif not items:
        note = ("Nothing was found for that word. This is NOT a finding that no decision in this corpus "
                "deals with the subject; try a different word. ") + note
    return Results(items=items, total=s["provision_count"] if exact else None, note=note, incomplete=partial)


async def get_decision(id: str) -> Decision:
    _need_enabled()
    ref = _http.clean(id)
    m = _ID.fullmatch(ref.removeprefix(PREFIX)) if ref.startswith(PREFIX) else None
    if not m or m["corpus"] not in _ALL or ".." in m["stem"]:
        raise BadRequest(f"{_WHO}: id is a Lexifina court id from search_caselaw, like "
                         f"'{PREFIX}illinois/illinois-supreme-court/2007/226-Ill-2d-515'.")
    corpus = m["corpus"]
    path = f"united-states/{corpus}/caselaw/decisions/{m['court']}/{m['year']}/{m['stem']}.md"
    res = await lexifina.call("read_law", path=path, max_chars=_PART)
    first = res.get("structuredContent") or {}
    if first.get("text") is None or not first.get("last_change"):
        raise NotFound(f"no decision {lexifina.esc(ref)} in Lexifina's record; use an id from search_caselaw.")
    parts, cur = [first["text"]], first
    for _ in range(_PARTS - 1):
        nxt = (cur.get("text_part") or {}).get("next_offset")
        if nxt is None:
            break
        cur = (await lexifina.call("read_law", path=path, max_chars=_PART, offset=nxt)).get("structuredContent") or {}
        parts.append(cur.get("text") or "")
    cut = (cur.get("text_part") or {}).get("next_offset")
    text = "".join(parts)
    meta = {}
    fm = _FRONT.match(text)
    if fm:
        text = text[fm.end():].strip()
        for line in fm[1].split("\n"):
            k, _, v = line.partition(":")
            if k.strip() in ("court", "docket", "decided", "citations", "reporter", "parties", "source_url"):
                meta[k.strip()] = v.strip().strip('"')
    info = await _info(corpus)
    note = _notice(corpus, info)
    if cut is not None:
        note += f" Only the first {cut:,} characters were read; the decision is longer."
    if not text:
        note += " Lexifina holds no opinion text for this decision (the Caselaw Access Project has none)."
    cite = (first.get("cite") or {}).get("pincite") or ""
    title = cite.split(", Case law:")[0] if ", Case law:" in cite else (meta.get("parties") or "").strip("[]\" ")
    cites = meta.get("citations", "").strip("[]").replace('"', "")
    return Decision(
        id=f"{PREFIX}{corpus}/{m['court']}/{m['year']}/{m['stem']}",
        title=lexifina.esc(title or cites or m["stem"]), text=text,
        url=meta.get("source_url") or lexifina.REPO, court=lexifina.esc(meta.get("court") or court_name(m["court"])),
        date=meta["decided"] if _DAY.fullmatch(meta.get("decided", "")) else "",
        case_number=lexifina.esc(meta.get("docket", "")),
        metadata={k: lexifina.esc(v) for k, v in {"Citations": cites, "Reporter": meta.get("reporter", ""),
                                                  "Corpus": info["name"] or corpus}.items() if v},
        note=note)
