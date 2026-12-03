"""Illinois Compiled Statutes (ILCS), read live from the General Assembly's file repository (ftp.ilga.gov). UNOFFICIAL.

Checked 2026-12-03 (13 requests to ftp.ilga.gov and 9 to www.ilga.gov in the research; this module touches only
ftp.ilga.gov; the saved pages are the evidence). Everything below is from those pages:
  * robots.txt: https://ftp.ilga.gov/robots.txt (610 bytes) and https://www.ilga.gov/robots.txt (828 bytes) are not
    identical. Both say, for all agents, "Disallow: /account", "/admin", "/search", "/api" and "Crawl-delay: 10";
    fontes is not a named bot. /ILCS/ is not disallowed. Only the www file carries the closing comment "Automated systems
    should prefer the file repository above (https://ftp.ilga.gov/) instead of repeatedly crawling the interactive
    website."; the ftp file has no such comment. This module reads ftp.ilga.gov only and MIN_INTERVAL is the
    Crawl-delay, 10 s.
  * Terms: the Disclaimers page (https://www.ilga.gov/Disclaimers, "Privacy, Security, and Legal Notices (April 2002)")
    says "These notices apply only to the Illinois General Assembly website." and "All sub-strings are part of this
    website." (the example sub-string it gives is www.ilga.gov/agencies/lis). Nothing read ties these notices to
    ftp.ilga.gov, a different host, and the ftp pages saved carry no notice of their own. The page also says "This
    website is provided as a public service. Access is subject to the following terms and conditions, which you
    expressly accept by using this site." and then covers privacy, logs, liability and "no warranty"; it says nothing
    on reuse, copying, automated access, commercial use or AI use. Every www page ends "ILGA.gov | All Rights Reserved"
    (the ftp pages saved do not). The terms found are silent, so the licence is "Not stated", commercial_use and ai_use
    are None, and it is not known that the notices cover the file repository at all.
  * Official or not: https://ftp.ilga.gov/ILCS/aReadMe/aReadMe.txt says "The only official copy of the law is the
    printed copy maintained by the Secretary of State's office." and "The provisions have NOT been edited for
    publication, and are NOT in any sense the \"official\" text of the Illinois Compiled Statutes as enacted into law.
    ... This site should not be cited as an official or authoritative source." So SOURCE.official is False.
  * Currency: the same readme says "This FTP site contains a static copy of the Illinois Compiled Statutes in HTML
    format. It was updated on 10/30/2026 with all Public Acts through 104-854. More recent Public Acts and updated
    statutes can be found on the Illinois General Assembly's website (www.ilga.gov) soon after they become law." and
    "This FTP site is generally updated in the Fall of each year." The repository's home page says it is synchronized
    once a day; the two statements disagree and this module goes by the readme, which is tied to the statutes. The
    module reads the readme and uses its date as as_of (a real calendar date only). The first section or list read in
    a process therefore costs a second request, 10 s after the first, so it takes about 20 s. A readme that was read is
    kept for 6 h; a failure is not kept: that answer has an empty as_of and says so, and the next call asks again.
  * Repealed sections: the readme says "If a Section was repealed on or after January 1, 1993, a notation to that
    effect should appear instead of text of the repealed Section." ("should appear" is not a guarantee). Before that a
    repealed section may have no file, so a 404 cannot tell a section that never existed from one repealed before 1993.
    One repealed Act was seen absent (720 ILCS 105, which the website lists); the readme does not say repealed Acts are
    left out, and no other repealed Act was checked.
  * Pages are decoded as cp1252 (as the readme is: it has a 0x92 apostrophe); a U+FFFD after decoding fails closed.
  * Reached only through the user's US VPN in the 2026-12 survey (earlier surveys timed out without it); not re-tested
    without it. If the site cannot be reached, the answer is a failure, never a substitute.
  * Pages (GET, no key):
      one section  /ILCS/Ch%20{CCCC}/Act%20{AAAA}/{CCCC}{AAAA}0K{section}.html   CCCC, AAAA zero-padded to four digits,
          then a fifth digit 0 (the readme: 00050 is Act 5, 00055 is Act 5.5). 720 ILCS 5/9-1 is
          /ILCS/Ch%200720/Act%200005/072000050K9-1.html. HTML 4 tables of <code><font> runs: the first line is
          "(720 ILCS 5/9-1) (from Ch. 38, par. 9-1)" (the cite, then the legacy cite), the second "Sec. 9-1. First degree
          murder." then the text, and the last line "(Source: P.A. 103-51, eff. 1-1-24; ...)". A line that the page
          wraps goes on in a nested table (one row, an indent cell and a cell with the rest of the line).
          A renumbered section is a stub: "Sec. 9-3.1. (Renumbered)." and "(Source: Renumbered by P.A. 96-710, ...)".
      act listing  /ILCS/Ch%20{CCCC}/Act%20{AAAA}/   an IIS directory listing, 112 KB for 720 ILCS 5 (923 links: the act
          title file ...0F.html, article headings ...0H<name>.html, sections ...0K<section>.html). The listing is in
          file-name order, not statutory order (the readme says the order cannot be read from the names).
    A missing section or act is an IIS 404 page ("404 - File or directory not found.").
  * Not seen, so not guessed: the directory name of an act with a decimal number (5.5): the readme gives the file name
    form but no listing showed such a directory, so a decimal act id is refused; a section whose number has a space or
    other punctuation (the readme says they exist), which is refused; a section with a table, a form or an image; the
    order of the section list; the caption of a section in the list (it needs one request per section). There is no
    word search (the website's search is disallowed by robots.txt).
"""
from __future__ import annotations

import re
import time
from datetime import date
from urllib.parse import quote, unquote

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "ftp.ilga.gov"
MIN_INTERVAL = {HOST: 10.0}
BASE = f"https://{HOST}/ILCS"
README = f"{BASE}/aReadMe/aReadMe.txt"
MAX_BYTES = 5 * 2**20
_TTL = 6 * 3600.0

UNOFFICIAL = ("The Illinois General Assembly's file repository says \u201cThe only official copy of the law is the printed "
              "copy maintained by the Secretary of State\u2019s office.\u201d and that the provisions \u201care NOT in any "
              "sense the \"official\" text of the Illinois Compiled Statutes as enacted into law\u201d and \u201cshould not "
              "be cited as an official or authoritative source\u201d (https://ftp.ilga.gov/ILCS/aReadMe/aReadMe.txt).")
STATIC = ("It is \u201ca static copy\u201d that \u201cis generally updated in the Fall of each year\u201d, so it can lag the "
          "General Assembly's website (www.ilga.gov) and recent Public Acts; the readme says \u201cMore recent Public Acts "
          "and updated statutes can be found on the Illinois General Assembly's website\u201d.")
TERMS = ("The terms are silent on reuse and automated access: the Disclaimers page "
         "(https://www.ilga.gov/Disclaimers) says \u201cThese notices apply only to the Illinois General Assembly "
         "website.\u201d and \u201cAll sub-strings are part of this website.\u201d, and nothing read ties those notices to "
         "ftp.ilga.gov, so it is not known that they cover the file repository. They say \u201cThis website is provided "
         "as a public service.\u201d and nothing about copying; the www pages end \u201cAll Rights Reserved\u201d. The "
         "www robots.txt recommends the file repository for automated systems (the ftp robots.txt has no such comment "
         "and the two files are not identical); both give a 10 second Crawl-delay.")
REPEALED = ("A section the repository does not hold gives a 404, which cannot tell a section that never existed from one "
            "repealed before 1 January 1993: the readme says that for a Section repealed on or after that date "
            "\u201ca notation to that effect should appear instead of text of the repealed Section\u201d, which is not a "
            "guarantee. One repealed Act that the website lists (720 ILCS 105) was not found in the repository; the "
            "readme does not say repealed Acts are left out, and no other repealed Act was checked.")
VPN = "In the 2026-12 survey the site answered only through a US VPN (not re-tested without it), so it may not answer from outside the United States."
COST = ("The first section or list read in a process also reads the readme (a second request), and requests to this "
        "host are spaced 10 seconds apart, so that first answer takes about 20 seconds; a readme that could not be "
        "read is asked for again on the next call.")

SOURCE = Source(
    "Illinois Compiled Statutes (Illinois General Assembly file repository ftp.ilga.gov, unofficial static copy)",
    f"{BASE}/", covers=("legislation",), official=False,
    licence="Not stated: the Disclaimers page (www only) says nothing on reuse; the www pages end "
            "\"All Rights Reserved\"",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="robots.txt of ftp.ilga.gov says Crawl-delay: 10; spacing here is 10 s; the first read in a process "
               "costs a second request (the readme); no 429 seen in the 22 requests of the 2026-12 check",
    terms_url="https://www.ilga.gov/Disclaimers",
    warning=UNOFFICIAL + " " + STATIC + " " + TERMS + " " + REPEALED + " " + COST + " " + VPN +
    " This source has no word search.")

_ID = re.compile(r"(?i)^(?:chapter\s*|ch\.?\s*)?(\d{1,4})(?:\s*ILCS\s*|\s*/\s*|\s+)(\d{1,4}(?:\.\d+)?)\s*/?$")
_SEC = r"\d[0-9A-Za-z]*(?:[.\-][0-9A-Za-z]+)*"
_SECTION = re.compile(_SEC)
_PROV = re.compile(rf"(?i)^(?:(?:(\d{{1,4}})\s*ILCS\s*(\d{{1,4}}(?:\.\d+)?)\s*/)\s*)?(?:(?:section|sec\.?|§+)\s*)?"
                   rf"({_SEC})((?:\s*\([0-9A-Za-z]{{1,4}}\)){{0,6}})$")
_CITE_LINE = re.compile(r"^\((\d{1,4}) ILCS (\d{1,4}(?:\.\d+)?)/(" + _SEC + r")\)((?:\s*\([^()]*\))*)$")
_HEAD = re.compile(r"^Sec\.\s+(\S+?)\.(?:\s+(.*))?$")
_README_DATE = re.compile(r"It was updated on (\d{1,2})/(\d{1,2})/(\d{4}) with all Public Acts through ([0-9]+-[0-9]+)")
_FILE = re.compile(r"^(\d{4})(\d{4})0([FHK])(.*)\.html$")
_README_CACHE: dict = {}
_LISTING: dict = {}


# --------------------------------------------------------------------------- inputs
def _act(id_: str) -> tuple[int, int]:
    s = _http.clean(id_)
    m = _ID.fullmatch(s)
    if not m:
        raise BadRequest(f"An Illinois Compiled Statutes law id is a chapter and an Act such as \"720 ILCS 5\" "
                         f"(Criminal Code of 2012) or \"35 ILCS 5\" (got {id_!r}).")
    if "." in m[2]:
        raise BadRequest(f"Act {m[2]} has a decimal number. The repository's directory name for such an Act was not seen "
                         "(the readme gives only the file-name form), so it is not guessed and nothing is fetched. "
                         "Open https://ftp.ilga.gov/ILCS/ to find it.")
    ch, act = int(m[1]), int(m[2])
    if not 1 <= ch <= 999 or not 1 <= act <= 9999:
        raise BadRequest(f"Chapter {ch} or Act {act} is out of range (chapters 1 to 999, Acts 1 to 9999); "
                         "the repository lists chapters 5 to 820.")
    return ch, act


def _provision(label: str, ch: int, act: int) -> tuple[str, str]:
    """(section number as typed, subsection part as typed or "")."""
    s = _http.clean(label)
    m = _PROV.fullmatch(s)
    if not m:
        raise BadRequest(f"An Illinois Compiled Statutes provision is a section number such as 9-1 or 9-1.2, or the full "
                         f"cite \"720 ILCS 5/9-1\" (got {label!r}). Section numbers with spaces or other punctuation "
                         "were not seen in a fetched page and are not guessed.")
    if m[1] and (int(m[1]), float(m[2])) != (ch, float(act)):
        raise BadRequest(f"{label!r} names {int(m[1])} ILCS {m[2]}, not {ch} ILCS {act}; use the matching id.")
    return m[3], re.sub(r"\s+", "", m[4] or "")


def _url_dir(ch: int, act: int) -> str:
    return f"{BASE}/Ch%20{ch:04d}/Act%20{act:04d}/"


# --------------------------------------------------------------------------- fetching
async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Illinois General Assembly's file repository could not be reached for {what} "
                          f"({type(e).__name__}); try again shortly. {VPN}", "network") from None
    if (r.url.host or "").lower() != HOST:
        raise SourceError(f"The Illinois file repository sent {what} to another host; nothing is returned. Open {url}",
                          r.status_code)
    if r.status_code in (301, 302, 303, 307, 308):
        raise SourceError(f"The Illinois file repository redirected {what} instead of answering; nothing is returned. "
                          f"Open {url}", r.status_code)
    if r.status_code == 404:
        raise NotFound(f"{what}: the Illinois file repository says it is not there (HTTP 404). {REPEALED} Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Illinois file repository failed for {what} (HTTP {r.status_code})", r.status_code)
    return r


async def _snapshot() -> tuple[str, str, str]:
    """(ISO date, "104-854", the date as the readme writes it) from the readme; kept only when it was read. A failure
    gives ("", "", "") for this call only and is not kept."""
    hit = _README_CACHE.get("v")
    if hit and time.monotonic() - hit[0] < _TTL:
        return hit[1]
    try:
        r = await _http.get(README, max_bytes=64 * 1024, follow_redirects=False)
        if r.status_code == 200 and (r.url.host or "").lower() == HOST:
            m = _README_DATE.search(" ".join(r.content.decode("cp1252", "replace").split()))
            if m:
                val = (date(int(m[3]), int(m[1]), int(m[2])).isoformat(), m[4], f"{m[1]}/{m[2]}/{m[3]}")
                _README_CACHE["v"] = (time.monotonic(), val)
                return val
    except Exception:
        pass
    return ("", "", "")


def _note(extra: str, snap: tuple[str, str, str]) -> str:
    if snap[0]:
        cur = (f"The repository's readme says \u201cIt was updated on {snap[2]} with all Public Acts through "
               f"{snap[1]}.\u201d (as_of is that date, {snap[0]}); later Public Acts are not in it.")
    else:
        cur = ("The repository's readme date could not be read, so this answer has no \"as of\" date; the copy is "
               "updated only in the Fall of each year.")
    return (extra + " " if extra else "") + cur + " " + UNOFFICIAL + " " + STATIC + " " + TERMS + " " + REPEALED


def _decode(r) -> str:
    """The page as cp1252 (the readme's encoding); a replacement character means a byte that is not cp1252."""
    text = r.content.decode("cp1252", "replace")
    if "\ufffd" in text:
        raise ValueError("undecodable byte")
    return text


# --------------------------------------------------------------------------- section page
def _flat(el) -> str:
    out = el.text or ""
    for c in el:
        if isinstance(c.tag, str):
            out += " " if c.tag == "br" else _flat(c)
        out += c.tail or ""
    return out


def _norm(s: str) -> str:
    return " ".join(s.split())


def _div_runs(div, add, split) -> None:
    """The <code> runs of one <div>: a <br> ends a line."""
    if (div.text or "").strip() or div.attrib.get("align") != "justify":
        raise ValueError("div")
    for el in div:
        if el.tag == "code":
            if any(d.tag not in ("font", "br") for d in el.iterdescendants()):
                raise ValueError("code content")
            add(_flat(el))
        elif el.tag == "br":
            split()
        elif el.tag == "p" and not len(el) and not (el.text or "").strip():
            pass
        else:
            raise ValueError("element")
        if (el.tail or "").strip():
            raise ValueError("stray text")
        add(el.tail or "")


def _lines(doc) -> list[str]:
    """The page's lines. A top-level row with a <div> starts a new line (and each <br> in it); a top-level row that is a
    nested table (an indent cell and a text cell) continues the line before it. Any other shape raises."""
    tables = doc.xpath("//body/table")
    if len(tables) != 1 or len(doc.xpath("//body/*")) != 1 or (doc.xpath("//body/text()") and
                                                                 "".join(doc.xpath("//body/text()")).strip()):
        raise ValueError("body")
    rows = tables[0].xpath("./tr")
    if not rows or tables[0].xpath("./*[not(self::tr)]"):
        raise ValueError("rows")
    out: list[str] = []
    cur = [""]

    def add(s):
        cur[0] += s

    def split():
        out.append(cur[0])
        cur[0] = ""

    for row in rows:
        cells = row.xpath("./td")
        if len(cells) != 1 or len(row) != 1:
            raise ValueError("row cells")
        kids = list(cells[0])
        if (cells[0].text or "").strip() or len(kids) != 1:
            raise ValueError("cell")
        k = kids[0]
        if k.tag == "div":
            split()
            _div_runs(k, add, split)
        elif k.tag == "table":
            sub = k.xpath("./tr")
            if not sub or k.xpath("./*[not(self::tr)]"):
                raise ValueError("nested rows")
            for tr in sub:
                tds = tr.xpath("./td")
                if len(tds) != 2 or len(tr) != 2 or _norm("".join(tds[0].itertext())):
                    raise ValueError("nested cells")
                inner = list(tds[1])
                if len(inner) != 1 or inner[0].tag != "div" or (tds[1].text or "").strip():
                    raise ValueError("nested content")
                add(" ")
                _div_runs(inner[0], add, lambda: (_ for _ in ()).throw(ValueError("break in a continuation")))
        else:
            raise ValueError("cell element")
        if (k.tail or "").strip():
            raise ValueError("cell tail")
    split()
    return [x for x in (_norm(s) for s in out) if x]


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ch, act = _act(id)
    sec, sub = _provision(provision, ch, act)
    cite = f"{ch} ILCS {act}/{sec}"
    url = f"{_url_dir(ch, act)}{ch:04d}{act:04d}0K{quote(sec, safe='.-')}.html"
    r = await _get(url, cite)
    odd = SourceError(f"The Illinois file repository's page for {cite} is not in a layout this adapter knows; nothing "
                      f"is returned. Open {url}", r.status_code)
    try:
        doc = lhtml.fromstring(_decode(r))
        lines = _lines(doc)
        if len(lines) < 3:
            raise ValueError("too short")
        cm = _CITE_LINE.match(lines[0])
        if not cm or f"{int(cm[1])} ILCS {cm[2]}/{cm[3]}".casefold() != cite.casefold():
            raise ValueError("cite line")
        hm = _HEAD.match(lines[1])
        if not hm or hm[1].casefold() != sec.casefold():
            raise ValueError("heading number")
        if not (lines[-1].startswith("(Source:") and lines[-1].endswith(")")):
            raise ValueError("source line")
        caption, body, source = hm[2] or "", lines[2:-1], lines[-1]
        if any(x.startswith(("(Source:", "(Text of Section")) or _HEAD.match(x) for x in body):
            raise ValueError("more than one version of the section")
        if not body and not caption.startswith("("):
            raise ValueError("no text and not a stub")
    except SourceError:
        raise
    except Exception:
        raise odd from None
    snap = await _snapshot()
    how = ""
    if not body:
        how = "The repository shows this section as a stub (no text); only its heading and source line are shown. "
    if sub:
        how += f"The whole section {sec} is returned; the subsection asked for ({sub}) was not isolated. "
    how += (f"The page's first line reads \"{lines[0]}\". The history line is {source} The page's indentation of "
            "subsections is not kept; lines the page wraps are joined. ")
    head = f"Sec. {hm[1]}." + (f" {caption}" if caption else "")
    return Provision(law_id=f"{ch} ILCS {act}", law_title=f"Illinois Compiled Statutes, {ch} ILCS {act}",
                     provision=hm[1], text=f"**{head}**" + ("\n\n" + "\n\n".join(body) if body else ""), url=url,
                     as_of=snap[0], note=_note(how.strip(), snap))


# --------------------------------------------------------------------------- toc
def _key(sec: str):
    """Statute order: digit runs by value, except the digits after a dot, which are a decimal part and are compared as
    a string of digits ("05" before "1", "15" before "2")."""
    out, prev = [], ""
    for p in re.findall(r"\d+|[^\d]+", sec):
        out.append((0, 0, p) if p.isdigit() and prev.endswith(".") else (0, int(p), "") if p.isdigit()
                   else (1, 0, p.casefold()))
        prev = p
    return out


class _BadFile(ValueError):
    pass


async def get_legislation_toc(id: str) -> Toc:
    ch, act = _act(id)
    base = _url_dir(ch, act)
    hit = _LISTING.get(base)
    if hit and time.monotonic() - hit[0] < _TTL:
        secs, nheads, size = hit[1]
    else:
        r = await _get(base, f"the section list of {ch} ILCS {act}")
        odd = SourceError(f"The Illinois file repository's listing for {ch} ILCS {act} is not in a layout this adapter "
                          f"knows; nothing is returned. Open {base}", r.status_code)
        try:
            text = _decode(r)
            doc = lhtml.fromstring(text)
            if not text.rstrip().endswith("</html>") or "</pre>" not in text:
                raise ValueError("cut off")
            if _norm("".join(doc.xpath("//head/title//text()"))) != f"{HOST} - /ILCS/Ch {ch:04d}/Act {act:04d}/":
                raise ValueError("title")
            hrefs = doc.xpath("//pre//a/@href")
            parent = f"/ILCS/Ch%20{ch:04d}/"
            if not hrefs or hrefs[0] != parent:
                raise ValueError("parent link")
            secs, nheads = [], 0
            for h in hrefs[1:]:
                pre = f"/ILCS/Ch%20{ch:04d}/Act%20{act:04d}/"
                if not h.startswith(pre):
                    raise _BadFile(h)
                fm = _FILE.match(unquote(h[len(pre):]))
                if not fm or int(fm[1]) != ch or int(fm[2]) != act:
                    raise _BadFile(unquote(h[len(pre):]))
                if fm[3] == "K":
                    if not _SECTION.fullmatch(fm[4]):
                        raise _BadFile(unquote(h[len(pre):]))
                    secs.append(fm[4])
                elif fm[3] == "H":
                    nheads += 1
            if not secs or len(set(secs)) != len(secs):
                raise ValueError("no sections")
        except SourceError:
            raise
        except _BadFile as e:
            raise SourceError(f"The Illinois file repository's listing for {ch} ILCS {act} is not in a layout this "
                              f"adapter knows (the file name {e.args[0]!r} is not one it handles); nothing is "
                              f"returned. Open {base}", r.status_code) from None
        except Exception:
            raise odd from None
        secs.sort(key=_key)
        size = len(r.content)
        _LISTING[base] = (time.monotonic(), (secs, nheads, size))
    snap = await _snapshot()
    entries = [TocEntry(f"Sec. {s}", 0, s) for s in secs]
    return Toc(id=f"{ch} ILCS {act}", title=f"Illinois Compiled Statutes, {ch} ILCS {act}", url=base, entries=entries,
               note=_note(f"This list is one directory listing of {size // 1024} KB. It holds the section numbers only, "
                          "without captions (a caption needs one request per section) and without the Act's title or "
                          f"its {nheads} article-heading files. The repository lists files by name; the entries here "
                          "are sorted by number, with a decimal part such as .05 placed before .1, which is not always "
                          "the statute's own order (the readme says the order cannot be read from the names). Stub sections "
                          "(renumbered or repealed) are listed like the rest.", snap))
