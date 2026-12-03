"""US state statute citations, resolved in Lexifina's record.

Lexifina's find_provision answers near misses as if they were hits (probed 2026-12-01: 720 ILCS 5/9-1, murder,
gave an Election Code section; Va. Code 18.2-32 gave 18.2-32.1 first). So a row counts only when its own
number is the one asked for; everything else is a candidate at most.
"""
from __future__ import annotations

import re

from . import lexifina
from .base import NotFound

_STATUTES = {"california", "district-of-columbia", "indiana", "new-jersey", "utah"}  # corpus "statutes", else "acts"
_REPEAT = {"california", "new-york", "texas", "maryland", "pennsylvania", "illinois", "maine", "massachusetts",
           "delaware", "vermont", "oklahoma"}
# Nebraska's comma sections ("28-3,100", "77-27,119.01") are one number: a hyphen part, a comma, exactly three digits
_NUM = r"(?:\d{1,4}-\d{1,3},\d{3}(?![\d,])(?:\.\d{1,3})?|\d+[A-Za-z]{0,2}(?:[.:/-]\d*[A-Za-z]{0,2}\d*)*(?<![.:/-]))"

# Short forms, dots and case ignored. State forms first, then the codes of the states that number each code anew.
_STATE = {
    "ala code": "alabama", "alaska stat": "alaska", "ars": "arizona", "ariz rev stat": "arizona", "cal": "california",
    "crs": "colorado", "colo rev stat": "colorado", "conn gen stat": "connecticut", "cgs": "connecticut", "cgsa": "connecticut", "del c": "delaware",
    "delc": "delaware", "del code": "delaware", "dc code": "district-of-columbia", "fla stat": "florida", "ocga": "georgia",
    "ga code": "georgia", "haw rev stat": "hawaii", "hrs": "hawaii", "ark code": "arkansas", "idaho code": "idaho", "ilcs": "illinois", "ind code": "indiana", "iowa code": "iowa",
    "ksa": "kansas", "kan stat": "kansas", "krs": "kentucky", "ky rev stat": "kentucky", "la rs": "louisiana", "lars": "louisiana",
    "la rev stat": "louisiana", "lsa rs": "louisiana", "mrs": "maine", "mrsa": "maine", "me rev stat": "maine", "md code": "maryland", "md": "maryland",
    "mgl": "massachusetts", "mass gen laws": "massachusetts", "mcl": "michigan", "mich comp laws": "michigan",
    "minn stat": "minnesota", "miss code": "mississippi", "mo rev stat": "missouri", "rsmo": "missouri",
    "mca": "montana", "mont code": "montana", "neb rev stat": "nebraska", "rrs neb": "nebraska", "nrs": "nevada", "nev rev stat": "nevada",
    "nh rev stat": "new-hampshire", "njsa": "new-jersey", "njs": "new-jersey", "nj stat": "new-jersey",
    "ny": "new-york", "ncgs": "north-carolina", "nc gen stat": "north-carolina", "ndcc": "north-dakota",
    "nd cent code": "north-dakota", "ohio rev code": "ohio", "okla stat": "oklahoma", "os": "oklahoma", "ors": "oregon",
    "or rev stat": "oregon", "pacs": "pennsylvania", "pa cons stat": "pennsylvania", "ri gen laws": "rhode-island", "rigl": "rhode-island",
    "sc code": "south-carolina", "sdcl": "south-dakota", "sd codified laws": "south-dakota", "tca": "tennessee",
    "tenn code": "tennessee", "tex": "texas", "utah code": "utah", "vsa": "vermont", "vt stat": "vermont",
    "va code": "virginia", "rcw": "washington", "wash rev code": "washington", "w va code": "west-virginia",
    "wva code": "west-virginia", "wis stat": "wisconsin", "wyo stat": "wyoming",
    # well-known short forms (R1b-3): NH RSA, Michigan MCLA, Missouri V.A.M.S., Ohio R.C., Florida F.S.
    "rsa": "new-hampshire", "nh rsa": "new-hampshire", "nh": "new-hampshire", "mcla": "michigan", "vams": "missouri", "rc": "ohio",
    "ohio rc": "ohio", "fs": "florida",
}
_WORDS = {"bus": "business", "prof": "professions", "civ": "civil", "proc": "procedure", "crim": "criminal",
          "gov": "government", "govt": "government", "veh": "vehicle", "lab": "labor", "fam": "family",
          "prob": "probate", "evid": "evidence", "educ": "education", "corp": "corporations", "ins": "insurance",
          "welf": "welfare", "inst": "institutions", "pub": "public", "res": "resources", "rev": "revenue",
          "prop": "property", "com": "commerce", "gen": "general", "oblig": "obligations",
          "dom": "domestic", "rel": "relations", "exec": "executive", "est": "estates", "penal": "penal",
          "transp": "transportation", "occ": "occupations", "fin": "finance", "util": "utilities", "elec": "elections",
          "cts": "courts", "jud": "judicial"}
# With the state taken from the caller, a query still has to look like a citation: a "§", "s."/"Sec.", or a code's name
# ("Penal Code 19.02"). Words and a number alone ("negligence 2024", "section 5") are a word search.
_CODE_WORD = set(_WORDS.values()) | {"code", "codes", "stat", "cplr", "cpl"}
_MARK = re.compile(r"§|(?<![\w.])(?:s|sec|f\.s)\.(?=\s|\d)", re.I)
# With the state taken from the caller, a bare section number is a citation too: "95.11", "28-3-109", "Section 95.11".
# Rule: nothing but the word "section"/"sec"/"s" before a number that has a separator ( . - : / ). A lone integer
# ("section 5", "5", "2024") and any other word ("Highway Law 5", "tort law 2024") stay a word search.
_SECTION_ONLY = {"section", "sec", "s"}
_DROP = {"and", "of", "the", "code", "codes", "law", "laws", "section", "sec", "s", "ann", "annotated", "act", "stat",
         "statutes", "c", "ch", "chapter", "art", "article", "title", "tit", "general", "revised"}


# What the record holds less of, or took from somewhere other than the state (list_jurisdictions and
# official_url of sampled provisions, 2026-12-01).
THIN = {
    "arkansas": "only a catalogue of acts (about 300 files), not the code", "hawaii": "only about 170 files",
    "mississippi": "about 4,400 files", "rhode-island": "about 2,000 files, not the whole code",
    "nebraska": "about 5,300 files", "idaho": "about 5,300 files",
    "wyoming": "acts as enacted; the code may not be fully consolidated",
    "colorado": "sampled text was taken from an archive.org copy of a 2023 edition, not from the state's site",
    "tennessee": "sampled text was taken from an archive.org copy of a 2020 edition, not from the state's site",
    "georgia": "sampled text was taken from a third-party dataset on GitHub, not from the state's site",
}


# A known section's citation found nothing here (tested 2026-12-01); word search works where the text is held.
NO_CITATION = {"arkansas", "mississippi"}


def note(slug: str) -> str:
    t = THIN.get(slug)
    return f"{slug.replace('-', ' ').title()}: {t}. Check the official text." if t else ""


def slug_of(jurisdiction: str) -> str:
    """The state a jurisdiction argument names. "georgia" alone is the country."""
    s = jurisdiction.removeprefix("united-states/").split("/")[0].replace(" ", "-")
    return s if s in _STATE.values() and (s != "georgia" or jurisdiction.startswith("united-states/")) else ""


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w ]+", " ", s.lower().replace(".", "").replace("'", ""))).strip()


def parse(cite: str, slug: str = "") -> tuple[str, list[str], list[str], str] | None:
    """(state slug, code-name words, leading numbers, section number), or None when it is not a state citation."""
    text = re.sub(r"\s+", " ", cite).strip()
    for short, full in ((r"C\.? ?P\.? ?L\.? ?R\.?", "Civ. Prac. Law & Rules"), (r"C\.? ?P\.? ?L\.?", "Crim. Proc. Law")):
        text = re.sub(rf"(?<=N\.Y\. ){short}(?= )", full, text)
    m = re.search(rf"(?<![\w.]){_NUM}(?=(?:\s*\([^)]*\))*[\s.,]*$)", text)
    if not m:
        return None
    number, head = m[0], text[:m.start()]
    if "/" in number:                                     # 720 ILCS 5/9-1
        act, number = number.split("/", 1)
        head += f" {act}"
    lead = re.findall(rf"(?<![\w.]){_NUM}", head)
    spaced = re.sub(r"\.\s+(?=[A-Z]\.)", ".", head)     # "N. Y." -> "N.Y."
    flat = _flat(re.sub(rf"(?<![\w.]){_NUM}", " ", spaced))
    for name in sorted(_STATE, key=len, reverse=True):
        if re.match(rf"{name}\b", flat):
            found, flat = _STATE[name], flat[len(name):].strip()
            break
    else:
        full = next((n for n in sorted(set(_STATE.values()), key=len, reverse=True)
                     if re.match(rf"{n.replace('-', ' ')}\b", flat)), "")
        found, flat = full, flat[len(full):].strip() if full else flat
    if not (slug or found) or (slug and found and slug != found):
        return None
    words = [_WORDS.get(w, w) for w in flat.split()]
    if not found and not (_MARK.search(cite) or _CODE_WORD & (set(words) | set(flat.split()))
                          or (slug == "louisiana" and "rs" in flat.split())      # "R.S. 14:30", "RS 14:30"
                          or (slug and re.search(r"[.:/-]", number) and set(flat.split()) <= _SECTION_ONLY)):
        return None
    return slug or found, [w for w in words if w not in _DROP], lead, number


# Not a section: the number of a subdivision, chapter, article or part, and a year.
_SUB = re.compile(r"(?:(?<![\w.])c|titles?|tit|subds?|subdivisions?|subsecs?|subsections?|paras?|paragraphs?|ch|chs|chapters?|arts?|articles?|pts?|parts?)"
                  r"\.?\s*$", re.I)
_YEAR = re.compile(r"(?:19|20)\d\d(?:-(?:(?:19|20)\d\d|\d\d))?$")   # 2024, and a span: 2023-2024, 2022-23
_AFTER_CODE = re.compile(r"(?:C\.?\s?S\.?(?:A\.?)?|Stats?\.?)\s*(?:§+\s*)?$")   # "Pa.C.S. 1921": a section, not a year
_JOINED = re.compile(r"\s*(?:/|,|;|&|and|or|through|thru|to|plus)?\s*(?:§+\s*)?$", re.I)
_PLAIN, _COMPOUND = re.compile(r"\d{3,}[A-Za-z]?$"), re.compile(r"\d+[A-Za-z]?(?:[.-]\d+[A-Za-z]*)+$")
_CODE_NAME = re.compile(r"\s*(?:[A-Z][A-Za-z]*\.|(?!(?:AND|OR|TO|THRU|THROUGH|PLUS|VS|ALSO)\b)[A-Z]{2,}\b)")  # "Pa.C.S.", "ILCS": a title before it


def several(query: str, lead: bool = False) -> tuple[str, str, list[str]] | None:
    """A citation that names more than one section: (the query cut after the first section, the first section, the
    others), else None. Counts the section-shaped numbers, not the words between them. Not counted: years, numbers
    in parentheses, numbers after subd./chapter/article/part and the like, and, when `lead` (the state cites a title
    first, "18 Pa.C.S. 2502"), a number followed by a code name. Hyphens inside a number never split it. Out of
    scope: a range glued without spaces ("18.2-32-18.2-33", "2502-2504") is one number here."""
    text = re.sub(r"\s+", " ", query).strip()
    flat = re.sub(r"\([^)]*\)", lambda m: " " * len(m[0]), text)
    found = []
    for m in re.finditer(rf"(?<![\w.]){_NUM}", flat):
        parts = [m[0]] if re.search(r"ILCS\s*$", flat[:m.start()]) else m[0].split("/")
        # 5 ILCS 140/7 is act/section, kept whole. Otherwise: 18.2-32/18.2-33, 768.81/768.82/768.83, 768.81/.82, 18.2-32/33, 1921/1922, 2502/2503/2504 (short tails are kept as written, never composed); not 720 ILCS 5/9-1
        if len(parts) > 1 and (_COMPOUND.match(parts[0]) or _PLAIN.match(parts[0])) and all(
                _COMPOUND.match(x) or re.fullmatch(r"\d+|\.\d+", x) for x in parts[1:]) and (
                all(_COMPOUND.match(x) for x in parts) or _COMPOUND.match(parts[0]) or len(parts) == 2 and re.fullmatch(r"\d+", parts[1])
                or len(parts) > 2 and all(_PLAIN.match(x) for x in parts)):
            spans, pos = [], m.start()
            for x in parts:
                spans.append((pos, pos + len(x)))
                pos += len(x) + 1
        else:
            spans = [(m.start(), m.end())]
        for a, b in spans:
            n = _Num(a, b, flat[a:b])
            if _SUB.search(flat[:a]) or (c := _CODE_NAME.match(flat, b)) and (lead or not c[0].endswith(".")):
                continue
            if text[:a].endswith(")"):                # 893.13(1)(a)1.: a sub-paragraph, not a section
                continue
            if lead and re.fullmatch(r"\d{1,2}", n.text) and re.match(r"\s*,?\s*(?:§|sec)", flat[b:], re.I):
                continue                              # Pa.C.S. 18 § 2502: the title, not a section
            if _YEAR.match(n.text) and not (lead and n.text[:4] == n.text and _is_section_year(flat[:a], found)):
                continue
            found.append(n)
    if len(found) < 2:
        return None
    cut = found[0].end() + len(re.match(r"(?:\s*\([^)]*\))*", text[found[0].end():])[0])
    return text[:cut], found[0].text, [m.text for m in found[1:]]


class _Num:
    def __init__(self, start: int, end: int, text: str):
        self.start, self.end_, self.text = start, end, text

    def end(self) -> int:
        return self.end_


def _is_section_year(before: str, found: list) -> bool:
    """A 19xx/20xx number in a title-first state is a section when it follows the code name ("1 Pa.C.S. 1921") or
    follows a section that was itself year-shaped, joined by a connector ("1921 and 1922"). A year after a comma or
    "and" behind any other section ("18 Pa.C.S. 2502, 2024") stays a year."""
    if _AFTER_CODE.search(before.rstrip()):
        return True
    return bool(found and _YEAR.match(found[-1].text) and _JOINED.fullmatch(before[found[-1].end_:]))


def has_number(heading: str, number: str) -> bool:
    """The heading's own number is `number`: 18.2-32 is not 18.2-32.1 and 16-5-1 is not 16-5-19."""
    return bool(re.match(rf"[^\d]{{0,60}}?(?:\d+[A-Za-z]?-(?=\d+[A-Za-z]*\.\d))?(?<![\w.:]){re.escape(number)}(?!\w|[.:-]\w)",
                         heading or "", re.I)
                or re.match(rf"\W*\d+-{re.escape(number)}(?!\w|[.:-]\w)", heading or "", re.I))


def _label_is(path: str, number: str) -> bool:
    """For rows without a heading: the file name holds the number's own digits, e.g. sec-0125-0025 for 125.25."""
    norm = lambda s: [re.sub(r"^0+(?=\d)", "", x) for x in re.findall(r"\d+[a-z]*", s.lower())]
    return norm(path.rsplit("/", 1)[-1].removesuffix(".md")) == norm(number)


def _lead_in(path: str, lead: list[str]) -> bool:
    """The title (or chapter) the citation gives is the one the act's folder starts with."""
    nums = [x.lstrip("0") for x in re.findall(r"\d+(?:-?[a-z](?![a-z]))?", path.split("/")[-2].lower())]
    return nums[:len(lead)] == [x.lower().lstrip("0") for x in lead]


def _names(text: str, slug: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower())) - _DROP - set(slug.split("-"))


def _named(row: dict, words: list[str], slug: str) -> bool:
    """The act is called exactly that: "Civil" is not Civil Procedure, "Insurance" not Unemployment Insurance."""
    def same(a, b):
        n = min(4, len(a), len(b))
        return a[:n] == b[:n]
    for text in (row["path"].split("/")[-2], row["heading"].partition("§")[0]):
        names = _names(text, slug)
        if len(names) == len(set(words)) and all(any(same(w, n) for n in names) for w in words):
            return True
    return False


def sure(slug: str, words: list[str], lead: list[str]) -> bool:
    """Enough to pick one provision: where numbers repeat across codes or titles, the citation names which."""
    return bool(words or lead) or slug not in _REPEAT


def _known_path(corpus: str, slug: str, lead: list[str], number: str) -> str:
    """The record's own file for a number, in the two states find_provision cannot look up (layout probed 2026-12-01)."""
    if slug == "minnesota" and (m := re.fullmatch(r"(\d+[A-Za-z]?)\.(\d{1,6})", number)):
        return f"{corpus.split('/ch-')[0]}/ch-{m[1].lower()}/{m[1].lower()}-{m[2]:0<6}.md"
    if slug == "illinois" and len(lead) == 2 and (m := re.fullmatch(r"(\d+)-(\d+)", number)):
        return f"{corpus}/ilcs-{lead[0]}-{lead[1]}-article-{m[1]:0>4}/sec-{m[1]:0>4}-{m[2]:0>4}.md"
    return ""


_VERMONT_FOLDER = {"13": "crimes", "11a": "corporations"}   # named by subject in the record; "property" is not mapped (unverified)


def _vermont_path(corpus: str, act: str, lead: list[str], number: str) -> str:
    """title-<n>/sec-<number, 4 digits><letter>.md (layout probed 2026-12-01); "" when the title or number is not plain."""
    m = re.fullmatch(r"(\d+)([A-Za-z]?)", number)
    if not m:
        return ""
    if act:
        base = act if re.search(r"/(?:title-\d+[a-z]?|crimes|corporations)$", act) else ""
    elif len(lead) == 1 and re.fullmatch(r"\d+[A-Za-z]?", lead[0]):
        t = lead[0].lower()
        base = f"{corpus}/{_VERMONT_FOLDER.get(t, f'title-{t}')}"
    else:
        base = ""
    return f"{base}/sec-{m[1]:0>4}{m[2].lower()}.md" if base else ""


async def _vermont_row(path: str, number: str) -> list[dict]:
    """The file, if it holds text whose own heading carries `number` (a neighbouring section is never returned)."""
    try:
        res = await lexifina.call("read_law", path=path, max_chars=200)
    except (NotFound, lexifina.BadRequest):
        return []
    line = ((res.get("structuredContent") or {}).get("text") or "").lstrip().split("\n", 1)[0].lstrip("# ").strip()
    return [{"path": path, "heading": line}] if line and has_number(line, number) else []


async def rows(slug: str, words: list[str], lead: list[str], number: str, act: str = "") -> list[dict]:
    """Provisions whose own number is `number`; when a code name or title number was given, only those in it."""
    place = f"united-states/{slug}"
    corpus = act or f"{place}/{'statutes' if slug in _STATUTES else 'acts'}"
    if slug == "vermont" and (guess := _vermont_path(corpus, act, lead, number)):
        return await _vermont_row(guess, number)     # the layout is regular: a miss is an absent section
    if guess := _known_path(corpus, slug, lead, number):
        try:
            res = await lexifina.call("read_law", path=guess, max_chars=200)
            s = res.get("structuredContent") or {}
            if s.get("text"):      # a file that does not exist is answered as a success without text
                return [{"path": guess, "heading": s.get("title") or s.get("heading") or ""}]
        except (NotFound, lexifina.BadRequest):
            pass
    tries = [(f"{' '.join(words)} {number}", act or place)] if words else []
    if lead:
        tries += [(f"ilcs-{'-'.join(lead)} {number}", place)] if slug == "illinois" else [
            (f"{kind} {lead[-1]} section {number}", place) for kind in ("title", "chapter")]
    tries += [(number, corpus), (f"section {number}", corpus), (f"{corpus} {number}", place)]
    for q, j in tries:
        try:
            res = await lexifina.call("find_provision", query=q, jurisdiction=j, max_results=10)
        except NotFound:
            continue
        except lexifina.BadRequest:
            continue
        ok = []
        for r in (res.get("structuredContent") or {}).get("results") or []:
            path, heading = r.get("path", ""), r.get("heading") or r.get("title") or ""
            heading = re.split(r"\s*\((?:read as|matched)", heading)[0]
            if not path.startswith(corpus + "/") or not path.endswith(".md"):
                continue
            if not (has_number(heading, number) if re.search(r"\d", heading[:60]) else _label_is(path, number)):
                continue
            if lead and not _lead_in(path, lead):
                continue
            row = {"path": path, "heading": heading}
            if not words or _named(row, words, slug):
                ok.append(row)
        if ok:
            return ok
    return []
