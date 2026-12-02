"""Draw the US state tile map from the same data as the state table in README.md.

    uv run python scripts/us_map.py

Writes docs/assets/us-map.svg and us-map-dark.svg (static, no script). One square tile per
state plus DC, in a fixed grid (no map data). Each tile's category comes from
readme_tables.us_state_status(), the function behind the README table:

  cite   statutes held, and a citation finds the section (table: Statutes "Yes", Find by citation "Yes")
  words  statutes held with a caveat (thin record, or text taken from another copy), or a citation
         does not find the section yet (the table's "Partly", "Yes, but" or "Not yet")
  none   statutes not held (the table's "Not held")
  key    official text read live only with the user's own key, the record answers without one (the table's
         "Needs your own key"; New York)

Categories differ by fill, border and a mark on the tile, not by colour alone. Also fills the
<!-- us-map:start/end --> block of README.md, directly above the us-states table (English README
only: the translations have no US section), and prints the alt text.
"""
from __future__ import annotations

import sys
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

# Same blue ramp and surfaces as coverage_map.py. text = tile code colour, chosen per fill.
THEMES = {
    "light": {"surface": "#fcfcfb", "ink": "#0b0b0b", "ink2": "#52514e", "line": "#1c5cab",
              "cite": "#1c5cab", "words": "#d3e4f9", "none": "#e9e8e3", "key": "#fcfcfb",
              "t_cite": "#ffffff", "t_words": "#0b0b0b", "t_none": "#52514e", "t_key": "#0b0b0b", "hatch": "#a8a69d"},
    "dark": {"surface": "#1a1a19", "ink": "#f0efec", "ink2": "#c3c2b7", "line": "#6da7ec",
             "cite": "#6da7ec", "words": "#23394f", "none": "#2c2c2a", "key": "#1a1a19",
             "t_cite": "#0b0b0b", "t_words": "#f0efec", "t_none": "#c3c2b7", "t_key": "#f0efec", "hatch": "#5b5a55"},
}
FONT = 'system-ui,-apple-system,&quot;Segoe UI&quot;,Helvetica,Arial,sans-serif'
TILE, GAP, PAD = 54, 5, 16
W = 2 * PAD + 11 * (TILE + GAP) - GAP
LEGEND = {
    "cite": "Statutes searchable by citation",
    "words": "Statutes held with a caveat, or found by words only",
    "none": "Statutes not held",
    "key": "Official text needs your own key (the record answers without)",
}


def categories() -> dict[str, str]:
    """code -> 'cite' | 'words' | 'none' | 'key', from the README table's data."""
    return {s["code"]: s["kind"] for s in readme_tables.us_state_status()}


def alt(cat: dict[str, str]) -> str:
    n = {k: sum(v == k for v in cat.values()) for k in LEGEND}
    return (f"Tile map of the 50 states and DC. {n['cite']} have statutes you can look up by citation, "
            f"{n['words']} have statutes held with a caveat or findable by words only, "
            f"{n['none']} {'has' if n['none'] == 1 else 'have'} no statutes held, "
            f"{n['key']} {'needs' if n['key'] == 1 else 'need'} your own key for live official text (the record answers without).")


def build(theme: str, cat: dict[str, str]) -> str:
    c = THEMES[theme]
    assert len(GRID) == 51 and len(set(GRID.values())) == 51 and set(GRID) == set(cat), "grid does not match states"
    names = {s["code"]: s["title"] for s in readme_tables.us_state_status()}
    step, top = TILE + GAP, 70
    out = [f'<text x="{PAD}" y="30" font-size="19" font-weight="600" fill="{c["ink"]}">US state statutes in Fontes</text>',
           f'<text x="{PAD}" y="50" font-size="12.5" fill="{c["ink2"]}">One tile per state and DC. '
           f'Same data as the state table in the README.</text>']
    mark = {"cite": "", "words": "*", "none": "", "key": "+"}
    for code, (col, row) in GRID.items():
        k = cat[code]
        x, y = PAD + col * step, top + row * step
        stroke = (f'stroke="{c["line"]}" stroke-width="2" stroke-dasharray="5 3"' if k == "words" else
                  f'stroke="{c["hatch"]}" stroke-width="1"' if k == "none" else
                  f'stroke="{c["line"]}" stroke-width="2"' if k == "key" else "")
        fill = f'fill="url(#h)"' if k == "none" else f'fill="{c[k]}"'
        label = names[code] + ": " + LEGEND[k].lower()
        out.append(f'<g data-code="{code.lower()}" data-kind="{k}"><title>{escape(label)}</title>'
                   f'<rect x="{x}" y="{y}" width="{TILE}" height="{TILE}" rx="4" {fill} {stroke}/>'
                   f'<text x="{x + TILE / 2}" y="{y + TILE / 2 + 5.5}" font-size="16" font-weight="700" '
                   f'text-anchor="middle" fill="{c["t_" + k]}">{code}{mark[k]}</text></g>')
    # Legend: sample tile, then text; the sample repeats the tile's fill, border and mark.
    y = top + 8 * step + 14
    for k in ("cite", "words", "none", "key"):
        stroke = (f'stroke="{c["line"]}" stroke-width="2" stroke-dasharray="5 3"' if k == "words" else
                  f'stroke="{c["hatch"]}" stroke-width="1"' if k == "none" else
                  f'stroke="{c["line"]}" stroke-width="2"' if k == "key" else "")
        fill = 'fill="url(#h)"' if k == "none" else f'fill="{c[k]}"'
        text = LEGEND[k] + (" (tile code ends in *)" if k == "words" else " (hatched)" if k == "none" else
                                  " (tile code ends in +, outlined)" if k == "key" else " (solid)")
        out.append(f'<rect x="{PAD}" y="{y}" width="26" height="26" rx="3" {fill} {stroke}/>'
                   f'<text x="{PAD + 38}" y="{y + 18}" font-size="13" fill="{c["ink"]}">{escape(text)}</text>')
        y += 34
    out.append(f'<text x="{PAD}" y="{y + 4}" font-size="11.5" fill="{c["ink2"]}">Placement is a fixed grid, not geography. '
               f'Court opinions are listed in the table.</text>')
    h = y + 20
    defs = (f'<defs><pattern id="h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="6" height="6" fill="{c["none"]}"/><line x1="0" y1="0" x2="0" y2="6" stroke="{c["hatch"]}" stroke-width="1.5"/></pattern></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
            f'font-family="{FONT}" role="img" aria-labelledby="t d"><title id="t">US state statutes in Fontes</title>'
            f'<desc id="d">{escape(alt(cat))}</desc>{defs}<rect width="{W}" height="{h}" rx="12" fill="{c["surface"]}"/>'
            + "".join(out) + "</svg>\n")


def block_md(a: str) -> str:
    return (f'<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/us-map-dark.svg">'
            f'<img src="docs/assets/us-map.svg" alt="{escape(a, {chr(34): "&quot;"})}" width="{W}"></picture></p>')


def fill_readme(cat: dict[str, str]) -> None:
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    body = block_md(alt(cat))
    new = i18n_docs.replace_block(text, "us-map", body)
    if new is None:  # first run: put the block directly above the table
        marker = "<!-- us-states:start -->"
        if text.count(marker) != 1:
            raise SystemExit("README.md needs exactly one <!-- us-states:start --> marker")
        new = text.replace(marker, f"<!-- us-map:start -->\n{body}\n<!-- us-map:end -->\n\n{marker}")
    if new != text:
        path.write_text(new, encoding="utf-8")


def main() -> None:
    cat = categories()
    OUT.mkdir(parents=True, exist_ok=True)
    for theme, name in (("light", "us-map.svg"), ("dark", "us-map-dark.svg")):
        (OUT / name).write_text(build(theme, cat), encoding="utf-8")
        print(f"wrote {(OUT / name).relative_to(ROOT)}")
    fill_readme(cat)
    print("counts:", {k: sum(v == k for v in cat.values()) for k in LEGEND})
    print("alt:", alt(cat))


if __name__ == "__main__":
    main()
