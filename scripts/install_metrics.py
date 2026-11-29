"""Append one dated row of install-funnel counts to research/install-metrics.csv.

    uv run python scripts/install_metrics.py

Aggregates only (GitHub traffic and release APIs, pypistats), as docs/PRIVACY.md promises.
Needs `gh` logged in with push access (the traffic API). GitHub keeps traffic for 14 days only,
so run it weekly. Download counts include bots and retries; the pypistats numbers are inflated
by the launchers' daily check, mirrors and CI: read them as an upper bound, not as users.
"""
from __future__ import annotations

import csv
import datetime
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research" / "install-metrics.csv"
REPO = "ykarapazar/fontes"
COLUMNS = ["date", "stars", "forks", "views_14d", "view_uniques_14d", "top_referrers",
           "downloads_total", "downloads_latest", "latest_tag", "downloads_by_release",
           "pypi_last_day_inflated", "pypi_last_week_inflated", "pypi_last_month_inflated"]


def gh(path: str):
    out = subprocess.run(["gh", "api", f"repos/{REPO}{path}", "--paginate", "--slurp"],
                         capture_output=True, text=True, check=True).stdout
    pages = json.loads(out)
    return pages[0] if len(pages) == 1 else [x for p in pages for x in p]


def row() -> dict:
    repo, views, refs, releases = gh(""), gh("/traffic/views"), gh("/traffic/popular/referrers"), gh("/releases")
    sums = {r["tag_name"]: sum(a["download_count"] for a in r["assets"]) for r in releases}
    latest = next((r["tag_name"] for r in releases if not r["draft"] and not r["prerelease"]), "")
    with urllib.request.urlopen("https://pypistats.org/api/packages/fontes-mcp/recent", timeout=30) as f:
        pypi = json.load(f)["data"]
    return {
        "date": datetime.date.today().isoformat(),
        "stars": repo["stargazers_count"], "forks": repo["forks_count"],
        "views_14d": views["count"], "view_uniques_14d": views["uniques"],
        "top_referrers": " ".join(f"{r['referrer']}:{r['uniques']}" for r in refs[:5]),
        "downloads_total": sum(sums.values()), "downloads_latest": sums.get(latest, 0),
        "latest_tag": latest,
        "downloads_by_release": " ".join(f"{t}:{n}" for t, n in sums.items()),
        "pypi_last_day_inflated": pypi["last_day"], "pypi_last_week_inflated": pypi["last_week"],
        "pypi_last_month_inflated": pypi["last_month"],
    }


if __name__ == "__main__":
    new = not OUT.exists()
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLUMNS)
        if new:
            w.writeheader()
        w.writerow(row())
    print(OUT.read_text(encoding="utf-8").splitlines()[-1])
