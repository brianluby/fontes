"""Connecticut General Statutes, live from the General Assembly website (www.cga.ct.gov).

Checked 2026-12-02 (6 requests to www.cga.ct.gov; the saved pages are the evidence):
  * robots.txt (https://www.cga.ct.gov/robots.txt): "User-agent: *" with Disallow lines for /cgi-bin/,
    /asp/cgabillstatus/, /asp/menu/, /audio/, /html/, /images/, /js/, /legpics/, /Misc/ and /spincludes/. The paths
    this module reads, /current/pub/titles.htm, /current/pub/title_NN.htm and /current/pub/chap_NNN.htm, are not
    disallowed. There is no Crawl-delay, no AI rule and no content signal, so the project default spacing is used.
    The site's own word search (search.cga.state.ct.us, and /cgi-bin/ on the main host) was not examined and is not
    used: this module has no search.
  * Terms: NOT READ. The footer of the home page links "Disclaimer" (/asp/menu/disclaimer.asp) and "Privacy Policy"
    (/asp/menu/privpolicy.asp); both are under /asp/menu/, which robots.txt disallows (information, not applied); the module's code never
    requests them and the research check did not fetch them either. The
    About page (https://www.cga.ct.gov/lco/statutes-about.asp, allowed) and the statute pages carry no copyright,
    terms, "official" or "unofficial" wording. So licence is "Not stated", commercial_use and ai_use are None, and
    the warning says the terms page could not be read and why. SOURCE.official is a plain bool (base.Source) with no
    "unknown" value and the site does not say whether the text is official, so it stays True and the note says so;
    the pages call themselves "GENERAL STATUTES OF CONNECTICUT" "(Prepared under the direction of the Legislative
    Commissioners' Office)".
  * Edition: /current/pub/titles.htm reads "Revised to January 1, 2025" and every page carries the note "Readers
    should refer to the 2026 Supplement, revised to January 1, 2026, for updated versions of statutes amended,
    repealed or added during the 2025 legislative sessions" (link /2026/sup/titles.htm). This module reads only the
    /current/pub/ revision, never the supplement (its layout was not seen), so an answer can be one supplement
    behind; every answer quotes the site's note.
  * Pages (GET, no key; all in /current/pub/):
      titles.htm       per title a row with a span "toc_ttl_desig" ("Title 52"), a link to title_52.htm (not for
                       reserved titles), a span "toc_rng_chaps" ("Chapters 895 to 931" and "(Secs. 52-1 to 52-660)")
                       and the name. The file name is read from the link (title_01.htm, title_53a.htm), never
                       computed.
      title_52.htm     h1 "TITLE 52*", rows with a link "Chapter 895" (chap_895.htm) and a span "toc_rng_secs"
                       ("Secs. 52-1 to 52-45"); the ranges map a section to its chapter. There is no section index.
      chap_925.htm     h2 "CHAPTER 925*", a contents list of p.toc_catchln links, then per section a p holding
                       <span class="catchln" id="sec_52-555">Sec. 52-555. Heading.</span> and the first text, further
                       p paragraphs with no class (a form in a section also uses Text-left/Form-right paragraphs and
                       a table), then p.source-first ("(1949 Rev., 8296; ...)"), p.history-first ("History: ..."),
                       p.cross-ref(-first), p.annotation(-first) (court annotations) and a table.nav_tbl. Letters
                       that look like digits are set in italics: 52-557<i>l</i>. A repealed section reads "Section
                       52-561 is repealed.", a moved one "Transferred to Sec. 52-571aa.", a range
                       <span id="secs_52-571o_to_52-571z">Secs. 52-571o to 52-571z.</span> "Reserved for future use."
    A section lookup is three requests when cold: titles.htm, the title page, the chapter page (the first two are
    kept for an hour, the last few chapter pages too).
  * Source line, history, cross-references and court annotations are cut only where the paragraph is of exactly those
    classes (and a source line starts with "(" and a history line with "History:"); a paragraph of any other kind
    after the first of them, an unknown class, a contents list that differs from the section list, a heading whose
    number is not the anchor's, or a chapter whose heading number is not the one asked for make the page a
    SourceError ("not in a layout this adapter knows") and nothing is returned.
  * Not seen, so not guessed: Title 42a (Uniform Commercial Code; the site calls its parts Articles, and a section
    reads 42a-2-201), so it is not read; the missing-chapter and missing-title answers of the site (a missing file
    is taken to be HTTP 404, and any 200 page without the expected heading is a SourceError); the supplement.
"""
from __future__ import annotations

import re
import time

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "www.cga.ct.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
BASE = f"https://{HOST}/current/pub"
MAX_BYTES = 5 * 2**20
_TTL = 3600.0

TERMS_URL = f"https://{HOST}/asp/menu/disclaimer.asp"
NOTE = ("Connecticut General Statutes from the Connecticut General Assembly website (www.cga.ct.gov); the pages are "
        "headed \"GENERAL STATUTES OF CONNECTICUT\" and \"(Prepared under the direction of the Legislative "
        "Commissioners’ Office)\". The site does not say whether this text is official. The site's Disclaimer "
        f"and Privacy Policy pages ({TERMS_URL}) are under /asp/menu/, which its robots.txt disallows (information, not applied); they were "
        "not read (no code path fetches them) and their terms are not known; the other pages state no reuse terms. The source line, history, "
        "cross-references and court annotations the site prints under each section are not included.")

SOURCE = Source(
    "Connecticut General Statutes (Connecticut General Assembly website)", f"https://{HOST}/lco/statutes.asp",
    covers=("legislation",),
    licence="Not stated: the statute pages and the About page state no reuse terms; the site's Disclaimer and "
            "Privacy Policy pages could not be read (see the warning)",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt has no Crawl-delay; the project default spacing is used, no 429 seen in the "
               "6 requests of the 2026-12 check",
    terms_url=TERMS_URL,
    warning="The terms of the Connecticut General Assembly website could not be read: its Disclaimer and Privacy "
            "Policy pages are under /asp/menu/, which its robots.txt disallows (information, not applied); no code in this module "
            "fetches them, so their terms were not read. The statute pages state no terms. The site does not say "
            "whether the text is official. The pages read are the /current/pub/ revision (\"Revised to January 1, "
            "2025\" when checked on 2026-12-02), and the site's own note points to a later supplement for newer "
            "versions, which this module does not read, so a section may be one supplement behind. This source has "
            "no word search.",
    official=True)

_NUM = r"\d{1,2}[a-z]?-\d{1,4}[a-z]{0,3}"
_SECTION = re.compile(_NUM)
_TITLE = re.compile(r"\d{1,2}[a-z]?")
_CHAPTER = re.compile(r"\d{1,3}[a-z]{0,2}")
_RANGE = re.compile(rf"Secs?\.\s+({_NUM})(?:\s+to\s+({_NUM}))?")
_CACHE: dict = {}
_CHAPTERS: dict = {}

_TAIL = {"source", "source-first", "history", "history-first", "annotation", "annotation-first", "cross-ref",
         "cross-ref-first"}
_BODY = {"Form-center", "Text-center", "Form-head", "lesser-head", "Form-left", "Text-left", "Text-left1",
         "Form-right", "tb", "tb-left", "tb-left1", "tb-left2", "tb-center", "tb-right", "nolead", "flush"}


# --------------------------------------------------------------------------- inputs
def _title_id(id_: str) -> str:
    s = re.sub(r"(?i)^(?:title|tit\.?)\s*", "", _http.clean(id_)).lower()
    if not _TITLE.fullmatch(s):
        raise BadRequest(f"A Connecticut General Statutes law id is a title such as 53a or 52, or a chapter written "
                         f"\"chapter 952\" (got {id_!r}). Title 42a (Uniform Commercial Code) is not read.")
    return s


def _law(id_: str) -> tuple[str, str]:
    """("title", "53a") or ("chapter", "952")."""
    s = _http.clean(id_)
    m = re.match(r"(?i)^(?:chapter|chap|ch)[\s._]*([0-9][0-9a-z]*)$", s)
    if m:
        c = m[1].lower()
        if not _CHAPTER.fullmatch(c):
            raise BadRequest(f"A Connecticut chapter id is written like \"chapter 952\" or \"chapter 903a\" "
                             f"(got {id_!r}).")
        return "chapter", c
    return "title", _title_id(s)


def _section(label: str) -> str:
    s = _http.clean(label)
    s = re.sub(r"(?i)^(connecticut\s+general\s+statutes(?:\s+annotated)?|conn\.?\s+gen\.?\s+stat\.?(?:\s+ann\.?)?|"
               r"c\.?\s?g\.?\s?s\.?(?:\s?a\.?)?)\s+", "", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip().lower()
    s = re.sub(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$", "", s)
    if _SECTION.fullmatch(s):
        return s
    raise BadRequest(f"A Connecticut General Statutes provision is a section number such as 53a-54a or 52-557b "
                     f"(got {label!r}). Other shapes (for example Title 42a section numbers such as 42a-2-201) were "
                     f"not seen on the site and are not guessed.")


def _key(num: str) -> tuple:
    """Sort key: 52-45 < 52-45a < 52-45b ... < 52-45z < 52-45aa < 52-46."""
    t, n = num.split("-")
    ti = re.fullmatch(r"(\d+)([a-z]?)", t)
    ni = re.fullmatch(r"(\d+)([a-z]*)", n)
    return (int(ti[1]), ti[2]), (int(ni[1]), len(ni[2]), ni[2])


# --------------------------------------------------------------------------- fetching
async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Connecticut General Assembly site could not be reached for {what} "
                          f"({type(e).__name__}); try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: the Connecticut General Assembly site says it could not be found (HTTP 404). "
                       f"Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Connecticut General Assembly site failed for {what} (HTTP {r.status_code})",
                          r.status_code)
    return r


def _odd(what: str, url: str, status=200) -> SourceError:
    return SourceError(f"The Connecticut General Assembly page for {what} is not in a layout this adapter knows; "
                       f"nothing is returned. Open {url}", status)


def _inline(el) -> str:
    """Text of an inline run: pieces joined as written (52-557<i>l</i> stays 52-557l), <br> as a space."""
    for br in el.iter("br"):
        br.tail = " " + (br.tail or "")
    return _http.clean("".join(el.itertext()))


def _doc(r, what: str, url: str):
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise _odd(what, url, r.status_code) from None


def _supplement(doc) -> str:
    for a in doc.xpath("//a"):
        t = _inline(a)
        if t.startswith("Note: Readers should refer to the") and "Supplement" in t:
            return t
    return ""


async def _titles():
    """(titles, meta): titles = [(number, file name or "", chapters text, sections text, name)], kept for an hour."""
    url = f"{BASE}/titles.htm"
    hit = _CACHE.get(url)
    if hit and time.monotonic() - hit[0] < _TTL:
        return hit[1]
    r = await _get(url, "the list of titles")
    doc = _doc(r, "the list of titles", url)
    rows = []
    for td in doc.xpath("//td[.//span[@class='toc_ttl_desig']]"):
        m = re.fullmatch(r"Title (\d{1,2})([a-z]?)", _inline(td.xpath("./descendant::span[@class='toc_ttl_desig']")[0]))
        if not m:
            raise _odd("the list of titles", url, r.status_code)
        a = td.xpath("./a[@href]")
        href = a[0].get("href") if a else ""
        if href and href != f"title_{int(m[1]):02d}{m[2]}.htm":
            raise _odd("the list of titles", url, r.status_code)
        rng = td.xpath("./span[@class='toc_rng_chaps']")
        rtxt = _http.clean(" ".join(_inline(x) for x in rng))
        sec = re.search(rf"\(Secs?\. ({_NUM}) to ({_NUM})\)", rtxt)
        nm = td.xpath("following-sibling::td[1]//span[@class='toc_ttl_name']")
        rows.append((m[1] + m[2], href, rtxt, sec[0] if sec else "", _inline(nm[0]) if nm else ""))
    if not rows:
        raise _odd("the list of titles", url, r.status_code)
    rev = ""
    for i in doc.xpath("//h2/i"):
        t = _inline(i)
        if t.startswith("Revised to "):
            rev = t
    meta = {"revised": rev, "supplement": _supplement(doc)}
    _CACHE[url] = (time.monotonic(), (rows, meta))
    return rows, meta


async def _title_page(title: str):
    """(url, [(chapter, name, first section, last section, range text, file name)], title name, meta)."""
    rows, meta = await _titles()
    row = next((x for x in rows if x[0] == title), None)
    if row is None:
        raise NotFound(f"Title {title} is not in the list of titles of the Connecticut General Statutes on the "
                       f"site. Titles are numbered like 1, 52, 53a.")
    if not row[1] or not row[3]:
        raise NotFound(f"Title {title} has no sections on the site: its entry reads \"{row[2]}\" ({row[4]}).")
    url = f"{BASE}/{row[1]}"
    hit = _CACHE.get(url)
    if hit and time.monotonic() - hit[0] < _TTL:
        return url, hit[1], row[4], meta
    r = await _get(url, f"title {title}")
    doc = _doc(r, f"title {title}", url)
    h = doc.xpath("//h1[@class='title-no']")
    m = re.match(r"TITLE\s+(\d{1,2}[a-z]?)\b", _inline(h[0]), re.I) if h else None
    if not m or m[1].lower() != title:
        raise _odd(f"title {title}", url, r.status_code)
    chapters = []
    for td in doc.xpath("//td[a[@class='toc_ch_link'][starts-with(normalize-space(.), 'Chapter')]]"):
        a = td.xpath("./a[@class='toc_ch_link']")[0]
        cm = re.fullmatch(r"Chapter (\d{1,3}[a-z]{0,2})", _inline(a))
        if not cm or not re.fullmatch(rf"chap_0*{cm[1]}\.htm", a.get("href") or ""):
            raise _odd(f"title {title}", url, r.status_code)
        sp = td.xpath("./span[@class='toc_rng_secs']")
        rm = _RANGE.fullmatch(_inline(sp[0])) if sp else None
        nm = td.xpath("following-sibling::td[1]/a")
        a0 = a1 = ""
        if rm:
            a0, a1 = rm[1], rm[2] or rm[1]
            if a0.split("-")[0] != title or a1.split("-")[0] != title or _key(a0) > _key(a1):
                raise _odd(f"title {title}", url, r.status_code)
        chapters.append((cm[1], _inline(nm[0]) if nm else "", a0, a1, _inline(sp[0]) if sp else "", a.get("href")))
    if not chapters:
        raise _odd(f"title {title}", url, r.status_code)
    _CACHE[url] = (time.monotonic(), chapters)
    return url, chapters, row[4], meta


# --------------------------------------------------------------------------- a chapter page
def _parse_chapter(r, ch: str, url: str):
    """(chapter name, [entry], supplement note); an entry is a dict with kind sec/range/pair, num (sec) or a/b (range; pair = the two sections "Secs. a and b" names),
    head (the site's heading text), body (list of paragraphs)."""
    what = f"chapter {ch}"
    doc = _doc(r, what, url)
    h = doc.xpath("//h2[@class='chap-no']")
    m = re.match(r"CHAPTER\s+(\d{1,3}[a-z]{0,2})\b", _inline(h[0]), re.I) if h else None
    if not m or m[1].lower().lstrip("0") != ch.lstrip("0"):
        raise _odd(what, url, r.status_code)
    nm = doc.xpath("//h2[@class='chap-name']")
    name = _inline(nm[0]) if nm else ""
    toc = []
    for p in doc.xpath("//p[@class='toc_catchln']"):
        a = p.xpath("./a[@href]")
        hm = re.fullmatch(r"#(secs?_[0-9a-z_-]+)", a[0].get("href")) if a else None
        if not hm:
            raise _odd(what, url, r.status_code)
        toc.append(hm[1])
    entries: list[dict] = []
    cur = None
    tail = False
    part = False
    for el in doc.iter("p", "table", "h3"):
        if el.xpath("ancestor::table"):
            continue
        if el.tag == "h3":                    # a part heading between two sections, then the part's own notes
            if (el.get("class") or "") not in ("part-no", "part-name") or cur is not None:
                raise _odd(what, url, r.status_code)
            part = True
            continue
        if el.tag == "table":
            if cur is None:
                continue
            if (el.get("class") or "") == "nav_tbl":
                cur = None
                continue
            if tail:
                raise _odd(what, url, r.status_code)
            rows = [" ".join(x for x in (_inline(td) for td in tr.xpath("./td|./th")) if x and x != "}")
                    for tr in el.xpath(".//tr")]
            cur["body"] += [x for x in rows if x]
            continue
        cls = (el.get("class") or "").split()
        sp = el.xpath("./span[@class='catchln']")
        if "toc_catchln" in cls or not sp and cur is None and not entries:
            continue                          # the contents list, and the notes before the first section
        if not sp and cur is None and part and cls and set(cls) <= {"front-note", "front-note-first"}:
            continue                          # notes on the part, not on a section
        if not sp and cur is None:
            raise _odd(what, url, r.status_code)
        if sp:
            if el.xpath(".//span[@class='catchln']") != sp or cls:
                raise _odd(what, url, r.status_code)
            part = False
            head, full = _inline(sp[0]), _inline(el)
            if not full.startswith(head):
                raise _odd(what, url, r.status_code)
            ident = sp[0].get("id") or ""
            sm = re.fullmatch(rf"sec_({_NUM})", ident)
            rm = re.fullmatch(rf"secs_({_NUM})_to_({_NUM})", ident)
            am = re.fullmatch(rf"secs_({_NUM})_and_({_NUM})", ident)
            first = full[len(head):].strip()
            if sm:
                if not re.match(rf"Sec\. {re.escape(sm[1])}\.", head):
                    raise _odd(what, url, r.status_code)
                cur = {"kind": "sec", "num": sm[1], "id": ident, "head": head, "body": [first] if first else []}
            elif rm:
                if not re.match(rf"Secs\. {re.escape(rm[1])} to {re.escape(rm[2])}\.", head):
                    raise _odd(what, url, r.status_code)
                cur = {"kind": "range", "a": rm[1], "b": rm[2], "id": ident, "head": head,
                       "body": [first] if first else []}
            elif am:
                if _key(am[1]) >= _key(am[2]) or not re.match(
                        rf"Secs\. {re.escape(am[1])} and {re.escape(am[2])}\.", head):
                    raise _odd(what, url, r.status_code)
                cur = {"kind": "pair", "a": am[1], "b": am[2], "id": ident, "head": head,
                       "body": [first] if first else []}
            else:
                raise _odd(what, url, r.status_code)
            entries.append(cur)
            tail = False
            continue
        if set(cls) & _TAIL:
            t = _inline(el)
            if len(cls) != 1 or (cls[0].startswith("source") and not (t.startswith("(") and t.endswith(")"))) or (
                    cls[0].startswith("history") and not t.startswith("History:")):
                raise _odd(what, url, r.status_code)
            tail = True
            continue
        if cls and not set(cls) <= _BODY or tail:
            raise _odd(what, url, r.status_code)
        t = _inline(el)
        if t:
            cur["body"].append(t)
    if not entries or [e["id"] for e in entries] != toc:
        raise _odd(what, url, r.status_code)
    return name, entries, _supplement(doc)


def _chapter_file(ch: str) -> str:
    """The file of chapter ch: the name a kept title page links when one lists the chapter, else the digits padded
    to three (the site names chap_014.htm, chap_054.htm, chap_925.htm; seen on saved pages) and the letters kept.
    UNVERIFIED: a chapter below 100 with letters (14a -> chap_014a.htm); no such name was seen on any saved page."""
    m = re.fullmatch(r"(\d+)([a-z]*)", ch)
    key = (str(int(m[1])) + m[2]) if m else ch
    for url, (ts, val) in list(_CACHE.items()):
        if "/title_" in url and time.monotonic() - ts < _TTL:
            for c in val:
                if c[0] == key and c[5]:
                    return c[5]
    return f"chap_{m[1].zfill(3)}{m[2]}.htm" if m else f"chap_{ch}.htm"


async def _chapter_page(ch: str, fname: str = ""):
    url = f"{BASE}/{fname or _chapter_file(ch)}"
    hit = _CHAPTERS.get(url)
    if hit and time.monotonic() - hit[0] < _TTL:
        return url, hit[1]
    r = await _get(url, f"chapter {ch}")
    data = _parse_chapter(r, ch, url)
    _http.lru_put(_CHAPTERS, url, (time.monotonic(), data), 4)
    return url, data


def _note(supplement: str = "", revised: str = "", extra: str = "") -> str:
    own = []
    if revised:
        own.append(f"The site's list of titles reads \"{revised}\".")
    own.append(f"The site's own note reads: \"{supplement}\"" if supplement else
               "The page carried no supplement note this adapter could find.")
    return (extra + " " if extra else "") + " ".join(own) + " " + NOTE


# --------------------------------------------------------------------------- provision
async def get_legislation_provision(id: str, provision: str) -> Provision:
    kind, ident = _law(id)
    num = _section(provision)
    title = num.split("-")[0]
    revised = ""
    tname = ""
    if kind == "title":
        if title != ident:
            raise BadRequest(f"Section {num} is in title {title}, not title {ident}. Use id {title} for it, or a "
                             f"section of title {ident}.")
        _, chapters, tname, meta = await _title_page(title)
        revised = meta["revised"]
        hits = [c for c in chapters if c[2] and _key(c[2]) <= _key(num) <= _key(c[3])]
        if len(hits) > 1:
            raise SourceError(f"The site's title {title} page lists section {num} in more than one chapter "
                              f"({', '.join(c[0] for c in hits)}); nothing is returned. Open {BASE}/title_{title}.htm", 200)
        if not hits:
            if any(not c[2] for c in chapters):
                raise SourceError(f"Section {num} is in no chapter range on the site's title {title} page, and a "
                                  f"chapter there has no section range this adapter can read, so it cannot say "
                                  f"whether the section exists; nothing is returned.", 200)
            raise NotFound(f"Section {num} is in no chapter of title {title} as the site's page for the title "
                           f"shows it (the chapters run {chapters[0][4]} ... {chapters[-1][4]}). Use "
                           f"get_legislation_toc with id {title} for the list.")
        ch, fname = hits[0][0], hits[0][5]
    else:
        ch, fname = ident, ""
    url, (chname, entries, supplement) = await _chapter_page(ch, fname)
    found = [e for e in entries if e["kind"] == "sec" and e["num"] == num]
    if len(found) > 1:
        raise SourceError(f"Chapter {ch} shows section {num} more than once; nothing is returned. Open {url}", 200)
    if not found:
        rng = next((e for e in entries if e["kind"] == "range" and _key(e["a"]) <= _key(num) <= _key(e["b"])), None)
        if rng:
            raise NotFound(f"Section {num} is not a section: the site shows it inside \"{rng['head']} "
                           f"{' '.join(rng['body'])}\" (chapter {ch}).")
        pr = next((e for e in entries if e["kind"] == "pair" and num in (e["a"], e["b"])), None)
        if pr:
            raise NotFound(f"Section {num} is not a section: the site shows it inside \"{pr['head']} "
                           f"{' '.join(pr['body'])}\" (chapter {ch}).")
        raise NotFound(f"Section {num} is not in chapter {ch} of the Connecticut General Statutes as the site shows "
                       f"it. Use get_legislation_toc with id \"chapter {ch}\" for the list of its sections.")
    e = found[0]
    how = ""
    sub = re.search(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}\s*$", provision)
    if sub:
        how = f"The whole section {num} is returned; the subsection asked for, {sub[0].strip()}, was not isolated."
    text = f"**{e['head']}**" + "".join("\n\n" + p for p in e["body"])
    law = f"{title}" if kind == "title" else f"chapter {ch}"
    ltitle = (f"Connecticut General Statutes, Title {title}" + (f" - {tname}" if tname else "") if kind == "title"
              else "Connecticut General Statutes") + f", Chapter {ch}" + (f" - {chname}" if chname else "")
    return Provision(law_id=law, law_title=ltitle, provision=num, text=text, url=f"{url}#{e['id']}", as_of="",
                     note=_note(supplement, revised, how))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    kind, ident = _law(id)
    if kind == "title":
        url, chapters, tname, meta = await _title_page(ident)
        return Toc(id=ident, title=f"Connecticut General Statutes, Title {ident}" + (f" - {tname}" if tname else ""),
                   url=url,
                   entries=[TocEntry(f"Chapter {c} {n}" + (f" ({rt})" if rt else ""), 0, "")
                            for c, n, _, _, rt, _ in chapters],
                   note=_note(meta["supplement"], meta["revised"], "Chapters of the title as the site lists them; "
                              "use \"chapter 952\" (the number shown) as the law id to list its sections."))
    url, (chname, entries, supplement) = await _chapter_page(ident)
    out = []
    for e in entries:
        if e["kind"] == "sec":
            bare = re.fullmatch(r"Sec\. [0-9a-z-]+\.", e["head"]) and e["body"]
            out.append(TocEntry(e["head"] + (f" {e['body'][0]}" if bare else ""), 0, e["num"]))
        else:
            out.append(TocEntry(f"{e['head']} {' '.join(e['body'])}".strip(), 0, ""))
    return Toc(id=f"chapter {ident}", title=f"Connecticut General Statutes, Chapter {ident}" +
               (f" - {chname}" if chname else ""), url=url, entries=out, note=_note(supplement))
