"""Draw two US state tile maps from the same data as the state table in README.md.

    uv run python scripts/us_map.py

Writes docs/assets/us-map-statutes{,-dark}.svg and us-map-courts{,-dark}.svg (static, no script).
One square tile per state plus DC, in a fixed grid (no map data). Categories come from
readme_tables.us_state_status(), which reads the registries, never a hand-kept list:

Statutes ("kind"; a state is live when its slug is in us_law.STATES)
  live   read live from the state's own site, no key (not always the official version)
  key    read live with the user's own free key (the module declares ENV or enabled(); New York)
  cite   not live; the record holds it and a citation finds the section (Lexifina)
  words  not live; the record holds it with a caveat, or finds it by words only
  none   not held
Court opinions ("court_kind"; live when the slug is in us_courts.COURTS)
  live   read live from the court, no key
  key    read live with the user's own free key (CourtListener, or a court module that declares a key)
  none   no court source

Categories differ by fill and outline (and a * on caveat tiles, + on the statutes key tile), not by colour alone.
Legend and alt text name Lexifina (unofficial record) and CourtListener (unofficial copy); empty categories are left out.
Also fills the <!-- us-map:start/end --> block of README.md, directly above the us-states table (English
README only), and prints the alt texts. render(out_dir) writes the four SVGs anywhere (for tests).
"""
from __future__ import annotations

import sys
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i18n_docs  # noqa: E402
import readme_tables  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "assets"

# code -> (column, row), 11 columns by 8 rows.
GRID = {
    "AK": (0, 0), "ME": (10, 0),
    "VT": (9, 1), "NH": (10, 1),
    "WA": (0, 2), "ID": (1, 2), "MT": (2, 2), "ND": (3, 2), "MN": (4, 2), "IL": (5, 2), "WI": (6, 2),
    "MI": (7, 2), "NY": (8, 2), "RI": (9, 2), "MA": (10, 2),
    "OR": (0, 3), "NV": (1, 3), "WY": (2, 3), "SD": (3, 3), "IA": (4, 3), "IN": (5, 3), "OH": (6, 3),
    "PA": (7, 3), "NJ": (8, 3), "CT": (9, 3),
    "CA": (0, 4), "UT": (1, 4), "CO": (2, 4), "NE": (3, 4), "MO": (4, 4), "KY": (5, 4), "WV": (6, 4),
    "VA": (7, 4), "MD": (8, 4), "DE": (9, 4),
    "AZ": (1, 5), "NM": (2, 5), "KS": (3, 5), "AR": (4, 5), "TN": (5, 5), "NC": (6, 5), "SC": (7, 5),
    "DC": (8, 5),
    "OK": (3, 6), "LA": (4, 6), "MS": (5, 6), "AL": (6, 6), "GA": (7, 6),
    "HI": (0, 7), "TX": (3, 7), "FL": (8, 7),
}

# Same blue ramp and surfaces as coverage_map.py. t_* = tile code colour, chosen per fill.
# edge = outline of the "none" tile and its key (at least 3:1 against the surface); hatch = the stripes.
THEMES = {
    "light": {"surface": "#fcfcfb", "ink": "#0b0b0b", "ink2": "#52514e", "line": "#1c5cab", "hatch": "#a8a69d",
              "edge": "#767469",
              "live": "#1c5cab", "cite": "#a9c9f2", "words": "#e6eefa", "key": "#fcfcfb", "none": "#e9e8e3",
              "t_live": "#ffffff", "t_cite": "#0b0b0b", "t_words": "#0b0b0b", "t_key": "#0b0b0b", "t_none": "#52514e"},
    "dark": {"surface": "#1a1a19", "ink": "#f0efec", "ink2": "#c3c2b7", "line": "#6da7ec", "hatch": "#5b5a55",
             "edge": "#8d8c83",
             "live": "#6da7ec", "cite": "#2f5580", "words": "#222e3b", "key": "#1a1a19", "none": "#2c2c2a",
             "t_live": "#0b0b0b", "t_cite": "#f0efec", "t_words": "#f0efec", "t_key": "#f0efec", "t_none": "#c3c2b7"},
}
FONT = 'system-ui,-apple-system,&quot;Segoe UI&quot;,Helvetica,Arial,sans-serif'
# 552 units wide: at 375px the SVG is shown at about 0.68, so 16-17 unit text is about 11px.
TILE, GAP, PAD = 44, 4, 14
W = 2 * PAD + 11 * (TILE + GAP) - GAP
HOW = {"live": "solid fill, no outline", "cite": "thin outline", "words": "dashed outline",
       "key": "heavy outline", "none": "hatched"}

# field of us_state_status(), title, legend (category -> label; empty categories are left out), marks on the tile
MAPS = {
    "statutes": {"field": "kind", "title": "US state statutes in Fontes",
                 "sub": "One tile per state and DC, same data as the README table.",
                 "marks": {"words": "*", "key": "+"},
                 "legend": {"live": "Read live from the state's site (not always official)",
                            "key": "Read live with your own free key",
                            "cite": "Record found by citation (Lexifina, unofficial)",
                            "words": "Record with a caveat or by words only (Lexifina, unofficial)",
                            "none": "Not held"}},
    # The 46 CourtListener states carry no per-tile mark, so the 5 live states stand out; fill and outline tell them apart.
    "courts": {"field": "court_kind", "title": "US state court opinions in Fontes",
               "sub": "One tile per state and DC, same data as the README table.",
               "marks": {},
               "legend": {"live": "Read live from the court, no key",
                          "key": "Read live with your own free key (CourtListener, unofficial)",
                          "none": "No court source"}},
}


def categories(which: str, status: list[dict] | None = None) -> dict[str, str]:
    """code -> category of one map ('statutes' or 'courts'), from the README table's data."""
    status = status if status is not None else readme_tables.us_state_status()
    return {s["code"]: s[MAPS[which]["field"]] for s in status}


def counts(which: str, cat: dict[str, str]) -> dict[str, int]:
    return {k: sum(v == k for v in cat.values()) for k in MAPS[which]["legend"]}


def shown(which: str, cat: dict[str, str]) -> list[str]:
    """Categories that have at least one state, in legend order."""
    n = counts(which, cat)
    return [k for k in MAPS[which]["legend"] if n[k]]


def alt(which: str, cat: dict[str, str], names: dict[str, str] | None = None) -> str:
    n = counts(which, cat)
    parts = []
    for k in shown(which, cat):
        text = MAPS[which]["legend"][k]
        part = f"{n[k]} {'state' if n[k] == 1 else 'states'}: {text[0].lower() + text[1:]}"
        if k == "live" and names:
            part += " (" + ", ".join(sorted(names[c] for c, v in cat.items() if v == k)) + ")"
        parts.append(part)
    return f"{MAPS[which]['title'].replace('US state', 'Tile map of US state')}, 50 states and DC. " + "; ".join(parts) + "."


def _style(k: str, c: dict) -> str:
    return (f'stroke="{c["line"]}" stroke-width="2.5" stroke-dasharray="6 3"' if k == "words" else
            f'stroke="{c["line"]}" stroke-width="1.5"' if k == "cite" else
            f'stroke="{c["edge"]}" stroke-width="1.5"' if k == "none" else
            f'stroke="{c["line"]}" stroke-width="3"' if k == "key" else "")


def build(which: str, theme: str, cat: dict[str, str], names: dict[str, str]) -> str:
    c, spec = THEMES[theme], MAPS[which]
    if len(GRID) != 51 or len(set(GRID.values())) != 51 or set(GRID) != set(cat):
        raise ValueError("the grid does not match the 50 states and DC")
    n = counts(which, cat)
    step, top = TILE + GAP, 72
    out = [f'<text x="{PAD}" y="30" font-size="21" font-weight="600" fill="{c["ink"]}">{escape(spec["title"])}</text>',
           f'<text x="{PAD}" y="53" font-size="16" fill="{c["ink2"]}">{escape(spec["sub"])}</text>']
    for code, (col, row) in GRID.items():
        k = cat[code]
        x, y = PAD + col * step, top + row * step
        fill = 'fill="url(#h)"' if k == "none" else f'fill="{c[k]}"'
        label = names[code] + ": " + spec["legend"][k][0].lower() + spec["legend"][k][1:]
        out.append(f'<g data-code="{code.lower()}" data-kind="{k}"><title>{escape(label)}</title>'
                   f'<rect x="{x}" y="{y}" width="{TILE}" height="{TILE}" rx="4" {fill} {_style(k, c)}/>'
                   f'<text x="{x + TILE / 2}" y="{y + TILE / 2 + 6}" font-size="17" font-weight="700" '
                   f'text-anchor="middle" fill="{c["t_" + k]}">{code}{spec["marks"].get(k, "")}</text></g>')
    # Legend, one entry per category that has states: sample tile (same fill and outline), count and label, then
    # how the tile looks. Lines are wrapped so the text stays large when the SVG is scaled down on a phone.
    y = top + 8 * step + 12
    for k in shown(which, cat):
        fill = 'fill="url(#h)"' if k == "none" else f'fill="{c[k]}"'
        lines = textwrap.wrap(f"{n[k]}  {spec['legend'][k]}", 46) + [(HOW[k] + (f", code ends in {spec['marks'][k]}" if k in spec["marks"] else "")).capitalize()]
        out.append(f'<rect x="{PAD + 2}" y="{y + 2}" width="30" height="30" rx="3" {fill} {_style(k, c)}/>')
        for i, line in enumerate(lines):
            out.append(f'<text x="{PAD + 46}" y="{y + 16 + 21 * i}" font-size="17" '
                       f'fill="{c["ink"] if i < len(lines) - 1 else c["ink2"]}"'
                       f'{" font-weight=" + chr(34) + "600" + chr(34) if i == 0 else ""}>{escape(line)}</text>')
        y += 21 * len(lines) + 14
    out.append(f'<text x="{PAD}" y="{y + 6}" font-size="16" fill="{c["ink2"]}">Placement is a fixed grid, not geography.</text>')
    h = y + 24
    defs = (f'<defs><pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="6" height="6" fill="{c["none"]}"/><line x1="0" y1="0" x2="0" y2="6" stroke="{c["hatch"]}" stroke-width="1.5"/></pattern></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
            f'font-family="{FONT}" role="img" aria-labelledby="t d"><title id="t">{escape(spec["title"])}</title>'
            f'<desc id="d">{escape(alt(which, cat, names))}</desc>{defs}<rect width="{W}" height="{h}" rx="12" fill="{c["surface"]}"/>'
            + "".join(out) + "</svg>\n")


def filename(which: str, theme: str) -> str:
    return f"us-map-{which}{'-dark' if theme == 'dark' else ''}.svg"


def block_md(alts: dict[str, str]) -> str:
    q = {chr(34): "&quot;"}
    return "\n".join(
        f'<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/{filename(w, "dark")}">'
        f'<img src="docs/assets/{filename(w, "light")}" alt="{escape(alts[w], q)}" width="{W}"></picture></p>' for w in MAPS)


def render(out_dir: Path, status: list[dict] | None = None) -> dict[str, dict[str, str]]:
    """Write the four SVGs into out_dir; return {map: category of each code}."""
    status = status if status is not None else readme_tables.us_state_status()
    names = {s["code"]: s["title"] for s in status}
    out_dir.mkdir(parents=True, exist_ok=True)
    cats = {w: categories(w, status) for w in MAPS}
    for w in MAPS:
        for theme in THEMES:
            (out_dir / filename(w, theme)).write_text(build(w, theme, cats[w], names), encoding="utf-8")
    return cats


def fill_readme(alts: dict[str, str]) -> None:
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    body = block_md(alts)
    new = i18n_docs.replace_block(text, "us-map", body)
    if new is None:
        raise SystemExit("README.md has no <!-- us-map:start/end --> markers")
    if new != text:
        path.write_text(new, encoding="utf-8")


def main() -> None:
    status = readme_tables.us_state_status()
    names = {s["code"]: s["title"] for s in status}
    cats = render(OUT, status)
    for old in ("us-map.svg", "us-map-dark.svg"):   # the single map this replaced
        (OUT / old).unlink(missing_ok=True)
    alts = {w: alt(w, cats[w], names) for w in MAPS}
    fill_readme(alts)
    for w in MAPS:
        print(w, counts(w, cats[w]))
        print("alt:", alts[w])


if __name__ == "__main__":
    main()
