"""Wyoming Statutes, live from the Legislative Service Office's own site (wyoleg.gov), one title PDF per request.

Checked 2026-12-02 (14 requests to wyoleg.gov, as counted in the request log; the saved pages and PDFs are the only evidence used here):
  * robots.txt (https://wyoleg.gov/robots.txt) answers HTTP 404 with an empty body: no rules, no Crawl-delay. The title PDFs
    are plain files that the site's own statutes download page links (not an API), so the project default spacing applies.
  * Terms: the site is an Angular single page app whose footer links "/Legislature/disclaimer"; the text sits in the script
    chunk https://wyoleg.gov/chunk-DRQC1Wyr.js (the rendered page was not looked at). It says: "Information on the Wyoming
    Legislature's website is made available as a public service. The information obtained from this site is not the official
    record, nor intended to replace the official record, of the Wyoming Legislature. The information on this website is subject
    to revision. The Wyoming Legislative Service Office makes no guarantee as to the accuracy, reliability, completeness, or
    timeliness of any information on the website." No copyright notice, terms of use or word on automated access, commercial
    use or AI use was found (the footer's Privacy Policy is a Google Sites page of the Attorney General and was not read), so
    licence, commercial_use and ai_use stay unknown.
  * Shape: https://wyoleg.gov/statutes/compress/title35.pdf is one PDF per title with a text layer (the site's own list links
    "Title01.pdf" to "Title42.pdf", "Title34.1.pdf", "Title97.pdf" and "Title99.pdf"; lower case "titleNN.pdf" answered 200
    too). Sizes: title 1 718 KB, 6 442 KB, 31 1.76 MB, 34 778 KB, 35 2.93 MB (the biggest read; the other titles were not
    sized). A number the site does not list (title43.pdf) answers HTTP 200 text/html, the app shell, not 404: a body that does
    not start with %PDF is therefore never parsed. There is no per-section URL and no search the module can use.
  * Text shape (titles 1, 6 and 35 read): "TITLE 35 - NAME", then "CHAPTER 11 - NAME", "ARTICLE 3 - NAME" lines, and a section
    starts on a line "35-11-318. Catchline." (the catchline can wrap to a second line); the text is hard-wrapped. A repealed
    section reads "1-1-110. Repealed by Laws 1986, ch. 24, § 2.". The same "T-C-S. " shape also appears at the start of
    wrapped body lines that cite another section, and one title (35) repeats a heading several times (35-11-320 five times,
    35-11-318 twice with two catchlines). The file states no edition or date (the PDF metadata has a creation date, 2026-05-08
    for titles 1 and 6, which is not an edition statement), so as_of stays empty.
  * Section boundaries: a line counts as a heading only if its title number is the PDF's own and its chapter number is the
    chapter named by the last CHAPTER line. A number found once is a heading. A number found more than once is accepted only
    if exactly one occurrence lies between its nearest single neighbours in order; otherwise the section is refused (SourceError).
    A section ends at the next heading, CHAPTER or ARTICLE line. If a refused line lies before that, the end is not known and
    the section is refused: a cut-off or merged text is never returned. A line that starts like a heading but follows a
    line that is mid-sentence (it does not end in . ; : ) or a quote, or ends "W.S.") may be a wrapped cross-reference;
    it is not counted as a heading if the number has one other heading in order, and the number is refused if all of its
    lines are of that kind. In the saved titles 1, 6 and 35
    (2,797 distinct numbers) it refuses 35-11-318 and 35-11-320 (repeated headings) and, because their ends cannot be
    told, 35-11-317 and 35-11-319: 4 sections, none in titles 1 and 6.
  * Requests per lookup: 1 (the title PDF, at most 5 MB; bigger is a SourceError). Nothing is kept between calls. Reading a
    2.9 MB title takes several seconds of PDF parsing (run in a thread; a live run of title 35 took 15.7 s with the fetch).
  * Not built: search (the site has none that works without a browser) and get_legislation_text (a whole title is too long).
    Title 34.1 (Uniform Commercial Code) was not fetched, so it is not supported.

Ids: a title "35" (or "01"), or a chapter "35-11". A provision is a section number such as "35-11-318" or "1-1-123.3" (a
leading section sign, "W.S." and "Wyo. Stat." are accepted) and must lie inside the id.
"""
from __future__ import annotations

import asyncio
import bisect
import re
from dataclasses import dataclass

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "wyoleg.gov"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
PDF = f"https://{HOST}/statutes/compress/title{{:02d}}.pdf"
MAX_BYTES = 5 * 2**20
TITLES = range(1, 43)

DISCLAIMER = ("Information on the Wyoming Legislature's website is made available as a public service. The information "
              "obtained from this site is not the official record, nor intended to replace the official record, of the "
              "Wyoming Legislature. The information on this website is subject to revision. The Wyoming Legislative "
              "Service Office makes no guarantee as to the accuracy, reliability, completeness, or timeliness of any "
              "information on the website.")
_PRINT = f"The site says its text is not the official record (its disclaimer: \"{DISCLAIMER}\")."

SOURCE = Source(
    "Wyoming Statutes, title PDFs (Legislative Service Office)", f"https://{HOST}/StateStatutes/StatutesDownload",
    covers=("legislation",),
    licence="Not stated: no terms of use or copyright notice was found on the site. Its disclaimer says the information is "
            "a public service, is not the official record and may be revised.",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt is absent (404), the project default spacing is used, no 429 seen in 14 requests of 2026-12",
    terms_url=f"https://{HOST}/Legislature/disclaimer",
    warning="Title PDFs of the Wyoming Statutes from the Legislative Service Office's site, not the official record by the "
            f"site's own words: \"{DISCLAIMER}\" One title PDF is read per lookup; a section number the PDF text shows "
            "more than once or out of order is refused. This source has no word search.",
    official=False)

_NUM = r"[1-9][0-9]*(?:\.[0-9]+)?"
_ID = re.compile(rf"0?([1-9][0-9]?)(?:-({_NUM}))?")
_SECTION = re.compile(rf"([1-9][0-9]?)-({_NUM})-({_NUM})")
_CHAPTER = re.compile(rf"CHAPTER ({_NUM}) - (\S.*)")
_ARTICLE = re.compile(rf"ARTICLE ({_NUM}) - (\S.*)")
_HEAD = re.compile(rf"([1-9][0-9]?)-({_NUM})-({_NUM})\. (\S.*)")
_GONE = re.compile(r"\b(Repealed|Renumbered|Transferred)\b", re.I)


# --------------------------------------------------------------------------- inputs
def _strip(s: str) -> str:
    s = _http.clean(s)
    s = re.sub(r"(?i)^(wyoming statutes|wyo\.? stat\.?( ann\.?)?|w\.s\.|section|sec\.?|§+)\s*", "", s)
    return re.sub(r"(?i)^(w\.s\.|§+)\s*", "", s).strip()


def _id(id_: str) -> tuple[int, str | None]:
    m = _ID.fullmatch(_strip(id_))
    if not m or int(m[1]) not in TITLES:
        raise BadRequest("A Wyoming Statutes id is a title number from 1 to 42 such as 35 (Title 34.1, the Uniform "
                         f"Commercial Code, is not supported) or a chapter such as 35-11; got {id_!r}.")
    return int(m[1]), m[2]


def _section(label: str) -> tuple[int, str, str]:
    m = _SECTION.fullmatch(_strip(label))
    if not m or int(m[1]) not in TITLES:
        raise BadRequest("A Wyoming Statutes provision is a section number such as 35-11-318 or 1-1-123.3 "
                         f"(title, chapter, section); got {label!r}.")
    return int(m[1]), m[2], m[3]


# --------------------------------------------------------------------------- fetching
def _blocked(url: str, status) -> SourceError:
    return SourceError(f"The Wyoming Legislature's site did not give the title PDF and may have blocked automated access "
                       f"(HTTP {status} or a page that is not a PDF). Nothing was retried and nothing is returned. "
                       f"Open {url} in a browser.", status)


async def _title_text(n: int) -> tuple[str, str]:
    """(text of title n's PDF, its URL). One request, nothing kept."""
    url = PDF.format(n)
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Wyoming Legislature's site could not be reached for title {n} ({type(e).__name__}); "
                          "try again shortly", "network") from None
    if r.status_code in (401, 403):
        raise _blocked(url, r.status_code)
    if r.status_code != 200:
        raise SourceError(f"The Wyoming Legislature's site failed for title {n} (HTTP {r.status_code})", r.status_code)
    if not r.content.startswith(b"%PDF"):
        raise _blocked(url, 200)
    try:
        text = await asyncio.to_thread(_http.pdf_text, r.content)
    except Exception:
        raise SourceError(f"The PDF of Wyoming title {n} could not be read; open {url}", 200) from None
    if not text.strip():
        raise SourceError(f"The PDF of Wyoming title {n} has no text layer; open {url}", 200)
    return text, url


# --------------------------------------------------------------------------- reading the PDF text
@dataclass
class _Head:
    line: int
    num: str            # "35-11-318"
    ch: str
    key: tuple
    ok: bool = False


class _Title:
    """Headings of one title's text, with the refusal rules from the module docstring applied."""

    def __init__(self, text: str, n: int):
        self.lines = text.split("\n")
        self.name = self.lines[0].strip()
        if not self.name.startswith(f"TITLE {n} - "):
            raise SourceError(f"The PDF of Wyoming title {n} does not start with its title line (it reads "
                              f"{self.name[:40]!r}); nothing is returned", 200)
        self.marks: list[tuple[int, str, str, str]] = []        # (line, kind, label, chapter)
        cands: list[_Head] = []
        ch = ""
        for i, ln in enumerate(self.lines):
            if m := _CHAPTER.fullmatch(ln):
                ch = m[1]
                self.marks.append((i, "chapter", ln, ch))
            elif m := _ARTICLE.fullmatch(ln):
                self.marks.append((i, "article", ln, ch))
            elif (m := _HEAD.fullmatch(ln)) and int(m[1]) == n and m[2] == ch:
                key = (tuple(int(x) for x in m[2].split(".")), tuple(int(x) for x in m[3].split(".")))
                cands.append(_Head(i, f"{m[1]}-{m[2]}-{m[3]}", ch, key))
        self.cands = cands
        pool: dict[str, list[_Head]] = {}
        for c in cands:
            if not self._doubtful(c.line):
                pool.setdefault(c.num, []).append(c)
        uniq = [c for c in cands if len(pool.get(c.num, ())) == 1 and pool[c.num][0] is c]
        for c in uniq:
            c.ok = True
        at = [c.line for c in uniq]
        fits: dict[str, list[_Head]] = {}
        for num, occ in pool.items():
            for c in occ if len(occ) > 1 else ():
                j = bisect.bisect_left(at, c.line)
                prev = uniq[j - 1] if j > 0 and uniq[j - 1].ch == c.ch else None
                nxt = uniq[j] if j < len(uniq) and uniq[j].ch == c.ch else None
                if (prev is None or prev.key < c.key) and (nxt is None or c.key < nxt.key):
                    fits.setdefault(num, []).append(c)
        self.refused: set[str] = set()
        for num in {c.num for c in cands}:
            occ = pool.get(num, [])
            if len(occ) > 1:
                if len(fits.get(num, [])) == 1:
                    fits[num][0].ok = True
                else:
                    self.refused.add(num)
            elif not occ:
                self.refused.add(num)       # every occurrence follows a line that is mid-sentence: cannot tell
        self.heads = [c for c in cands if c.ok]
        # lines where a section may start but which cannot be settled (an end there is unknown)
        self.unsettled = sorted(c.line for c in cands if c.num in self.refused)

    def _doubtful(self, line: int) -> bool:
        """True if the line before (blank page-break lines skipped) is mid-sentence, so that a "T-C-S. " line start may be
        a wrapped cross-reference: it does not end a sentence (. ; : ) or a quote), or it ends "W.S.". Lines after a TITLE,
        CHAPTER, ARTICLE, Division, Part or Subchapter line, or after an all-capitals line (a wrapped article name), are fine."""
        j = line - 1
        while j >= 0 and not self.lines[j].strip():
            j -= 1
        if j < 0:
            return False
        p = self.lines[j].rstrip()
        if re.search(r"W\.S\.?$", p):
            return True
        if re.match(r"(TITLE|CHAPTER|ARTICLE|Division|Part|Subchapter) ", p) or p == p.upper():
            return False
        return p[-1] not in '.;:)"'

    def _next_event(self, after: int) -> tuple[int, str]:
        """The first line after `after` that ends a section: (line, kind), kind in head/mark/unsettled/end."""
        best = (len(self.lines), "end")
        for line, kind in ([(h.line, "head") for h in self.heads] + [(m[0], "mark") for m in self.marks]
                           + [(u, "unsettled") for u in self.unsettled]):
            if line > after and line < best[0]:
                best = (line, kind)
        return best

    def heading(self, line: int, limit: int) -> tuple[str, int]:
        """(heading text, PDF lines used): the heading line, joined with up to two following lines while it does not
        yet end with a full stop."""
        used = 1
        while not self.lines[line + used - 1].endswith(".") and used < 3 and line + used < limit:
            used += 1
        if not self.lines[line + used - 1].endswith("."):
            used = 1
        return " ".join(self.lines[line:line + used]), used


def _wrong(num: str, why: str, url: str) -> SourceError:
    return SourceError(f"The PDF text of section {num} cannot be read reliably ({why}); nothing is returned. "
                       f"Open {url} and look for {num}.", 200)


def _note(extra: str = "") -> str:
    return (f"{extra}The file states no edition or date. {_PRINT}").strip()


# --------------------------------------------------------------------------- provision
async def get_legislation_provision(id: str, provision: str) -> Provision:
    n, ch = _id(id)
    tn, c, s = _section(provision)
    num = f"{tn}-{c}-{s}"
    if tn != n or (ch is not None and ch != c):
        raise BadRequest(f"Section {num} is not inside id {id.strip()}. Use the id {tn} (or {tn}-{c}) for it.")
    text, url = await _title_text(n)
    t = _Title(text, n)
    found = [h for h in t.cands if h.num == num]
    if not found:
        raise NotFound(f"Section {num}: no heading with this number in the title {n} PDF of the Wyoming Legislature. It "
                       f"may not exist, may have been renumbered, or may be inside a repealed range. Check {url}")
    if num in t.refused:
        raise _wrong(num, f"the number appears {len(found)} times as a heading in the PDF text and the true one cannot be told", url)
    head = next(h for h in found if h.ok)
    end, kind = t._next_event(head.line)
    if kind == "unsettled":
        raise _wrong(num, "a line after it that may be the next heading cannot be placed", url)
    if kind == "head":
        nxt = next(h for h in t.heads if h.line == end)
        if nxt.ch != head.ch or nxt.key <= head.key:
            raise _wrong(num, f"the next heading, {nxt.num}, is out of order", url)
    top, used = t.heading(head.line, end)
    body = t.lines[head.line + used:end]
    if not top.startswith(f"{num}. "):
        raise _wrong(num, "the heading line is not the one asked for", url)
    gone = bool(_GONE.search(top))
    return Provision(
        law_id=str(n), law_title=f"Wyoming Statutes, {t.name}", provision=num,
        text="\n\n".join([f"**{top}**"] + (["\n".join(body)] if body else [])), url=url, as_of="",
        note=_note("The PDF marks this number as repealed, renumbered or transferred; its own words are shown. "
                   if gone else ""))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    n, ch = _id(id)
    text, url = await _title_text(n)
    t = _Title(text, n)
    if ch is not None and not any(m[1] == "chapter" and m[3] == ch for m in t.marks):
        raise NotFound(f"Chapter {n}-{ch}: no CHAPTER {ch} line in the title {n} PDF of the Wyoming Legislature. Check {url}")
    events = sorted([(m[0], "mark", m) for m in t.marks] + [(h.line, "head", h) for h in t.heads] +
                    [(u, "unsettled", None) for u in t.unsettled], key=lambda e: e[0])
    entries: list[TocEntry] = []
    in_article = False
    for k, (line, kind, obj) in enumerate(events):
        if kind == "unsettled":
            continue
        limit = events[k + 1][0] if k + 1 < len(events) else len(t.lines)
        if kind == "mark":
            _, what, label, mch = obj
            if ch is not None and mch != ch:
                continue
            in_article = what == "article"
            entries.append(TocEntry(label, 1 if what == "article" else 0, ""))
        else:
            if ch is not None and obj.ch != ch:
                continue
            entries.append(TocEntry(t.heading(line, limit)[0], 2 if in_article else 1, obj.num))
    if not any(e.provision for e in entries):
        raise SourceError(f"The PDF of Wyoming title {n} listed no section headings this adapter can place; open {url}", 200)
    left = sorted(r for r in t.refused if ch is None or r.split("-")[1] == ch)
    extra = (f"{len(left)} section number(s) appear more than once or out of place in the PDF text and are left out "
             f"({', '.join(left[:8])}{'...' if len(left) > 8 else ''}); asking for one gives an error. " if left else "")
    what = ("Chapters, articles and sections of the title; read one section with get_legislation_provision. "
            if ch is None else "Sections of the chapter; read one with get_legislation_provision. ")
    ids = str(n) if ch is None else f"{n}-{ch}"
    return Toc(id=ids, title=f"Wyoming Statutes, {t.name}" + ("" if ch is None else f", Chapter {ch}"), url=url,
               entries=entries, note=_note(what + extra))
