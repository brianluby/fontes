"""Tanzania: Acts of Parliament, from the Parliament of Tanzania's POLIS portal (polis.bunge.go.tz).
Legislation only. No case law is built.

Verified 2026-12-03 (honest User-Agent, 0.25 s spacing):

  * The portal's Acts page is a JavaScript table that reads one JSON list: GET
    https://polis.bunge.go.tz/api/acts/async -> {"data": [...]} (1,177 rows, all at once, no
    paging, no search). Fields: id (the portal's own id, a string), file_url, title_en, title_sw,
    posted (a year, sometimes broken: "-0001", "0194"), act_no, bill_id. The PDF is
    https://polis.bunge.go.tz + file_url (spaces and apostrophes must be percent-encoded). There
    is no server search, so the list is cached for a few hours and matched here on the English
    and Swahili titles, the Act number and the year.
  * Coverage of that list: Acts 1963-1995 and 2015-2026 as enacted (amending Acts included), plus 13
    Revised Edition chapters (R.E. 2022, e.g. "Chapter 16-The Penal Code"). Nothing for 1996-2014
    and no consolidated texts of the other Acts. The portal has no dates, only a year. Titles are
    mostly English, some Swahili; the Acts are English texts ("Toleo la Kiingereza").
  * Text layers: 2015-2026 Acts and the 2022 Revised Editions have a real text layer (the Penal
    Code is ~293k characters). Acts of 1963-1995 are scans with an OCR layer: readable but
    garbled in places, and a few have no text at all (only the line "NAKALA MTANDAO (ONLINE
    DOCUMENT)"); those are refused with the PDF link. 9 rows of the list have no file and are
    left out.
  * Sections: modern Acts print "12.-(1) text" or "12. text" with the marginal note on the lines
    before it ("Immature age / Acts Nos. 4 of 1998 / s. 4; / 15.-(1) ..."). A marginal note is
    sometimes on the same line as the section number, then that section is missed in the contents
    (it still sits inside the text of the section before it).

Terms and robots.txt (2026-12-03):
  * polis.bunge.go.tz/robots.txt: "User-agent: * / Disallow:" (empty; everything allowed), no
    Crawl-delay.
  * No terms-of-use page was found on polis.bunge.go.tz or parliament.go.tz. The footer of
    parliament.go.tz carries only a copyright line, "all rights reserved" (e-Government Authority).
    So commercial_use and ai_use are unknown (None).
"""
from __future__ import annotations

import re
import time
from urllib.parse import quote

from .. import _http
from ..base import BadRequest, Jurisdiction, NotFound, Source, SourceError
from ..models import LawHit, LawText, Provision, Results, Toc, TocEntry

HOST = "polis.bunge.go.tz"
BASE = f"https://{HOST}"
LIST_URL = BASE + "/api/acts/async"
NAME = "Parliament of Tanzania (POLIS)"
LIST_TTL = 3 * 3600
MAX_PDF = 40_000_000
GAP = "Nothing from 1996 to 2014 is on the portal, and Acts of 1963-1995 are scans with OCR text."

_list_cache: dict = {}
_cache: dict = {}

_SEC = re.compile(r"^(\d{1,3})([A-Z]{0,2}) ?\.(?:\s*-\s*(?=\()|\s+(?=\S))(.*)")
_INLINE_SEC = re.compile(r"^([A-Za-z][A-Za-z’'-]*(?: [A-Za-z’'-]+){0,3}|Cap\. \d{1,3}[A-Z]?) (\d{1,3})([A-Z]{0,2}) ?\.(?:-(?=\()| (?=[A-Z]))(.*)")
_NEW_PARA = re.compile(r"^(\(\w{1,5}\)\s|PART |CHAPTER |SCHEDULE|THE \w+ SCHEDULE|ARRANGEMENT)")
_AMEND = re.compile(r"^(Acts? Nos?\.?|Ord\. No\.?|R\.L\.|GNs\. Nos\.|\d+ of \d{4}[;,]?|s{1,2}\. ?\d+\w*[;,]?|Cap\. ?\d+|Sch\.?|G\.?N\.?.*|and|ss\.?.*)$")
_HEAD_NUM = re.compile(r"^\d{1,4}$")


def _year(row: dict) -> str:
    y = str(row.get("posted") or "")
    if re.fullmatch(r"(19[6-9]\d|20[0-3]\d)", y):
        return y
    m = re.findall(r"(?<!\d)(19[6-9]\d|20[0-3]\d)(?!\d)", row.get("title_en") or "")
    return m[-1] if m else ""


def _rows(data: list) -> list[dict]:
    out = []
    for r in data:
        if not r.get("file_url") or not r.get("id"):
            continue
        title = _http.clean(r.get("title_en") or r.get("title_sw") or "")
        title = re.sub(r"^The (Chapter \d+)", r"\1", title)
        year = _year(r)
        cap = re.match(r"(?i)Chapter\s+(\d+)\b", title)
        act = str(r.get("act_no") or "").strip()
        number = f"Cap. {cap[1]}" if cap else (f"Act No. {act} of {year}" if act.isdigit() and year else "")
        out.append({"id": str(r["id"]), "title": title, "title_sw": _http.clean(r.get("title_sw") or ""),
                    "year": year, "number": number, "act_no": act, "file_url": r["file_url"],
                    "re": bool(cap)})
    return out


def _pdf_url(file_url: str) -> str:
    return BASE + quote(file_url, safe="/")


async def _all_rows() -> list[dict]:
    hit = _list_cache.get("rows")
    if hit and time.monotonic() - hit[0] < LIST_TTL:
        return hit[1]
    r = await _http.get(LIST_URL)
    if r.status_code != 200:
        raise SourceError(_http.error(NAME, "Acts list failed", r.status_code), r.status_code)
    try:
        data = r.json()["data"]
    except (ValueError, KeyError, TypeError):
        raise SourceError(f"Error ({NAME}): the Acts list is not the expected JSON. Open {BASE}.")
    rows = _rows(data)
    _list_cache["rows"] = (time.monotonic(), rows)
    return rows


async def _pdf_text(row: dict) -> str:
    url = _pdf_url(row["file_url"])
    r = await _http.get(url)
    if r.status_code == 404:
        raise NotFound(f"The portal lists '{row['id']}' but the file is missing ({url}).")
    if r.status_code != 200 or not r.content.startswith(b"%PDF") or len(r.content) > MAX_PDF:
        raise SourceError(_http.error(NAME, "PDF download failed", r.status_code), r.status_code)
    return _http.pdf_text(r.content)


def _norm_id(id: str) -> str:
    m = re.fullmatch(r"(?:.*/)?(\d{1,6})/?", (id or "").strip())
    if not m:
        raise BadRequest("A Tanzania law id is the POLIS id from search_legislation, e.g. '1830' "
                         "(the Penal Code, Cap. 16).")
    return m[1]


def _label(p: str) -> str:
    s = _http.clean(p).strip(" .:")
    s = re.sub(r"(?i)^(section|sec\.?|s\.|article|art\.?)\s*", "", s).strip(" .:")
    if not re.fullmatch(r"\d{1,3}[A-Za-z]{0,2}", s):
        raise BadRequest(f"Provision '{p}' not understood. Use a section number: '15', 'section 18A' or 's. 5'.")
    return s.upper()


def _clean_lines(text: str) -> list[str]:
    lines = [ln for ln in text.split("\n") if ln]
    if not lines:
        return []
    counts: dict[str, int] = {}
    for ln in lines:
        counts[ln] = counts.get(ln, 0) + 1
    head = next((ln for ln in lines[:30] if counts[ln] >= 3 and re.search(r"[A-Za-z]{3}", ln)), None)
    out = []
    for i, ln in enumerate(lines):
        if head and ln == head:
            continue
        if head and _HEAD_NUM.match(ln) and ((i and lines[i - 1] == head) or
                                              (i + 1 < len(lines) and lines[i + 1] == head)):
            continue                                  # page number next to the running head
        out.append(ln)
    return out


def _is_margin(ln: str) -> bool:
    return bool(_AMEND.match(ln)) or (len(ln) <= 34 and not ln.isupper() and not re.search(r"[.;:,]$", ln) and not _SEC.match(ln)
                                      and not _NEW_PARA.match(ln))


def _margin_start(lines: list[str], idx: int, floor: int) -> int:
    """Index where the marginal note of the section at `idx` starts (the lines just before it)."""
    k = idx
    while k > floor and idx - k < 10 and _is_margin(lines[k - 1]):
        k -= 1
    return k


def _sections(lines: list[str]) -> list[tuple[int, str, str, str]]:
    """(line index, label, rest of line, inline marginal note) of the body's run of sequential section numbers. Every "1."
    opens a candidate run (a contents list, the body, numbered schedule rows); a number joins each
    run it continues (gaps up to 10 for repealed sections). Contents lists (the same numbers again later,
    spread much wider) are dropped; then the earliest run at least half as long as the longest wins
    (schedules come after the body)."""
    runs: list[dict] = []
    for i, ln in enumerate(lines):
        m = _SEC.match(ln)
        pre = ""
        if not m:      # marginal note on the same line: "Intoxication 14.-(1) Save as ..."
            m = _INLINE_SEC.match(ln)
            if m:
                pre = m[1]
                m = _SEC.match(ln[len(pre) + 1:])
        if not m:
            continue
        inline = bool(pre)
        n, suf, rest = int(m[1]), m[2], m[3]
        entry = (i, f"{n}{suf}", _http.clean(rest), "" if pre.startswith("Cap. ") else pre)
        for run in runs:
            if inline and n != run["last"] + 1:      # only where the numbering continues exactly
                continue
            if (n == run["last"] and suf and suf > run["sfx"]) or run["last"] < n <= run["last"] + 10:
                run["items"].append(entry)
                run["last"], run["sfx"] = n, suf
        if n == 1 and not suf:
            runs.append({"items": [entry], "last": 1, "sfx": ""})
    runs = [r for r in runs if len(r["items"]) >= 2]
    if not runs:
        return []
    # contents lists: the same numbers come again later, spread much wider
    runs = [r for k, r in enumerate(runs)
            if not any(_mean_gap(o["items"]) >= 2 * _mean_gap(r["items"])
                       and len({i[1] for i in r["items"]} & {i[1] for i in o["items"]}) >= 0.5 * len(o["items"])
                       for o in runs[k + 1:])] or runs
    top = max(len(r["items"]) for r in runs)
    return [r for r in runs if len(r["items"]) >= 0.5 * top][0]["items"]


def _mean_gap(items: list) -> float:
    """Median line gap between the first ten numbers (a contents list may later absorb body numbers)."""
    gaps = sorted(b[0] - a[0] for a, b in zip(items[:10], items[1:10]))
    return gaps[len(gaps) // 2] if gaps else 0.0


def _toc_titles(lines: list[str], body: list) -> dict[str, str]:
    """label -> title from the arrangement list (the nearest earlier run), else {}."""
    if not body:
        return {}
    first = body[0][0]
    titles: dict[str, str] = {}
    prev = -1
    for i, ln in enumerate(lines[:first]):
        m = _SEC.match(ln)
        if not m:
            continue
        lab = f"{int(m[1])}{m[2]}"
        title = _http.clean(m[3])
        j = i + 1
        while title and not re.search(r"[.\]]$", title) and j < first and not _SEC.match(lines[j]) \
                and not re.match(r"^(PART|CHAPTER|SCHEDULE|[A-Z ,]{8,}$)", lines[j]) and j - i < 3:
            title += " " + lines[j]
            j += 1
        if lab not in titles or i > prev:
            titles[lab] = title.rstrip(".")
        prev = i
    return titles


def _paras(lines: list[str]) -> str:
    paras: list[str] = []
    for ln in lines:
        if not paras or _NEW_PARA.match(ln) or _SEC.match(ln):
            paras.append(ln)
        else:
            paras[-1] += " " + ln
    return "\n\n".join(paras)


def _heading(lines: list[str], start: int, idx: int, pre: str = "") -> str:
    return _http.clean(" ".join([ln for ln in lines[start:idx] if not _AMEND.match(ln)] + [pre]))


async def _law(id: str) -> dict:
    lid = _norm_id(id)
    if lid in _cache:
        return _cache[lid]
    row = next((r for r in await _all_rows() if r["id"] == lid), None)
    if not row:
        raise NotFound(f"No Act with id '{lid}' on the Parliament of Tanzania portal. Use search_legislation for ids.")
    url = _pdf_url(row["file_url"])
    raw = await _pdf_text(row)
    ocr = raw.lstrip().startswith("NAKALA MTANDAO")
    body = re.sub(r"NAKALA MTANDAO \(ONLINE DOCUMENT\)", "", raw).strip()
    if len(body) < 300:
        raise SourceError(f"Error ({NAME}): this PDF is a scan without a usable text layer. Open it: {url}")
    lines = _clean_lines(body)
    secs = _sections(lines)
    law = {"row": row, "id": lid, "title": row["title"], "url": url, "lines": lines, "secs": secs,
           "titles": _toc_titles(lines, secs), "ocr": ocr}
    return _http.lru_put(_cache, lid, law, 8)


class Tanzania(Jurisdiction):
    code = "tz"
    name = "Tanzania"
    languages = ("en", "sw")
    aliases = ("tanzania", "tza", "tanzanie", "united republic of tanzania")
    sources = (
        Source(
            name="Parliament of Tanzania: Acts (POLIS, polis.bunge.go.tz)",
            url=BASE + "/",
            covers=("legislation",),
            licence="No terms of use found; parliament.go.tz footer carries only a copyright line, "
                    "'all rights reserved' (e-Government Authority). robots.txt of polis.bunge.go.tz: "
                    "'User-agent: * / Disallow:' (nothing disallowed).",
            commercial_use=None,
            ai_use=None,
            auth="none (public JSON list behind the site's JavaScript table)",
            rate_limit="unknown; 0.25 s spacing, no 429 seen in ~10 requests (2026-12)",
            terms_url="https://www.parliament.go.tz/",
            warning="Acts as enacted plus 13 Revised Edition chapters (R.E. 2022); not a consolidated statute "
                    "book. Nothing is posted for 1996-2014. "
                    "1963-1995 Acts are scans with OCR text that can be garbled: check the PDF before quoting.",
        ),
    )
    legislation_filters = {"year": "year of the Act, e.g. 2022"}
    min_interval = {HOST: 0.25}
    notes = ("Acts of Parliament from the portal's PDF list (~1,170): Acts 1963-1995 and 2015-2026 as "
             "enacted, plus 13 Revised Edition chapters (R.E. 2022, e.g. the Penal Code Cap. 16). "
             "Nothing for 1996-2014. Titles in English, some Swahili. Not a consolidated statute book.")
    gaps = (
        "Acts of 1996-2014: not on the Parliament portal (the list jumps from 1995 to 2015)",
        "Consolidated current texts of most Acts: only 13 Revised Edition chapters (R.E. 2022) are "
        "posted; the rest are the Acts as enacted, amendments separate",
        "Acts of 1963-1995: scans with OCR text, garbled in places; a few have no text layer and are refused",
        "Case law: not built (the judiciary's TanzLII is not an official-source lane in Fontes yet)",
        "Subsidiary legislation and Bills: not included",
    )
    samples = {
        "legislation_query": "penal code",
        "law_id": "1830",
        "provision": "15",
    }

    async def search_legislation(self, query, *, limit, page, filters):
        f = filters or {}
        year = str(f.get("year") or "").strip()
        if year and not re.fullmatch(r"\d{4}", year):
            raise BadRequest("year is four digits, e.g. 2022.")
        words = [w for w in re.sub(r"[^\w]+", " ", _http.fold_ascii(query or "").lower()).split() if w]
        rows = []
        for r in await _all_rows():
            if year and r["year"] != year:
                continue
            hay = re.sub(r"[^\w]+", " ", _http.fold_ascii(
                f"{r['title']} {r['title_sw']} {r['number']} act no {r['act_no']} cap {r['number'][5:]} {r['year']}"
            ).lower())
            toks = set(hay.split())
            if all(w in toks or (len(w) > 2 and w in hay) for w in words):
                rows.append(r)
        phrase = " ".join(words)
        rows.sort(key=lambda r: (phrase not in re.sub(r"[^\w]+", " ", _http.fold_ascii(r["title"]).lower()),
                                 not r["re"], -int(r["year"] or 0), r["title"]))
        limit = max(1, int(limit))
        start = (max(1, int(page)) - 1) * limit
        items = [LawHit(id=r["id"], title=r["title"], type="Act" if not r["re"] else "Revised Edition (R.E. 2022)",
                        number=r["number"], date="", status="",
                        snippet=f"Year {r['year']}" if r["year"] else "",
                        url=_pdf_url(r["file_url"])) for r in rows[start:start + limit]]
        return Results(items=items, total=len(rows),
                       note="Matches the English and Swahili titles, the Act number and the year. The portal "
                            "list covers 1963-1995 and 2015-2026 only (nothing for 1996-2014) and holds 13 "
                            "Revised Edition chapters; the other Acts are as enacted, so 0 results does not "
                            "mean the law does not exist. The portal gives only a year, no date.")

    async def get_legislation_text(self, id):
        law = await _law(id)
        row = law["row"]
        note = ""
        if law["ocr"]:
            note = "Scanned Act with OCR text: letters and numbers can be wrong. Check the PDF before quoting."
        elif row["re"]:
            note = "Revised Edition 2022 text as posted by Parliament."
        return LawText(id=law["id"], title=law["title"], text=_paras(law["lines"]), url=law["url"],
                       metadata={k: v for k, v in (("number", row["number"]), ("year", row["year"])) if v},
                       note=note)

    async def get_legislation_toc(self, id):
        law = await _law(id)
        if len(law["secs"]) < 2:
            raise NotFound(f"No section structure found in '{law['id']}'. Use get_legislation_text.")
        lines, secs = law["lines"], law["secs"]
        entries = []
        for k, (i, lab, rest, pre) in enumerate(secs):
            floor = secs[k - 1][0] + 1 if k else 0
            head = law["titles"].get(lab) or _heading(lines, _margin_start(lines, i, floor), i, pre) or rest[:90]
            entries.append(TocEntry(title=f"Section {lab} – {head}", level=0, provision=lab))
        return Toc(id=law["id"], title=law["title"], url=law["url"], entries=entries)

    async def get_legislation_provision(self, id, provision):
        want = _label(provision)
        law = await _law(id)
        lines, secs = law["lines"], law["secs"]
        for k, (i, lab, _, pre) in enumerate(secs):
            if lab != want:
                continue
            floor = secs[k - 1][0] + 1 if k else 0
            start = _margin_start(lines, i, floor)
            if k + 1 < len(secs):
                end = _margin_start(lines, secs[k + 1][0], i + 1)
            else:
                end = len(lines)
            head = _heading(lines, start, i, pre)
            body = lines[i:end]
            if pre:
                body = [lines[i][len(pre) + 1:]] + body[1:]
            text = _paras(body)
            if head:
                text = f"**{head}**\n\n{text}"
            return Provision(law_id=law["id"], law_title=law["title"], provision=lab, text=text, url=law["url"],
                             note=("Scanned Act with OCR text; check the PDF before quoting." if law["ocr"] else ""))
        raise NotFound(f"No section {want} in '{law['id']}'. Labels look like '15', 'section 18A' or 's. 5'. "
                       "A section whose marginal note shares its line can be missing from the contents.")
