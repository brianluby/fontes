"""Idaho Statutes (Idaho Code), live from the Idaho Legislature's website (legislature.idaho.gov). UNOFFICIAL.

Checked 2026-12-03 (15 requests to legislature.idaho.gov; the saved pages are the evidence). Everything below is from
those pages:
  * robots.txt (https://legislature.idaho.gov/robots.txt, HTTP 200): User-agent * disallows /wp-admin/ (except
    admin-ajax.php), some /committee-calendar/action~... paths, /*controller=ai1ec_exporter_controller*, /*/action~*/ and
    one wp-content file; some named bots (Semrushbot, AhrefsBot, ...) are disallowed. /statutesrules/ is not disallowed.
    There is no Crawl-delay, so MIN_INTERVAL is the repo's slow default for a government site, 3.0 s.
  * Terms: the only written terms found are the Site Disclaimer (https://legislature.idaho.gov/site-disclaimer/): "The
    Legislature and the Legislative Services Office try to ensure the accuracy and timeliness of the information placed
    on this server by making regular updates. There may be times between updates, however, when information is not
    current, and we apologize for any inconvenience this may cause. Neither the state of Idaho nor any agency, official
    or employee of the state can be liable for the results of any actions arising from use of this information.
    Official copies of the Idaho Code are published for the Idaho Code Commission by LEXIS Publishing." It says nothing
    about copying, reuse, automated access, commercial use or AI use. The page footer says "(c) 2026 Idaho State
    Legislature." The Privacy Policy mentions only copying of what a user submits. Not read: the "Cybersecurity" page
    and any Idaho Code copyright statement elsewhere. The licence is "Not stated"; commercial_use and ai_use are None.
    The maintainer's rule applies (a government site with no terms against it; one section per
    request); the silence of the terms is disclosed on every answer.
  * Official or not: the disclaimer says official copies of the Idaho Code are published for the Idaho Code Commission
    by LEXIS Publishing, so the website's copy is not that edition. SOURCE.official is False and every answer says so.
  * Currency (https://legislature.idaho.gov/statutesrules/howcurrentisthislaw/, linked from every statute page):
    "Idaho Statutes and Constitutions are updated to the web July 1 following the legislative session. Idaho Statutes and
    Constitutions are current through the 2026 Legislative Session." The section pages carry no date. This module does
    not fetch that page; the sentence is quoted as read on 2026-12-03.
  * Reachability: in the 2026-12 research the site answered only through the user's US VPN (an earlier survey saw
    timeouts from outside the US). From other countries it may time out; that is a SourceError here.
  * Pages (GET, no key, plain HTML; the site redirects an address without a closing slash to the one with it, which this
    module requests directly):
      title list   /statutesrules/idstat/                lists Title 1 .. Title 74 (not used: the title is typed by the caller)
      title page   /statutesrules/idstat/Title18/        h1.lso-toc "TITLE 18 CRIMES AND PUNISHMENTS", one table of chapters: a
          row has the link "CHAPTER 40" (/statutesrules/idstat/Title18/T18CH40), the name and a PDF link; a repealed chapter
          is listed without a link and with "[REPEALED]" in its name. The page lists no section numbers.
      chapter page /statutesrules/idstat/Title18/T18CH40/  h1.lso-toc title, h2.lso-toc "CHAPTER 40 HOMICIDE", one table:
          rows "18-4001" (link /Title18/T18CH40/SECT18-4001) and the catchline in capitals.
      section page /statutesrules/idstat/Title18/T18CH40/SECT18-4001/  the law sits in <div class="pgbrk"> inside the page's
          main block: divs "TITLE 18", its name, "CHAPTER 40", its name, then a heading div
          <span>18-4001.&nbsp;&nbsp;<span style="text-transform: uppercase">Murder defined.&nbsp;</span>Murder is ...</span>,
          more divs for the next subsections, a div "History:" and a div "[18-4001, added 1972, ch. 336, ...]".
    Before the block the page carries a stray piece of the publisher's conversion tool, a second <title>pecnv.out</title>
    (once, outside the block). It is dropped only when it is exactly that and only once; any other stray text fails closed.
    A missing section or chapter is HTTP 404 with the site's own error page, seen only for the address WITHOUT the
    closing slash. The 404 for the trailing-slash form this module requests was never observed; that it is also a 404
    is a guess, and the live missing-section and missing-chapter tests rest on it. Any 404 here is NotFound, and its
    message says only that the site answered 404 (it does not claim the section was repealed or never existed).
  * The chapter of a section is not derivable from its number by any rule seen (18-4001 is in chapter 40, 18-302 in
    chapter 3). The title page lists no section numbers, so a citation without the chapter cannot be resolved from it
    exactly. So the id is "<title>/<chapter>" ("18/40") and is required; the table of contents of the title ("18") lists
    its chapters and the one of a chapter ("18/40") its sections.
  * A repealed section looks like a missing one: the chapter lists only sections in force and a repealed section's page
    was never seen (whole repealed chapters and titles are listed without a link). Disclosed.
  * Not seen, so not guessed: a section with a table, a section without a catchline, a lettered chapter, a section number
    of another shape (for example the 28-2-314 shape of the commercial code), a page without "History:". Each of those
    either fails closed or is rejected before any request.
  * No search: the site's search is not a documented API and is not used.
"""
from __future__ import annotations

import re
from urllib.parse import urljoin, urlsplit

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "legislature.idaho.gov"
MIN_INTERVAL = {HOST: 3.0}
BASE = f"https://{HOST}/statutesrules/idstat"
MAX_BYTES = 5 * 2**20
SITE_TITLE = "Idaho State Legislature"
STRAY = "pecnv.out"

NOT_TESTED = "Not yet tested live by Fontes; the site was checked by hand on 2026-12-03."
UNOFFICIAL = ("The Idaho Legislature's Site Disclaimer says \"Official copies of the Idaho Code are published for the "
              "Idaho Code Commission by LEXIS Publishing.\" (https://legislature.idaho.gov/site-disclaimer/), so this "
              "website copy is not the official edition: treat it as unofficial.")
TERMS = ("The only written terms found, the Site Disclaimer, says \"There may be times between updates, however, when "
         "information is not current\" and says nothing about copying, reuse or automated access.")
CURRENT = ("The site's \"How current is this law?\" page (https://legislature.idaho.gov/statutesrules/howcurrentisthislaw/) "
           "said on 2026-12-03: \"Idaho Statutes and Constitutions are updated to the web July 1 following the "
           "legislative session. Idaho Statutes and Constitutions are current through the 2026 Legislative Session.\" "
           "The section page itself carries no date, and this module did not re-read that page.")
LIMITS = ("Title 28-style three-part section numbers (28-2-314) and lettered chapters are not supported. "
          "A repealed section cannot be told from one that never existed (both answer not found). In the 2026-12 research "
          "the site answered only through a US VPN; from other countries it may time out. There is no word search.")

SOURCE = Source(
    "Idaho Statutes (Idaho Legislature website, unofficial)", "https://legislature.idaho.gov/statutesrules/idstat/",
    covers=("legislation",), official=False,
    licence="Not stated: the Site Disclaimer says nothing about copying, reuse or automated access; the page footer "
            "says \"© 2026 Idaho State Legislature.\"",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="no Crawl-delay in robots.txt (it allows /statutesrules/); spacing here is 3 s per request; no 429 seen "
               "in the 15 requests of the 2026-12 check",
    terms_url="https://legislature.idaho.gov/site-disclaimer/",
    warning=NOT_TESTED + " " + UNOFFICIAL + " " + TERMS + " " + CURRENT + " " + LIMITS)

_SEC = r"\d{1,2}-\d{1,5}[A-Z]{0,2}"
_SECTION = re.compile(_SEC)
_CITE = re.compile(r"(?i)^(?:idaho\s+code(?:\s+ann\.?)?|i\.?\s*c\.?|idaho\s+stat(?:utes)?\.?)\s*")
_INLINE = {"a", "span", "i", "b", "em", "strong", "u", "br", "font", "small", "big"}


def _norm(s: str) -> str:
    return " ".join(s.split())


def _flat(el) -> str:
    """Text of an element with inline children joined without added spaces (a <br> is one space)."""
    out = el.text or ""
    for c in el:
        if isinstance(c.tag, str):
            out += " " if c.tag == "br" else _flat(c)
        out += c.tail or ""
    return out


# --------------------------------------------------------------------------- inputs
def _ids(id_: str) -> tuple[str, str]:
    """(title, chapter or "") from "18/40", "Title 18 Chapter 40", or "18" for a title."""
    s = _http.clean(id_)
    s = re.sub(r"(?i)^title\s*", "", s)
    m = re.fullmatch(r"(\d{1,2})(?:\s*(?:/|,|\s)\s*(?:chapter\s*|ch\.?\s*)?(\d{1,3}))?", s, re.I)
    if not m or int(m[1]) == 0 or (m[2] is not None and int(m[2]) == 0):
        raise BadRequest(f"An Idaho Statutes law id is a title and chapter such as 18/40 (Title 18, Chapter 40), or a "
                         f"title such as 18 for the list of its chapters (got {id_!r}).")
    return str(int(m[1])), (str(int(m[2])) if m[2] else "")


def _section(label: str) -> tuple[str, str]:
    """(section number, subsection part as typed or "")."""
    s = _http.clean(label)
    s = _CITE.sub("", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip().upper()
    m = re.fullmatch(rf"({_SEC})((?:\s*\([0-9A-Z]{{1,4}}\)){{0,6}})", s)
    if m:
        return m[1], m[2].strip()
    raise BadRequest(f"An Idaho Statutes provision is a section number such as 18-4001 or 18-4004A (got {label!r}). Other "
                     "shapes, such as the three-part 28-2-314, were not seen on the site and are not supported.")


# --------------------------------------------------------------------------- fetching
def _note(extra: str = "") -> str:
    return ((extra + " " if extra else "") + NOT_TESTED + " " + UNOFFICIAL + " " + TERMS + " " + CURRENT + " " + LIMITS)


async def _get(url: str, what: str):
    """GET with no automatic redirect. One hop is followed only to the same address with or without the closing slash
    (the site's own redirect); any other redirect, host or address fails closed."""
    for hop in range(2):          # the loop always returns or raises
        try:
            r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
        except SourceError:
            raise
        except Exception as e:
            raise SourceError(f"The Idaho Legislature's site could not be reached for {what} ({type(e).__name__}); "
                              "try again shortly (in the 2026-12 research the site answered only through a US VPN)",
                              "network") from None
        if (r.url.host or "").lower() != HOST:
            raise SourceError(f"The Idaho Legislature's site sent {what} to another host; nothing is returned. "
                              f"Open {url}", r.status_code)
        if r.status_code in (301, 302, 303, 307, 308):
            target = urljoin(url, r.headers.get("location", ""))
            a, b = urlsplit(target), urlsplit(url)
            if (hop == 0 and a.scheme == "https" and (a.hostname or "").lower() == HOST and not a.query
                    and a.path.rstrip("/").lower() == b.path.rstrip("/").lower()):
                url = target
                continue
            raise SourceError(f"The Idaho Legislature's site redirected {what} instead of answering; nothing is "
                              f"returned. Open {url}", r.status_code)
        if r.status_code == 404:
            raise NotFound(f"{what}: the Idaho Legislature's site answered HTTP 404 for {url}")
        if r.status_code != 200:
            raise SourceError(f"The Idaho Legislature's site failed for {what} (HTTP {r.status_code})", r.status_code)
        return r


def _doc(r, what: str, url: str):
    if "\ufffd" in r.text:
        raise SourceError(f"The Idaho Legislature's page for {what} contains damaged characters (U+FFFD), so its text "
                          f"cannot be trusted; nothing is returned. Open {url}", r.status_code)
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The Idaho Legislature's page for {what} could not be read (empty or not a web page); "
                          f"open {url}", r.status_code) from None


def _odd(what: str, url: str, status) -> SourceError:
    return SourceError(f"The Idaho Legislature's page for {what} is not in a layout this adapter knows; nothing is "
                       f"returned. Open {url}", status)


def _titles(doc, raw: str, want: str) -> bool:
    """True when the page has the stray conversion-tool title (exactly once, as a second <title>)."""
    ts = [_norm("".join(t.itertext())) for t in doc.xpath("//title")]
    if ts == [want]:
        if STRAY in raw:
            raise ValueError("stray text elsewhere")
        return False
    if ts == [want, STRAY] and raw.count(STRAY) == 1:
        return True
    raise ValueError("title")


# --------------------------------------------------------------------------- provision
async def get_legislation_provision(id: str, provision: str) -> Provision:
    title, chap = _ids(id)
    num, sub = _section(provision)
    if not chap:
        raise BadRequest(f"Idaho's chapter cannot be worked out from a section number, so the law id must be the title "
                         f"and chapter, such as {title}/40. get_legislation_toc with the id {title} lists the chapters "
                         f"of Title {title}, and with {title}/<chapter> the sections of one chapter.")
    if num.split("-")[0] != title:
        raise BadRequest(f"Section {num} is in Title {num.split('-')[0]}, not Title {title}. Use an id that starts with "
                         f"{num.split('-')[0]}/ for it, or a section of Title {title}.")
    what = f"section {num}"
    url = f"{BASE}/Title{title}/T{title}CH{chap}/SECT{num}/"
    r = await _get(url, f"{what} (Title {title}, Chapter {chap})")
    doc = _doc(r, what, url)
    odd = _odd(what, url, r.status_code)
    try:
        stray = _titles(doc, r.text, f"Section {num} - {SITE_TITLE}")
        blocks = doc.xpath("//div[@class='pgbrk']")
        if (len(blocks) != 1 or stray and blocks[0].xpath(f".//title[normalize-space()='{STRAY}']")
                or (blocks[0].text or "").strip()):
            raise ValueError("block")
        divs = []
        for k in blocks[0]:
            if k.tag == "p" and not (k.text or "").strip() and not len(k) and not (k.tail or "").strip():
                continue
            if k.tag != "div" or (k.tail or "").strip():
                raise ValueError("element")
            if any(d.tag not in _INLINE for d in k.iterdescendants() if isinstance(d.tag, str)):
                raise ValueError("nested element")
            divs.append(k)
        if len(divs) < 6:
            raise ValueError("too few blocks")
        head = [_norm(_flat(d)) for d in divs[:4]]
        if head[0] != f"TITLE {title}" or head[2] != f"CHAPTER {chap}" or not head[1] or not head[3]:
            raise ValueError("title or chapter heading")
        hd = divs[4]
        if (hd.text or "").strip() or len(hd) != 1 or hd[0].tag != "span" or (hd[0].tail or "").strip():
            raise ValueError("heading shape")
        span = hd[0]
        if _norm(span.text or "") != f"{num}.":          # the heading-number guard
            raise ValueError("heading number")
        cat = [c for c in span if isinstance(c.tag, str)]
        if (not cat or cat[0].tag != "span" or "text-transform: uppercase" not in (cat[0].get("style") or "")
                or len(cat[0]) or not _norm(cat[0].text or "").endswith(".")):
            raise ValueError("catchline")
        caption = _norm(cat[0].text)
        first = _norm((cat[0].tail or "") + "".join(
            (" " if c.tag == "br" else _flat(c)) + (c.tail or "") for c in cat[1:]))
        rest = divs[5:]
        hist = [i for i, d in enumerate(rest) if _norm(_flat(d)) == "History:"]
        if len(hist) > 1:
            raise ValueError("two history marks")
        body_divs, hist_divs = (rest[:hist[0]], rest[hist[0] + 1:]) if hist else (rest, [])
        history = _norm(" ".join(_flat(d) for d in hist_divs))
        if hist and not (len(hist_divs) == 1 and history.startswith("[") and history.endswith("]")
                         and history.count("[") == 1 and history.count("]") == 1 and f"{num}" in history):
            raise ValueError("history")
        if not hist and any(t.startswith("[") and t.endswith("]") and num in t for t in (_norm(_flat(d)) for d in body_divs)):
            raise ValueError("bracketed history line without a History: div")
        body = ([first] if first else []) + [t for t in (_norm(_flat(d)) for d in body_divs) if t]
        if not body:
            raise ValueError("empty")
        if any(t.startswith("History:") for t in body):
            raise ValueError("history inside text")
    except SourceError:
        raise
    except Exception:
        raise odd from None
    how = ""
    if sub:
        how += f"The whole section {num} is returned; the subsection asked for ({sub}) was not isolated. "
    if stray:
        how += (f"The page carries a stray piece of the publisher's conversion tool (a second page title, \"{STRAY}\"); "
                "it is not part of the law and was ignored. ")
    if hist:
        how += "The bracketed History line (when the section was added and amended) is left out. "
    note = _note(how + f"Section {num} of Title {title}, Chapter {chap} ({head[3].title()}). The catchline in the "
                 "heading is as the site shows it.")
    return Provision(law_id=f"{title}/{chap}", law_title=f"Idaho Code, Title {title} {head[1].title()}, Chapter {chap} {head[3].title()}",
                     provision=num, text=f"**{num} {caption}**\n\n" + "\n\n".join(body), url=url, as_of="", note=note)


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    title, chap = _ids(id)
    if chap:
        return await _toc_chapter(title, chap)
    return await _toc_title(title)


def _heads(doc, title: str, with_chapter: str | None):
    h1 = doc.xpath("//h1[@class='lso-toc']")
    h2 = doc.xpath("//h2[@class='lso-toc']")
    if len(h1) != 1 or len(h2) != (1 if with_chapter else 0):
        raise ValueError("headings")
    t = _norm(_flat(h1[0]))
    if not t.startswith(f"TITLE {title} ") or len(t) <= len(f"TITLE {title} "):
        raise ValueError("title heading")
    c = ""
    if with_chapter:
        c = _norm(_flat(h2[0]))
        if not c.startswith(f"CHAPTER {with_chapter} ") or len(c) <= len(f"CHAPTER {with_chapter} "):
            raise ValueError("chapter heading")
    tables = (h2 or h1)[0].xpath("following::table[1]")
    if not tables:
        raise ValueError("table")
    return t, c, tables[0]


async def _toc_chapter(title: str, chap: str) -> Toc:
    what = f"Title {title}, Chapter {chap}"
    url = f"{BASE}/Title{title}/T{title}CH{chap}/"
    r = await _get(url, what)
    doc = _doc(r, what, url)
    odd = _odd(what, url, r.status_code)
    try:
        if _norm("".join(doc.xpath("//head/title//text()"))) != f"Chapter {chap} - {SITE_TITLE}":
            raise ValueError("title")
        t, c, table = _heads(doc, title, chap)
        entries: list[TocEntry] = []
        for tr in table.xpath("./tr"):
            tds = tr.xpath("./td")
            links = tds[0].xpath("./a") if tds else []
            if len(tds) != 3 or len(links) != 1:
                raise ValueError("row")
            num = _norm(_http.text(links[0]))
            if re.fullmatch(r"\d{1,2}-\d{1,3}-\d{1,5}[A-Z]{0,2}", num):
                raise SourceError(f"The Idaho Legislature's page for {what} lists a three-part section number ({num}); "
                                  f"that shape is not supported by this adapter, so nothing is returned. Open {url}",
                                  r.status_code)
            if (not re.fullmatch(_SEC, num) or num.split("-")[0] != title
                    or links[0].get("href") != f"/statutesrules/idstat/Title{title}/T{title}CH{chap}/SECT{num}"):
                raise ValueError("row link")
            cap = _norm(_http.text(tds[2]))
            if not cap:
                raise ValueError("row caption")
            entries.append(TocEntry(f"{num} {cap}", 0, num))
        if not entries or len({e.provision for e in entries}) != len(entries):
            raise ValueError("no rows")
    except SourceError:
        raise
    except Exception:
        raise odd from None
    return Toc(id=f"{title}/{chap}", title=f"Idaho Code, {t.title()}, {c.title()}", url=url, entries=entries,
               note=_note("Only sections the site lists are shown (repealed sections are not, and look like missing "
                          "ones); the catchlines are as the site lists them, in capitals."))


async def _toc_title(title: str) -> Toc:
    what = f"Title {title}"
    url = f"{BASE}/Title{title}/"
    r = await _get(url, what)
    doc = _doc(r, what, url)
    odd = _odd(what, url, r.status_code)
    try:
        if _norm("".join(doc.xpath("//head/title//text()"))) != f"Title {title} - {SITE_TITLE}":
            raise ValueError("title")
        t, _, table = _heads(doc, title, None)
        entries: list[TocEntry] = []
        for tr in table.xpath("./tr"):
            tds = tr.xpath("./td")
            if len(tds) < 3:
                raise ValueError("row")
            label = _norm(_http.text(tds[0]))
            m = re.fullmatch(r"CHAPTER (\d{1,3})", label)
            name = _norm(_http.text(tds[2]))
            links = tds[0].xpath("./a")
            if re.fullmatch(r"CHAPTER \d{1,3}[A-Z]{1,2}", label):
                raise SourceError(f"The Idaho Legislature's page for {what} lists a lettered chapter ({label}); that "
                                  f"shape is not supported by this adapter, so nothing is returned. Open {url}",
                                  r.status_code)
            if not m or not name:
                raise ValueError("row label")
            if links:
                if len(links) != 1 or links[0].get("href") != f"/statutesrules/idstat/Title{title}/T{title}CH{m[1]}":
                    raise ValueError("row link")
                entries.append(TocEntry(f"Chapter {m[1]} {name} (id {title}/{m[1]})", 0, ""))
            elif "[REPEALED]" in name:
                entries.append(TocEntry(f"Chapter {m[1]} {name}", 0, ""))
            else:
                raise ValueError("chapter without link and not repealed")
        if not entries:
            raise ValueError("no rows")
    except SourceError:
        raise
    except Exception:
        raise odd from None
    return Toc(id=title, title=f"Idaho Code, {t.title()}", url=url, entries=entries,
               note=_note("Chapters are listed with the id to use for their sections (get_legislation_toc with that id, "
                          "or get_legislation_provision with that id and a section number). The site lists repealed "
                          "chapters without a page. The title page lists no section numbers."))
