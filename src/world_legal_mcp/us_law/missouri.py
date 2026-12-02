"""Revised Statutes of Missouri (RSMo), live from the Missouri Revisor of Statutes website (revisor.mo.gov). UNOFFICIAL.

Checked 2026-12-02 (13 requests to revisor.mo.gov; the saved pages are the evidence). Everything below is from those pages:
  * robots.txt: https://revisor.mo.gov/robots.txt answers HTTP 301 to /main/Home.aspx, which is the home page (HTML), so
    the site publishes no robots rules and no Crawl-delay. Section pages carry <meta name="robots" content="index,
    nofollow" />, chapter pages "noindex, follow"; this module follows no link it finds, it builds each address itself.
  * Terms: the About page has a heading "Terms of use" and under it only the words "Terms of Use: TBD". The "Notices"
    heading on that page is empty. Home, Help and About end with "\u00a9Missouri Legislature, all rights reserved."
    (the page has the HTML entity &copy;, the copyright sign). No page read says anything about copying, reuse, automated access, commercial use or
    AI use. Not read: JCLR.aspx and Info.aspx. The survey's phrase about headnotes and annotations being used "by
    permission" was not found on any page read. So the licence is "Not stated", commercial_use and ai_use are None.
    The maintainer's rule applies (no terms and a government site: citizens can use it); the "all rights reserved" line
    and the unfinished terms page are disclosed on every answer.
  * Official or not: FAQ.aspx, "Are the statutes on this website the official statutes in force in Missouri?": "No. The
    original rolls as enacted by the General Assembly and deposited in the Secretary of State's office are the official
    statutes of Missouri." and "the statutes posted on this website are an uncertified and unofficial posting of RSMo and
    are intended for informational purposes only. They are as accurate and complete as the Revisor can make them, but
    they are not the official statutes of the state, and should not be treated as such." Home and About also carry the
    banner "Official Website for the Revised Statutes of Missouri" (it names the site, not the text). The FAQ answer is
    specific, so SOURCE.official is False and every answer says so.
  * Bot rule (the site's nofish page, the page every missing id leads to): "The system tracks cumulative accesses by IP
    address, as well as recent accesses. Recent accesses are tracked over a thirty second interval. If the time between
    accesses is shorter than one second multiple times in that thirty second interval you might see this page." and
    "Trying to access pages that don't exist will be directed here." MIN_INTERVAL is 2.0 s because the site's
    own rule counts accesses under one second apart (above the project default of 0.25 s; no Crawl-delay exists). The
    gaps between the research requests were not all that large, so the check does not prove 2 s is safe.
  * A missing id costs TWO server hits that the throttle does not space: the 302 to /Main/nofish.aspx and the nofish
    page itself (httpx follows the redirect inside one call). The site counts hits under 1 s several times in 30 s, so
    a few missing ids in a row can bring the block page. The NotFound message says so.
  * Pages (GET, no key, no form):
      one section  /main/OneSection.aspx?section=565.020   title "... RSMo Section 565.020"; div.norm holds
          <p class="norm"><span class="bold">  565.020.  HEADNOTE. — </span>1.  text</p>, further <p class="norm">
          paragraphs, then <div class="foot"> (law line "(L. 1983 S.B. 276, ...)", "Effective 7-13-16", "CROSS REFERENCE:",
          court annotations); span#effdt "Effective -  13 Jul 2016, 2 histories"
      repealed section 1.022: div.norm holds only <span class="bold">  1.022.  (Repealed L. 1975 H.B. 945 § 1)</span>
      chapter list /main/OneChapter.aspx?chapter=1   div "Title I LAWS AND STATUTES" + text "Chapter 1 <name>", then one
          table: rows "1.010" link PageSelect.aspx?section=1.010&bid=..., headnote (long ones cut with "..."), the
          effective date "(8/28/2015)"; a row with one text cell and no link is a group heading
    A missing section or chapter is a 302 to /Main/nofish.aspx (HTTP 200, "NO FISHING!"), not a 404.
  * Cut: the whole div.foot. The Revisor says the headnote "is not part of the law, and therefore has no legal
    significance whatsoever"; it is kept in the heading line only, as the section's caption.
  * Not seen, so not guessed: a transferred section, a section with a table or form, a section with a future effective
    date (the chapter list shows such dates; which version OneSection shows is unknown), a chapter with letters, the
    word search (an ASP.NET form POST, not used: this module has no search), how the site tells "does not exist" from
    "you are going too fast" (the nofish page prints "Speeding: n"). What that counter means is this module's reading,
    unproven: n > 0 is treated as too fast (SourceError), n == 0 as a missing id (NotFound), and a page whose counter is
    missing or unparseable is a SourceError, never NotFound.
"""
from __future__ import annotations

import re
from urllib.parse import urlsplit

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "revisor.mo.gov"
MIN_INTERVAL = {HOST: 2.0}
BASE = f"https://{HOST}"
MAX_BYTES = 5 * 2**20

UNOFFICIAL = ("The Missouri Revisor of Statutes says the statutes on its website are \"an uncertified and unofficial "
              "posting of RSMo and are intended for informational purposes only\" and \"are not the official statutes of "
              "the state\"; it points to the certified RSMo sets and supplements "
              "(https://revisor.mo.gov/main/FAQ.aspx).")
TERMS = ("The site's Terms of Use page says only \"Terms of Use: TBD\" and its pages end with "
         "\"\u00a9Missouri Legislature, all rights reserved.\"; no reuse terms are stated.")

SOURCE = Source(
    "Revised Statutes of Missouri (Missouri Revisor of Statutes website, unofficial)", f"{BASE}/main/Home.aspx",
    covers=("legislation",), official=False,
    licence="Not stated: the Terms of Use page says only \"Terms of Use: TBD\"; the pages end with "
            "\"\u00a9Missouri Legislature, all rights reserved.\"",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="the site says it tracks accesses by IP address and shows a block page if the time between accesses is "
               "shorter than one second multiple times in thirty seconds; spacing here is 2 s (a missing id is two hits the throttle does not space); no 429 seen in the 13 "
               "requests of the 2026-12 check; robots.txt redirects to the home page (no rules, no Crawl-delay)",
    terms_url=f"{BASE}/main/About.aspx",
    warning=UNOFFICIAL + " " + TERMS + " This source has no word search.")

_SEC = r"\d{1,3}\.[0-9][0-9A-Z-]{2,9}"
_SECTION = re.compile(_SEC)
_CHAPTER = re.compile(r"\d{1,3}")
_CITE = re.compile(r"(?i)^(?:(?:v\.?\s*a\.?\s*m\.?\s*s\.?|r\.?\s*s\.?\s*mo\.?|mo\.?\s*rev\.?\s*stat\.?(?:\s*ann\.?)?|"
                   r"mo\.?\s*ann\.?\s*stat\.?|rsmo)\s*)")
_HEAD = re.compile(rf"^({_SEC})\.\s+(.+)$")
_EFFDT = re.compile(r"Effective\s*-\s*(\d{1,2}\s+[A-Z][a-z]{2}\s+\d{4})")
_SPEEDING = re.compile(r"Speeding:\s*(\d+)")
_INLINE = {"a", "span", "i", "b", "em", "strong", "u", "sub", "sup", "br", "font", "small", "big"}


def _flat(el) -> str:
    """Text of an element with inline children joined without added spaces (a <br> is one space)."""
    out = el.text or ""
    for c in el:
        if isinstance(c.tag, str):
            out += " " if c.tag == "br" else _flat(c)
        out += c.tail or ""
    return out


def _norm(s: str) -> str:
    return " ".join(s.split())


def _table_block(div) -> str:
    """Text of the one layout seen for a table inside a section: <div> holding <p class=tiny> (only a soft hyphen),
    <div align=center> with one plain <table> of <tr><td> rows, and a second tiny <p>. A row becomes a line, its cells
    are joined with " | ". Anything else raises, so no cell text is dropped or guessed."""
    kids = list(div)
    if (div.attrib or len(kids) != 3 or [k.tag for k in kids] != ["p", "div", "p"]
            or any(k.get("class") != "tiny" or len(k) or _norm((k.text or "").replace("\u00ad", "")) for k in (kids[0], kids[2]))
            or dict(kids[1].attrib) != {"align": "center"} or len(kids[1]) != 1 or kids[1][0].tag != "table"):
        raise ValueError("table wrapper")
    if (kids[1].text or "").strip() or (kids[1][0].tail or "").strip():
        raise ValueError("table wrapper text")
    rows = list(kids[1][0])
    if not rows or any(r.tag != "tr" or (r.text or "").strip() or (r.tail or "").strip() for r in rows):
        raise ValueError("table rows")
    lines = []
    for r in rows:
        cells = list(r)
        if not cells or any(c.tag != "td" or c.get("colspan") or c.get("rowspan") or (c.tail or "").strip()
                            for c in cells):
            raise ValueError("table cells")
        if any(d.tag not in _INLINE for c in cells for d in c.iterdescendants()):
            raise ValueError("table cell content")
        lines.append(" | ".join(_norm(_flat(c)) for c in cells))
    return "\n".join(lines)


# --------------------------------------------------------------------------- inputs
def _chapter(id_: str) -> str:
    s = _http.clean(id_)
    s = re.sub(r"(?i)^(?:chapter|ch\.?)\s*", "", s)
    if not _CHAPTER.fullmatch(s):
        raise BadRequest(f"A Missouri Revised Statutes law id is a chapter number such as 1, 565 or 400 (got {id_!r}).")
    return str(int(s))


def _section(label: str) -> tuple[str, str]:
    """(section number, subsection part as typed or "")."""
    s = _http.clean(label)
    s = _CITE.sub("", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip().upper()
    m = re.fullmatch(rf"({_SEC})((?:\.\d{{1,2}})?(?:\s*\([0-9A-Z]{{1,4}}\)){{0,6}})", s)
    if m:
        return m[1], m[2].strip()
    if _CHAPTER.fullmatch(s):
        raise BadRequest(f"'{s}' is a chapter, not a section. A provision is a section number such as {s}.010; for the "
                         f"list of the chapter's sections use get_legislation_toc with the id {s}.")
    raise BadRequest(f"A Missouri Revised Statutes provision is a section number such as 1.010, 565.020 or 400.2A-103 "
                     f"(got {label!r}). Other shapes were not seen on the site and are not guessed.")


# --------------------------------------------------------------------------- fetching
def _note(extra: str = "") -> str:
    return ((extra + " " if extra else "") + UNOFFICIAL + " " + TERMS + " Read live from revisor.mo.gov; the page "
            "gives no single \"current through\" date.")


async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Missouri Revisor's site could not be reached for {what} ({type(e).__name__}); "
                          "try again shortly", "network") from None
    if (r.url.host or "").lower() != HOST:
        raise SourceError(f"The Missouri Revisor's site sent {what} to another host; nothing is returned. Open {url}",
                          r.status_code)
    if r.url.path.lower().endswith("/nofish.aspx"):
        sp = _SPEEDING.search(r.text)
        if not sp:
            raise SourceError(f"The Missouri Revisor's site showed its \"NO FISHING!\" page for {what} without a "
                              "readable Speeding counter, so it cannot be told whether the id does not exist or the "
                              f"requests came too fast; nothing is returned. Check {url}", r.status_code)
        if int(sp[1]) > 0:
            raise SourceError(f"The Missouri Revisor's site showed its block page for {what} and counts requests that "
                              "came too fast; wait a minute and try again", r.status_code)
        raise NotFound(f"{what}: the Missouri Revisor's site answered its \"NO FISHING!\" page (Speeding: 0), which it "
                       f"uses for a section or chapter that does not exist (and for requests that come too fast). A "
                       "missing id costs two requests to the site (the redirect and the page) and the throttle does not "
                       "space them (not spaced); the site counts requests under one second apart several times in "
                       f"thirty seconds, so do not try many missing ids in a row. Check {url}")
    if r.status_code == 404:
        raise NotFound(f"{what}: the Missouri Revisor's site says it could not be found (HTTP 404). Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Missouri Revisor's site failed for {what} (HTTP {r.status_code})", r.status_code)
    return r


def _doc(r, what: str, url: str):
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The Missouri Revisor's page for {what} could not be read (empty or not a web page); "
                          f"open {url}", r.status_code) from None


# --------------------------------------------------------------------------- provision
async def get_legislation_provision(id: str, provision: str) -> Provision:
    ch = _chapter(id)
    num, sub = _section(provision)
    if num.split(".")[0] != ch:
        raise BadRequest(f"Section {num} is in chapter {num.split('.')[0]}, not chapter {ch}. "
                         f"Use id {num.split('.')[0]} for it, or a section of chapter {ch}.")
    url = f"{BASE}/main/OneSection.aspx?section={num}"
    r = await _get(url, f"section {num}")
    doc = _doc(r, f"section {num}", url)
    odd = SourceError(f"The Missouri Revisor's page for section {num} is not in a layout this adapter knows; nothing is "
                      f"returned. Open {url}", r.status_code)
    try:
        title = _norm("".join(doc.xpath("//head/title//text()")))
        if not title.endswith(f"RSMo Section {num}"):
            raise ValueError("title")
        links = doc.xpath("//p[@title='Return to section list for Chapter " + ch + "']/a/@href")
        if len(links) != 1 or not links[0].endswith(f"chapter={ch}"):
            raise ValueError("chapter link")
        eff = [_EFFDT.search(_norm(_http.text(e))) for e in doc.xpath("//span[@id='effdt']")]
        if len(eff) != 1 or not eff[0]:
            raise ValueError("effective date")
        blocks = doc.xpath("//div[@class='norm' and (./p[@class='norm'] or ./span[@class='bold'])]")
        if len(blocks) != 1:
            raise ValueError("block")
        block = blocks[0]
        paras, bolds, foot_seen = [], [], False
        parts = []          # the text blocks in page order: a <p> element, or a table already turned into text
        for el in block:
            tag, cls = el.tag, el.get("class", "")
            if foot_seen:
                raise ValueError("after footnotes")
            if tag == "div" and cls == "foot":
                foot_seen = True
            elif tag == "p" and cls == "norm":
                paras.append(el)
                parts.append(el)
            elif tag == "div" and not cls:
                parts.append(_table_block(el))
            elif tag == "span" and cls == "bold":
                bolds.append(el)
            else:
                raise ValueError("element")
        for el in [d for p in paras + bolds for d in p.iterdescendants()]:
            if el.tag not in _INLINE:
                raise ValueError("nested element")
        # heading: the bold span, alone (repealed) or the first thing inside the first paragraph
        if bolds and not paras:
            span = bolds[0]
        elif not bolds and paras and paras[0].xpath("./span[@class='bold']"):
            span = paras[0].xpath("./span[@class='bold']")[0]
        else:
            raise ValueError("heading")
        head = _norm(_flat(span))
        hm = _HEAD.match(head)
        if not hm or hm[1] != num:
            raise ValueError("heading number")
        rest = hm[2]
        gone = not paras
        if gone and parts:
            raise ValueError("table without paragraphs")
        if gone:
            if not rest.startswith("("):
                raise ValueError("no text and not a repeal marker")
            caption = rest
        else:
            if not rest.endswith("—") or not rest[:-1].strip():
                raise ValueError("headnote")
            caption = rest[:-1].strip()
        body = []
        if paras:
            span.drop_tree()
            for p in parts:
                t = p if isinstance(p, str) else _norm(_flat(p))
                if t:
                    body.append(t)
            if not body:
                raise ValueError("empty")
    except SourceError:
        raise
    except Exception:
        raise odd from None
    how = ""
    if gone:
        how = ("The site shows this section as repealed or otherwise no longer text; only its heading is shown. ")
    if sub:
        how += (f"The whole section {num} is returned; the subsection asked for ({sub}) was not isolated. ")
    note = _note(how + f"This is the version the page shows, which it marks \"Effective - {eff[0][1]}\". The "
                 "footnotes (the history line, effective-date and cross-reference lines, prior revisions and court "
                 "annotations) are left out. The headnote in the heading is the Revisor's editorial summary; the site "
                 "says \"The headnote is not part of the law\".")
    return Provision(law_id=ch, law_title=f"Revised Statutes of Missouri, Chapter {ch}", provision=num,
                     text=f"**{num} {caption}**" + ("\n\n" + "\n\n".join(body) if body else ""), url=url, as_of="",
                     note=note)


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    ch = _chapter(id)
    url = f"{BASE}/main/OneChapter.aspx?chapter={ch}"
    r = await _get(url, f"chapter {ch}")
    doc = _doc(r, f"chapter {ch}", url)
    odd = SourceError(f"The Missouri Revisor's page for chapter {ch} is not in a layout this adapter knows; nothing is "
                      f"returned. Open {url}", r.status_code)
    try:
        if not _norm("".join(doc.xpath("//head/title//text()"))).endswith(f"RSMo Chapter {ch}"):
            raise ValueError("title")
        heads = doc.xpath("//div[./a[@title='full headnotes']]")
        if len(heads) != 1:
            raise ValueError("heading")
        h = heads[0]
        title_line = _norm(" ".join(h.xpath("./p[1]//text()")))
        cm = re.fullmatch(rf"Chapter {ch}\s+(.+?)(?:\s*[^\w\s'.,&()-]+)*", _norm(" ".join(h.xpath("./text()"))))
        if not cm or not title_line.startswith("Title "):
            raise ValueError("chapter heading")
        name = cm[1]
        tables = h.xpath("./following-sibling::table[1]")
        if not tables:
            raise ValueError("table")
        entries: list[TocEntry] = []
        level = 0
        for tr in tables[0].xpath(".//tr"):
            cells = tr.xpath("./td")
            links = tr.xpath(".//a[contains(@href, 'PageSelect.aspx?section=')]")
            if links:
                lm = re.fullmatch(rf"/main/PageSelect\.aspx\?section=({_SEC})&bid=\d+&hl=", links[0].get("href", ""))
                label = _norm(_http.text(links[0]))
                if not lm or lm[1] != label or label.split(".")[0] != ch or len(cells) < 2:
                    raise ValueError("row")
                entries.append(TocEntry(f"{label} {_norm(_http.text(cells[1]))}", level, label))
            else:
                texts = [_norm(_http.text(c)) for c in cells]
                if sum(1 for t in texts if t) != 1:
                    raise ValueError("heading row")
                entries.append(TocEntry([t for t in texts if t][0], 0, ""))
                level = 1
        if not any(e.provision for e in entries):
            raise ValueError("no rows")
    except SourceError:
        raise
    except Exception:
        raise odd from None
    return Toc(id=ch, title=f"Revised Statutes of Missouri, Chapter {ch} {name} ({title_line})", url=url, entries=entries,
               note=_note("Only sections in force are listed; repealed and transferred ones are not (the site has a "
                          "separate list). The date after each caption is the effective date the site shows. The site "
                          "cuts long headnotes in this list with \"...\"."))
