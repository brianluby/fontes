"""Pennsylvania Consolidated Statutes (Pa.C.S.), live from the General Assembly's site (www.palegis.us).

Checked 2026-12-01 from the saved logs pa-retry.txt, pa-round3.txt and the raw pages in pa/raw/; nothing else
is claimed here.
  * robots.txt has "Disallow: /cfdocs/" and "Disallow: /legislation/bills/*" (both under a UserWay scanner agent, not under "*")
    and no rule and no Crawl-delay for /statutes/. The 2 second interval is this adapter's own choice.
  * The Legal Notices page (/legal) says the site and all information on it is "an information service only",
    "not intended to replace official versions of the same information" and presented "AS IS without
    warranty". It has no clause on automated access, copying or reuse. The privacy policy (about subscriber and
    SMS privacy and messaging terms) and the site credits (photo credits, and a drone photographer's own "All
    Rights Reserved" line) were read too: neither has a clause on use, copying, reuse or automated access of
    the statute text. No webmaster page was read; the privacy policy only gives a webmaster email address. The
    only copyright mark found is a <meta name="Copyright" content="Copyright 2026"> in the page head. So the
    licence is not stated.
  * A section page (verified for 18 Pa.C.S. 2502, 2702.1 and 42 Pa.C.S. 5524; the same URL shape matches
    the 742 section links of the saved title 18 contents page; three sections were fetched live and compared
    with the page text on 2026-12-01):
      https://www.palegis.us/statutes/consolidated/view-statute?35&iFrame=true&txtType=HTM&ttl=<title>
      &div=0&chpt=<N // 100>&sctn=<N % 100>&subsctn=<decimal part, or 0>
    The page has <title>Section N.D - Title T - NAME</title> (D is 0 for a section without a decimal), a
    hidden <div class="Comment">TcN[.D]s</div> marker, and the text as <p> paragraphs starting "§ N. Heading".
  * A section that does not exist is answered HTTP 200 with a generic page ("could not be found", Error VS-8):
    NotFound. A missing decimal (2502.7) is answered silently with the page of 2502 (title says 2502.0):
    NotFound. Anything else that is not the page asked for is a SourceError, never text.
  * Only numeric sections in chapters 1 to 99 (N from 100 to 9999) are requested. Chapters of 100 or more
    and lettered chapters (62A) are unverified: refused without a request.
  * A title's chapter and section list is a 3.5 to 7.3 MB page, over the 5 MB limit of _http, so no list
    below the titles is offered. No search and no full text.
  * The page's <meta name="revised"> is when the page was produced, not a date the text came into force: it
    is shown as "page revised ..." in the note and as_of stays empty.
Ids: a title number ("18"; "01" works); provision: a section number ("2502", "2702.1", "§ 2502").
"""
from __future__ import annotations

import re
from html.parser import HTMLParser

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "www.palegis.us"
MIN_INTERVAL = {HOST: 2.0}
BASE = f"https://{HOST}/statutes/consolidated"
MAX_BYTES = 5 * 2**20

SOURCE = Source(
    "Pennsylvania Consolidated Statutes (General Assembly of Pennsylvania, Legislative Data Processing Center)",
    BASE, covers=("legislation",),
    licence="Not stated. The Legal Notices page says the site's information is made available as an information "
            "service only, is not intended to replace official versions, and is presented AS IS without warranty; "
            "it has no clause on automated access, copying or reuse. The privacy policy and the site credits "
            "were read too and have no clause on use, copying, reuse or automated access of the statute text; no "
            "webmaster page was read. The only copyright mark found is a <meta name=\"Copyright\" "
            "content=\"Copyright 2026\"> in the page head",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="robots.txt has no rule or Crawl-delay for /statutes/ (it disallows /cfdocs/ and "
               "/legislation/bills/* under a UserWay scanner agent, not under '*'); 2 seconds between requests is this adapter's own choice; no 429 seen in "
               "the 11 requests of the 2026-12 check log",
    terms_url=f"https://{HOST}/legal",
    warning="This is the General Assembly's online text of the Pennsylvania Consolidated Statutes. The site says "
            "it is not intended to replace official versions and is provided AS IS.",
    official=True)

# Titles listed on the contents page https://www.palegis.us/statutes/consolidated (saved 2026-12-01); the
# Constitution (ttl=0) is not a title of the Consolidated Statutes. Titles 19, 21, 41, 55 and 56 are not listed.
TITLES: dict[int, str] = {
    1: "GENERAL PROVISIONS",
    2: "ADMINISTRATIVE LAW AND PROCEDURE",
    3: "AGRICULTURE",
    4: "AMUSEMENTS",
    5: "ATHLETICS AND SPORTS",
    6: "BAILEES AND FACTORS",
    7: "BANKS AND BANKING",
    8: "BOROUGHS AND INCORPORATED TOWNS",
    9: "BURIAL GROUNDS",
    10: "CHARITIES",
    11: "CITIES",
    12: "COMMERCE AND TRADE",
    13: "COMMERCIAL CODE",
    14: "COMMUNITY AFFAIRS",
    15: "CORPORATIONS AND UNINCORPORATED ASSOCIATIONS",
    16: "COUNTIES",
    17: "CREDIT UNIONS",
    18: "CRIMES AND OFFENSES",
    20: "DECEDENTS, ESTATES AND FIDUCIARIES",
    22: "DETECTIVES AND PRIVATE POLICE",
    23: "DOMESTIC RELATIONS",
    24: "EDUCATION",
    25: "ELECTIONS",
    26: "EMINENT DOMAIN",
    27: "ENVIRONMENTAL RESOURCES",
    28: "ESCHEATS",
    29: "FEDERAL RELATIONS",
    30: "FISH",
    31: "FOOD",
    32: "FORESTS, WATERS AND STATE PARKS",
    33: "FRAUDS, STATUTE OF",
    34: "GAME",
    35: "HEALTH AND SAFETY",
    36: "HIGHWAYS AND BRIDGES",
    37: "HISTORICAL AND MUSEUMS",
    38: "HOLIDAYS AND OBSERVANCES",
    39: "INSOLVENCY AND ASSIGNMENTS",
    40: "INSURANCE",
    42: "JUDICIARY AND JUDICIAL PROCEDURE",
    43: "LABOR",
    44: "LAW AND JUSTICE",
    45: "LEGAL NOTICES",
    46: "LEGISLATURE",
    47: "LIQUOR",
    48: "LODGING AND HOUSING",
    49: "MECHANICS' LIENS",
    50: "MENTAL HEALTH",
    51: "MILITARY AFFAIRS",
    52: "MINES AND MINING",
    53: "MUNICIPALITIES GENERALLY",
    54: "NAMES",
    57: "NOTARIES PUBLIC",
    58: "OIL AND GAS",
    59: "PARTNERSHIPS",
    60: "PEDDLERS",
    61: "PRISONS AND PAROLE",
    62: "PROCUREMENT",
    63: "PROFESSIONS AND OCCUPATIONS (STATE LICENSED)",
    64: "PUBLIC AUTHORITIES AND QUASI-PUBLIC CORPORATIONS",
    65: "PUBLIC OFFICERS",
    66: "PUBLIC UTILITIES",
    67: "PUBLIC WELFARE",
    68: "REAL AND PERSONAL PROPERTY",
    69: "SAVINGS ASSOCIATIONS",
    70: "SECURITIES",
    71: "STATE GOVERNMENT",
    72: "TAXATION AND FISCAL AFFAIRS",
    73: "TOWNSHIPS",
    74: "TRANSPORTATION",
    75: "VEHICLES",
    76: "WEIGHTS, MEASURES AND STANDARDS",
    77: "WORKMEN'S COMPENSATION",
    78: "ZONING AND PLANNING",
    79: "SUPPLEMENTARY PROVISIONS",
}

_TITLE_ID = re.compile(r"[0-9]{1,3}")
_SECTION = re.compile(r"([0-9]{1,9})(?:\.([0-9]{1,3}))?")
_TITLE_TAG = re.compile(r"Section ([0-9]+)\.([0-9]+) - Title ([0-9]+) - ([^<]+)")
_MARKER = re.compile(r"([0-9]+)c([0-9]+(?:\.[0-9]+)?)s")
_REVISED = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2} [AP]M")


def _title(id_: str) -> int:
    s = str(id_ or "").strip()
    if not _TITLE_ID.fullmatch(s) or int(s) not in TITLES:
        raise BadRequest("A Pennsylvania Consolidated Statutes id is a title number such as 18 or 42 "
                         f"(titles {', '.join(str(t) for t in TITLES)}); got {id_!r}.")
    return int(s)


def _section(label: str) -> tuple[int, str, str]:
    """(number, decimal part or "0", label) of a section number."""
    s = re.sub(r"(?i)^(?:section|sec\.?|§+)\s*", "", _http.clean(label))
    m = _SECTION.fullmatch(s)
    if not m:
        raise BadRequest("A Pennsylvania section is a number such as 2502 or 2702.1 (a leading § is accepted); "
                         f"got {label!r}.")
    n = int(m[1])
    if not 100 <= n <= 9999:
        raise BadRequest(f"Pennsylvania section {s}: this adapter has verified only numeric sections in chapters "
                         "1 to 99 (the number divided by 100 is the chapter). Chapters of 100 or more, lettered "
                         "chapters such as 62A and sections below 100 are unverified, so no request was made.")
    return n, m[2] or "0", s


class _Page(HTMLParser):
    """Title, revised stamp, hidden markers and the paragraphs of the text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.revised = "", ""
        self.markers: list[str] = []
        self.marker_at: list[int] = []   # how many paragraphs came before each marker
        self.paras: list[str] = []
        self._cur: list[str] | None = None
        self._skip = 0           # inside head, style, script
        self._in_title = False
        self._marker = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("name") or "").lower() == "revised":
            self.revised = a.get("content") or ""
        elif tag == "title":
            self._in_title = True
        elif tag in ("style", "script"):
            self._skip += 1
        elif tag == "div" and "Comment" in (a.get("class") or "").split():
            self._marker = True
            self.markers.append("")
            self.marker_at.append(len(self.paras))
        elif tag == "p":
            self._cur = []
        elif tag == "br" and self._cur is not None:
            self._cur.append(" ")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag in ("style", "script"):
            self._skip = max(0, self._skip - 1)
        elif tag == "div":
            self._marker = False
        elif tag == "p" and self._cur is not None:
            t = _http.clean("".join(self._cur))
            if t:
                self.paras.append(t)
            self._cur = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif self._skip:
            return
        elif self._marker:
            self.markers[-1] += data
        elif self._cur is not None:
            self._cur.append(data)


def _url(t: int, n: int, d: str) -> str:
    return (f"{BASE}/view-statute?35&iFrame=true&txtType=HTM&ttl={t:02d}&div=0&chpt={n // 100}"
            f"&sctn={n % 100}&subsctn={d}")


async def _fetch(url: str, what: str) -> str:
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Pennsylvania General Assembly site could not be reached for {what} "
                          f"({type(e).__name__}); try again shortly", "network") from None
    if 300 <= r.status_code < 400:
        raise SourceError(f"The Pennsylvania General Assembly site answered {what} with a redirect "
                          f"(HTTP {r.status_code}), which is not followed; open {BASE}", r.status_code)
    if r.status_code != 200:
        raise SourceError(f"The Pennsylvania General Assembly site failed for {what} (HTTP {r.status_code}); "
                          f"open {BASE}", r.status_code)
    return r.text


async def get_legislation_provision(id: str, provision: str) -> Provision:
    t = _title(id)
    n, d, label = _section(provision)
    num = f"{n}.{d}" if d != "0" else str(n)
    what = f"{t} Pa.C.S. {num}"
    url = _url(t, n, d)
    html = await _fetch(url, what)
    if "Error VS-8" in html and "could not be found" in html:
        raise NotFound(f"{what} was not found on the General Assembly's site. Check {BASE}")
    pg = _Page()
    pg.feed(html)
    tm = _TITLE_TAG.fullmatch(_http.clean(pg.title))
    if not tm:
        raise SourceError(f"The General Assembly's site answered {what} with a page this adapter does not "
                          f"recognise; nothing is returned. Open {url}", 200)
    pn, pd, pt = int(tm[1]), tm[2], int(tm[3])
    if pt == t and pn == n and pd == "0" and d != "0":
        # asking for a decimal that does not exist is answered with the page of the whole number
        raise NotFound(f"{what} was not found: the site answered with section {n} instead. Check {BASE}")
    if (pt, pn, pd) != (t, n, d):
        raise SourceError(f"The General Assembly's site answered {what} with Title {pt} section {pn}.{pd} "
                          f"instead; nothing is returned. Open {url}", 200)
    # A heading marker (...h) may come first (a subchapter's heading and contents); the section's own marker
    # must be the only section marker on the page, and the text is taken from it onward.
    secs = [(i, _MARKER.fullmatch(_http.clean(m))) for i, m in enumerate(pg.markers)]
    secs = [(i, mk) for i, mk in secs if mk]
    if len(secs) != 1 or int(secs[0][1][1]) != t or secs[0][1][2] != num:
        raise SourceError(f"The page the General Assembly's site gave for {what} carries another section's "
                          f"marker, or more than one; nothing is returned. Open {url}", 200)
    paras = pg.paras[pg.marker_at[secs[0][0]]:]
    if not paras or not paras[0].startswith(f"§ {num}."):
        raise SourceError(f"The page the General Assembly's site gave for {what} does not begin with "
                          f"section {num}; nothing is returned. Open {url}", 200)
    stamp = pg.revised.strip()
    note = ("The text as the General Assembly's site shows it now; it gives no date the text came into force."
            + (f" The page's own stamp says page revised {stamp}, which is not an in-force date."
               if _REVISED.fullmatch(stamp) else ""))
    if re.search(r"\bRepealed\b", paras[0]):
        note += " The site's own heading for this section says Repealed; the text is the page's own words."
    return Provision(law_id=str(t), law_title=f"Pennsylvania Consolidated Statutes, Title {t} {TITLES[t]}",
                     provision=num, text="\n\n".join(paras), url=url, as_of="", note=note)


async def get_legislation_toc(id: str) -> Toc:
    s = str(id or "").strip().lower()
    if s not in ("", "titles"):
        _title(id)
        raise BadRequest(f"A title's chapter and section list is not offered: the site's page for it is 3.5 to "
                         "7.3 MB, over the 5 MB over-the-wire limit of this adapter. Read a section with "
                         f"get_legislation_provision on the id of title {int(s)} and the section number, "
                         "for example 2502.")
    entries = [TocEntry(f"Title {t}. {name} [{t}]", 0, "") for t, name in TITLES.items()]
    return Toc(id="titles", title="Pennsylvania Consolidated Statutes, titles", url=BASE, entries=entries,
               note="Titles only; the number in brackets is the id of a title. Chapter and section lists are not "
                    "offered (each title's list is over the 5 MB limit). Read one section with "
                    "get_legislation_provision on the title's id and the section number. "
                    "Titles 19, 21, 41, 55 and 56 are not on the site's contents page.")
