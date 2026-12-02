"""Code of Virginia, live from the Virginia General Assembly's Virginia Law site (law.lis.virginia.gov).

Checked 2026-12-01. Evidence is in the saved logs: va-check.txt (11 requests: robots.txt, then 10 API and
page requests, each with the status shown) and the saved raw answers (sec-30-*.json and toc30-*.json: 9
section answers and 2 chapter lists, 10 of them JSON and one a redirect page); nothing else is claimed here.
  * robots.txt (https://law.lis.virginia.gov/robots.txt): "User-agent: *  Crawl-delay: 10", and
    "User-agent: GPTBot  Disallow: /". Nothing else. We are not GPTBot; the 10 s delay is kept.
  * Terms: the developers page (/developers/) says "the following RESTful web services are available in
    both JSON and XML" and links /jsonapi/ (the operation list). It and the operation pages state no terms of
    use and no limit on automated reading. The footer reads "Copyright Commonwealth of Virginia. All rights
    reserved." The Virginia Code Commission FAQ says the Code of Virginia is not copyrighted material while
    the print volumes contain copyrighted annotations and case histories, which the online Code leaves out.
    Section 30-147 says all parts of any code published by the Commission become the exclusive property of
    the Commonwealth "to be used only as the Commission may direct". Section 30-34.10:3 says no person
    "shall receive access from the legislative electronic information system for resale without first
    applying to the Director". So the licence is not stated: licence text says so, commercial_use is None.
  * Keyless JSON API, all GET, base https://law.lis.virginia.gov/api/ (the /jsonapi/ page lists these names):
      CoVTitlesGetListOfJson                       list of titles (not used here: no saved answer for it,
                                                   apilist.json is empty; the names rest on /jsonapi/ only)
      CoVChaptersGetListOfJson/{title}             chapters of a title (va-check.txt: 200 for title 1)
      CoVSectionsGetListOfJson/{title}/{chapter}   sections of a chapter (va-check.txt: 200 for 1/2.1)
      CoVSectionsGetSectionDetailsJson/{section}   one section, text in "Body" (va-check.txt: 200 for 1-200,
                                                   18.2-308.2%3A1, 2.2-3700, 8.01-229, 1-240)
  * Two checks, two behaviours. The earlier check (va-check.txt) got 200 on paths WITHOUT a trailing slash for
    sections, one chapter list and one sections list, and one redirect for section 30-149 without a slash
    (sec-30-149.json holds "Document Moved" pointing at the slash form). The later check (2026-12-01,
    va-paths.txt, 8 requests) got 301 "Document Moved" to the same URL plus a trailing slash for every path
    without one (sections 1-200, 1-9999 and 30-149, chapter list 99999, sections list 1/9999.9). So the site's
    behaviour changed or varies between the two checks. The slash form is what this module uses for every API
    path. Slash forms answered 200 JSON in va-paths.txt for three section requests: 1-200 (a section), 1-9999
    (200 with {"TitleNumber":null,"TitleName":null,"ChapterList":[]}, handled here as NotFound) and 30-149 (a
    section).
  * Verified in the third check (2026-12-01, va-live-check.txt, 6 requests through this module, all 200): the
    slash forms of the chapter list (CoVChaptersGetListOfJson/{title}/) and the sections list
    (CoVSectionsGetListOfJson/{title}/{chapter}/) answer 200. A missing chapter (1/999) answers 200 with null
    fields, and a missing title (999) answers 200 with an empty ChapterList; both are handled here as NotFound.
    The text of section 1-200 matched the raw body, and the table of contents of 1/2.1 had 65 entries, with
    articles 1 and 2 matched by the article pattern.
  * Still unverified: the subpart number forms (subparts were not exercised); the 301 behaviour for paths
    without a trailing slash, which is as seen in va-paths.txt only; and the title list endpoint, which this
    module does not use. This module treats an empty list, a 404 and a mismatched title or chapter number as
    NotFound or SourceError, and never returns text for them. A redirect is a SourceError (not NotFound).
  * A section answer carries the section's own number, title and chapter, which are compared with what was
    asked before anything is returned.
  * Search: no search operation is documented or keyless, so search_legislation is left out. Full text of a
    whole chapter would need one request per section (10 s each), so get_legislation_text is left out too.
  * The site shows the current Code only, with no edition date: as_of stays empty.
  * Redirects: a redirect from the API is never followed (follow_redirects is off), to another host or to the
    same one: it is reported as a failure with no second request, and the message carries no part of the
    Location header. This module never requests a web page, only the API.

Ids: "<title>/<chapter>", for example "1/2.1" (Title 1, Chapter 2.1) or "2.2/37"; the Table of Contents also
takes a bare title such as "2.2" and lists its chapters. A provision is a section number: "1-200", "2.2-3700",
"8.01-229", "18.2-308.2:1" (a leading section sign is accepted).
"""
from __future__ import annotations

import re
from urllib.parse import quote

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "law.lis.virginia.gov"
MIN_INTERVAL = {HOST: 10.0}
API = f"https://{HOST}/api"
MAX_BYTES = 5 * 2**20

SOURCE = Source(
    "Virginia Law, Code of Virginia (Virginia General Assembly, Division of Legislative Automated Systems)",
    f"https://{HOST}/vacode", covers=("legislation",),
    licence="Not stated. The Virginia Code Commission FAQ says the Code of Virginia is not copyrighted material, "
            "while the print volumes contain copyrighted annotations and case histories (the online Code leaves "
            "these out). Section 30-147 of the Code says all parts of any code the Commission publishes remain "
            "the exclusive property of the Commonwealth to be used only as the Commission may direct. Section "
            "30-34.10:3 says no person may receive access from the legislative electronic information system for "
            "resale without first applying to the Director of the Division of Legislative Automated Systems. The "
            "API pages state no terms of use; the footer reads Copyright Commonwealth of Virginia, All rights "
            "reserved. Separately, the LIS API Terms of Service (seen when registering for an LIS API key) say "
            "\"The Services are offered for your personal and non-commercial use only\" (section 2); they apply to "
            "APIs that link or refer to the Terms, and the keyless law.lis.virginia.gov API pages carry no link to "
            "those Terms",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="documented: robots.txt Crawl-delay 10 (seconds between requests), kept here; robots.txt "
               "disallows GPTBot only; no 429 seen in the 2026-12-01 checks (25 requests in all)",
    terms_url=f"https://{HOST}/developers/", official=True)

_TITLE = r"[0-9]{1,3}(?:\.[0-9]{1,2})?[A-Z]?"
_CHAPTER = r"[0-9]{1,3}(?:\.[0-9]{1,2})?[A-Z]?"
_TITLE_RE = re.compile(_TITLE)
_ID_RE = re.compile(rf"({_TITLE})/({_CHAPTER})")
_SECTION_RE = re.compile(rf"({_TITLE})-([0-9]{{1,5}}(?:[.:][0-9]{{1,3}}[A-Z]?){{0,3}}[A-Z]?)")


def _ascii(s: str, what: str) -> str:
    # str.upper() turns some non-ASCII letters into ASCII ones (dotless i, long s, Kelvin sign), so refuse
    # anything outside ASCII before upper-casing or matching.
    if not str(s or "").isascii():
        raise BadRequest(f"A Code of Virginia {what} uses plain ASCII characters only; got {s!r}.")
    return s or ""


def _site(v, pattern: re.Pattern | None = None) -> str | None:
    # Text from the site is checked like user input before it reaches a label, an id or a URL: ASCII first
    # (so upper() cannot turn dotless i, long s or the Kelvin sign into ASCII), then the same pattern.
    s = "" if v is None else str(v)
    if not s.isascii():
        return None
    s = s.upper()
    if pattern is not None and not pattern.fullmatch(s):
        return None
    return s


_NUM_RE = re.compile(_CHAPTER)
_UNIT_RE = re.compile(r"[0-9]{1,3}(?:\.[0-9]{1,3})?[A-Z]{0,2}")  # article and subpart numbers


def _unit(kind: str, raw, name) -> str | None:
    """Heading line for an article or subpart. A number that is not recognised is not dropped: a short plain
    ASCII label is kept, anything else becomes a generic line (the site's text never reaches a label unchecked)."""
    num = "" if raw is None else str(raw)
    if not num and not name:
        return None
    n = _site(num, _UNIT_RE) if num else ""
    if n is not None:
        return f"{kind} {n}. {_http.clean(name)}".strip()
    c = _http.clean(num)
    if c.isascii() and len(c) <= 12 and re.fullmatch(r"[A-Za-z0-9 .\-]+", c):
        return f"{kind} {c}. {_http.clean(name)}".strip()
    return "Unrecognised unit"


def _split_id(id_: str) -> tuple[str, str]:
    s = _ascii(id_, "id").strip().upper()
    m = _ID_RE.fullmatch(s)
    if m:
        return m[1], m[2]
    if _TITLE_RE.fullmatch(s):
        return s, ""
    raise BadRequest("A Code of Virginia id is a title and chapter such as 1/2.1 or 2.2/37 "
                     f"(the table of contents also takes a title alone, such as 2.2); got {id_!r}.")


def _section(label: str) -> tuple[str, str]:
    # the section sign is the only non-ASCII character a label may carry, and only as a leading prefix
    _ascii(re.sub(r"^\s*§+", "", label or ""), "provision")
    s = _http.clean(label)
    s = re.sub(r"(?i)^(section|sec\.?|§+)\s*", "", s).strip().upper()
    m = _SECTION_RE.fullmatch(s)
    if not m:
        raise BadRequest("A Code of Virginia provision is a section number such as 1-200, 2.2-3700 or "
                         f"18.2-308.2:1; got {label!r}.")
    return m[1], s


async def _json(path: str, what: str):
    url = f"{API}/{path}/"  # the site redirects the form without a trailing slash (see the module note)
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Virginia Law site could not be reached for {what} ({type(e).__name__}); "
                          "try again shortly", "network") from None
    if 300 <= r.status_code < 400:
        # never followed, to another host or the same one: the API paths are requested as documented
        raise SourceError(f"The Virginia Law site answered {what} with a redirect (HTTP {r.status_code}), which is "
                          f"not followed; open https://{HOST}/vacode", r.status_code)
    if r.status_code == 404:
        raise NotFound(f"{what}: not found on the Virginia Law site")
    if r.status_code != 200:
        raise SourceError(f"The Virginia Law site failed for {what} (HTTP {r.status_code})", r.status_code)
    try:
        return r.json()
    except Exception:
        raise SourceError(f"The Virginia Law site answered {what} with something that is not JSON; "
                          f"open https://{HOST}/vacode", r.status_code) from None


def _page_url(title: str, chapter: str, section: str) -> str:
    return f"https://{HOST}/vacode/title{title}/chapter{chapter}/section{section}/"


_NOTE = ("The Code of Virginia as the site shows it now; it gives no edition date. "
         "Check the page at the link, it is the official text.")


async def get_legislation_provision(id: str, provision: str) -> Provision:
    title, chapter = _split_id(id)
    sec_title, sec = _section(provision)
    if sec_title != title:
        raise BadRequest(f"Section {sec} is in Title {sec_title}, not Title {title}. Use an id that starts "
                         f"with {sec_title}/ for it.")
    what = f"section {sec}"
    d = await _json(f"CoVSectionsGetSectionDetailsJson/{quote(sec, safe='')}", what)
    rows = d.get("ChapterList") if isinstance(d, dict) else None
    if isinstance(d, dict) and not rows and not d.get("TitleNumber"):
        # 200 with null or empty fields: nothing was found (what the live site answers for a section that does
        # not exist is unverified; see the module note)
        raise NotFound(f"Code of Virginia section {sec} does not exist on the Virginia Law site "
                       f"(it returned nothing). Check https://{HOST}/vacode")
    if not isinstance(rows, list):
        raise SourceError(f"The Virginia Law site answered {what} in a layout this adapter does not know; "
                          f"open https://{HOST}/vacode/{quote(sec, safe='')}/", 200)
    if not rows:
        raise NotFound(f"Code of Virginia section {sec} does not exist on the Virginia Law site "
                       f"(it returned nothing). Check https://{HOST}/vacode")
    got = [r for r in rows if isinstance(r, dict) and _site(r.get("SectionNumber", "")) == sec]
    if len(got) != 1 or len(rows) != 1 or _site(d.get("TitleNumber", "")) != title:
        shown = ", ".join(str(r.get("SectionNumber") or "?") for r in rows if isinstance(r, dict))
        raise SourceError(f"The Virginia Law site's answer for section {sec} showed {shown or 'nothing usable'} "
                          f"(Title {d.get('TitleNumber')}) instead; nothing is returned. "
                          f"Open https://{HOST}/vacode/{quote(sec, safe='')}/", 200)
    row = got[0]
    ch = _site(row.get("ChapterNum"), _NUM_RE)
    if ch is None:
        raise SourceError(f"The Virginia Law site's answer for section {sec} carried a chapter number this adapter "
                          f"does not accept; nothing is returned. Open https://{HOST}/vacode/{quote(sec, safe='')}/", 200)
    if chapter and ch != chapter:
        raise BadRequest(f"Section {sec} is in Chapter {ch} of Title {title}, not Chapter {chapter}. "
                         f"Use id {title}/{ch} for it.")
    body = _http.html_to_md(row.get("Body") or "")
    if not body.strip():
        raise SourceError(f"The Virginia Law site returned no text for section {sec}; "
                          f"open https://{HOST}/vacode/{quote(sec, safe='')}/", 200)
    name = _http.clean(row.get("SectionTitle"))
    heading = f"**§ {sec}. {name}**" if name else f"**§ {sec}**"
    return Provision(law_id=f"{title}/{ch}", law_title=f"Code of Virginia, Title {title} {_http.clean(d.get('TitleName'))}, "
                     f"Chapter {ch} {_http.clean(row.get('ChapterName'))}",
                     provision=sec, text=f"{heading}\n\n{body}", url=_page_url(title, ch, sec), as_of="", note=_NOTE)


async def get_legislation_toc(id: str) -> Toc:
    title, chapter = _split_id(id)
    if not chapter:
        d = await _json(f"CoVChaptersGetListOfJson/{quote(title, safe='')}", f"title {title}")
        chs = d.get("ChapterList") if isinstance(d, dict) else None
        if not isinstance(chs, list):
            raise SourceError("The Virginia Law site answered in a layout this adapter does not know; "
                              f"open https://{HOST}/vacode", 200)
        if not chs or _site(d.get("TitleNumber", "")) != title:
            raise NotFound(f"Code of Virginia title {title} does not exist on the Virginia Law site. "
                           f"Check https://{HOST}/vacode")
        entries = []
        for c in chs:
            cn = _site(c.get("ChapterNum"), _NUM_RE) if isinstance(c, dict) else None
            if cn:
                entries.append(TocEntry(f"Chapter {cn}. {_http.clean(c.get('ChapterName'))} [{title}/{cn}]", 0, ""))
        return Toc(id=title, title=f"Code of Virginia, Title {title} {_http.clean(d.get('TitleName'))}",
                   url=f"https://{HOST}/vacode/title{title}/", entries=entries,
                   note="Chapters of the title; the id of each chapter is shown in brackets, use it to list its sections. " + _NOTE)
    d = await _json(f"CoVSectionsGetListOfJson/{quote(title, safe='')}/{quote(chapter, safe='')}",
                    f"chapter {title}/{chapter}")
    arts = d.get("ArticleList") if isinstance(d, dict) else None
    if not isinstance(arts, list):
        raise SourceError("The Virginia Law site answered in a layout this adapter does not know; "
                          f"open https://{HOST}/vacode/title{title}/chapter{chapter}/", 200)
    if not arts:
        raise NotFound(f"Code of Virginia title {title}, chapter {chapter} does not exist on the Virginia Law "
                       f"site. Check https://{HOST}/vacode/title{title}/")
    if _site(d.get("TitleNumber", "")) != title or _site(d.get("ChapterNum", "")) != chapter:
        raise SourceError(f"The Virginia Law site's answer for {title}/{chapter} showed Title "
                          f"{d.get('TitleNumber')} Chapter {d.get('ChapterNum')} instead; nothing is returned.", 200)
    entries: list[TocEntry] = []
    other_title = 0
    for a in arts:
        if not isinstance(a, dict):
            continue
        lvl = 0
        head = _unit("Article", a.get("ArticleNum"), a.get("ArticleName"))
        if head:
            entries.append(TocEntry(head, 0, ""))
            lvl = 1
        for sp in a.get("SubPartList") or []:
            if not isinstance(sp, dict):
                continue
            sub = _unit("Subpart", sp.get("SubPartNum"), sp.get("SubPartName"))
            if sub:
                entries.append(TocEntry(sub, lvl, ""))
            for s in sp.get("SectionList") or []:
                if not isinstance(s, dict):
                    continue
                n = str(s.get("SectionNumber") or "")
                m = _SECTION_RE.fullmatch(n.upper()) if n.isascii() else None
                if not m:
                    continue
                if m[1] != title:
                    other_title += 1
                    continue
                entries.append(TocEntry(f"§ {n}. {_http.clean(s.get('SectionTitle'))}", lvl + (1 if sub else 0), n))
    note = _NOTE
    if other_title:
        note = (f"{other_title} entries were left out because their number does not belong to this title. " + _NOTE)
    return Toc(id=f"{title}/{chapter}",
               title=f"Code of Virginia, Title {title} {_http.clean(d.get('TitleName'))}, "
                     f"Chapter {chapter} {_http.clean(d.get('ChapterName'))}",
               url=f"https://{HOST}/vacode/title{title}/chapter{chapter}/", entries=entries, note=note)
