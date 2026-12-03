"""Live state statutes, one module per state (see us_law/<slug>.py).

Each module has HOST, SOURCE, MIN_INTERVAL and async functions with the Jurisdiction method
signatures; what a source cannot do is left out. A live id is "us-live/<slug>/<id the module
understands>". The wiring in jurisdictions/us_states.py reads LAW, MIN_INTERVALS and SOURCES.
"""
from __future__ import annotations

import re
from importlib import import_module

# slug -> module name; a state is added here once its module and tests are checked.
STATES: dict[str, str] = {"florida": "florida", "new-york": "new_york", "pennsylvania": "pennsylvania",
                          "virginia": "virginia", "minnesota": "minnesota", "montana": "montana",
                          "west-virginia": "west_virginia",
                          "south-dakota": "south_dakota", "maryland": "maryland", "wyoming": "wyoming",
                          "south-carolina": "south_carolina", "utah": "utah",
                          "delaware": "delaware", "iowa": "iowa", "north-dakota": "north_dakota",
                          "louisiana": "louisiana", "washington": "washington", "hawaii": "hawaii",
                          "missouri": "missouri", "connecticut": "connecticut", "maine": "maine",
                          "kentucky": "kentucky",
                          "vermont": "vermont", "rhode-island": "rhode_island", "new-jersey": "new_jersey",
                          "michigan": "michigan", "illinois": "illinois", "nebraska": "nebraska",
                          "massachusetts": "massachusetts", "oregon": "oregon", "idaho": "idaho"}
# new-york is live only while the user's own key is set; see enabled() in new_york.py and live() below. Its SOURCE and
# MIN_INTERVAL are merged always.

def _pa_title(section: str, lead: list[str]) -> str:
    """Title of "18 Pa.C.S. 2502": the one number before the code's name, if it is a listed title; else ""."""
    t = lead[0].lstrip("0") if len(lead) == 1 and re.fullmatch(r"[0-9]{1,3}", lead[0]) else ""
    return t if t and int(t) in import_module(f"{__name__}.pennsylvania").TITLES else ""


# slug -> function turning a section number from a citation ("768.81") into a live chapter id
# (leading zeros of a chapter are dropped: 095.11 is chapter 95)
# virginia: a section number is "<title>-<number>", and the title (18.2-32 is in title 18.2) is the id that works
# without knowing the chapter; the module finds the chapter itself and rejects a number that is not a section.
CITE_TO_ID: dict[str, object] = {"florida": lambda section: re.sub(r"^0+(?=\d)", "", section.split(".")[0]),
                                 "virginia": lambda section: section.split("-")[0],
                                 "pennsylvania": _pa_title,
                                 # minnesota: "609.02" -> chapter "609" (digits and capital letters, as the Revisor's chapters
                                 # such as 103A); any other shape is "" and stays on the record
                                 "minnesota": lambda section: (section.split(".")[0].upper() if re.fullmatch(
                                     r"[0-9]{1,3}[A-Za-z]{0,2}\.[0-9]{1,6}", section) else ""),
                                 # montana: "1-13-101" -> title "1" (the module finds chapter, part and section from the
                                 # site's index pages); any other shape is "" and stays on the record
                                 "montana": lambda section: (section.split("-")[0] if import_module(
                                     f"{__name__}.montana")._SECTION.fullmatch(section) else ""),
                                 # west-virginia: "11-21-1" -> chapter "11", "5A-3-1" -> "5A"; any other shape is ""
                                 "west-virginia": lambda section: (section.split("-")[0].upper() if import_module(
                                     f"{__name__}.west_virginia")._SECTION.fullmatch(section) else ""),
                                 # south-dakota: "22-18-1" -> title "22" ("23A-1-1" -> "23A"); any other shape is ""
                                 "south-dakota": lambda section: (section.split("-")[0].upper() if import_module(
                                     f"{__name__}.south_dakota")._SECTION.fullmatch(section.upper()) else ""),
                                 # idaho: "Idaho Code Title 18, Chapter 40, 18-4001" -> id "18/40" (CITE_LEAD: the title and
                                 # chapter before the section; the chapter is not derivable from the section number, so a
                                 # bare "Idaho Code 18-4001", one number, a title that is not the section's, or another
                                 # section shape is "" and stays on the record)
                                 "idaho": lambda section, lead: (f"{lead[0]}/{lead[1]}" if len(lead) == 2 and re.fullmatch(
                                     r"[1-9][0-9]?", lead[0]) and re.fullmatch(r"[1-9][0-9]{0,2}", lead[1]) and import_module(
                                     f"{__name__}.idaho")._SECTION.fullmatch(section.upper()) and section.startswith(
                                     lead[0] + "-") else ""),
                                 # maryland: no entry. The id is an article code (gcr = Criminal Law) and the section
                                 # number alone never names the article ("3-202" is in several), so its citations
                                 # stay on the record.
                                 # wyoming: "35-11-318" -> title "35" (one title PDF per lookup); a title the module
                                 # does not hold (34.1, 97, 99) or any other shape is ""
                                 "wyoming": lambda section: (section.split("-")[0] if (
                                     m := import_module(f"{__name__}.wyoming"))._SECTION.fullmatch(section)
                                     and int(section.split("-")[0]) in m.TITLES else ""),
                                 # south-carolina: "15-3-90" -> chapter "15-3", "36-2A-101" -> "36-2A" (the page is a
                                 # chapter); any other shape is ""
                                 "south-carolina": lambda section: (
                                     f"{int(m[1])}-{m[2].lstrip('0') or '0'}" if (m := import_module(
                                         f"{__name__}.south_carolina")._SEC_ID.fullmatch(section.upper())) else ""),
                                 # utah: "78B-6-201" -> title "78B" (the module reads shell and content file of the
                                 # section); any other shape is ""
                                 "utah": lambda section: (section.split("-")[0].upper() if import_module(
                                     f"{__name__}.utah")._SECTION.fullmatch(section) else ""),
                                 # delaware: "8 Del. C. 102" -> title "8" (CITE_LEAD: the one number before the code's
                                 # name); no title number, several, or a leading zero is ""
                                 "delaware": lambda section, lead: (lead[0] if len(lead) == 1 and re.fullmatch(
                                     r"[1-9][0-9]?", lead[0]) and import_module(f"{__name__}.delaware")._SECTION.fullmatch(
                                     section.upper()) else ""),
                                 # iowa: "714.16" -> chapter "714" (2A.1 -> "2A"); any other shape is ""
                                 "iowa": lambda section: (section.split(".")[0].upper() if import_module(
                                     f"{__name__}.iowa")._SECTION.fullmatch(section.upper()) else ""),
                                 # north-dakota: "12.1-16-01" -> chapter "12.1-16"; any other shape is ""
                                 "north-dakota": lambda section: ("-".join(section.split("-")[:2]) if import_module(
                                     f"{__name__}.north_dakota")._SECTION.fullmatch(section) else ""),
                                 # louisiana: "14:30" -> title "14"; any other shape is ""
                                 "louisiana": lambda section: (section.split(":")[0] if re.fullmatch(
                                     r"\d{1,2}:\S+", section) else ""),
                                 # washington: "9A.36.031" -> chapter "9A.36" (title 9A, chapter 36); any other shape is ""
                                 "washington": lambda section: (".".join(section.upper().split(".")[:2]) if import_module(
                                     f"{__name__}.washington")._SECTION.fullmatch(section.upper()) else ""),
                                 # hawaii: "707-701" -> chapter "707" ("103D-101" -> "103D"); any other shape (colon
                                 # numbers, two-digit decimals) is ""
                                 "hawaii": lambda section: (section.split("-")[0].upper().lstrip("0") if import_module(
                                     f"{__name__}.hawaii")._SECTION.fullmatch(section) else ""),
                                 # missouri: "565.020" -> chapter "565" ("400.2A-103" -> "400"; a trailing subsection
                                 # "565.020.2" is kept for the module); any other shape is ""
                                 "missouri": lambda section: (section.split(".")[0] if re.fullmatch(
                                     r"\d{1,3}\.[0-9][0-9A-Za-z-]{2,9}(?:\.\d{1,2})?", section) else ""),
                                 # connecticut: "53a-54a" -> title "53a"; title 42a (the module raises BadRequest
                                 # for it) and any other shape is "", so the citation stays on the record
                                 "connecticut": lambda section: (section.split("-")[0].lower() if import_module(
                                     f"{__name__}.connecticut")._SECTION.fullmatch(section.lower()) and not section.lower(
                                     ).startswith("42a-") else ""),
                                 # maine: "tit. 17-A, 201" -> title "17-A" (CITE_LEAD: the one title before the code's
                                 # name); no title, several, a leading zero or a bad section is ""
                                 "maine": lambda section, lead: (lead[0].upper() if len(lead) == 1 and (
                                     m := import_module(f"{__name__}.maine"))._TITLE.fullmatch(lead[0].upper()) and
                                     lead[0][0] != "0" and m._SECTION.fullmatch(section.upper()) else ""),
                                 # kentucky: "507.020" -> chapter "507" ("304.12-230" -> "304", "202A.011" -> "202A"; the
                                 # module finds the subtitle itself); any other shape is ""
                                 "kentucky": lambda section: (section.split(".")[0].upper() if import_module(
                                     f"{__name__}.kentucky")._SECTION.fullmatch(section.upper()) else ""),
                                 # vermont: "12 V.S.A. 512" -> title "12" (CITE_LEAD: the one title number before the
                                 # code's name; "9A" is an appendix title); hyphenated sections (9A "2-201") are ""
                                 "vermont": lambda section, lead: (lead[0].upper() if len(lead) == 1 and re.fullmatch(
                                     r"[1-9][0-9]?[A-Za-z]{0,2}", lead[0]) and re.fullmatch(
                                     r"[0-9]{1,5}[a-z]{0,2}", section) else ""),
                                 # rhode-island: "11-23-1" -> chapter "11-23" ("11-9.1-3" -> "11-9.1", "6A-2.1-101" ->
                                 # "6A-2.1"); a number with no hyphen is ""
                                 "rhode-island": lambda section: section.rsplit("-", 1)[0] if "-" in section else "",
                                 # new-jersey: "2C:11-3" -> title "2C"; a number with no colon is ""
                                 "new-jersey": lambda section: section.split(":")[0] if ":" in section else "",
                                 # michigan: "750.316" -> chapter "750" ("750.317a" too; a chapter is 1 to 3 digits, no
                                 # leading zero); the section stays "750.316" for the module; any other shape is ""
                                 "michigan": lambda section: (section.split(".")[0] if re.fullmatch(
                                     r"[1-9]\d{0,2}\.\d{1,5}[A-Za-z]{0,3}", section) else ""),
                                 # illinois: "720 ILCS 5/9-1" -> id "720/5" (CITE_LEAD: chapter and Act before the
                                 # code's name, section "9-1" stays as is; the id has no spaces because a live id
                                 # may not hold any, and the module reads "720/5" as "720 ILCS 5"); no pair, a decimal Act ("5 ILCS 5.5", which the
                                 # module refuses) or an out-of-range number is ""
                                 "illinois": lambda section, lead: (f"{lead[0]}/{lead[1]}" if len(lead) == 2 and all(
                                     re.fullmatch(r"[1-9]\d{0,3}", x) for x in lead) and int(lead[0]) <= 999 and import_module(
                                     f"{__name__}.illinois")._SECTION.fullmatch(section) else ""),
                                 # nebraska: "28-303" -> chapter "28" ("28-3,100" and "28-105.01" too); any other shape is ""
                                 "nebraska": lambda section: (section.split("-")[0] if import_module(
                                     f"{__name__}.nebraska")._SECTION.fullmatch(section) else ""),
                                 # massachusetts: "M.G.L. c. 266, s. 30" -> chapter "266" (CITE_LEAD: the one chapter before
                                 # the section; "93A" too); section labels with a comma or a fraction ("3, 4", "102A 1/2")
                                 # do not parse as one number, so they are ""
                                 "massachusetts": lambda section, lead: (lead[0].upper() if len(lead) == 1 and re.fullmatch(
                                     r"[1-9][0-9]{0,2}[A-Za-z]{0,2}", lead[0]) and re.fullmatch(
                                     r"[0-9]{1,4}[A-Za-z]{0,3}", section) else ""),
                                 # oregon: "163.005" -> chapter "163" ("646A.075" -> "646A"); the module checks the rest
                                 "oregon": lambda section: (section.split(".")[0].upper() if re.fullmatch(
                                     r"[1-9][0-9]{0,2}[A-Za-z]?\.[0-9]{3,5}[A-Za-z]?", section) else "")}

# slugs whose live id may end in "/<provision>" ('us-live/new-york/PEN/125.25'); Virginia's "18.2/4" is title/chapter.
# New York has no citation mapping: its code names are many, so its citations stay on the record.
PROVISION_IN_ID: frozenset = frozenset({"new-york"})

# slugs whose live id needs the leading numbers of the citation too ("18" in "18 Pa.C.S. 2502"): CITE_TO_ID gets
# (section, lead) and "" means the citation names no usable title, so it is not answered live
CITE_LEAD: frozenset = frozenset({"pennsylvania", "delaware", "maine", "vermont", "illinois", "massachusetts", "idaho"})

# slugs whose bare number in a query ("768") is a chapter, not a section (Florida chapters run 1 to 1999)
CHAPTER_ONLY: frozenset = frozenset({"florida"})

# slug -> code-name words (as us_cite.parse returns them) a live citation may carry beside the state's name;
# any other word means another code ("Fla. Penal Code 782.04") and is not answered from the live statutes.
CITE_WORDS: dict[str, frozenset] = {"florida": frozenset({"fs", "fsa"}), "virginia": frozenset({"virginia"}),
                                    "pennsylvania": frozenset({"pacs", "pacsa"}),
                                    "iowa": frozenset({"ica"}), "north-dakota": frozenset({"century"}),
                                    "louisiana": frozenset({"rs"}),
                                    "washington": frozenset({"revenue", "washington"}),
                                    "missouri": frozenset({"mo"}),
                                    "massachusetts": frozenset({"gl", "mgla"})}

LAW: dict[str, object] = {s: import_module(f"{__name__}.{m}") for s, m in STATES.items()}
MIN_INTERVALS: dict[str, float] = {}
SOURCES: list = []
for _m in LAW.values():
    MIN_INTERVALS.update(_m.MIN_INTERVAL)
    SOURCES.append(_m.SOURCE)


def live(slug: str | None = None):
    """The live module of one state, or None; with no slug, {slug: module} of every state live right now.
    A module with enabled() (a keyed source, New York) counts only while it says so, read at call time."""
    on = {s: m for s, m in LAW.items() if getattr(m, "enabled", lambda: True)()}
    return on if slug is None else on.get(slug)
