"""West Virginia Code, live from the Legislature's web copy (code.wvlegislature.gov). NOT the official version.

Checked 2026-12-02 (10 requests to code.wvlegislature.gov, 4 to www.wvlegislature.gov; the saved pages are the
evidence):
  * robots.txt (https://code.wvlegislature.gov/robots.txt, 200): "User-agent: *", "Disallow: /wp-admin/",
    "Allow: /wp-admin/admin-ajax.php", a Sitemap line. No Crawl-delay. Chapter, article and section paths are not
    disallowed. (The old www.wvlegislature.gov/WVCODE/ path IS disallowed there and is not used.)
  * Terms: the code. site shows no terms of its own (its footer has no terms link). The Legislature's site terms, read
    2026-12-02 at https://www.wvlegislature.gov/termsofuse.cfm ("Web Site Terms of Use & Disclaimer"), are relied on.
    The sentence that decides the label, verbatim: "Copies of the WV Code, Bills, Resolutions, Journals, Calendars,
    Indexes, and Bill Status Information are not the official versions. Users are encouraged to use the official
    printed versions to verify the content of any information contained in this Web site." The terms also disclaim
    any warranty of accuracy and say "Unauthorized attempts to defeat or circumvent security features, to use the
    system for other than intended purposes, to deny service to authorized users, ... or otherwise to interfere with
    the system or its operation is prohibited." No sentence read bans automated access, scraping or reuse, and none
    sets a rate limit. Reading one section on a user's request defeats no security feature and denies no service;
    the spacing below is kept. Licence, commercial use and AI use are not stated, so they stay None.
  * Every answer therefore says: West Virginia Legislature web copy, not the official version; the official
    version is the printed Code.
  * Pages (GET, no key, plain HTML, WordPress on IIS, no challenge or rate limit seen):
      chapter  https://code.wvlegislature.gov/11/          the chapter's articles (div.art-head with a link)
      article  https://code.wvlegislature.gov/11-21/       the article's sections (div.sec-head with a link)
      section  https://code.wvlegislature.gov/11-21-1/     div.sectiontext: h4 "§11-21-1. Legislative findings."
                                                           and one <p> per paragraph
    Letters are part of the number: chapter 5A, article 21A, section 11-21-94a (the headings print the section's
    letter in lower case, the links in upper case; both work as a URL).
  * SOFT 404: a missing section, article or chapter answers HTTP 200 with a chapter page (the missing section
    9999 of article 11-21 gave chapter 1) and no div.sectiontext. Not-found is decided by that, never by the status,
    and the h4 citation must equal the one asked for or nothing is returned.
  * A repealed section has a page whose h4 is only "§11-21-33." and whose text is "Repealed." and the Acts line.
  * Under the text the page lists "Bill History For §..." as session and bill-number pairs (no "(Acts, ...)" source
    note). Those lines are kept at the end of the text.
  * Search: the site has a search box but no keyless documented route was found, so search_legislation is left out
    (the word search of the record answers, with its own label). get_legislation_text answers one section only: a
    whole article is not one page (the site's "display all" is a script call, an undocumented endpoint, not used).

Ids: a chapter "11" or "5A", an article "11-21" or "5A-3" (as get_legislation_toc shows them), or a section
"11-21-1". A provision is a section number such as "11-21-1", "11-21-94a" or "5A-3-1" (a leading "W. Va. Code",
"West Virginia Code", section sign and trailing subsection letters "(a)(1)" are accepted) and must lie inside the id.
"""
from __future__ import annotations

import re

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import LawText, Provision, Toc, TocEntry

HOST = "code.wvlegislature.gov"
MIN_INTERVAL = {HOST: 2.0}
BASE = f"https://{HOST}/"
MAX_BYTES = 5 * 2**20

TERMS_URL = "https://www.wvlegislature.gov/termsofuse.cfm"
TERMS_QUOTE = ("Copies of the WV Code, Bills, Resolutions, Journals, Calendars, Indexes, and Bill Status Information "
               "are not the official versions. Users are encouraged to use the official printed versions to verify "
               "the content of any information contained in this Web site.")
OFFICIAL_NOTE = ("West Virginia Legislature web copy, not the official version; the official version is the printed "
                 f"Code (the Legislature's Terms of Use, {TERMS_URL}: \"{TERMS_QUOTE}\").")

SOURCE = Source(
    "West Virginia Code, web copy (West Virginia Legislature)", f"https://{HOST}/", covers=("legislation",),
    licence="Not stated: the code. site shows no terms of its own. The Legislature's site terms "
            f"({TERMS_URL}) say the copies of the WV Code are not the official versions, disclaim any warranty and "
            "do not ban automated access; nothing read speaks to reuse, commercial use or AI use",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="no limit stated; robots.txt has no Crawl-delay; 2 s spacing here, no 429 seen in the 14 requests of "
               "the 2026-12-02 check",
    terms_url=TERMS_URL,
    warning="West Virginia Legislature web copy, not the official version; the official version is the printed Code "
            f"(Terms of Use: \"{TERMS_QUOTE}\"). This source has no word search.",
    official=True)

_CH = r"[0-9]{1,2}[A-Za-z]{0,2}"
_SEC = r"[0-9]{1,4}[A-Za-z]{0,2}"
_CHAPTER = re.compile(_CH)
_ARTICLE = re.compile(rf"({_CH})-({_CH})")
_SECTION = re.compile(rf"({_CH})-({_CH})-({_SEC})")
_PARENS = re.compile(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$")
_D = "[-\u2010\u2011\u2012\u2013\u2014]"      # the headings sometimes print an en dash for the hyphen (§5A–3-14)
_HEAD = re.compile(rf"[\s\ufeff\u200b]*§\s*({_CH}){_D}({_CH}){_D}({_SEC})(?![0-9A-Za-z])", re.I)


def _canon(ch: str, art: str, sec: str) -> str:
    return f"{ch.upper()}-{art.upper()}-{sec.lower()}"


def _ident(id_: str) -> tuple[str, ...]:
    """(chapter,), (chapter, article) or (chapter, article, section), letters normalised."""
    s = _http.clean(id_)
    s = re.sub(r"(?i)^(chapter|ch\.?|article|art\.?|§+)\s*", "", s).strip()
    for rx in (_CHAPTER, _ARTICLE, _SECTION):
        if rx.fullmatch(s):
            parts = s.split("-")
            return (parts[0].upper(), *(p.upper() for p in parts[1:2]), *(p.lower() for p in parts[2:3]))
    raise BadRequest("A West Virginia Code id is a chapter such as 11 or 5A, an article such as 11-21 or 5A-3, or a "
                     f"section such as 11-21-1 (as the table of contents shows them); got {id_!r}.")


def _section(label: str) -> tuple[str, str, str, bool]:
    """(chapter, article, section, subsection letters were cut off) from a citation or section number."""
    s = _http.clean(label)
    s = re.sub(r"(?i)^(?:w\.?\s?va\.?|west\s+virginia)(?:\s+code)?(?:\s+ann(?:otated|\.)?)?\s*", "", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip()
    cut = False
    m = _PARENS.search(s)
    if m:
        s, cut = s[:m.start()].strip(), True
    m = _SECTION.fullmatch(s)
    if m:
        return m[1].upper(), m[2].upper(), m[3].lower(), cut
    if _CHAPTER.fullmatch(s) or _ARTICLE.fullmatch(s):
        raise BadRequest(f"'{s}' is a chapter or an article, not a section. A provision is a section number such as "
                         "11-21-1 or 5A-3-1a; for the list of sections use get_legislation_toc with the article id "
                         "such as 11-21.")
    raise BadRequest(f"A West Virginia Code provision is a section number such as 11-21-1, 11-21-94a or 5A-3-1 "
                     f"(chapter-article-section); got {label!r}.")


def _inside(ident: tuple[str, ...], sec: tuple[str, str, str]) -> bool:
    return ident == (sec[0], sec[1], sec[2])[:len(ident)]


def _url(*parts: str) -> str:
    return BASE + "-".join(parts) + "/"


async def _page(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The West Virginia Legislature's code site could not be reached for {what} "
                          f"({type(e).__name__}); try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: the Legislature's code site says it could not be found. Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The West Virginia Legislature's code site failed for {what} (HTTP {r.status_code})",
                          r.status_code)
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The Legislature's page for {what} could not be read (empty or not a web page); "
                          f"open {url}", r.status_code) from None


def _note(extra: str = "") -> str:
    return " ".join(x for x in (extra, OFFICIAL_NOTE,
                                "The page gives no edition date; the site says its sections are updated regularly as "
                                "new legislation takes effect and points to its Bill Status database for effective "
                                "dates.") if x)


def _chapter_title(doc, ch: str) -> str:
    """'CHAPTER 11. TAXATION.' from the page's chapter heading, or '' if the page shows another chapter or none."""
    for h in doc.xpath("//div[@id='chpsel-container']/h3"):
        t = _http.text(h)
        if re.match(rf"CHAPTER\s+{re.escape(ch)}\.", t, re.I):
            return t
    return ""


def _text_of(el) -> list[str]:
    out = []
    for c in el:
        if not isinstance(c.tag, str) or c.tag == "h4":
            continue
        t = _http.text(c)
        if t:
            out.append(t)
    return out


def _history(doc) -> str:
    rows = []
    for d in doc.xpath("//div[@id='codeaffected']//div[@class='textwidget']/div"):
        kids = [_http.text(x) for x in d.xpath("./div")]
        if len(kids) == 2 and all(kids):
            rows.append(f"{kids[0]} ({kids[1]})")
    return ("**Bill history** (sessions and bills the page lists for this section, newest first as shown): "
            + "; ".join(rows) + ".") if rows else ""


def _read_section(doc, ch: str, art: str, sec: str, url: str):
    """(text, heading, repealed) of the section the page shows, only if it is the one asked for."""
    boxes = doc.xpath("//div[contains(concat(' ', normalize-space(@class), ' '), ' sectiontext ')]")
    if not boxes:
        if not doc.xpath("//div[@id='chpsel-container']"):      # not a page of the code site at all
            raise SourceError(f"The Legislature's page for section {_canon(ch, art, sec)} is not in a layout this "
                              f"adapter knows (no section text and no chapter page); open {url}", 200)
        raise NotFound(f"West Virginia Code section {_canon(ch, art, sec)} was not found on the Legislature's code "
                       f"site (it answers a missing section with a chapter page). Check {url}")
    if len(boxes) != 1:
        raise SourceError(f"The Legislature's page for section {_canon(ch, art, sec)} is in a layout this adapter "
                          f"does not know; open {url} to read it", 200)
    box = boxes[0]
    heads = box.xpath("./h4")
    head = _http.clean(_http.text(heads[0]).replace("\ufeff", "").replace("\u200b", "")) if heads else ""
    m = _HEAD.match(head)
    if not m or _canon(m[1], m[2], m[3]) != _canon(ch, art, sec):
        raise SourceError(f"The Legislature's page for section {_canon(ch, art, sec)} showed "
                          f"{head or 'no section heading'} instead; nothing is returned. Open {url}", 200)
    body = _text_of(box)
    repealed = bool(body) and body[0].lower().startswith("repealed")
    parts = [f"**{head}**", *body]
    hist = _history(doc)
    if hist:
        parts.append(hist)
    return "\n\n".join(parts), head, repealed


async def _section_doc(ch: str, art: str, sec: str):
    url = _url(ch, art, sec)
    doc = await _page(url, f"section {_canon(ch, art, sec)}")
    return doc, url, *_read_section(doc, ch, art, sec, url)


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ident = _ident(id)
    ch, art, sec, cut = _section(provision)
    if not _inside(ident, (ch, art, sec)):
        raise BadRequest(f"Section {_canon(ch, art, sec)} is not inside '{'-'.join(ident)}'. Use the id {ch} or "
                         f"{ch}-{art} for it, or a section inside '{'-'.join(ident)}'.")
    doc, url, text, head, repealed = await _section_doc(ch, art, sec)
    notes = []
    if repealed:
        notes.append("The page says this section is Repealed.")
    if cut:
        notes.append("The subsection letters or numbers you added were not looked for; the whole section is returned.")
    title = _chapter_title(doc, ch)
    return Provision(law_id=ident[0] if len(ident) == 1 else "-".join(ident),
                     law_title=f"West Virginia Code, {title or 'chapter ' + ch}", provision=_canon(ch, art, sec),
                     text=text, url=url, as_of="", note=_note(" ".join(notes)))


async def get_legislation_text(id: str) -> LawText:
    ident = _ident(id)
    if len(ident) < 3:
        raise BadRequest("The West Virginia Code site has no page with a whole article or chapter. Read an article's "
                         "sections with get_legislation_toc (id such as 11-21), then each one with "
                         "get_legislation_provision or get_legislation_text with a section id such as 11-21-1.")
    ch, art, sec = ident
    doc, url, text, head, repealed = await _section_doc(ch, art, sec)
    title = _chapter_title(doc, ch)
    return LawText(id=_canon(ch, art, sec), title=f"West Virginia Code, {title or 'chapter ' + ch}: {head}",
                   text=text, url=url, as_of="", metadata={"sections": "1"},
                   note=_note("The page says this section is Repealed." if repealed else ""))


async def get_legislation_toc(id: str) -> Toc:
    ident = _ident(id)
    if len(ident) == 3:
        raise BadRequest(f"'{_canon(*ident)}' is a section; read it with get_legislation_provision. A table of "
                         f"contents is for a chapter such as {ident[0]} or an article such as {ident[0]}-{ident[1]}.")
    ch = ident[0]
    url = _url(*ident)
    what = f"chapter {ch}" if len(ident) == 1 else f"article {ident[0]}-{ident[1]}"
    doc = await _page(url, what)
    chap = _chapter_title(doc, ch)
    if not chap:
        if doc.xpath("//div[@id='chpsel-container']/h3"):      # the soft 404: another chapter's page
            raise NotFound(f"West Virginia Code {what} was not found on the Legislature's code site (it answers a "
                           f"missing page with another chapter's page). Check {url}")
        raise SourceError(f"The Legislature's page for {what} is in a layout this adapter does not know; "
                          f"open {url}", 200)
    entries: list[TocEntry] = []
    if len(ident) == 1:
        for a in doc.xpath("//div[@id='results-box']/div[contains(concat(' ', normalize-space(@class), ' '), ' art-head ')]/a"):
            m = re.fullmatch(rf"/{re.escape(ch)}-({_CH})/", a.get("href") or "", re.I)
            label = _http.text(a)
            lm = re.match(rf"ARTICLE\s+({_CH})\.", label, re.I)
            if not m or not lm or lm[1].upper() != m[1].upper():
                raise SourceError(f"The Legislature's page for {what} held a row ({label or '?'}) that does not "
                                  f"match its link; nothing is returned. Open {url}", 200)
            entries.append(TocEntry(f"{label} [{ch}-{m[1].upper()}]", 0, ""))
        title, extra = f"West Virginia Code, {chap}", ("Each article's id is shown in square brackets; list its "
                                                       "sections with get_legislation_toc and that id.")
    else:
        art = ident[1]
        heads = doc.xpath(f"//div[@id='ah-{art}' and contains(concat(' ', normalize-space(@class), ' '), ' art-head ')]")
        if not heads:
            raise NotFound(f"West Virginia Code {what} was not found on the Legislature's code site. Check {url}")
        art_title = _http.text(heads[0])
        if not re.match(rf"ARTICLE\s+{re.escape(art)}\.", art_title, re.I):
            raise SourceError(f"The Legislature's page for {what} showed {art_title or 'no article heading'} "
                              f"instead; nothing is returned. Open {url}", 200)
        for a in doc.xpath(f"//div[@data-id='ah-{art}' and contains(concat(' ', normalize-space(@class), ' '), ' sec-head ')]/a"):
            label = _http.text(a)
            lm, hm = _HEAD.match(label), re.fullmatch(rf"/({_CH})-({_CH})-({_SEC})/", a.get("href") or "", re.I)
            # the link decides the id; a heading that names another section than its link is a fault, but a heading the
            # parser cannot read (the site's rows are not uniform) is shown as it is
            if not hm or (hm[1].upper(), hm[2].upper()) != (ch, art) or (lm and _canon(*lm.groups()) != _canon(*hm.groups())):
                raise SourceError(f"The Legislature's page for {what} held a row ({label or '?'}) that does not "
                                  f"match its link; nothing is returned. Open {url}", 200)
            entries.append(TocEntry(_http.clean(label.replace("\ufeff", "")), 0, _canon(*hm.groups())))
        title, extra = f"West Virginia Code, {chap} {art_title}", "Rows marked Repealed are listed as the page shows them."
    if not entries:
        raise SourceError(f"The Legislature's page for {what} has no list of {'articles' if len(ident) == 1 else 'sections'} "
                          f"in a layout this adapter knows; open {url}", 200)
    return Toc(id="-".join(ident), title=title, url=url, entries=entries, note=_note(extra))
