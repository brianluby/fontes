"""Nebraska Revised Statutes, live from the Nebraska Legislature's website (nebraskalegislature.gov).

Checked 2026-12-03 (12 requests; the saved pages are the evidence). Everything below is from those pages:
  * Reachability: an earlier survey (2026-12-02) got connection timeouts from this machine's ordinary network; on
    2026-12-03 the host answered only through the user's US VPN. From outside the United States it may not answer, and
    every answer says so.
  * robots.txt (https://nebraskalegislature.gov/robots.txt): "User-agent: *", Disallow /trans/search.php,
    /bills/search_by_date.php and /bills/search_by_introducer.php, and "Crawl-delay: 3". /laws/ is not disallowed.
    MIN_INTERVAL is 3.0 s. The site's statute search (/laws/laws.php) dropped the connection twice and is not used:
    this module has no search.
  * Terms: the 8 saved HTML pages (not robots.txt or the missing-chapter body) end with "Copyright (c) Nebraska Legislature, all rights reserved." and "OFFICIAL NEBRASKA
    GOVERNMENT WEBSITE"; the header says "The official site of the Nebraska Unicameral Legislature". The Disclaimer
    (https://nebraskalegislature.gov/contact/disclaimer.php) says: "The Nebraska Unicameral Legislature makes every
    attempt to ensure accuracy and reliability of the data in the documents contained on this web site. However, the
    Nebraska Unicameral Legislature makes no warranty, guarantee, or promise, express or implied, concerning the content
    of the documents. For matters affecting legal or other rights, or to confirm content, please refer to the printed
    version of the appropriate official publication." The privacy page
    (https://nebraskalegislature.gov/contact/privacy.php) has no sentence on reuse or automated access. The Frequent
    Questions and ADA pages were not read. No sentence granting or forbidding reuse or automated reading was found, so
    licence, commercial_use and ai_use are "not stated"/None, and the copyright line is quoted in every answer. SOURCE.official
    is False (the site calls itself the official site, but its Disclaimer sends legal matters to the printed official
    publication, so it does not say its text is official) and the answer says so.
  * Currency: the home page (https://nebraskalegislature.gov/) said on 2026-12-03 "Updated Statutes: The online Nebraska
    statutes have been updated as of May 27, 2026". Section and chapter pages carry no date, so as_of stays empty and
    the note quotes the home page's line, read once on that day, not per answer.
  * Pages (GET, no key, HTML):
      section   /laws/statutes.php?statute=28-303   <h1>Nebraska Revised Statute 28-303</h1>, then
          div#stat_panel (card header "Chapter 28") > div.statute holding <h2>28-303.</h2>, <h3>catchline</h3>, <p> text
          paragraphs, a plain <div> with <h2>Source</h2> and a list of the amending Acts (and "Note:" items), and
          <div class="statute_source"> with <h2>Annotations</h2> (case notes: not law, left out).
          A repealed section is the <h2> and an <h3> "Repealed. Laws 2025, LB80, § 52." with no paragraph.
          A missing section is HTTP 200 with <h1>Nebraska Revised Statute </h1> and an <h2> "Unable to find the
          statute, please check to make sure you are looking for a valid statute." and no stat_panel.
      chapter   /laws/browse-chapters.php?chapter=28   one request, 544 KB for chapter 28 (789 sections), a table row per
          section: a link "/laws/statutes.php?statute=28-303" (text "View Statute" in a hidden span, then the number)
          and the catchline. Repealed sections stay listed. A missing chapter is HTTP 200 with the plain body
          "Unable to find statute directory for Chapter 9999 aborting."
      The number is the query value as typed. Shapes of section numbers seen in chapter 28's list (789 rows): 28-101,
      28-1908, 28-105.01, 28-3,100 (a comma, 12 rows). Only these shapes are accepted; letters were not seen and are
      refused. Chapters on the site's list are the plain integers 1 to 90 (the unified commercial code and other
      non-numbered material were not seen).
  * Not seen, so not guessed: a section page with a table, a list or other markup inside the text (the text of such a
    page is refused, not flattened), a stub other than "Repealed" or "Transferred" without paragraphs, a section that
    belongs to a chapter other than its prefix, sections of other chapters than 28, the print variant, and any answer
    to a non-US address.
"""
from __future__ import annotations

import re

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "nebraskalegislature.gov"
MIN_INTERVAL = {HOST: 3.0}
BASE = f"https://{HOST}/laws"
MAX_BYTES = 5 * 2**20

DISCLAIMER_URL = f"https://{HOST}/contact/disclaimer.php"
OFFICIAL = ("The site calls itself \"The official site of the Nebraska Unicameral Legislature\", but its Disclaimer "
            f"({DISCLAIMER_URL}) says: \"The Nebraska Unicameral Legislature makes every attempt to ensure accuracy and "
            "reliability of the data in the documents contained on this web site. However, the Nebraska Unicameral "
            "Legislature makes no warranty, guarantee, or promise, express or implied, concerning the content of the "
            "documents. For matters affecting legal or other rights, or to confirm content, please refer to the printed "
            "version of the appropriate official publication.\" So this is the Legislature's website text, not the "
            "printed official publication: check the print for anything that matters.")
TERMS = ("The footer of each of the 8 saved pages that was checked ends with \"Copyright © Nebraska Legislature, all rights reserved.\" No sentence "
         "granting or forbidding reuse or automated reading was found on the Disclaimer or the privacy page "
         f"({HOST}/contact/privacy.php); the Frequent Questions and ADA pages were not read. robots.txt allows /laws/ "
         "and asks for a Crawl-delay of 3 seconds, which this module keeps.")
CURRENCY = ("The site's home page said on 2026-12-03: \"Updated Statutes: The online Nebraska statutes have been updated "
            "as of May 27, 2026\". The section and chapter pages carry no date of their own, so this page's currency "
            "is not known.")
REACH = ("The site answered from this project's checks only through a US VPN (2026-12-03); from an ordinary network "
         "outside the United States its connections timed out (2026-12-02), so it may not answer from outside the United States.")

SOURCE = Source(
    "Nebraska Revised Statutes (Nebraska Legislature website)", f"{BASE}/browse-statutes.php",
    covers=("legislation",),
    licence="Not stated: the footer of the saved pages ends with \"Copyright © Nebraska Legislature, all rights reserved.\" and no reuse "
            "terms were found; the Disclaimer says to refer to the printed version of the appropriate official "
            "publication for matters affecting legal or other rights",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="robots.txt: Crawl-delay 3 (read 2026-12-03); spacing here is 3 s; no 429 seen in the 12 requests of "
               "the 2026-12 check",
    terms_url=DISCLAIMER_URL,
    warning=OFFICIAL + " " + TERMS + " " + CURRENCY + " " + REACH + " Case notes (\"Annotations\") are not read. This "
            "source has no word search.",
    official=False)

_SEC = r"[1-9]\d{0,3}-\d{1,5}(?:,\d{1,4})?(?:\.\d{1,3})?"
_SECTION = re.compile(_SEC)
_CHAPTER = re.compile(r"[1-9]\d{0,3}")
_CITE = re.compile(r"(?i)^(?:neb\.?\s*rev\.?\s*stat\.?(?:\s*ann\.?)?|r\.?\s*r\.?\s*s\.?\s*neb\.?)\s*")
_SUBSEC = re.compile(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$")
_STAT_HREF = re.compile(r"^/laws/statutes\.php\?statute=(" + _SEC + r")$")
_HEADER = re.compile(r"^Revised Statutes Chapter ([1-9]\d{0,3}) - (.+)$")
_STUB = re.compile(r"^(?:Repealed|Transferred)\b")
_MISSING_SECTION = ("Unable to find the statute, please check to make sure you are looking for a valid statute.")
_INLINE = {"a", "span", "i", "b", "em", "strong", "u", "br"}   # sub and sup are not here: no saved page has them, and flattening would glue words


# --------------------------------------------------------------------------- inputs
def _chapter(id_: str) -> str:
    s = re.sub(r"(?i)^(?:chapter|ch\.?)\s*", "", _http.clean(id_))
    if not _CHAPTER.fullmatch(s):
        raise BadRequest(f"A Nebraska Revised Statutes law id is a chapter number such as 28 or 77 (got {id_!r}).")
    return s


def _section(label: str) -> tuple[str, str]:
    """(section number, subsection part as typed or "")."""
    s = _CITE.sub("", _http.clean(label))
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip()
    sub = _SUBSEC.search(s)
    if sub:
        s = s[:sub.start()]
    if _SECTION.fullmatch(s):
        return s, sub[0].strip() if sub else ""
    if _CHAPTER.fullmatch(s):
        raise BadRequest(f"'{s}' is a chapter, not a section. A provision is a section number such as {s}-101; for "
                         f"the list of the chapter's sections use get_legislation_toc with the id {s}.")
    raise BadRequest(f"A Nebraska Revised Statutes provision is a section number such as 28-303, 28-105.01 or 28-3,100 "
                     f"(got {label!r}). Other shapes were not seen on the site and are not guessed.")


# --------------------------------------------------------------------------- fetching
async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Nebraska Legislature's site could not be reached for {what} ({type(e).__name__}); "
                          f"{REACH}", "network") from None
    if r.status_code in (301, 302, 303, 307, 308):
        raise SourceError(f"The Nebraska Legislature's site redirected {what} instead of answering; nothing is "
                          f"returned. Open {url}", r.status_code)
    if r.status_code != 200:
        raise SourceError(f"The Nebraska Legislature's site failed for {what} (HTTP {r.status_code}). Open {url}",
                          r.status_code)
    return r


def _odd(what: str, url: str, status=200) -> SourceError:
    return SourceError(f"The Nebraska Legislature's page for {what} is not in a layout this adapter knows; nothing "
                       f"is returned. Open {url}", status)


def _clean(s: str, odd: SourceError) -> str:
    """Fail closed on a replacement character (undecodable bytes, or one in the page itself)."""
    if "\ufffd" in s:
        raise odd
    return s


def _doc(r, what: str, url: str):
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise _odd(what, url, r.status_code) from None


def _norm(s: str) -> str:
    return " ".join(s.split())


def _note(extra: str = "") -> str:
    return ((extra + " " if extra else "") + "Read live from nebraskalegislature.gov. " + OFFICIAL + " " + TERMS + " " +
            CURRENCY + " " + REACH)


# --------------------------------------------------------------------------- provision
def _para(p) -> str:
    if any(not isinstance(e.tag, str) or e.tag not in _INLINE for e in p.iterdescendants()):
        raise ValueError("markup")
    for br in p.xpath(".//br"):
        br.tail = " " + (br.tail or "")
    return _norm("".join(p.itertext()))


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ch = _chapter(id)
    num, subsec = _section(provision)
    pch = num.split("-")[0]
    if pch != ch:
        raise BadRequest(f"Section {num} is in chapter {pch}, not chapter {ch}. Use id {pch} for it, or a section of "
                         f"chapter {ch}.")
    url = f"{BASE}/statutes.php?statute={num}"
    what = f"section {num}"
    r = await _get(url, what)
    doc = _doc(r, what, url)
    odd = _odd(what, url, r.status_code)
    h1 = doc.xpath("//div[@class='main-content']/h1")
    if len(h1) != 1:
        raise odd
    panel = doc.xpath("//div[@id='stat_panel']")
    if not panel:
        h2 = [_norm("".join(h.itertext())) for h in doc.xpath("//div[@class='main-content']/h2")]
        if _norm("".join(h1[0].itertext())) == "Nebraska Revised Statute" and h2 == [_MISSING_SECTION]:
            raise NotFound(f"Section {num} is not on the Nebraska Legislature's site: it answered \"{_MISSING_SECTION}\" "
                           f"({url}). For the sections that exist use get_legislation_toc with the id {ch}.")
        raise odd
    stat = doc.xpath("//div[@id='stat_panel']//div[@class='statute']")
    head = doc.xpath("//div[@id='stat_panel']/div[@class='card-header leg-header']")
    if (len(panel) != 1 or len(stat) != 1 or len(head) != 1 or _norm("".join(head[0].itertext())) != f"Chapter {ch}"
            or _norm("".join(h1[0].itertext())) != f"Nebraska Revised Statute {num}"):
        raise odd
    if (stat[0].text or "").strip() or any((e.tail or "").strip() for e in stat[0]):   # loose text beside the elements
        raise odd
    kids = [e for e in stat[0] if isinstance(e.tag, str)]
    try:
        if len(kids) < 2 or kids[0].tag != "h2" or kids[1].tag != "h3":
            raise ValueError("head")
        if _norm("".join(kids[0].itertext())) != f"{num}.":       # the heading-number guard
            raise ValueError("number")
        catch = _norm("".join(kids[1].itertext()))
        paras, source, annot = [], "", False
        i = 2
        while i < len(kids) and kids[i].tag == "p":
            t = _para(kids[i])
            if t:
                paras.append(t)
            i += 1
        if i < len(kids) and kids[i].tag == "div" and kids[i].get("class") is None:
            h = kids[i].xpath("./h2")
            uls = kids[i].xpath("./ul")
            if (len(h) != 1 or _norm("".join(h[0].itertext())) != "Source" or len(uls) != 1
                    or len([e for e in kids[i] if isinstance(e.tag, str)]) != 2):
                raise ValueError("source")
            source = " ".join(_norm("".join(li.itertext())) for li in uls[0].xpath("./li"))
            i += 1
        if i < len(kids) and kids[i].tag == "div" and kids[i].get("class") == "statute_source":
            h = kids[i].xpath("./h2")
            if len(h) != 1 or _norm("".join(h[0].itertext())) != "Annotations":
                raise ValueError("annotations")
            annot = True
            i += 1
        if i != len(kids) or not catch:
            raise ValueError("tail")
        if not paras and not _STUB.match(catch):
            raise ValueError("no text")
    except ValueError:
        raise odd from None
    _clean(catch + "".join(paras) + source, odd)
    gone = catch.startswith("Repealed")
    how = ""
    if not paras:
        how += ("The site shows this section as repealed; only the stub it prints is shown. " if gone else
                "The site shows only a catchline for this section (a stub); nothing else is shown. ")
    if source:
        how += (f"The site's Source list (the amending Acts, not law text, left out of the text; its \"Note:\" items "
                f"can matter): {source} ")
    if annot:
        how += "The site's Annotations (case notes, not law) are left out. "
    if subsec:
        how += f"The whole section {num} is returned; the subsection asked for ({subsec}) was not isolated. "
    return Provision(law_id=ch, law_title=f"Nebraska Revised Statutes, Chapter {ch}", provision=num,
                     text=f"**{num}. {catch}**" + ("\n\n" + "\n\n".join(paras) if paras else ""), url=url,
                     as_of="", note=_note(how.strip()))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    ch = _chapter(id)
    url = f"{BASE}/browse-chapters.php?chapter={ch}"
    what = f"the contents of chapter {ch}"
    r = await _get(url, what)
    if r.text.strip() == f"Unable to find statute directory for Chapter {ch} aborting.":
        raise NotFound(f"Chapter {ch} is not on the Nebraska Legislature's site: it answered \"Unable to find statute "
                       f"directory for Chapter {ch} aborting.\" For the list of chapters open {BASE}/browse-statutes.php")
    doc = _doc(r, what, url)
    odd = _odd(what, url, r.status_code)
    # Completeness: every saved page (8 of 8 HTML pages) ends with the footer copyright line and a closing </html>;
    # a page cut short by the network lacks them. The page prints no section count, so a complete page with rows
    # missing cannot be told apart from a full one.
    if not r.text.rstrip().endswith("</html>") or "Copyright \u00a9 Nebraska Legislature" not in r.text:
        raise odd
    h1 = doc.xpath("//div[@class='main-content']/h1")
    head = doc.xpath("//div[@class='card-header leg-header']")
    if len(h1) != 1 or _norm("".join(h1[0].itertext())) != "Nebraska Revised Statutes Chapters" or len(head) != 1:
        raise odd
    m = _HEADER.match(_norm("".join(head[0].itertext())))
    if not m or m[1] != ch:
        raise odd
    entries: list[TocEntry] = []
    seen: set = set()
    for tr in doc.xpath("//table//tr"):
        spans = tr.xpath("./td/span")
        a = spans[0].xpath("./a") if len(spans) == 3 else []
        hm = _STAT_HREF.match(a[0].get("href") or "") if len(a) == 1 else None
        if not hm or _norm("".join(a[0].xpath("./text()"))) != hm[1] or hm[1].split("-")[0] != ch or hm[1] in seen:
            raise odd
        seen.add(hm[1])
        entries.append(TocEntry(_clean(f"{hm[1]} {_http.text(spans[1])}", odd).strip(), 0, hm[1]))
    if not entries:
        raise odd
    return Toc(id=ch, title=f"Nebraska Revised Statutes, Chapter {ch} {m[2].strip()}", url=url, entries=entries,
               note=_note(f"The whole chapter list is one page ({len(r.content) // 1024} KB, {len(entries)} sections); "
                          "repealed sections stay in the list; the captions are the site's section catchlines. The page prints no section "
                          "count, so it was checked only for its closing </html> and footer: rows missing from a page "
                          "that arrived whole cannot be detected. "))
