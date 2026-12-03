"""Italy: national legislation from Normattiva (Istituto Poligrafico e Zecca dello Stato for the
Presidenza del Consiglio dei Ministri). Search via the Normattiva open-data API; texts from
www.normattiva.it by URN:NIR. Case law: Corte costituzionale only, from its open-data bulk
files (see the "Corte costituzionale" section below and `notes`).

Gotchas this code encodes (verified 2026-11-05 from a UK IP):
  * Search is the open-data API (api.normattiva.it/.../bff-opendata/v1/api/v1/ricerca/avanzata,
    keyless JSON POST). Title/text words are OR-ed and results come sorted by date, never by
    relevance ("codice civile" -> 2,532 hits, newest first). Quotes and AND are not supported
    ("codice AND civile" returns an empty body). Number + year filters are exact, so a query
    like "r.d. 262/1942" or "legge 241/1990" is parsed into number/year/type filters.
  * The open-data API has no text endpoint (only search + bulk collections), so texts come
    from www.normattiva.it/uri-res/N2Ls?<urn>. The resolver is lenient: it accepts
    urn:nir:stato:<denominazione dotted lower-case>:<date>;<number> for every act type
    (even ministerial "decreto"), which is how ids are built from search hits. An unknown
    URN gives an HTML page titled "Normattiva - Errore" with HTTP 200.
  * The act page embeds the whole article tree (2.6 MB / 6-12 s for the Codice civile).
    `~artN` selects one article, but only for the right annex: the Codice civile is annex 2
    of R.D. 262/1942 (`;262:2~art2043`); the preleggi are annex 1. An unknown article
    silently returns the act's first article, so the returned heading is checked.
  * Tree links carry art.flagTipoArticolo = annex number (0 = the act's own articles) and
    idSottoArticolo (1 = plain, 2 = bis, 3 = ter...). We label the biggest annex's articles
    "art. N" and the others "art. N (atto)" / "art. N (all. K)".
  * The AJAX article endpoint and the whole-act export (/esporta/attoCompleto) are bound to
    the server session: they return the error page unless the same act was just opened with
    the same cookies. get_legislation_text opens the act and exports it under one lock.
  * Texts are the version in force today ("vigente"); the site says they are not official,
    the Gazzetta Ufficiale is.
"""
from __future__ import annotations

import asyncio
import datetime
import io
import json
import os
import re
import sqlite3
import time
import unicodedata
import zipfile
import zlib
from pathlib import Path

import httpx
from lxml import etree

from .. import _http, update_check
from ..base import BadRequest, Jurisdiction, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, LawHit, LawText, Provision, Results, Toc, TocEntry

API = "https://api.normattiva.it/t/normattiva.api/bff-opendata/v1/api/v1"
SITE = "https://www.normattiva.it"

_URN_RE = re.compile(r"^urn:nir:[a-z.]+:[a-z.]+:\d{4}-\d{2}-\d{2}(;[0-9a-z.-]+)?$")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# "262/1942", "n. 262 del 1942", "n.262 1942"
_NUM_YEAR_RE = re.compile(r"(?<![\d/])\b(?:n\.?\s*)?(\d+)\s*(?:/|del|\s)\s*((?:18|19|20)\d{2})\b", re.I)
# "91/92", "n. 241 del 90": a citation with a 2-digit year. Not a date ("12/03/20", "del 12 marzo"),
# a season ("2023/24") or an article reference ("art. 3/12").
_SHORT_YEAR_RE = re.compile(
    r"(?<![/\d])(?<!art\. )(?<!art )(?!(?:18|19|20)\d{2}\b)(\d{1,4})\s*(?:/\s*|\bdel\s+)(\d{2})"
    r"(?![\d/]|\s*(?:gen|feb|mar|apr|mag|giu|lug|ago|set|ott|nov|dic)[^\W\d_]*)", re.I)
_ABBREV = {  # common citation abbreviations -> denominazioneAtto
    "l": "LEGGE", "legge": "LEGGE", "l. cost": "LEGGE COSTITUZIONALE",
    "legge costituzionale": "LEGGE COSTITUZIONALE",
    "d.lgs": "DECRETO LEGISLATIVO", "dlgs": "DECRETO LEGISLATIVO", "d. lgs": "DECRETO LEGISLATIVO",
    "decreto legislativo": "DECRETO LEGISLATIVO",
    "d.l": "DECRETO-LEGGE", "dl": "DECRETO-LEGGE", "decreto-legge": "DECRETO-LEGGE",
    "decreto legge": "DECRETO-LEGGE",
    "d.p.r": "DECRETO DEL PRESIDENTE DELLA REPUBBLICA", "dpr": "DECRETO DEL PRESIDENTE DELLA REPUBBLICA",
    "d.p.c.m": "DECRETO DEL PRESIDENTE DEL CONSIGLIO DEI MINISTRI",
    "dpcm": "DECRETO DEL PRESIDENTE DEL CONSIGLIO DEI MINISTRI",
    "r.d": "REGIO DECRETO", "rd": "REGIO DECRETO", "regio decreto": "REGIO DECRETO",
    "d.m": "DECRETO MINISTERIALE", "decreto": "DECRETO",
}
_TREE_TOKEN_RE = re.compile(
    r'<li class="box_(?:articoli|allegati|allegati_small)"><span>(?P<box>.*?)</span>'
    r'|data-target="#coll_\d+"[^>]*>(?P<head>.*?)</a></div><span class="snippets"><div[^>]*>'
    r'(?P<snip>.*?)</div>'
    r"|showArticle\('(?P<link>/atto/caricaArticolo\?[^']*)'[^>]*>(?P<text>[^<]*)</a>", re.S)

_page_cache: dict[str, dict] = {}
_session_lock = asyncio.Lock()


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _plain(html: str) -> str:
    return _http.clean(_http.html_to_md(html).replace("\n", " ")) if html else ""


def _heading(html: str) -> str:
    """TOC heading text: _plain minus bold '*' markers and the ((...)) amendment brackets."""
    return _http.clean(re.sub(r"\*+|\(\(|\)\)", "", _plain(html)))


def _slug(denominazione: str) -> str:
    """'DECRETO DEL PRESIDENTE DELLA REPUBBLICA' -> 'decreto.del.presidente.della.repubblica'."""
    s = unicodedata.normalize("NFKD", denominazione).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]+", ".", s).strip(".")


def _urn(a: dict) -> str:
    date = str(a.get("dataEmanazione") or a.get("dataGU") or "")[:10]  # Costituzione: no dataEmanazione
    num = _http.clean(a.get("numeroAttoAlfanumerico") or a.get("numeroAtto") or "")
    urn = f"urn:nir:stato:{_slug(a.get('denominazioneAtto') or '')}:{date}"
    return f"{urn};{num.lower()}" if num and num != "0" else urn


def _url(urn: str) -> str:
    return f"{SITE}/uri-res/N2Ls?{urn}"


def _check_urn(id: str) -> str:
    urn = (id or "").strip().split("~")[0].lower()
    urn = re.sub(r"(;[0-9a-z.-]+):\d+$", r"\1", urn)  # drop an annex suffix (";262:2")
    if not _URN_RE.match(urn):
        raise BadRequest(f"{id!r} is not a URN:NIR. Use e.g. 'urn:nir:stato:legge:1990-08-07;241' "
                         "(L. 241/1990) or 'urn:nir:stato:regio.decreto:1942-03-16;262' "
                         "(Codice civile). Find ids with search_legislation.")
    return urn


def _norm(s: str) -> str:
    """Keep only digits and letters, plus a dot between digits: art. 9.1 is not art. 91."""
    s = re.sub(r"(\d)\.(\d)", r"\1_\2", s.lower())
    return re.sub(r"[^0-9a-z_]", "", s).replace("_", ".")


def _art_key(label: str) -> str:
    """'art. 768 bis' / 'Art. 768-bis' / '768bis' / 'articolo 12 (all. 1)' / 'art. 9.1'
    -> '768bis' / '12all1' / '9.1'."""
    s = label.lower().replace("allegato", "all").replace("articolo", "")
    return re.sub(r"^0+(?=\d)", "", _norm(re.sub(r"\bart\b\.?", "", s)))  # "009" == "9"


def _roman_int(s: str) -> int:
    vals = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}
    n = 0
    for a, b in zip(s, s[1:] + " "):
        n += -vals[a] if vals.get(b, 0) > vals[a] else vals[a]
    return n


def _art_label(text: str) -> tuple[str, str]:
    """Tree link text '2 bis' / 'art. 768 bis' -> ('2 bis', '2bis')."""
    t = _http.clean(re.sub(r"(?i)^art\.?\s*", "", text))
    return t, _norm(t)


def _reset_session() -> None:
    jar = _http.get_client().cookies.jar
    for c in [c for c in jar if "normattiva" in c.domain]:
        jar.clear(c.domain, c.path, c.name)


async def _fetch_act(urn: str) -> str:
    r = await _http.get(_url(urn))
    if r.status_code != 200:
        raise SourceError(f"Normattiva returned HTTP {r.status_code} for {urn}", r.status_code)
    html = r.text
    if "<title>Normattiva - Errore" in html:
        raise NotFound(f"Normattiva has no act {urn}. Check the URN with search_legislation.")
    if 'id="albero"' not in html:
        raise SourceError(f"unexpected Normattiva page for {urn} (no article tree)", r.status_code)
    return html


def _body(html: str) -> str:
    i = html.find('<div class="bodyTesto">')
    if i < 0:
        return ""
    j = html.find('<div class="d-flex justify-content-between px-5', i)
    return html[i:j if j > 0 else None]


def _act_title(html: str) -> str:
    h2 = re.search(r'<div id="titoloAtto"[^>]*>\s*<h2[^>]*>(.*?)</h2', html, re.S)
    head = _heading(re.sub(r"(?s)<!--.*?-->", "", h2.group(1))) if h2 else ""
    h3 = re.search(r"</div>\s*<h3[^>]*>(.*?)</h3>", html[h2.end() if h2 else 0:], re.S)
    sub = re.sub(r"\s*\(\w{8,9}\)\s*$", "", _heading(h3.group(1))) if h3 else ""
    return f"{head} — {sub}" if head and sub else head or sub


def _parse_act(urn: str, html: str) -> dict:
    a = html.find('<div id="albero">')
    tree = html[a:html.find('class="bodyTesto"', a)]
    raw, section, n_by_annex = [], "", {}
    for m in _TREE_TOKEN_RE.finditer(tree):
        if m.group("box") is not None:
            box = _heading(m.group("box"))
            if box != "Allegati":
                section = box
                raw.append(("sec", box))
        elif m.group("head") is not None:
            lines = [_heading(x) for x in re.split(r"<br\s*/?>", m.group("snip"))]
            raw.append(("head", " — ".join(x for x in [_heading(m.group("head")), *lines] if x)))
        else:
            link, text = m.group("link"), m.group("text")
            if "imUpdate=true" in link:
                continue
            annex = int(re.search(r"flagTipoArticolo=(\d+)", link).group(1))
            shown, key = _art_label(text)
            n_by_annex[annex] = n_by_annex.get(annex, 0) + 1
            raw.append(("art", (annex, shown, key, section, link.replace("&amp;", "&"))))
    if not n_by_annex:
        raise SourceError(f"no articles found in the Normattiva tree for {urn}")
    primary = max(n_by_annex, key=lambda k: (n_by_annex[k], k))
    entries, arts = [], {}
    for kind, v in raw:
        if kind == "sec":
            entries.append(TocEntry(title=v, level=0))
        elif kind == "head":
            entries.append(TocEntry(title=v, level=1))
        else:
            annex, shown, key, sec, link = v
            qual = "" if annex == primary else " (atto)" if annex == 0 else f" (all. {annex})"
            label = f"art. {shown}{qual}"
            full = _art_key(label)
            if full in arts:
                continue
            arts[full] = (annex, key, label, link)
            entries.append(TocEntry(title=label, level=2, provision=label))
    export = re.search(r"esporta/attoCompleto\?([^\"']*)", html)
    return {"title": _act_title(html) or urn, "entries": entries, "arts": arts,
            "export": export.group(1).replace("&amp;", "&") if export else ""}


async def _act(urn: str) -> dict:
    if urn not in _page_cache:
        _http.lru_put(_page_cache, urn, _parse_act(urn, await _fetch_act(urn)), 8)
    return _page_cache[urn]


def _law_hit(a: dict) -> LawHit:
    title = _http.clean(str(a.get("titoloAtto") or "").strip("[] "))
    title = re.sub(r"\s*\(\w{8,9}\)\s*$", "", title)
    desc = _http.clean(a.get("descrizioneAtto"))
    urn = _urn(a)
    return LawHit(id=urn, title=f"{desc} — {title}" if desc and title else desc or title or urn,
                  type=_http.clean(a.get("denominazioneAtto")),
                  number=_http.clean(a.get("numeroAttoAlfanumerico") or a.get("numeroAtto")),
                  date=str(a.get("dataEmanazione") or a.get("dataGU") or "")[:10],
                  snippet=f"GU n. {_http.clean(a.get('numeroGU'))} del {a.get('dataGUStr', '')}".strip(),
                  url=_url(urn))


def _parse_query(query: str) -> dict:
    """Pull 'type number/year' citations out of a free-text query."""
    q, body = _http.clean(query), {}
    if q.lower().rstrip(".") in ("costituzione", "cost", "costituzione della repubblica italiana",
                                 "constitution"):
        return {"denominazioneAtto": "COSTITUZIONE"}
    m = _NUM_YEAR_RE.search(q)
    if not m and (sm := _SHORT_YEAR_RE.search(q)):
        raise BadRequest(f"year must be 4 digits (e.g. 1992) in citation {sm.group(0)!r}.")
    if m:
        body["numeroProvvedimento"], body["annoProvvedimento"] = m.group(1), m.group(2)
        rest = _http.clean(q[:m.start()] + " " + q[m.end():]).lower().rstrip(".,")
        rest = re.sub(r"\s*\.\s*", ".", rest).rstrip(".")
        typ = _ABBREV.get(rest) or _ABBREV.get(rest.replace(".", ""))
        if typ:
            body["denominazioneAtto"] = typ
        elif rest:
            body["titoloRicerca"] = rest
    elif q:
        body["titoloRicerca"] = q
    return body


# --------------------------------------------------------------------------- #
# Corte costituzionale: case law from the Corte's open-data bulk files
# --------------------------------------------------------------------------- #
# The Corte has no query API: dati.cortecostituzionale.it publishes zipped XML of every
# pronuncia (sentenze and ordinanze), regenerated daily, under CC BY-SA 3.0. ADAPTER_SPEC
# says "no bulk download, no disk cache"; the maintainer approved this exception for this
# source only. The zip is downloaded once into the user cache dir (FONTES_CACHE_DIR, as in
# update_check.py), turned into a local SQLite FTS5 index, and re-downloaded when older than
# _CC_REFRESH_DAYS. www.cortecostituzionale.it (bot wall) is never fetched; only the
# open-data host is. Search is local, so it is a full-text AND search with bm25 ranking.
_CC_HOST = "dati.cortecostituzionale.it"
_CC_BASE = f"https://{_CC_HOST}/opendata/distribuzione/"
_CC_HOME = f"https://{_CC_HOST}/"
_CC_LICENCE_URL = "https://creativecommons.org/licenses/by-sa/3.0/"
# key -> (first year, last year, file, size shown to the user)
_CC_PERIODS = {
    "2001_oggi": (2001, 9999, "CC_OpenPronunce_2001_oggi.zip", "about 57 MB"),
    "1981_2000": (1981, 2000, "CC_OpenPronunce_1981_2000.zip", "about 36 MB"),
    "1956_1980": (1956, 1980, "CC_OpenPronunce_1956_1980.zip", "about 15 MB"),
}
_CC_REFRESH_DAYS = 30
_CC_RETRY_AFTER = 3600.0           # after a failed refresh, use the stale copy for an hour
_CC_INDEX_VERSION = 1
_CC_ATTRIBUTION = ("Source: Corte costituzionale, open data (https://dati.cortecostituzionale.it), "
                   f"licence CC BY-SA 3.0 ({_CC_LICENCE_URL}): reuse needs this attribution and "
                   "the same licence.")


def _cc_disk_note() -> str:
    return (f"Local cache: about 149 MB on disk for 2001-today, and about 140 MB more for 1956-2000 "
            f"if a year filter before 2001 fetches it (besides the downloads, deleted after indexing), "
            f"in {_cc_dir()}. To remove it, delete that folder; it is rebuilt on next use.")


_CC_TYPES = {"S": "sentenza", "O": "ordinanza"}
_CC_ECLI_RE = re.compile(r"ECLI:IT:COST:((?:19|20)\d{2}):(\d{1,4})", re.I)
_CC_CITE_RE = re.compile(r"(?<![\d/])(?:n\.?\s*)?(\d{1,4})\s*(?:/|del)\s*((?:19|20)\d{2})(?![\d/])", re.I)
_CC_TYPE_WORD_RE = re.compile(r"\b(sentenza|sent|ordinanza|ord)\b\.?", re.I)
_cc_locks: dict[str, asyncio.Lock] = {}
_cc_failed: dict[str, float] = {}


def _cc_dir() -> Path:
    return update_check.cache_file().parent / "corte-costituzionale"


def _cc_paths(key: str) -> tuple[Path, Path]:
    d = _cc_dir()
    return d / f"pronunce_{key}.sqlite", d / f"pronunce_{key}.json"


def _cc_period(year: int) -> str | None:
    return next((k for k, (lo, hi, *_r) in _CC_PERIODS.items() if lo <= year <= hi), None)


def _cc_text(p) -> str:
    """The pronuncia as markdown: one paragraph per source line, headings for the court's own
    section titles (Ritenuto in fatto, Considerato in diritto, the epigraph title)."""
    out: list[str] = []

    def add(s):
        out.extend(line for line in (x.strip() for x in re.split(r"[\r\n]+", s or "")) if line)

    def walk(el):
        if el.tag in ("titolo", "fatto", "diritto"):
            if h := _http.clean(el.text):
                out.append(f"## {h}")
        else:
            if el.tag == "dispositivo":
                out.append("## Dispositivo")
            add(el.text)
        for c in el:
            walk(c)
            add(c.tail)

    if (body := p.find("pronuncia_testo")) is not None:
        for c in body:
            walk(c)
    return "\n\n".join(out)


def _cc_build(zip_path: Path, db_path: Path, meta: dict) -> int:
    """Read the bulk zip (a zip of yearly zips of XML) into a SQLite FTS5 file; returns the row count."""
    tmp = db_path.with_suffix(".tmp")
    tmp.unlink(missing_ok=True)
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    con = sqlite3.connect(tmp)
    n = 0
    try:
        con.executescript(
            "PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF;"
            "CREATE TABLE d(id INTEGER PRIMARY KEY, year INT, num INT, tipo TEXT, ecli TEXT,"
            " presidente TEXT, relatore TEXT, redattore TEXT, decisa TEXT, depositata TEXT, body BLOB);"
            "CREATE INDEX d_yn ON d(year, num);"
            "CREATE VIRTUAL TABLE f USING fts5(body, content='', tokenize='unicode61 remove_diacritics 2');")

        def xml_members(zf):
            for name in sorted(zf.namelist()):
                info = zf.getinfo(name)
                if info.file_size > 400 * 2**20:
                    continue
                if name.lower().endswith(".xml"):
                    yield zf.read(name)
                elif name.lower().endswith(".zip"):
                    with zipfile.ZipFile(io.BytesIO(zf.read(name))) as inner:
                        yield from xml_members(inner)

        with zipfile.ZipFile(zip_path) as zf:
            for xml in xml_members(zf):
                for p in etree.fromstring(xml, parser):
                    t = p.find("pronuncia_testata")
                    if t is None:
                        continue
                    g = lambda k: _http.clean(t.findtext(k))   # noqa: E731
                    year, num = g("anno_pronuncia"), g("numero_pronuncia")
                    if not (year.isdigit() and num.isdigit()):
                        continue
                    text = _cc_text(p)
                    n += 1
                    con.execute("INSERT INTO d VALUES (?,?,?,?,?,?,?,?,?,?,?)", (
                        n, int(year), int(num), g("tipologia_pronuncia"),
                        g("ecli") or f"ECLI:IT:COST:{year}:{num}", g("presidente"),
                        g("relatore_pronuncia"), g("redattore_pronuncia"),
                        _http.iso_date(g("data_decisione")), _http.iso_date(g("data_deposito")),
                        zlib.compress(text.encode("utf-8"), 6)))
                    con.execute("INSERT INTO f(rowid, body) VALUES (?,?)", (n, text))
        if not n:
            raise SourceError("the Corte costituzionale open-data file held no decisions")
        meta["rows"] = n
        con.execute(f"PRAGMA user_version={_CC_INDEX_VERSION}")
        con.commit()
    finally:
        con.close()
    os.replace(tmp, db_path)
    return n


async def _cc_download(key: str, dest: Path) -> int:
    url = _CC_BASE + _CC_PERIODS[key][2]
    part = dest.with_suffix(".part")
    size = 0
    await _http._throttle(url)    # not in _http: a streaming download to disk (candidate to promote)
    stat = _http.stats.setdefault(_CC_HOST, {"requests": 0, "limited": 0, "max_wait": 0.0})
    stat["requests"] += 1
    async with _http.get_client().stream("GET", url, timeout=httpx.Timeout(60.0, connect=15.0)) as r:
        if r.status_code != 200:
            raise SourceError(f"Corte costituzionale open data returned HTTP {r.status_code} for {url}",
                              r.status_code)
        expect = r.headers.get("content-length", "")
        with open(part, "wb") as fh:
            async for chunk in r.aiter_bytes():
                fh.write(chunk)
                size += len(chunk)
    if expect.isdigit() and int(expect) != size and "content-encoding" not in r.headers:
        part.unlink(missing_ok=True)
        raise SourceError(f"download of {url} was cut short ({size} of {expect} bytes)")
    if not zipfile.is_zipfile(part):
        part.unlink(missing_ok=True)
        raise SourceError(f"{url} did not return a zip file")
    os.replace(part, dest)
    return size


def _cc_label(key: str) -> str:
    return key.replace("_oggi", "_today").replace("_", "-")


def _cc_when(ts: float) -> str:
    return datetime.date.fromtimestamp(ts).isoformat()


async def _cc_ensure(key: str, notes: list[str]) -> Path:
    """Path of the period's index, downloading or refreshing it first when needed."""
    db, meta_path = _cc_paths(key)
    async with _cc_locks.setdefault(key, asyncio.Lock()):
        meta: dict = {}
        if db.exists():
            try:
                meta = json.loads(meta_path.read_text())
            except (OSError, ValueError):
                meta = {}
        have = db.exists() and meta.get("version") == _CC_INDEX_VERSION and "checked_at" in meta
        age = time.time() - meta.get("checked_at", 0) if have else None
        if have and age < _CC_REFRESH_DAYS * 86400:
            return db
        if have and time.monotonic() - _cc_failed.get(key, -_CC_RETRY_AFTER) < _CC_RETRY_AFTER:
            notes.append(f"The local copy of the {_cc_label(key)} decisions is from "
                         f"{_cc_when(meta['checked_at'])} (a refresh failed a moment ago).")
            return db
        # The open-data files are regenerated every day, so a HEAD (ETag, Last-Modified) differs
        # even when no decision changed: it cannot tell us to skip the download. Just fetch again.
        label, size = _cc_label(key), _CC_PERIODS[key][3]
        try:
            _cc_dir().mkdir(parents=True, exist_ok=True)
            started = time.monotonic()
            zpath = db.with_suffix(".zip")
            nbytes = await _cc_download(key, zpath)
            new = {"version": _CC_INDEX_VERSION, "checked_at": time.time(), "bytes": nbytes,
                   "file": _CC_PERIODS[key][2]}
            await asyncio.to_thread(_cc_build, zpath, db, new)
            zpath.unlink(missing_ok=True)
            meta_path.write_text(json.dumps(new))
        except (httpx.HTTPError, SourceError, OSError, sqlite3.Error, zipfile.BadZipFile) as e:
            _cc_failed[key] = time.monotonic()
            if not have:
                if isinstance(e, SourceError):
                    raise
                raise SourceError(f"could not download the Corte costituzionale open data "
                                  f"({type(e).__name__}: {e}). The first search needs the file "
                                  f"({size}); try again with a connection.") from e
            notes.append(f"Could not refresh the local copy of the {label} decisions "
                         f"({type(e).__name__}); using the copy from {_cc_when(meta['checked_at'])}.")
            return db
        verb = "refreshed" if have else "downloaded"
        notes.append(f"This call {verb} the Corte costituzionale open-data file for {label} "
                     f"({nbytes / 1e6:.0f} MB) and built a local index in "
                     f"{time.monotonic() - started:.0f} s; it is re-fetched when {_CC_REFRESH_DAYS} days old.")
        return db


def _cc_year(v, name: str) -> int:
    v = _http.clean(v)
    if not re.fullmatch(r"(?:19|20)\d{2}", v):
        raise BadRequest(f"{name} must be 4 digits (e.g. 2014), got {v!r}.")
    return int(v)


def _cc_parse(query: str, filters: dict) -> dict:
    """Search spec: fts (MATCH string or ''), tokens, and number/year/tipo/year range filters."""
    q = query or ""
    spec: dict = {"number": None, "tipo": None, "lo": 1956, "hi": 9999}
    year = None
    if m := _CC_ECLI_RE.search(q):
        spec["number"], year = int(m.group(2)), int(m.group(1))
        q = q[:m.start()] + " " + q[m.end():]
    elif m := _CC_CITE_RE.search(q):
        spec["number"], year = int(m.group(1)), int(m.group(2))
        q = q[:m.start()] + " " + q[m.end():]
        for w in _CC_TYPE_WORD_RE.findall(q):
            spec["tipo"] = "S" if w.lower().startswith("sent") else "O"
        q = _CC_TYPE_WORD_RE.sub(" ", q)
    if filters.get("number"):
        v = _http.clean(filters["number"])
        if not (v.isascii() and v.isdigit() and int(v) > 0):
            raise BadRequest(f"number must be a positive number, got {v!r}.")
        spec["number"] = int(v)
    if filters.get("year"):
        year = _cc_year(filters["year"], "year")
    if year is not None:
        spec["lo"] = spec["hi"] = year
    for k, key in (("year_from", "lo"), ("year_to", "hi")):
        if filters.get(k):
            if filters.get("year"):
                raise BadRequest("use either year or year_from/year_to, not both.")
            spec[key] = _cc_year(filters[k], k)
    if spec["lo"] > spec["hi"]:
        raise BadRequest("year_from must not be after year_to.")
    if t := _http.clean(filters.get("type")).lower():
        if t not in ("sentenza", "ordinanza"):
            raise BadRequest("type must be 'sentenza' or 'ordinanza'.")
        spec["tipo"] = "S" if t == "sentenza" else "O"
    parts = []
    for phrase, word in re.findall(r'"([^"]+)"|([^\W_]+)', q):
        if text := (phrase or word).replace('"', " ").strip():
            parts.append(f'"{text}"')
    spec["fts"] = " ".join(parts)
    spec["words"] = [w for ph, wd in re.findall(r'"([^"]+)"|([^\W_]+)', q) for w in (ph or wd).split()]
    if not parts and spec["number"] is None and spec["tipo"] is None and spec["lo"] == 1956 and spec["hi"] == 9999:
        raise BadRequest("give words to search for, a citation like 'sentenza 238/2014' or an ECLI "
                         "(ECLI:IT:COST:2014:238), or a year/number/type filter.")
    return spec


def _cc_snippet(text: str, words: list[str]) -> str:
    start = 0
    for w in words:
        if m := re.search(re.escape(w), text, re.I):
            start = max(0, m.start() - 120)
            break
    else:
        if m := re.search(r"\bnel giudizio\b", text):
            start = m.start()
    return _http.clean(text[start:start + 320].replace("#", "")) + ("…" if start + 320 < len(text) else "")


def _cc_hit(row, text: str, words: list[str]) -> DecisionHit:
    return DecisionHit(
        id=row["ecli"], title=_cc_title(row["tipo"], row["num"], row["year"]),
        court="Corte costituzionale", date=row["decisa"] or row["depositata"],
        case_number=f"{row['num']}/{row['year']}", snippet=_cc_snippet(text, words),
        url=_cc_url(row["year"], row["num"]))


def _cc_title(tipo: str, num: int, year: int) -> str:
    return f"Corte costituzionale, {_CC_TYPES.get(tipo, 'pronuncia')} n. {num}/{year}"


def _cc_url(year: int, num: int) -> str:
    # The Corte's own page for a pronuncia, for people to open. Never fetched here (bot wall).
    return f"https://www.cortecostituzionale.it/actionSchedaPronuncia.do?anno={year}&numero={num}"


def _cc_connect(db: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def _cc_search(dbs: list[Path], spec: dict, limit: int, page: int) -> tuple[int, list]:
    """Returns (total, [(sort key, row dict, text)]) for the requested page across the period files."""
    cond, args = ["d.year BETWEEN ? AND ?"], [spec["lo"], spec["hi"]]
    if spec["number"] is not None:
        cond.append("d.num = ?")
        args.append(spec["number"])
    if spec["tipo"]:
        cond.append("d.tipo = ?")
        args.append(spec["tipo"])
    where = " AND ".join(cond)
    need = page * limit
    total, rows = 0, []
    for db in dbs:
        con = _cc_connect(db)
        try:
            if spec["fts"]:
                base = f"FROM f JOIN d ON d.id = f.rowid WHERE f MATCH ? AND {where}"
                a = [spec["fts"], *args]
                order, key = "ORDER BY bm25(f)", "bm25(f)"
            else:
                base = f"FROM d WHERE {where}"
                a = list(args)
                order, key = "ORDER BY d.year DESC, d.num DESC", "0"
            total += con.execute(f"SELECT count(*) {base}", a).fetchone()[0]
            for r in con.execute(f"SELECT d.*, {key} AS score {base} {order} LIMIT ?", [*a, need]):
                rows.append((r["score"] if spec["fts"] else (-r["year"], -r["num"]),
                             dict(r, body=zlib.decompress(r["body"]).decode("utf-8"))))
        finally:
            con.close()
    rows.sort(key=lambda x: x[0])
    return total, [r for _s, r in rows[(page - 1) * limit:page * limit]]


def _cc_get(db: Path, year: int, num: int):
    con = _cc_connect(db)
    try:
        r = con.execute("SELECT * FROM d WHERE year = ? AND num = ?", (year, num)).fetchone()
        return dict(r, body=zlib.decompress(r["body"]).decode("utf-8")) if r else None
    finally:
        con.close()


def _cc_cached_note(keys: list[str]) -> str:
    spans = [_CC_PERIODS[k][:2] for k in keys]
    lo, hi = min(s[0] for s in spans), max(s[1] for s in spans)
    dates = []
    for k in keys:
        try:
            dates.append(json.loads(_cc_paths(k)[1].read_text())["checked_at"])
        except (OSError, ValueError, KeyError):
            pass
    copy = f", copy from {_cc_when(min(dates))}" if dates else ""
    extra = (" Decisions of 1956-2000 are a separate download (about 51 MB), fetched when a year "
             "filter reaches before 2001." if lo >= 2001 and not all(
                 _cc_paths(k)[0].exists() for k in ("1981_2000", "1956_1980")) else "")
    return (f"Searched a local copy of the Corte's open data for {lo}-{'today' if hi == 9999 else hi}"
            f"{copy} (words are AND-ed, ranked by relevance).{extra}")


# --------------------------------------------------------------------------- #
# Adapter
# --------------------------------------------------------------------------- #
class Italy(Jurisdiction):
    code = "it"
    name = "Italy"
    languages = ("it",)
    aliases = ("ita", "italy", "italia")
    sources = (
        Source(
            "Normattiva open-data API (Istituto Poligrafico e Zecca dello Stato)",
            "https://dati.normattiva.it/",
            covers=("legislation",),
            licence=("CC BY 4.0 from 2026-01-01 (dati.normattiva.it 'Dati disponibili' page, read "
                     "2026-11-05; CC BY-NC 4.0 during the 2025 trial)"),
            commercial_use=True,
            ai_use=None,
            auth="none",
            rate_limit=("unknown (not documented); 1 s spacing, no 429 seen in ~20 requests "
                        "(2026-11-05)"),
            terms_url="https://dati.normattiva.it/",
        ),
        Source(
            "Normattiva — www.normattiva.it (texts by URN:NIR)",
            "https://www.normattiva.it/",
            covers=("legislation",),
            licence=("reproduction allowed if the source is named and the text is said to be "
                     "non-authentic and free (Note legali); only the Gazzetta Ufficiale is official"),
            commercial_use=None,
            ai_use=None,
            auth="none",
            rate_limit=("unknown (not documented); 1 s spacing, no 429 seen in ~25 requests "
                        "(2026-11-05). Codice civile pages are 2.6 MB and take 6-12 s."),
            terms_url="https://www.normattiva.it/staticPage/legal",
        ),
        Source(
            "Corte costituzionale open data (dati.cortecostituzionale.it): decisions 1956-today",
            "https://dati.cortecostituzionale.it/",
            covers=("caselaw",),
            licence=("CC BY-SA 3.0 (Creative Commons Attribution-ShareAlike), stated on "
                     "dati.cortecostituzionale.it: 'rilasciati con licenza Creative Commons (CC BY SA 3.0) "
                     "per il libero riuso' (read 2026-12-03)"),
            commercial_use=True,    # CC BY-SA 3.0 allows commercial reuse with attribution and share-alike
            ai_use=None,            # CC BY-SA 3.0 does not address AI use; an empty robots.txt is not permission
            auth="none",
            rate_limit=("none stated; the data is a few bulk zips (57 MB for 2001-today, 36 MB for "
                        "1981-2000, 15 MB for 1956-1980), downloaded once and re-fetched after 30 days; "
                        "1 s spacing (2026-12)"),
            terms_url="https://dati.cortecostituzionale.it/",
            warning=("Corte costituzionale decisions come from the Corte's open data, licence CC BY-SA 3.0 "
                     "(https://creativecommons.org/licenses/by-sa/3.0/): name the Corte costituzionale as "
                     "source and share reuse under the same licence. The first search downloads a 57 MB "
                     "file (2001-today; 1956-2000 is a further 51 MB, fetched only for a year filter before "
                     "2001) and searches it locally; it is refreshed after 30 days. The local copy takes about "
                     "149 MB on disk for 2001-today, and about 140 MB more for 1956-2000 once fetched (the zips are "
                     "deleted after indexing), in the Fontes cache folder "
                     "'corte-costituzionale' inside the user cache dir (FONTES_CACHE_DIR if set); "
                     "delete that folder to remove it, it is rebuilt on next use."),
            probe={"caselaw_query": "immunità giurisdizionale Stati", "decision_id": "ECLI:IT:COST:2014:238"},
        ),
    )
    caselaw_filters = {
        "year": "year of the decision's number, e.g. 2014 (1956 onward)",
        "year_from": "first year of a span, e.g. 2010",
        "year_to": "last year of a span, e.g. 2020",
        "number": "decision number within the year, e.g. 238",
        "type": "sentenza or ordinanza",
    }
    legislation_filters = {
        "search_in": "title (default) or text (words in the text of the act)",
        "type": "denominazione as Normattiva spells it, e.g. LEGGE, DECRETO LEGISLATIVO, "
                "DECRETO-LEGGE, REGIO DECRETO, DECRETO DEL PRESIDENTE DELLA REPUBBLICA",
        "number": "act number, e.g. 241",
        "year": "year of the act, e.g. 1990 (one year only; for a span use year_from / year_to)",
        "year_from": "first year of a span, e.g. 2022 (acts from 1 Jan of that year onward)",
        "year_to": "last year of a span, e.g. 2024 (acts up to 31 Dec of that year)",
        "order": "recente (default, newest first) or vecchio (oldest first)",
    }
    min_interval = {"api.normattiva.it": 1.0, "www.normattiva.it": 1.0, _CC_HOST: 1.0}
    notes = ("National legislation from Normattiva, text in force today. Law id = URN:NIR (Codice "
             "civile: urn:nir:stato:regio.decreto:1942-03-16;262; Costituzione: "
             "urn:nir:stato:costituzione:1947-12-27, transitional provisions as 'art. XVIII (all. 1)'). "
             "Search ORs words and sorts by date; cite as 'legge 241/1990' or use type/number/year filters. "
             "Case law: Corte costituzionale only (sentenze and ordinanze 1956-today, id = ECLI like "
             "ECLI:IT:COST:2014:238), read from the Corte's open data (CC BY-SA 3.0) kept in a local "
             "copy: the first search downloads 57 MB (2001-today; 1956-2000 is a further 51 MB, "
             "fetched for a year filter before 2001). Words are AND-ed; cite 'sentenza 238/2014' for "
             "one decision. Cassazione (Italgiure) is unreachable from outside Italy.")
    gaps = (
        "Corte costituzionale: no head notes (massime are a separate open-data file, not read) and no "
        "English translations; the text is the open-data copy, refreshed every 30 days (www.cortecostituzionale.it is not read)",
        "Corte di cassazione case law (Italgiure): site down / unreachable from outside Italy (2026-11)",
        "Administrative, appeal and lower-court case law: not researched yet",
        "Regional legislation: not researched yet (Normattiva is national law only)",
    )
    samples = {
        "caselaw_query": "immunità giurisdizionale Stati",
        "decision_id": "ECLI:IT:COST:2014:238",
        "legislation_query": "r.d. 262/1942",
        "law_id": "urn:nir:stato:regio.decreto:1942-03-16;262",
        "provision": "art. 2043",
    }

    async def search_caselaw(self, query, *, limit, page, filters):
        spec = _cc_parse(query, filters)
        limit, page = max(1, min(int(limit), 100)), max(1, int(page))
        ranged = (spec["lo"], spec["hi"]) != (1956, 9999)
        keys = [k for k, (lo, hi, *_r) in _CC_PERIODS.items()
                if (lo <= spec["hi"] and spec["lo"] <= hi if ranged
                    else k == "2001_oggi" or _cc_paths(k)[0].exists())]
        notes: list[str] = []
        dbs = [await _cc_ensure(k, notes) for k in keys]
        total, rows = await asyncio.to_thread(_cc_search, dbs, spec, limit, page)
        hits = [_cc_hit(r, r["body"], spec["words"]) for r in rows]
        notes += [_cc_cached_note(keys), _cc_disk_note(), _CC_ATTRIBUTION]
        return Results(hits, total=total, note=" ".join(notes))

    async def get_decision(self, id):
        raw = _http.clean(id)
        if m := _CC_ECLI_RE.fullmatch(raw):
            year, num = int(m.group(1)), int(m.group(2))
        elif m := (re.fullmatch(r"(?:n\.?\s*)?(\d{1,4})\s*/\s*((?:19|20)\d{2})", raw)
                   or re.fullmatch(r"((?:19|20)\d{2})\s*/\s*(\d{1,4})", raw)):
            a, b = int(m.group(1)), int(m.group(2))
            year, num = (b, a) if b > 1900 else (a, b)
        else:
            raise BadRequest(f"{id!r} is not a Corte costituzionale id. Use the ECLI, e.g. "
                             "ECLI:IT:COST:2014:238 (also accepted: 238/2014).")
        key = _cc_period(year)
        if key is None or year < 1956:
            raise NotFound(f"no Corte costituzionale decisions for the year {year} (they start in 1956).")
        notes: list[str] = []
        db = await _cc_ensure(key, notes)
        r = await asyncio.to_thread(_cc_get, db, year, num)
        if r is None:
            raise NotFound(f"no decision n. {num}/{year} in the Corte costituzionale open data "
                           f"(copy from {_cc_when(json.loads(_cc_paths(key)[1].read_text())['checked_at'])}).")
        meta = {"ECLI": r["ecli"], "Tipo": _CC_TYPES.get(r["tipo"], r["tipo"]),
                "Presidente": r["presidente"], "Relatore": r["relatore"], "Redattore": r["redattore"],
                "Data decisione": r["decisa"], "Data deposito": r["depositata"]}
        return Decision(
            id=r["ecli"], title=_cc_title(r["tipo"], r["num"], r["year"]), text=r["body"],
            url=_cc_url(r["year"], r["num"]), court="Corte costituzionale",
            date=r["decisa"] or r["depositata"], case_number=f"{r['num']}/{r['year']}",
            metadata={k: v for k, v in meta.items() if v}, note=" ".join([*notes, _cc_disk_note(), _CC_ATTRIBUTION]))

    async def search_legislation(self, query, *, limit, page, filters):
        body = _parse_query(query or "")
        search_in = str(filters.get("search_in", "title")).strip().lower()
        if search_in not in ("title", "text"):
            raise BadRequest("search_in must be 'title' or 'text'.")
        if search_in == "text" and "titoloRicerca" in body:
            body["testoRicerca"] = body.pop("titoloRicerca")
        if filters.get("type"):
            body["denominazioneAtto"] = _http.clean(filters["type"]).upper()
        for key, api in (("number", "numeroProvvedimento"), ("year", "annoProvvedimento")):
            if filters.get(key):
                v = _http.clean(filters[key])
                if not (v.isascii() and v.isdigit()):
                    raise BadRequest(f"{key} must be digits, got {v!r}.")
                if key == "year" and not re.fullmatch(r"(?:18|19|20)\d{2}", v):
                    raise BadRequest(f"year must be 4 digits (e.g. 1992), got {v!r}.")
                if key == "number" and int(v) == 0:
                    raise BadRequest(f"number must be positive, got {v!r}.")
                body[api] = str(int(v)) if key == "number" else v
        for key, api, tail in (("year_from", "dataInizioEmanazione", "-01-01"),
                               ("year_to", "dataFineEmanazione", "-12-31")):
            if filters.get(key):
                v = _http.clean(filters[key])
                if not re.fullmatch(r"(?:18|19|20)\d{2}", v):
                    raise BadRequest(f"{key} must be 4 digits (e.g. 2022), got {v!r}.")
                if "annoProvvedimento" in body:
                    raise BadRequest("use either year or year_from/year_to, not both.")
                body[api] = v + tail
        if (body.get("dataInizioEmanazione", "") > body.get("dataFineEmanazione", "9999")):
            raise BadRequest("year_from must not be after year_to.")
        if not body:
            raise BadRequest("give a query (words in the title, or a citation like 'legge "
                             "241/1990') or a type/number/year filter.")
        order = str(filters.get("order", "recente")).strip().lower()
        if order not in ("recente", "vecchio"):
            raise BadRequest("order must be 'recente' or 'vecchio'.")
        body["orderType"] = order
        body["paginazione"] = {"paginaCorrente": max(1, int(page)),
                               "numeroElementiPerPagina": max(1, min(int(limit), 100))}
        r = await _http.post(f"{API}/ricerca/avanzata", json=body)
        if r.status_code != 200:
            raise SourceError(f"Normattiva search returned HTTP {r.status_code}", r.status_code)
        try:
            data = r.json()
        except ValueError:
            raise SourceError("Normattiva search returned no JSON (unsupported query syntax? "
                              "AND/quotes are not supported)", r.status_code)
        if denom := body.get("denominazioneAtto"):
            known = {v.upper() for v in _ABBREV.values()}
            if not data.get("listaAtti") and denom not in known:
                raise BadRequest(f"type {denom!r} matched nothing. Use Normattiva's spelling, "
                                 "e.g. LEGGE, DECRETO LEGISLATIVO, DECRETO-LEGGE, REGIO DECRETO.")
        items = [_law_hit(a) for a in data.get("listaAtti") or []]
        note = ("Title words are OR-ed and results are sorted by date, not relevance; narrow with "
                "a citation ('d.lgs. 196/2003') or type/number/year filters.")
        return Results(items[:limit], total=data.get("numeroAttiTrovati"),
                       note=note if "titoloRicerca" in body or "testoRicerca" in body else "")

    async def get_legislation_toc(self, id):
        urn = _check_urn(id)
        act = await _act(urn)
        return Toc(id=urn, title=act["title"], url=_url(urn), entries=act["entries"])

    async def get_legislation_provision(self, id, provision):
        urn = _check_urn(id)
        key = _art_key(provision or "")
        if not re.match(r"^[0-9ivxlc]", key):
            raise BadRequest(f"provision {provision!r} not understood. Use e.g. 'art. 2043', "
                             "'2043', 'art. 2 bis', 'art. 12 (all. 1)' or 'art. XVIII (all. 1)'.")
        act = await _act(urn)
        if key not in act["arts"]:
            raise NotFound(f"{provision!r} not found in {urn}. See get_legislation_toc for the labels.")
        annex, art, label, link = act["arts"][key]
        # Roman-numbered articles (Costituzione, Disposizioni transitorie I-XVIII) open by number.
        roman = re.fullmatch(r"[ivxlc]+", art)
        frag = f"{urn}{f':{annex}' if annex else ''}~art{_roman_int(art) if roman else art}"
        url = _url(frag)
        # Normattiva serves articles by session state (after art. 9, ~art9.1 gives art. 9), so
        # each lookup starts a fresh session, under the lock.
        async with _session_lock:
            _reset_session()
            body = _body(await _fetch_act(frag))
            if not self._is_art(body, art, roman):
                # The URN resolver can serve a sibling (…;91~art9 gives art. 9.1): fall back to
                # the article's tree link, which needs the act opened in the same fresh session.
                _reset_session()
                await _fetch_act(urn)
                r = await _http.get(SITE + link)
                body, url = _body(r.text) or r.text, _url(urn)
                if r.status_code != 200 or not self._is_art(body, art, roman):
                    raise SourceError(f"Normattiva did not return {label} for {frag}")
        return Provision(law_id=urn, law_title=act["title"], provision=label,
                         text=self._trim(_http.html_to_md(body)), url=url, as_of=_http.today())

    @staticmethod
    def _trim(md: str) -> str:
        """Drop the promulgation preamble before the first '## Art.' heading and the trailing
        AVVERTENZA notes block that Normattiva serves around article 1 / the last article."""
        m = re.search(r"(?m)^## Art\.", md)
        if m:
            md = md[m.start():]
        m = re.search(r"(?m)^AVVERTENZA:", md)
        if m:
            md = md[:m.start()]
        return md.rstrip() + "\n"

    @staticmethod
    def _is_art(body: str, art: str, roman) -> bool:
        plain = re.sub(r"<[^>]+>", " ", body)
        m = (re.search(rf"(?<![A-Za-z])({art.upper()})(?![A-Za-z])", plain[:600]) if roman else
             re.search(r"Art\.\s*([0-9]+(?:\.[0-9]+)?(?:\s*-?\s*[a-z]+)?)", plain))
        return bool(m) and _norm(m.group(1)) == art

    async def get_legislation_text(self, id):
        urn = _check_urn(id)
        async with _session_lock:  # export is bound to the act last opened in this session
            _reset_session()
            html = await _fetch_act(urn)
            act = _parse_act(urn, html)
            _http.lru_put(_page_cache, urn, act, 8)
            if not act["export"]:
                raise SourceError(f"no whole-act export link on the Normattiva page for {urn}")
            r = await _http.get(f"{SITE}/esporta/attoCompleto?{act['export']}")
        if r.status_code != 200 or "Normattiva - Export" not in r.text:
            raise SourceError(f"Normattiva whole-act export failed for {urn}", r.status_code)
        parts = re.findall(r'<div class="bodyTesto">(.*?)(?=<div class="bodyTesto">|<footer|$)',
                           r.text, re.S)
        mds = [t for t in (_http.html_to_md(p) for p in parts) if t]
        # Big acts: the export silently stops (Codice civile at art. 1115) with a "..." block.
        truncated = bool(mds) and mds[-1].strip() == "..."
        if truncated:
            mds.pop()
        text = "\n\n".join(mds)
        if not text:
            raise SourceError(f"empty Normattiva export for {urn}", r.status_code)
        meta = {}
        if truncated:
            last = re.findall(r"Art\.\s*(\d+[\w-]*)", text)
            meta["truncated"] = f"Normattiva's export stops after art. {last[-1] if last else '?'}"
            text += (f"\n\n[{meta['truncated']} of {len(act['arts'])} articles. Use "
                     "get_legislation_toc + get_legislation_provision for the rest.]")
        return LawText(id=urn, title=act["title"], text=text, url=_url(urn), as_of=_http.today(),
                       metadata=meta)
