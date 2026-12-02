"""The US tile maps: categories come from the registries, and every state is drawn (offline)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import us_map  # noqa: E402
from world_legal_mcp import us_courts, us_law  # noqa: E402


def test_categories_follow_registries():
    import readme_tables
    status = readme_tables.us_state_status()
    by_slug = {s["slug"]: s for s in status}
    for slug, m in us_law.LAW.items():
        keyed = hasattr(m, "enabled") or hasattr(m, "ENV")
        assert by_slug[slug]["kind"] == ("key" if keyed else "live")
    for slug in us_courts.COURTS:
        assert by_slug[slug]["court_kind"] in ("live", "key")
    assert {s["kind"] for s in status} <= set(us_map.MAPS["statutes"]["legend"])
    assert {s["court_kind"] for s in status} <= set(us_map.MAPS["courts"]["legend"])


def _lum(h):
    ch = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    ch = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in ch]
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]


def _contrast(a, b):
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_render_all_four(tmp_path):
    import re
    cats = us_map.render(tmp_path)
    names = {s["code"]: s["title"] for s in __import__("readme_tables").us_state_status()}
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "us-map-courts-dark.svg", "us-map-courts.svg", "us-map-statutes-dark.svg", "us-map-statutes.svg"]
    for which, cat in cats.items():
        assert len(cat) == 51
        n = us_map.counts(which, cat)
        assert sum(n.values()) == 51
        for theme in us_map.THEMES:
            svg = (tmp_path / us_map.filename(which, theme)).read_text()
            tiles = re.findall(r'<g data-code="(\w+)" data-kind="(\w+)">', svg)
            assert len(tiles) == 51
            assert {c.upper(): k for c, k in tiles} == cat
            legend = us_map.MAPS[which]["legend"]
            alt_text = us_map.alt(which, cat, names)
            assert alt_text in svg.replace("&amp;", "&")
            for k, label in legend.items():
                if n[k]:
                    assert f"{n[k]} {'state' if n[k] == 1 else 'states'}: {label[0].lower() + label[1:]}" in alt_text
                else:  # an empty category is in neither the legend nor the alt text
                    assert label not in alt_text and label.split(" (")[0] not in svg
            # every legend swatch (rect outside a <g>) of a shown category is there once
            assert svg.count('<rect x="16" ') == len(us_map.shown(which, cat))
    # sources are named as unofficial
    assert "Lexifina, unofficial" in us_map.alt("statutes", cats["statutes"])
    assert "CourtListener, unofficial" in us_map.alt("courts", cats["courts"])


def test_embed_names_exist_after_render(tmp_path):
    import re
    cats = us_map.render(tmp_path)
    alts = {w: us_map.alt(w, cats[w]) for w in us_map.MAPS}
    block = us_map.block_md(alts)
    refs = set(re.findall(r'docs/assets/(us-map-[\w-]+\.svg)', block))
    assert len(refs) == 4 and refs == {p.name for p in tmp_path.iterdir()}
    assert f'width="{us_map.W}"' in block


def test_contrast_of_outlines():
    for theme, c in us_map.THEMES.items():
        for key in ("edge", "line"):
            assert _contrast(c[key], c["surface"]) >= 3, (theme, key)
        for k in ("live", "cite", "words", "none"):
            assert _contrast(c["t_" + k], c[k]) >= 4.5, (theme, k)


def test_grid_mismatch_is_an_error(tmp_path):
    import pytest
    status = __import__("readme_tables").us_state_status()
    cat = us_map.categories("courts", status)
    cat.pop("DC")
    with pytest.raises(ValueError):
        us_map.build("courts", "light", cat, {})
