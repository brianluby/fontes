"""New Jersey Statutes, live from the Legislature's statute database (lis.njleg.state.nj.us).

Checked 2026-12-03 (12 requests to the database hosts; the saved pages are the evidence):
  * robots.txt (https://njleg.state.nj.us/robots.txt, reached by redirect from lis.njleg.state.nj.us and
    pub.njleg.gov; https://www.njleg.gov/robots.txt says the same): "User-agent: *" and "Allow: /". No
    Crawl-delay, nothing about bots or AI.
  * Terms: the only written terms are the Disclaimer https://www.njleg.gov/disclaimer: "This information is provided
    free of charge to the public in compliance with Chapter 319 of the Laws of 1995 of New Jersey (C.52:11-78) ...
    There are no representations or warranties, express or implied, of any kind with regard to this information, and
    any use of this information is made at the risk of the user. The text of the statutes and Constitution of New
    Jersey are not annotated. The database may include laws that have not become operable due to unmet conditions,
    have expired, have been ruled inoperable by a court, or have otherwise become inoperable. Effective dates are not
    typically included." The footer of the same page says "(c) 2026 New Jersey Office of Legislative Services All
    rights reserved." Nothing read speaks to automated access, commercial use or AI use, so those stay None.
  * The database is a Folio NXT app (JavaScript). Two plain GET answers behind it are used, both allowed by robots.txt
    and both undocumented endpoints behind the website (not a documented API):
      list   .../nxt/gateway.dll/statutes/1?f=xmlcontents&command=getchildren&basepathid=<node path>&maxnodes=N
             XML. basepathid statutes/1 lists the titles ("TITLE 2C   THE NEW JERSEY CODE OF CRIMINAL JUSTICE");
             statutes/1/<title node> lists that title's sections as <n ct="text/xml" id=... t="2C:11-3  Murder.">.
      text   .../nxt/gateway.dll/statutes/1/<title node>/<section node>?f=templates&fn=document-frame.htm
             HTML: <div class="Headnotes"><div>2C:11-3  Murder.</div></div> and <div class="Normal-Level"> holding the
             text with <br> line breaks and the source line ("amended 1979, c.178 ...") at the end.
    The node numbers are sequential integers that change whenever the database is rebuilt, so they are never kept: a
    read is three requests (title list, the title's sections, the section). A section absent from its title's list is
    NotFound. The database holds current text only: repealed sections were not seen in it, so none is promised.
  * The page does not say it is the official version, and it states no edition date: as_of stays empty.
  * Id shapes: a title is 1 to 2 digits and up to two capital letters (1, 2C, 34A); a section is title, a colon,
    article, a dash, number ("2C:11-3", "39:4-50", "2C:1-4.1", "2C:11-3a"). Appendix A is not supported.
  * No search: the site's search is a JavaScript form and no results URL was seen, so none is offered.
"""
from __future__ import annotations

import re
from urllib.parse import quote

from lxml import etree
from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "lis.njleg.state.nj.us"
MIN_INTERVAL = {HOST: _http.DEFAULT_INTERVAL}
BASE = f"https://{HOST}/nxt/gateway.dll/"
VID = "Publish:10.1048/Enu"
MAX_BYTES = 5 * 2**20
DISCLAIMER = "https://www.njleg.gov/disclaimer"

NOTE = ("The Legislature's statute database (unannotated), read now; the page states no edition date. The Legislature's "
        f"Disclaimer ({DISCLAIMER}) says the database may include laws that have not become operable, have expired or "
        "have been ruled inoperable, and that effective dates are not typically included. The page does not say it is "
        "the official version; check the official print or the source law.")

SOURCE = Source(
    "New Jersey Statutes (Office of Legislative Services, statute database)",
    "https://lis.njleg.state.nj.us/nxt/gateway.dll/statutes/1?f=templates&fn=default.htm&vid=Publish:10.1048/Enu",
    covers=("legislation",),
    licence=f"The Legislature's Disclaimer ({DISCLAIMER}) says the information is provided free of charge to the public "
            "and used at the user's own risk; its footer reads \"All rights reserved\". It has no word on automated "
            "access, commercial use or AI use",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; robots.txt allows everything and has no Crawl-delay; the project default spacing is used",
    terms_url=DISCLAIMER,
    warning="This is the Legislature's web database (unannotated). The page does not say it is the official version, and "
            "the Disclaimer says it may include laws that are no longer operable and that effective dates are not "
            "typically included. Each read is three requests because the site's node numbers change. This source has "
            "no word search and does not show repealed sections.",
    official=False)

_TITLE = re.compile(r"[0-9]{1,2}[A-Z]{0,2}")
_SECTION = re.compile(r"([0-9]{1,2}[A-Z]{0,2}):([0-9]{1,3}[A-Z]{0,2})-([0-9]{1,4}(?:\.[0-9]{1,3})?(?:[A-Z]{1,2}[0-9]{0,2})?(?:\.[0-9]{1,3})?)", re.I)
_PARENS = re.compile(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$")
_LABEL = re.compile(r"([0-9]{1,2}[A-Za-z]{0,2}:\S*?)\.?(?:\s|$)")


def _title(id_: str) -> str:
    s = _http.clean(id_).upper()
    if not _TITLE.fullmatch(s):
        raise BadRequest(f"A New Jersey law id is a title number such as 2C, 39 or 34A (got {id_!r}).")
    return s


def _token(title: str, article: str, number: str) -> str:
    return f"{title.upper()}:{article.upper()}-{number.lower()}"


def _section(label: str) -> tuple[str, str]:
    """(section token such as 2C:11-3a, the trailing (a)(1) asked for or '')."""
    s = _http.clean(label)
    s = re.sub(r"(?i)^(n\.?\s*j\.?\s*s\.?\s*a\.?|n\.?\s*j\.?\s*stat(?:utes|s)?\.?\s*(?:ann\.?)?|n\.?\s*j\.?\s*s\.?)\s+", "", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§)\s*", "", s).strip()
    sub = ""
    m = _PARENS.search(s)
    if m:
        sub, s = m[0].strip(), s[:m.start()].strip()
    m = _SECTION.fullmatch(s)
    if not m:
        raise BadRequest(f"A New Jersey provision is a section such as 2C:11-3 or 39:4-50, with its title before the "
                         f"colon (got {label!r}). Other shapes were not seen on the site and are not guessed.")
    return _token(*m.groups()), sub


async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Legislature's statute site could not be reached for {what} ({type(e).__name__}); "
                          "try again shortly", "network") from None
    if r.status_code == 404:
        raise NotFound(f"{what}: the Legislature's statute site says it could not be found. Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Legislature's statute site failed for {what} (HTTP {r.status_code})", r.status_code)
    return r


def _list_url(path: str) -> str:
    return (f"{BASE}statutes/1?f=xmlcontents&command=getchildren&basepathid={quote(path, safe='')}"
            f"&vid={VID}&maxnodes=5000")


def _doc_url(node_id: str) -> str:
    return f"{BASE}{node_id}?f=templates&fn=document-frame.htm&vid={VID}"


def _nodes(r, what: str, url: str):
    try:
        root = etree.fromstring(r.content)
        nodes = root.find("nodes")
    except Exception:
        raise SourceError(f"The Legislature's list for {what} could not be read (empty or not the expected XML); "
                          f"nothing is returned. Open {url}", r.status_code) from None
    if root.tag != "toc" or nodes is None:
        raise SourceError(f"The Legislature's list for {what} is in a layout this adapter does not know; "
                          f"nothing is returned. Open {url}", r.status_code)
    return nodes


async def _find_title(title: str) -> tuple[str, str]:
    """(node id, title name) of a title, from the list of titles."""
    url = _list_url("statutes/1")
    nodes = _nodes(await _get(url, "the list of titles"), "the list of titles", url)
    for n in nodes.findall("n"):
        m = re.fullmatch(r"TITLE\s+(\S+)\s+(.*)", _http.clean(n.get("t")))
        if m and m[1].upper() == title and n.get("ct") == "application/folder" and re.fullmatch(r"statutes/1/\d+", n.get("id", "")):
            return n.get("id"), m[2]
    raise NotFound(f"Title {title} was not found in the New Jersey Statutes database. Check "
                   f"{SOURCE.url}")


async def _sections(title: str) -> tuple[str, str, list[tuple[str, str, str]], bool]:
    """(title node id, title name, [(token, heading label, node id)], list cut off)."""
    tid, name = await _find_title(title)
    url = _list_url(tid)
    nodes = _nodes(await _get(url, f"Title {title}"), f"Title {title}", url)
    out, cut = [], False
    for n in nodes.iter("n"):
        ct = n.get("ct")
        if ct == "application/morenode":
            cut = True
        elif ct == "text/xml":
            t = _http.clean(n.get("t"))
            if not n.get("id", "").startswith(tid + "/"):
                raise SourceError(f"The Legislature's list for Title {title} held a row ({t[:40]!r}) outside the title; "
                                  f"nothing is returned. Open {url}")
            m = _LABEL.match(t)
            k = _SECTION.fullmatch(m[1]) if m else None
            # a row that is not a plain section number (a note, "14:8-22(1)") is kept as a heading, never fetched
            out.append((_token(*k.groups()) if k else "", t, n.get("id")))
    return tid, name, out, cut


def _body_text(doc, token: str, url: str) -> tuple[str, str]:
    heads = doc.xpath("//div[@class='Headnotes']/div")
    body = doc.xpath("//div[@class='Normal-Level']")
    if not heads or not body:
        raise SourceError(f"The Legislature's page for {token} is in a layout this adapter does not know; "
                          f"nothing is returned. Open {url}")
    head = _http.clean(heads[0].text_content())
    m = _LABEL.match(head)
    k = _SECTION.fullmatch(m[1]) if m else None
    if not k or _token(*k.groups()) != token:
        raise SourceError(f"The Legislature's page for {token} showed {head[:60] or 'no heading'!r} instead; "
                          f"nothing is returned. Open {url}")
    for br in body[0].iter("br"):
        br.tail = "\n" + (br.tail or "")
    lines = [_http.clean(x) for x in body[0].text_content().split("\n")]
    text = "\n\n".join([f"**{head}**", *[x for x in lines if x]])
    return head, text


async def get_legislation_provision(id: str, provision: str) -> Provision:
    title = _title(id)
    token, sub = _section(provision)
    if token.split(":")[0] != title:
        raise BadRequest(f"Section {token} is in Title {token.split(':')[0]}, not Title {title}. "
                         f"Use id {token.split(':')[0]} for it, or a section of Title {title}.")
    tid, name, rows, cut = await _sections(title)
    hits = [r for r in rows if r[0] == token]
    if len(hits) > 1:
        raise SourceError(f"The Legislature's list for Title {title} has more than one row for {token}; nothing is "
                          f"returned. Open {SOURCE.url}")
    if not hits and cut:
        raise SourceError(f"The Legislature's list for Title {title} is cut off, so it cannot be told whether section "
                          f"{token} exists; nothing is returned. Open {SOURCE.url}")
    if not hits:
        raise NotFound(f"New Jersey Statutes section {token} was not found in Title {title} of the Legislature's "
                       f"database (repealed sections are not shown). Check {SOURCE.url}")
    url = _doc_url(hits[0][2])
    r = await _get(url, f"section {token}")
    try:
        doc = lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The Legislature's page for {token} could not be read (empty or not a web page); "
                          f"nothing is returned. Open {url}", r.status_code) from None
    _head, text = _body_text(doc, token, url)
    note = (f"You asked for {sub} of section {token}; the whole section is returned, read it inside. " if sub else "") + NOTE
    return Provision(law_id=title, law_title=f"New Jersey Statutes, Title {title}: {name}", provision=token,
                     text=text, url=url, as_of="", note=note)


async def get_legislation_toc(id: str) -> Toc:
    title = _title(id)
    tid, name, rows, cut = await _sections(title)
    url = _list_url(tid)
    if cut or not rows:
        raise SourceError(f"The Legislature's list for Title {title} is cut off or empty, so it is not given as the "
                          f"table of contents; open {SOURCE.url}")
    return Toc(id=title, title=f"New Jersey Statutes, Title {title}: {name}", url=url,
               entries=[TocEntry(_http.clean(re.sub(r"^(\S+?)\.?(\s)", r"\1\2", t, count=1)) if tok else t, 0, tok) for tok, t, _ in rows],
               note=NOTE)
