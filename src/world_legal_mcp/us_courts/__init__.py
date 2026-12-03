"""Live court-opinion modules, one per state, read from the court's own site.

Each module exposes HOST(S), SOURCE, MIN_INTERVAL and async functions with the
Jurisdiction method signatures. What a source cannot do is left out.
"""
from __future__ import annotations

from importlib import import_module

_SLUGS = ["illinois", "south-dakota", "washington", "west-virginia", "virginia",
          "montana", "maine", "iowa", "new-mexico", "rhode-island",
          "district-of-columbia", "colorado", "connecticut", "ohio", "wyoming", "delaware", "arkansas"]
_MODULES = {"illinois": "illinois", "south-dakota": "south_dakota", "washington": "washington",
            "west-virginia": "west_virginia", "virginia": "virginia", "montana": "montana",
            "maine": "maine", "iowa": "iowa", "new-mexico": "new_mexico",
            "rhode-island": "rhode_island",
            "district-of-columbia": "district_of_columbia", "colorado": "colorado", "connecticut": "connecticut", "ohio": "ohio", "wyoming": "wyoming", "delaware": "delaware", "arkansas": "arkansas"}

COURTS: dict[str, object] = {}
for _slug in _SLUGS:
    try:
        COURTS[_slug] = import_module(f"{__name__}.{_MODULES[_slug]}")
    except ModuleNotFoundError:  # module not written yet
        pass

try:  # Lexifina's record of older state decisions: one module for all states
    LEXIFINA_STATE = import_module(f"{__name__}.lexifina_state")
except ModuleNotFoundError:
    LEXIFINA_STATE = None

MIN_INTERVALS: dict[str, float] = {}
SOURCES: list = []
for _m in COURTS.values():
    MIN_INTERVALS.update(getattr(_m, "MIN_INTERVAL", {}))
    if getattr(_m, "SOURCE", None) is not None:
        SOURCES.append(_m.SOURCE)
