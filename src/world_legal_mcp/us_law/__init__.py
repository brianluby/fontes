"""Live official state statutes, one module per state (see us_law/<slug>.py).

Each module has HOST, SOURCE, MIN_INTERVAL and async functions with the Jurisdiction method
signatures; what a source cannot do is left out. A live id is "us-live/<slug>/<id the module
understands>". The wiring in jurisdictions/us_states.py reads LAW, MIN_INTERVALS and SOURCES.
"""
from __future__ import annotations

import re
from importlib import import_module

# slug -> module name; a state is added here once its module and tests are checked.
STATES: dict[str, str] = {"florida": "florida", "new-york": "new_york", "pennsylvania": "pennsylvania",
                          "virginia": "virginia", "minnesota": "minnesota", "montana": "montana"}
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
                                     f"{__name__}.montana")._SECTION.fullmatch(section) else "")}

# slugs whose live id may end in "/<provision>" ('us-live/new-york/PEN/125.25'); Virginia's "18.2/4" is title/chapter.
# New York has no citation mapping: its code names are many, so its citations stay on the record.
PROVISION_IN_ID: frozenset = frozenset({"new-york"})

# slugs whose live id needs the leading numbers of the citation too ("18" in "18 Pa.C.S. 2502"): CITE_TO_ID gets
# (section, lead) and "" means the citation names no usable title, so it is not answered live
CITE_LEAD: frozenset = frozenset({"pennsylvania"})

# slugs whose bare number in a query ("768") is a chapter, not a section (Florida chapters run 1 to 1999)
CHAPTER_ONLY: frozenset = frozenset({"florida"})

# slug -> code-name words (as us_cite.parse returns them) a live citation may carry beside the state's name;
# any other word means another code ("Fla. Penal Code 782.04") and is not answered from the live statutes.
CITE_WORDS: dict[str, frozenset] = {"florida": frozenset({"fs", "fsa"}), "virginia": frozenset({"virginia"}),
                                    "pennsylvania": frozenset({"pacs", "pacsa"})}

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
