"""Vermont Statutes Annotated, live from the General Assembly's "Vermont Statutes Online" (legislature.vermont.gov/statutes).

THIS COPY IS UNOFFICIAL, by the site's own words. Checked 2026-12-03 (12 requests to legislature.vermont.gov, 30 s apart;
the saved pages are the only evidence used here):
  * robots.txt (https://legislature.vermont.gov/robots.txt) gives every agent "Crawl-delay: 30" and disallows only
    /bill/loadBillDetailedStatus/, /bill/loadBillRollCalls/, /bill/loadBillRollCallDetails/ and /bill/loadBillsIntroduced/.
    /statutes/ is not disallowed. The 30 s delay is kept (MIN_INTERVAL below); a lookup by chapter costs 1 request, a
    lookup by title costs 2 (title page, then the section), so it can take about 30 to 60 s.
  * Terms, https://legislature.vermont.gov/home/site-resources/disclaimers ("Disclaimers--Privacy, Security, and Legal
    Notices"): "The website is provided as a public service. Access is subject to the following terms and conditions,
    which you expressly accept by using this site." "Use of the Vermont General Assembly website is at the user's sole
    risk." "The website is not intended to replace any official source. If information on this website may affect your
    legal rights, refer to the relevant official source of the information." "... some of the information on the website
    is provisional and subject to change. The information is provided "as is" with no expressed or implied warranties
    of any kind." The page has no ban on bots, automated access, scraping or AI use and says nothing about commercial
    use or reuse; every page footer says "Copyright 2026 State of Vermont. All rights reserved." So commercial_use is
    left unstated (None) and the copyright notice is quoted in SOURCE.
  * Official status: every /statutes page carries the banner "The Statutes below now include the actions of the 2026
    session of the General Assembly. NOTE: The Vermont Statutes Online is an unofficial copy of the Vermont Statutes
    Annotated that is provided as a convenience." So SOURCE.official is False and every answer repeats the banner.
  * Shapes (ordinary web pages, none an undocumented API):
      /statutes/title/12                  chapters of a title, each with "Contains: §§ 461 - 595"
      /statutes/chapter/12/023            sections of a chapter, grouped under "Subchapter 001: ..."
      /statutes/section/12/023/00512      one section; the number is zero padded to 5 digits, a letter stays lower case
                                          (00555a). The page has h2.statute-title, h3.statute-chapter, a "(Cite as:
                                          12 V.S.A. § 512)" line and one div whose first bold line is "§ 512. Heading".
    The URL needs the chapter. A title id (12) therefore reads the title page first and takes the one chapter whose
    "Contains" range holds the section; if no range holds it the section does not exist (NotFound, 1 request); if more
    than one range holds it (title 9A, whose articles each start at 101) the caller must give the chapter id (9A/002).
  * A MISSING section (12/023/00999): HTTP 200, a page whose title, heading and "(Cite as:  V.S.A. )" are empty and which
    has no section text. That is NotFound. A repealed section (12/023/00595): the normal page whose heading reads
    "§ 595. Repealed.  1971, No. 185 (Adj. Sess.), § 237, eff. March 29, 1972." (shown as the page shows it).
  * Not verified: the 404 or other answer to an unknown title or chapter (such a page that is not the expected shape is a
    SourceError, never a guess); sections of title 9A and other articles numbered like 2-201 (the hyphenated numbers are
    refused, the padding was not read); titles "Appendix" (refused); how long a page may be.
  * Currency: the banner says which session the text includes; there is no per-page date, so as_of stays empty. The
    section's own history (amended ... eff. ...) stays at the end of the text as the page has it.
  * Search: /statutes/search is a form (GET /statutes/SearchForm) with a hidden SecurityID token tied to a session; it
    was not used, so search_legislation is left out. get_legislation_text is left out too (the whole-chapter page was
    read but is not offered).

Ids: a title "12" or a chapter "12/023" (a title with a letter is "9A"; an article of it "9A/002"). A provision is a section
number such as "512" or "555a"; "§ 512", "Section 512", "12 V.S.A. § 512" and "Vt. Stat. Ann. tit. 12, § 512" are
accepted, and a title in the provision must be the id's title.
"""
from __future__ import annotations

import re
import time

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "legislature.vermont.gov"
MIN_INTERVAL = {HOST: 30.0}      # robots.txt: "Crawl-delay: 30" for every agent
BASE = f"https://{HOST}/statutes/"
MAX_BYTES = 2 * 2**20
CACHE_SECONDS = 3600

TERMS_URL = f"https://{HOST}/home/site-resources/disclaimers"
UNOFFICIAL_QUOTE = ("The Vermont Statutes Online is an unofficial copy of the Vermont Statutes Annotated that is "
                    "provided as a convenience.")
TERMS_QUOTE = ("The website is not intended to replace any official source.  If information on this website may affect "
               "your legal rights, refer to the relevant official source of the information.")
COPYRIGHT_QUOTE = "Copyright 2026 State of Vermont. All rights reserved."
NOTE = (f"Unofficial copy: the Vermont General Assembly's site says \"{UNOFFICIAL_QUOTE}\" ({BASE}). Its terms say "
        f"\"{TERMS_QUOTE}\" ({TERMS_URL}).")

SOURCE = Source(
    "Vermont Statutes Online (Vermont General Assembly, Office of Legislative Counsel; unofficial copy)", BASE,
    covers=("legislation",),
    licence=f"Vermont General Assembly website terms ({TERMS_URL}): no limit on automated access or reuse is stated; "
            f"\"{TERMS_QUOTE}\" The site's footer says \"{COPYRIGHT_QUOTE}\"",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="robots.txt Crawl-delay: 30 for all agents; 30 s between requests here; no 429 seen in 12 requests (2026-12)",
    terms_url=TERMS_URL,
    warning=f"{NOTE} \"{COPYRIGHT_QUOTE}\" (page footer). Check the official source before relying on a section.",
    official=False)

_TITLE = re.compile(r"([0-9]{1,2})([A-Za-z]{0,2})")
_CHAP = re.compile(r"([0-9]{1,3})([A-Za-z]{0,2})")
_NUM = r"([0-9]{1,5})([A-Za-z]{0,2})"
_PROV = re.compile(
    rf"(?:(?:([0-9]{{1,2}}[A-Za-z]{{0,2}})\s*V\.?\s*S\.?\s*A\.?|Vt\.?\s*Stat\.?\s*Ann\.?\s*tit\.?\s*([0-9]{{1,2}}[A-Za-z]{{0,2}})\s*,?)\s*)?"
    rf"(?:§+|sections?|sec\.?)?\s*{_NUM}", re.I)
_CITE = re.compile(r"\(Cite as:\s*([0-9]{1,2}[A-Za-z]{0,2}) V\.S\.A\. § ([0-9]+[A-Za-z]*)\)")
_CACHE: dict[str, tuple[float, str]] = {}


# --------------------------------------------------------------------------- inputs
def _tt(t: str) -> str:
    """Title token as the site's URLs write it: 12, 01, 09A."""
    m = _TITLE.fullmatch(t)
    return f"{int(m[1]):02d}{m[2].upper()}"


def _cc(c: str) -> str:
    m = _CHAP.fullmatch(c)
    return f"{int(m[1]):03d}{m[2].upper()}"


def _show(t: str) -> str:
    return t.lstrip("0") or "0"


def _id(id_: str) -> tuple[str, str]:
    """(title token, chapter token or "")."""
    s = (id_ or "").strip()
    parts = s.split("/")
    if len(parts) > 2 or not _TITLE.fullmatch(parts[0]) or (len(parts) == 2 and not _CHAP.fullmatch(parts[1])):
        raise BadRequest("A Vermont statutes id is a title such as 12 or 9A, or a chapter such as 12/023 (the title, a "
                         f"slash, the chapter number as the table of contents shows it); got {id_!r}.")
    return _tt(parts[0]), (_cc(parts[1]) if len(parts) == 2 else "")


def _section(label: str, title: str) -> str:
    m = _PROV.fullmatch(_http.clean(label))
    if not m:
        raise BadRequest("A Vermont statutes provision is a section number such as 512 or 555a (with or without § or "
                         f"\"12 V.S.A.\"); got {label!r}.")
    given = m[1] or m[2]
    if given and _tt(given) != title:
        raise BadRequest(f"Section {m[3]}{m[4].lower()} is cited in title {given.upper()}, but the id is title "
                         f"{_show(title)}.")
    return f"{int(m[3])}{m[4].lower()}"


def _pad(num: str) -> str:
    m = re.fullmatch(r"([0-9]+)([a-z]*)", num)
    return f"{int(m[1]):05d}{m[2]}"


def _key(num: str) -> tuple[int, str]:
    m = re.fullmatch(r"([0-9]+)([a-z]*)", num.lower())
    if not m:
        raise SourceError(f"The Vermont page lists a section number this adapter does not read ({num!r}); nothing is "
                          "returned.", 200)
    return int(m[1]), m[2]


# --------------------------------------------------------------------------- fetching
async def _fetch(url: str, what: str) -> str:
    hit = _CACHE.get(url)
    now = time.monotonic()
    if hit and now - hit[0] < CACHE_SECONDS:
        return hit[1]
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Vermont Statutes Online could not be reached for {what} ({type(e).__name__}); try "
                          "again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: not found on the Vermont Statutes Online (HTTP 404). Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Vermont Statutes Online failed for {what} (HTTP {r.status_code}); nothing is returned. "
                          f"Open {url}", r.status_code)
    if r.text.strip():
        _CACHE[url] = (now, r.text)
    return r.text


def _parse(text: str, what: str, url: str):
    try:
        doc = lhtml.fromstring(text)
        main = doc.xpath("//div[@id='main-content']")
    except Exception:
        raise SourceError(f"The Vermont page for {what} could not be read; nothing is returned. Open {url}", 200) from None
    if len(main) != 1:
        raise SourceError(f"The Vermont page for {what} is not in the shape this adapter reads; nothing is returned. "
                          f"Open {url}", 200)
    return main[0]


def _t(el) -> str:
    return _http.clean(_http.text(el)).replace("\xa0", " ").strip() if el is not None else ""


def _colon(s: str) -> str:
    return re.sub(r"\s*:\s*", ": ", s, count=1)


def _flat(el) -> str:
    return re.sub(r"\s+", " ", el.text_content().replace("\xa0", " ")).strip()


def _note(main, extra: str = "") -> str:
    banner = main.xpath(".//div[contains(@class,'alert')]/p")
    said = _flat(banner[0]).replace("NOTE:", "NOTE:") if banner else ""
    parts = [extra.strip(), NOTE]
    if said:
        parts.append(f"The page's banner reads: \"{said}\"")
    else:
        parts.append("The page carried no banner this time; the notice above is from the site as read on 2026-12-03.")
    return " ".join(p for p in parts if p)


def _heads(main, url: str, what: str):
    """(title token, title name, chapter token or "", chapter name) from h2.statute-title / h3.statute-chapter."""
    h2 = main.xpath(".//h2[contains(@class,'statute-title') or contains(@class,'statute-header')]")
    h3 = main.xpath(".//h3[contains(@class,'statute-chapter')]")
    if len(h2) != 1:
        raise SourceError(f"The Vermont page for {what} has no title heading; nothing is returned. Open {url}", 200)
    m = re.fullmatch(r"Title\s+(\S+?)\s*:\s*(.*)", _flat(h2[0]))
    if not m or not _TITLE.fullmatch(m[1]):
        raise SourceError(f"The Vermont page for {what} has a title heading this adapter does not read "
                          f"({_flat(h2[0])!r}); nothing is returned. Open {url}", 200)
    chap, cname = "", ""
    if h3:
        c = re.fullmatch(r"(?:Chapter|Article)\s+(\S+?)\s*:\s*(.*)", _flat(h3[0]))
        if not c or not _CHAP.fullmatch(c[1]):
            raise SourceError(f"The Vermont page for {what} has a chapter heading this adapter does not read "
                              f"({_flat(h3[0])!r}); nothing is returned. Open {url}", 200)
        chap, cname = _cc(c[1]), c[2]
    return _tt(m[1]), m[2], chap, cname


async def _title_ranges(title: str) -> tuple[str, list[tuple[str, str, str, str, str]]]:
    """(title name, [(chapter token, heading, lo, hi, label)]) from the title page."""
    url = f"{BASE}title/{title}"
    main = _parse(await _fetch(url, f"title {_show(title)}"), f"title {_show(title)}", url)
    t, name, _, _ = _heads(main, url, f"title {_show(title)}")
    if t != title:
        raise SourceError(f"The Vermont page for title {_show(title)} showed title {_show(t)}; nothing is returned. "
                          f"Open {url}", 200)
    out = []
    for li in main.xpath(".//ul[contains(@class,'statutes-list')]/li"):
        a = li.xpath("./a")
        if not a:
            continue
        href = re.fullmatch(r"/statutes/chapter/([0-9]{1,2}[A-Za-z]{0,2})/([0-9]{1,3}[A-Za-z]{0,2})", a[0].get("href", ""))
        rng = re.fullmatch(r".*Contains:\s*§§?\s*([0-9]+[a-z]*)\s*-\s*([0-9]+[a-z]*)\s*", _flat(li), re.I)
        if not href or not rng or _tt(href[1]) != title:
            raise SourceError(f"The Vermont page for title {_show(title)} lists a row this adapter does not read "
                              f"({_flat(li)[:80]!r}); nothing is returned. Open {url}", 200)
        out.append((_cc(href[2]), _flat(a[0]), rng[1].lower(), rng[2].lower(), f"§§ {rng[1]} - {rng[2]}"))
    if not out:
        raise SourceError(f"The Vermont page {url} listed no chapters this adapter knows; open it", 200)
    return name, out


# --------------------------------------------------------------------------- provision
async def get_legislation_provision(id: str, provision: str) -> Provision:
    title, chapter = _id(id)
    num = _section(provision, title)
    what = f"section {num} of title {_show(title)}"
    if not chapter:
        _, rows = await _title_ranges(title)
        k = _key(num)
        hit = [r[0] for r in rows if _key(r[2]) <= k <= _key(r[3])]
        if not hit:
            raise NotFound(f"{what}: no chapter of title {_show(title)} contains section {num} according to "
                           f"{BASE}title/{title}")
        if len(hit) > 1:
            raise BadRequest(f"Section {num} lies in the ranges of several chapters of title {_show(title)} "
                             f"({', '.join(f'{_show(title)}/{c}' for c in hit)}); give the chapter id, for example "
                             f"{_show(title)}/{hit[0]}.")
        chapter = hit[0]
    url = f"{BASE}section/{title}/{chapter}/{_pad(num)}"
    main = _parse(await _fetch(url, what), what, url)
    cite = main.xpath(".//div[contains(@class,'statute-citation')]")
    detail = main.xpath(".//ul[contains(@class,'statutes-detail')]/li")
    if len(cite) != 1:
        raise SourceError(f"The Vermont page for {what} has no citation line; nothing is returned. Open {url}", 200)
    c = _flat(cite[0])
    if not detail and re.fullmatch(r"\(Cite as:\s*V\.S\.A\.\s*\)", c):
        raise NotFound(f"{what}: the Vermont Statutes Online has no such section (its page is empty). Check {url}")
    m = _CITE.fullmatch(c)
    if not m or len(detail) != 1:
        raise SourceError(f"The Vermont page for {what} is not in the shape this adapter reads; nothing is returned. "
                          f"Open {url}", 200)
    if _tt(m[1]) != title or m[2].lower() != num:
        raise SourceError(f"The Vermont page for {what} showed {m[1]} V.S.A. § {m[2]} instead; nothing is returned. "
                          f"Open {url}", 200)
    t, tname, ch, cname = _heads(main, url, what)
    if t != title or (ch and ch != chapter):
        raise SourceError(f"The Vermont page for {what} showed title {_show(t)} chapter {ch} instead; nothing is "
                          f"returned. Open {url}", 200)
    lines = []
    for el in detail[0].xpath("./div/*"):
        s = _flat(el)
        if s:
            lines.append(s)
    if not lines or not re.match(rf"§\s*{re.escape(num)}\.", lines[0], re.I):
        raise SourceError(f"The Vermont page for {what} did not start with its number and heading; nothing is "
                          f"returned. Open {url}", 200)
    text = "\n\n".join([f"**{lines[0]}**", *lines[1:]])
    extra = ("The page's own heading says \"Repealed\" (or Reserved or Renumbered); its words are shown." if re.match(
        rf"§\s*{re.escape(num)}\.\s*(?:\[?(?:repealed|reserved|renumbered)\b)", lines[0], re.I) else "")
    cname_ = f"Chapter {chapter}" + (f": {cname}" if cname else "")
    return Provision(law_id=f"{_show(title)}/{chapter}",
                     law_title=f"Vermont Statutes Annotated, Title {_show(title)}: {tname}, {cname_}",
                     provision=num, text=text, url=url, as_of="", note=_note(main, extra))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    title, chapter = _id(id)
    if not chapter:
        tname, rows = await _title_ranges(title)
        url = f"{BASE}title/{title}"
        entries = [TocEntry(f"{_colon(r[1])} [{_show(title)}/{r[0]}] ({r[4]})", 0, "") for r in rows]
        main = _parse(await _fetch(url, f"title {_show(title)}"), f"title {_show(title)}", url)
        what = "Chapters of the title; the id of each chapter is in brackets, use it to list its sections."
        return Toc(id=_show(title), title=f"Vermont Statutes Annotated, Title {_show(title)}: {tname}", url=url,
                   entries=entries, note=_note(main, what))
    url = f"{BASE}chapter/{title}/{chapter}"
    what_ = f"chapter {_show(title)}/{chapter}"
    main = _parse(await _fetch(url, what_), what_, url)
    t, tname, ch, cname = _heads(main, url, what_)
    if t != title or ch != chapter:
        raise SourceError(f"The Vermont page for {what_} showed title {_show(t)} chapter {ch or 'none'} instead; "
                          f"nothing is returned. Open {url}", 200)
    entries: list[TocEntry] = []
    for li in main.xpath(".//ul[contains(@class,'statutes-list')]/li"):
        a = li.xpath("./a")
        if not a:
            s = li.xpath("./strong")
            if s and _flat(s[0]):
                entries.append(TocEntry(_colon(_flat(s[0])), 0, ""))
                continue
            raise SourceError(f"The Vermont list for {what_} has a row this adapter does not read; nothing is "
                              f"returned. Open {url}", 200)
        label = _flat(a[0])
        m = re.match(r"§\s*([0-9]+[a-z]*)\.", label)
        href = re.fullmatch(r"/statutes/section/([0-9]{2}[A-Z]{0,2})/([0-9]{3}[A-Z]{0,2})/([0-9]{5}[a-z]*)", a[0].get("href", ""))
        if not m or not href or href[1] != title or href[2] != chapter or href[3] != _pad(m[1]):
            raise SourceError(f"The Vermont list for {what_} has a row this adapter does not read ({label[:60]!r}); "
                              f"nothing is returned. Open {url}", 200)
        entries.append(TocEntry(label, 1, m[1]))
    if not any(e.provision for e in entries):
        raise SourceError(f"The Vermont page {url} listed no sections this adapter knows; open it", 200)
    return Toc(id=f"{_show(title)}/{chapter}",
               title=f"Vermont Statutes Annotated, Title {_show(title)}: {tname}, Chapter {chapter}: {cname}", url=url,
               entries=entries, note=_note(main, "Sections of the chapter; read one with get_legislation_provision."))
