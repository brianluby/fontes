"""Kentucky Revised Statutes (KRS), live from the Legislative Research Commission's statute site
(apps.legislature.ky.gov). UNVERIFIED as official, so answered as UNOFFICIAL.

Checked 2026-12-02 (the saved pages and PDFs are the evidence). Everything below is from those pages:
  * robots.txt: https://apps.legislature.ky.gov/robots.txt answers HTTP 404 (no rules, no Crawl-delay).
    https://legislature.ky.gov/robots.txt was requested once and answered HTTP 403 ("The request is blocked."). The
    Disclaimers page of that host answered 403 in an earlier survey. The Policies, Security, Accessibility and Certified
    Versions pages were NOT requested, because that host blocks this client. So the rules of legislature.ky.gov are
    unknown, and this module never requests that host.
  * Terms: every apps page ends with "Copyright [year] Kentucky Legislative Research Commission / All rights Reserved"
    (the year is written by a script) and links Policies, Security, Disclaimer and Accessibility pages on
    legislature.ky.gov/policies-security/. The terms could not be read, so they are unknown: the licence is "Not
    stated", commercial_use and ai_use are None. The maintainer's rule (a government site with no readable terms, one
    section per request) is applied and the copyright line and the unread terms are disclosed on every answer.
  * Official or not: no page read says. The Certified Versions page (legislature.ky.gov/Law/Statutes/Pages/KRSEDS.aspx)
    is on the blocked host and was not requested. So SOURCE.official is False and every answer says the status is
    unverified.
  * Each chapter page says "Chapter titles, centered headings, section catchlines, and explanatory notes are for
    informational purposes only and do not constitute any part of the law. For general laws governing construction of
    statutes, see KRS Chapter 446." plus "Includes enactments through the 2026 Regular Session" and "The KRS database
    was last updated on 12/01/2026".
  * Pages (GET, no key):
      title list     /law/statutes/                    "TITLE ..." then <a class="chapter" href="chapter.aspx?id=N">CHAPTER 507
          CRIMINAL HOMICIDE </a>; a chapter with parts is followed by <ul class="subchapter"> of entries "Subtitle 12.
          Trade Practices and Frauds", "Subchapter 5. ...", "Article 2. ..." with their own chapter.aspx?id=. An entry
          with no href is "(Not yet utilized.)". N is an internal number.
      chapter page   /law/statutes/chapter.aspx?id=N   span#Banner1_lblPageTitle "KRS Chapter 507" (empty on a
          subtitle page), then <a class="statute" href="statute.aspx?id=M">.020  Murder. </a>: the label is the KRS
          number without the chapter ("507.020" is ".020", "304.12-230" is ".12-230"). Repealed sections stay listed
          (".12-015  Repealed, 1986.").
      one section    /law/statutes/statute.aspx?id=M   a PDF (M is an internal number, not the KRS number).
    First line "507.020 Murder.", body lines, then a line "Effective: July 13, 1984" and "History: ...". A repealed
    section is "304.12-015 Repealed, effective July 15, 1986.", "Catchline at repeal: ..." and "History: Repealed ...".
    A missing statute id is HTTP 200 and a redirect to /law/statutes/index.aspx (the title page, HTML), not a 404; this
    module reaches a section only through an id taken from the chapter list, asks for no redirect to be followed, and
    never returns a non-PDF answer as text.
  * The PDF text layer sometimes puts a stray space inside a word ("th is", "rea sonably", "withou t"); the text is not
    repaired and every answer says so.
  * Not seen, so not guessed: a chapter whose sections hide in a Subchapter or an Article (only Subtitle 12 of Chapter 304
    was read), a section range in a list row, a PDF with a running header or a table, how long chapters are listed,
    whether the internal ids stay put (the chapter list is read on every request, so they are never kept), the site's
    search (no search here). Where the chapter has parts this module cannot place a section in, it says so.
"""
from __future__ import annotations

import re
import time
from urllib.parse import urlsplit

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "apps.legislature.ky.gov"
MIN_INTERVAL = {HOST: 3.0}
BASE = f"https://{HOST}/law/statutes"
MAX_BYTES = 5 * 2**20
_TTL = 3600.0

UNOFFICIAL = ("The site does not say whether it is the official edition of the Kentucky Revised Statutes, and the "
              "Legislative Research Commission's Certified Versions page "
              "(https://legislature.ky.gov/Law/Statutes/Pages/KRSEDS.aspx) was not requested (that host blocks this "
              "client), so the status is unverified: treat this as unofficial and check the Commission's certified version for anything that "
              "matters.")
TERMS = ("Every page of the site ends with \"Copyright [year] Kentucky Legislative Research Commission / All rights "
         "Reserved\". The site's terms could not be read: its Policies, Security, Disclaimers and Accessibility "
         "pages are on legislature.ky.gov, a host that blocks this client (its robots.txt answered HTTP 403 and its "
         "Disclaimers page answered 403 in an earlier survey), so the pages beside the Disclaimers page were not "
         "requested (https://legislature.ky.gov/policies-security/Pages/Disclaimers.aspx). No reuse terms are known. "
         "The robots.txt of apps.legislature.ky.gov does not exist (HTTP 404).")
HEADINGS = ("The site says: \"Chapter titles, centered headings, section catchlines, and explanatory notes are for "
            "informational purposes only and do not constitute any part of the law.\"")
PDF_NOTE = ("The text is read from the section's PDF, which can put a stray space inside a word (for example \"th is\" "
            "or \"rea sonably\"), and stray spaces can touch numbers and citations too; it is not repaired, so it is "
            "not byte-exact. Line breaks of the PDF are joined with a space, except that a line ending in a hyphen is "
            "joined without one when the next line starts with a digit or a lowercase letter (so \"304.17A-\" and "
            "\"708\" give 304.17A-708); only the breaks before a numbered or lettered paragraph that follows a "
            "sentence end are kept as paragraph breaks. Check the official PDF before quoting.")

SOURCE = Source(
    "Kentucky Revised Statutes (Legislative Research Commission website, unverified as official)",
    f"{BASE}/", covers=("legislation",), official=False,
    licence="Not stated: every page ends with \"Copyright [year] Kentucky Legislative Research Commission / All rights "
            "Reserved\"; the site's terms could not be read",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; apps.legislature.ky.gov has no robots.txt (404), so no Crawl-delay; spacing here is 3 s; "
               "no 429 seen in the 11 requests of the 2026-12 check",
    terms_url="https://legislature.ky.gov/policies-security/Pages/Disclaimers.aspx",
    warning=UNOFFICIAL + " " + TERMS + " " + HEADINGS + " The PDF text can have stray spaces inside words, so it is "
            "not byte-exact. This source has no word search.")

_CH = r"\d{1,3}[A-Z]?"
_PART = r"\d+[A-Z]?"
_CHAPTER = re.compile(_CH)
_REF = re.compile(rf"({_CH})(?:\s*/\s*({_PART}))?")
_SECTION = re.compile(rf"({_CH})\.({_PART}(?:-{_PART})?)")
_LABEL = re.compile(rf"\.{_PART}(?:-{_PART})?")
_CITE = re.compile(r"(?i)^(?:krs|k\.?r\.?s\.?|ky\.?\s*rev\.?\s*stat\.?(?:\s*ann\.?)?)\s*")
_SUBSEC = re.compile(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$")
_TITLE_CH = re.compile(rf"^CHAPTER\s+({_CH})\s+(.+)$")
_TITLE_PART = re.compile(rf"^(Subtitle|Subchapter|Article)\s+({_PART})\b\.?\s*(.*)$")
_STAT_HREF = re.compile(r"^statute\.aspx\?id=(\d+)$")
_CH_HREF = re.compile(r"^chapter\.aspx\?id=(\d+)$")
_SESSION = re.compile(r"^Includes enactments through the (.+)$")
_RUNDATE = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
_TITLES: list = []        # [(time, parsed title list)]


# --------------------------------------------------------------------------- inputs
def _ref(id_: str) -> tuple[str, str]:
    """(chapter, subtitle or "")."""
    s = _http.clean(id_).upper()
    s = re.sub(r"^(?:KRS\s*)?(?:CHAPTER|CH\.?)?\s*", "", s)
    m = _REF.fullmatch(s)
    if not m:
        raise BadRequest(f"A Kentucky Revised Statutes law id is a chapter number such as 507, 61 or 202A, or a chapter "
                         f"and a subtitle written 304/12 (got {id_!r}).")
    return m[1], m[2] or ""


def _section(label: str) -> tuple[str, str, str]:
    """(chapter, list label such as ".020" or ".12-230", subsection part as typed or "")."""
    s = _http.clean(label)
    s = _CITE.sub("", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip().upper()
    sub = _SUBSEC.search(s)
    if sub:
        s = s[:sub.start()]
    m = _SECTION.fullmatch(s)
    if m:
        return m[1], "." + m[2], sub[0].strip() if sub else ""
    if _CHAPTER.fullmatch(s):
        raise BadRequest(f"'{s}' is a chapter, not a section. A provision is a section number such as {s}.010; for the "
                         f"list of the chapter's sections use get_legislation_toc with the id {s}.")
    raise BadRequest(f"A Kentucky Revised Statutes provision is a section number such as 507.020 or 304.12-230 "
                     f"(got {label!r}). Other shapes were not seen on the site and are not guessed.")


# --------------------------------------------------------------------------- fetching
async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Kentucky Legislative Research Commission's site could not be reached for {what} "
                          f"({type(e).__name__}); try again shortly", "network") from None
    if (r.url.host or "").lower() != HOST:
        raise SourceError(f"The Kentucky site sent {what} to another host; nothing is returned. Open {url}",
                          r.status_code)
    if r.status_code in (301, 302, 303, 307, 308):
        raise SourceError(f"The Kentucky site redirected {what} instead of "
                          f"answering; nothing is returned. Open {url}", r.status_code)
    if r.status_code == 404:
        raise NotFound(f"{what}: the Kentucky site says it could not be found (HTTP 404). Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Kentucky site failed for {what} (HTTP {r.status_code})", r.status_code)
    return r


def _doc(r, what: str, url: str):
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The Kentucky site's page for {what} could not be read (empty or not a web page); "
                          f"open {url}", r.status_code) from None


def _norm(s: str) -> str:
    return " ".join(s.split())


async def _titles() -> dict:
    """{chapter: {"id": str|None, "name": str, "parts": [(kind, number, name, id|None)]}} from the title list (1 h)."""
    if _TITLES and time.monotonic() - _TITLES[0][0] < _TTL:
        return _TITLES[0][1]
    url = f"{BASE}/"
    r = await _get(url, "the list of chapters")
    doc = _doc(r, "the list of chapters", url)
    odd = SourceError(f"The Kentucky site's list of chapters is not in a layout this adapter knows; nothing is "
                      f"returned. Open {url}", r.status_code)
    out: dict = {}
    cur = None
    anchors = doc.xpath("//div[@id='Panel1']//a[@class='chapter' or @class='subchapter']")
    if not anchors:
        raise odd
    for a in anchors:
        text = _norm(_http.text(a))
        href = a.get("href")
        idm = _CH_HREF.match(href) if href else None
        if href and not idm:
            raise odd
        mc = _TITLE_CH.match(text)
        mp = _TITLE_PART.match(text)
        if mc:
            if mc[1] in out:
                raise odd
            cur = out[mc[1]] = {"id": idm[1] if idm else None, "name": mc[2].strip(), "parts": []}
        elif mp:
            if cur is None:
                raise odd
            cur["parts"].append((mp[1], mp[2].upper(), mp[3].strip(), idm[1] if idm else None))
        else:
            cur = None          # "CHAPTERS 50 TO 55 (Not yet utilized.)" and other headings
    if "507" not in out:
        raise odd
    _TITLES[:] = [(time.monotonic(), out)]
    return out


async def _listing(page_id: str, chapter: str, sub: bool, what: str):
    """({label: (statute id, caption)}, as-of ISO date, session text) of a chapter page or a subtitle page."""
    url = f"{BASE}/chapter.aspx?id={page_id}"
    r = await _get(url, what)
    doc = _doc(r, what, url)
    odd = SourceError(f"The Kentucky site's page for {what} is not in a layout this adapter knows; nothing is "
                      f"returned. Open {url}", r.status_code)
    title = _norm("".join(doc.xpath("//span[@id='Banner1_lblPageTitle']//text()")))
    if title != ("" if sub else f"KRS Chapter {chapter}"):
        raise odd
    sess = _SESSION.match(_norm("".join(doc.xpath("//span[@id='Banner1_LastCondificationSession']//text()"))))
    run = _RUNDATE.match(_norm("".join(doc.xpath("//span[@id='Banner1_runDate']//text()"))))
    if not sess or not run or not any("informational purposes only" in _norm(_http.text(a))
                                      for a in doc.xpath("//span[@class='enactment']//a")):
        raise odd
    rows: dict = {}
    for a in doc.xpath("//a[@class='statute']"):
        m = _STAT_HREF.match(a.get("href") or "")
        text = _norm(_http.text(a))
        lab, _, cap = text.partition(" ")
        if not m or not _LABEL.fullmatch(lab) or lab in rows:
            raise odd
        rows[lab] = (m[1], cap.strip())
    if not rows:
        raise odd
    return rows, f"{run[3]}-{run[1]}-{run[2]}", sess[1], url


def _note(extra: str, as_of: str, session: str) -> str:
    return ((extra + " " if extra else "") + f"Read live from apps.legislature.ky.gov; the site says it \"Includes "
            f"enactments through the {session}\" and that the KRS database was last updated on {as_of}. " +
            UNOFFICIAL + " " + TERMS + " " + HEADINGS)


def _part_of(chap: dict, num: str) -> tuple:
    if not chap["parts"]:
        raise NotFound(f"This chapter has no subtitles on the Kentucky site's list, so there is no Subtitle {num}. "
                       f"Use the chapter number alone.")
    hits = [p for p in chap["parts"] if p[0] == "Subtitle" and p[1] == num]
    if not hits:
        raise NotFound(f"The Kentucky site's list shows no Subtitle {num} in this chapter. For the parts that exist "
                       f"use get_legislation_toc with the chapter number alone.")
    if len(hits) != 1:
        raise SourceError(f"The Kentucky site's list shows Subtitle {num} more than once in this chapter; nothing "
                          "is returned.")
    if not hits[0][3]:
        raise NotFound(f"Subtitle {num} of this chapter has no page on the Kentucky site ({hits[0][2]}).")
    return hits[0]


# --------------------------------------------------------------------------- provision
def _paragraphs(lines: list[str]) -> str:
    out: list[str] = []
    for ln in lines:
        if out and re.search(r"[A-Za-z0-9]-$", out[-1]) and re.match(r"[0-9a-z]", ln):
            out[-1] += ln           # "304.17A-" + "708", "twenty-" + "one": no space inside a citation or a word
        elif out and not (re.match(r"^\(\d+[A-Za-z]?\)|^\([a-z]{1,2}\)|^\([A-Z]\)", ln)
                        and re.search(r"[.:;]$|;\s*(?:or|and)$", out[-1])):
            out[-1] += " " + ln
        else:
            out.append(ln)
    return "\n\n".join(out)


_HIST_LINE = re.compile(r"Acts|\bch\.|\bsec\.|\beffective\b|\b(?:1[6-9]|20)\d\d\b")


def _cut(lines: list[str]) -> int:
    """Index where the closing "Effective:" / "History:" block starts. It is the LAST such block; an "Effective:" line
    in the middle of the text stays in the text. After the History line only wrapped Acts citations are accepted; any
    other trailing content (a Commission note, a second block) raises, so no text is dropped silently."""
    hist = [i for i, ln in enumerate(lines) if i and ln.startswith("History:")]
    if hist:
        h = hist[-1]
        if any(ln.startswith(("History:", "Effective:")) for ln in lines[h + 1:]) or any(
                ln.startswith("History:") for ln in lines[1:h]):
            raise ValueError("second block")
        if any(ln.startswith("Legislative Research Commission") or not _HIST_LINE.search(ln) for ln in lines[h + 1:]):
            raise ValueError("trailing content")
        return h - 1 if h > 1 and lines[h - 1].startswith("Effective:") else h
    eff = [i for i, ln in enumerate(lines) if i and ln.startswith("Effective:")]
    if not eff or eff[-1] != len(lines) - 1:
        raise ValueError("no closing Effective or History line")
    return eff[-1]


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ch, sub = _ref(id)
    pch, label, subsec = _section(provision)
    if pch != ch:
        raise BadRequest(f"Section {pch}{label} is in chapter {pch}, not chapter {ch}. Use id {pch} for it, or a "
                         f"section of chapter {ch}.")
    num = f"{ch}{label}"
    titles = await _titles()
    chap = titles.get(ch)
    if chap is None:
        raise NotFound(f"Chapter {ch} is not in the Kentucky site's list of chapters. For the list use "
                       f"{BASE}/")
    if not chap["id"]:
        raise NotFound(f"Chapter {ch} ({chap['name']}) has no page on the Kentucky site.")
    hy = re.match(rf"^\.({_PART})-", label)
    if sub:
        page = _part_of(chap, sub)
    elif hy and chap["parts"]:
        if any(p[0] != "Subtitle" for p in chap["parts"]):
            raise SourceError(f"Chapter {ch} has parts other than subtitles; this adapter cannot tell which holds "
                              f"section {num}, so nothing is returned. Open {BASE}/")
        page = _part_of(chap, hy[1])
    else:
        page = None
    page_id, is_sub = (page[3], True) if page else (chap["id"], False)
    what = f"section {num}"
    rows, as_of, session, lurl = await _listing(page_id, ch, is_sub, f"the contents of {'subtitle ' + page[1] + ' of ' if page else ''}chapter {ch}")
    row = rows.get(label)
    if row is None:
        if chap["parts"] and not page:
            raise SourceError(f"Chapter {ch} has subtitles or other parts and section {num} is not on its own page, so it "
                              f"cannot be told whether it exists; nothing is returned. Open {BASE}/")
        if sub:
            raise NotFound(f"Section {num} is not in subtitle {page[1]} of chapter {ch} ({lurl}). That does not say the "
                           f"section does not exist: it may be in another part of the chapter, for example one listed "
                           f"on the chapter-level page; ask with the id {ch} or with another subtitle.")
        raise NotFound(f"Section {num} is not in the Kentucky site's list for "
                       f"{'subtitle ' + page[1] + ' of ' if page else ''}chapter {ch} ({lurl}).")
    url = f"{BASE}/statute.aspx?id={row[0]}"
    r = await _get(url, what)
    odd = SourceError(f"The Kentucky site's PDF for section {num} is not in a layout this adapter knows (or is not a "
                      f"PDF, or has no text layer); nothing is returned. Open {url}", r.status_code)
    if not r.content.startswith(b"%PDF"):
        raise odd
    try:
        lines = [ln for ln in _http.pdf_text(r.content).splitlines() if ln.strip()]
        if not lines or not lines[0].startswith(num + " ") or len(lines[0]) <= len(num) + 1:
            raise ValueError("heading")
        cut = _cut(lines)
        eff = lines[cut] if lines[cut].startswith("Effective:") else ""
        head, body = lines[0], lines[1:cut]
    except Exception:
        raise odd from None
    gone = re.match(rf"^{re.escape(num)} Repealed\b", head) is not None
    how = ""
    if gone:
        how = "The site shows this section as repealed; only the stub it prints is shown. "
    if not eff and not gone:
        how += "The PDF has no \"Effective:\" line. "
    elif eff:
        how += f"The PDF says \"{_norm(eff)}\". "
    how += "The Effective and History lines (the amending Acts) are left out. "
    if subsec:
        how += (f"The whole section {num} is returned; the subsection asked for ({subsec}) was not isolated. ")
    note = _note(how + PDF_NOTE, as_of, session)
    return Provision(law_id=ch, law_title=f"Kentucky Revised Statutes, Chapter {ch} {chap['name']}", provision=num,
                     text=f"**{_norm(head)}**" + ("\n\n" + _paragraphs([_norm(b) for b in body]) if body else ""),
                     url=url, as_of=as_of, note=note)


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    ch, sub = _ref(id)
    titles = await _titles()
    chap = titles.get(ch)
    if chap is None:
        raise NotFound(f"Chapter {ch} is not in the Kentucky site's list of chapters. For the list use {BASE}/")
    if not chap["id"]:
        raise NotFound(f"Chapter {ch} ({chap['name']}) has no page on the Kentucky site.")
    page = _part_of(chap, sub) if sub else None
    rows, as_of, session, url = await _listing(page[3] if page else chap["id"], ch, bool(page),
                                               f"the contents of chapter {ch}")
    entries: list[TocEntry] = []
    if not page:
        for kind, n, name, pid in chap["parts"]:
            entries.append(TocEntry(f"{kind} {n}. {name}" + ("" if pid else " (no page)"), 0, ""))
    for lab, (_, cap) in rows.items():
        entries.append(TocEntry(f"{ch}{lab} {cap}".strip(), 1 if chap["parts"] else 0, f"{ch}{lab}"))
    where = f"Chapter {ch} {chap['name']}" + (f", Subtitle {sub} {page[2]}" if page else "")
    extra = "Repealed sections stay in the list. "
    if chap["parts"] and not page:
        extra += (f"This chapter has parts (listed first, without sections); read the sections of a Subtitle with the id "
                  f"{ch}/<subtitle number>, for example {ch}/{chap['parts'][0][1]}. Parts other than subtitles are not "
                  "handled by this adapter. ")
    return Toc(id=f"{ch}/{sub}" if sub else ch, title=f"Kentucky Revised Statutes, {where}", url=url, entries=entries,
               note=_note(extra + "The captions are the site's section catchlines.", as_of, session))
