"""Michigan Compiled Laws (MCL), live from the Michigan Legislature website (legislature.mi.gov). UNOFFICIAL.

Checked 2026-12-03 (13 requests to legislature.mi.gov; the saved pages are the evidence). Everything below is from them:
  * robots.txt: https://legislature.mi.gov/robots.txt answers HTTP 404 (the site's HTML error page), so there are no
    rules and no Crawl-delay. The written policy applies instead.
  * Terms: https://legislature.mi.gov/Home/AutomatedDataCollectionPolicy (linked in every page footer): "Automated
    collection of data from the Michigan Legislature Website is permitted subject to the following requirements:",
    "Automated data collection must not impact site integrity or other users' abiliy to access the site.", "Automated
    requests are limited to a maximum of one (1) request per second.", "Uptime is not guaranteed. During periods of high
    server load, automated data collection may be temporarily blocked or restricted without notice." and "These
    requirements may change at any time without notice." It names two resources: the LitWebServices API (bills and
    legislators only, no statute operation) and "https://legislature.mi.gov/documents/mcl/", chapter files ("Chapter N.xml",
    from 2 KB for a short chapter such as 13 to 38 MB for chapter 324; not used: one section per request is the page
    below). The Acceptable Use page (https://legislature.mi.gov/Home/
    AcceptableUse) says "Users must respect the legal protection provided by copyright and license to programs and data
    made available by The Services."; no reuse terms for the statute text were found on the pages read (the DMCA and
    Privacy pages were not read). So the licence is "Not stated".
  * Official or not: every page footer says "The information obtained from this site is not intended to replace official
    versions of that information and is subject to revision." and gives no warranty of accuracy, timeliness or
    completeness. SOURCE.official is False and every answer says so.
  * Reachability: the survey of 2026-12-01 saw "connection refused" for one URL from the maintainer's machine; the pages
    above were read only through a US VPN. Whether the site refuses addresses outside the US was not tested without the VPN, so
    this is a disclosed limit and not a proven rule. A failure to connect says so.
  * Pages (GET, no key, no form). The id of a section is built, never looked up: citation MCL 750.316 is
        /Laws/MCL?objectName=mcl-750-316        (letters lower case: mcl-750-317a)
    The "Sec." line of the penal code (chapter 750) equals the part after the dot ("Sec. 317a."), checked. Other acts
    number their sections themselves: MCL 15.231 reads "Sec. 1." (Act 442 of 1976, read 2026-12-03); there the Sec. line
    must be present and well formed but is not compared, and the answer's note says it is the act's own numbering.
    one section: div.sectionWrapper with div.excerpt (h1.h2 act title "(EXCERPT)", h1.h3 "Act 328 of 1931"), h1.h4
      "750.316 <caption>", p.margin8Px "Sec. 316." (after an empty p.margin8Px on some pages), the text paragraphs (<p> with leading &nbsp;), then ONE div.editorials
      with "History:", "Constitutionality:", "Former Law:" and "Compiler's Notes:" paragraphs (each label in a bold span).
      A repealed section has h1.h4 "750.319 Repealed.  2015, Act 210, Eff. Mar. 14, 2016.", no text paragraph and a
      "Compiler's Notes:" line. Every page carries a banner "Michigan Compiled Laws Complete Through PA 114 of 2026 and
      includes Initiated Law 1 of 2026".
    chapter /Laws/MCL?objectName=mcl-chap750 : table of acts (Act 328 of 1931 / Statute / title with section range)
    act     /Laws/MCL?objectName=mcl-Act-328-of-1931 : rows of type Section (few) and type Division (CHAPTER XLV HOMICIDE
      (750.316...750.329a), 93 of them for the Penal Code); object name of a division mcl-328-1931-XLV
    division /Laws/MCL?objectName=mcl-328-1931-XLV : rows of type Section with the caption
    An id the site has no page for gets HTTP 400 (not 404) with the page "An Error Occurred While Processing Your
    Request / Error Code: 400" ("invalid search syntax"); the answer says the site answered that page, not more. Only that known page is NotFound; any other 400 or layout is a SourceError.
  * Cut: the whole div.editorials (history line, case annotations, former law). For a repealed section the Compiler's
    Notes line is kept because it is all there is. The text paragraphs before it are returned whole.
  * Not seen, so not guessed (all fail closed): a section with a table, image, struck-through text, superscript or
    subscript, or a span style other than bold; a "Sec." line in another form; a section with a future effective date,
    any section state other than "Repealed", a chapter with an act type other than "Statute", a division that holds
    divisions, the word search (not used: this module has none).
"""
from __future__ import annotations

import re
from urllib.parse import urlsplit

import httpx
from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "legislature.mi.gov"
MIN_INTERVAL = {HOST: 2.0}
BASE = f"https://{HOST}"
MAX_BYTES = 5 * 2**20
MAX_ACTS = 4           # acts opened per chapter table of contents
MAX_DIVISIONS = 8      # division pages opened per chapter table of contents

UNOFFICIAL = ("The Michigan Legislature website says that \"The information obtained from this site is not intended to "
              "replace official versions of that information and is subject to revision\" and gives no warranty of "
              "accuracy, timeliness or completeness (page footer, https://legislature.mi.gov).")
TERMS = ("Its Automated Data Collection Policy (https://legislature.mi.gov/Home/AutomatedDataCollectionPolicy) says: "
         "\"Automated collection of data from the Michigan Legislature Website is permitted subject to the following "
         "requirements\": at most one request per second, no harm to site integrity, and \"Uptime is not guaranteed. "
         "During periods of high server load, automated data collection may be temporarily blocked or restricted without "
         "notice.\"")
REACH = ("In the 2026-12-01 survey the site refused a connection for one URL from the maintainer's machine; the pages "
         "were read only through a US VPN, so it may not answer from outside the United States.")

SOURCE = Source(
    "Michigan Compiled Laws (Michigan Legislature website, unofficial)", f"{BASE}/Laws/ChapterIndex",
    covers=("legislation",), official=False,
    licence="Not stated: the Automated Data Collection Policy permits automated collection at one request per second "
            "and says nothing about reuse of the text; the footer says the information is \"not intended to replace "
            "official versions\"",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="the policy limits automated requests to one per second and says they may be blocked or restricted "
               "without notice; spacing here is 2 s; robots.txt answers 404 (no rules, no Crawl-delay)",
    terms_url=f"{BASE}/Home/AutomatedDataCollectionPolicy",
    warning=UNOFFICIAL + " " + TERMS + " " + REACH + " This source has no word search.")

_CH = r"\d{1,3}"
_SEC = r"\d{1,5}[a-z]{0,3}"
_CHAPTER = re.compile(_CH)
_CITE = re.compile(r"(?i)^(?:m\.?\s*c\.?\s*l\.?\s*a?\.?|mich(?:igan)?\.?\s*comp(?:iled)?\.?\s*laws?(?:\s*ann(?:otated)?\.?)?)\s*")
_HEAD = re.compile(rf"^({_CH})\.({_SEC})\s+(.+)$")
_SECLINE = re.compile(rf"^Sec\.\s*({_SEC})\.$")
_ERR = "An Error Occurred While Processing Your Request"
_INLINE = {"a", "span", "i", "b", "em", "strong", "u", "br", "font", "small", "big"}   # no sub/sup: they carry meaning
_LOST = {"sup", "sub", "strike", "s", "del"}   # markers _flat would drop or keep as plain text: unknown layout
_BOLD = re.compile(r"font-weight:\s*bold;?")
_BANNER = re.compile(r"Michigan Compiled Laws Complete Through[^\n]*")


def _flat(el) -> str:
    """Text of el. Raises ValueError (the caller's unknown layout) on a marker the text would lose: sup/sub/strike/s/del
    and any span style other than bold."""
    out = el.text or ""
    for c in el:
        if isinstance(c.tag, str):
            if c.tag in _LOST or (c.tag == "span" and c.get("style") is not None
                                  and not _BOLD.fullmatch(c.get("style").strip().lower())):
                raise ValueError("markup the text would lose")
            out += " " if c.tag == "br" else _flat(c)
        out += c.tail or ""
    return out


def _norm(s: str) -> str:
    return " ".join(s.split())


# --------------------------------------------------------------------------- inputs
def _chapter(id_: str) -> str:
    s = _http.clean(id_)
    s = re.sub(r"(?i)^(?:chapter|ch\.?)\s*", "", s)
    if not _CHAPTER.fullmatch(s):
        raise BadRequest(f"A Michigan Compiled Laws law id is the number before the dot of the citation, such as 750 "
                         f"for MCL 750.316 (got {id_!r}).")
    return str(int(s))


def _section(label: str, ch: str) -> tuple[str, str]:
    """(section part after the chapter and dot, subsection part as typed or "")."""
    s = _http.clean(label)
    s = _CITE.sub("", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip().lower()
    m = re.fullmatch(rf"(?:({_CH})\.)?({_SEC})((?:\s*\([0-9a-z]{{1,4}}\)){{0,6}})", s)
    if not m:
        raise BadRequest(f"A Michigan Compiled Laws provision is a section number such as 750.316 or 750.317a "
                         f"(got {label!r}). Other shapes were not seen on the site and are not guessed.")
    if m[1] and str(int(m[1])) != ch:
        raise BadRequest(f"Section {m[1]}.{m[2]} is in chapter {int(m[1])}, not chapter {ch}. "
                         f"Use id {int(m[1])} for it, or a section of chapter {ch}.")
    return m[2], m[3].strip()


# --------------------------------------------------------------------------- fetching
def _url(object_name: str) -> str:
    return f"{BASE}/Laws/MCL?objectName={object_name}"


def _is_error_page(text: str) -> bool:
    try:
        d = lhtml.fromstring(text)
        h1 = [_norm(_http.text(e)) for e in d.xpath("//main//h1")]
        h2 = [_norm(_http.text(e)) for e in d.xpath("//main//h2")]
    except Exception:
        return False
    return h1 == [_ERR] and "Error Code: 400" in h2


async def _get(url: str, what: str):
    try:
        r = await _http.get(url, max_bytes=MAX_BYTES, follow_redirects=False)
    except SourceError:
        raise
    except (httpx.HTTPError, OSError) as e:      # timeouts are both; anything else is a bug and propagates
        raise SourceError(f"The Michigan Legislature's site could not be reached for {what} ({type(e).__name__}); "
                          f"try again shortly. {REACH}", "network") from None
    if (r.url.host or "").lower() != HOST:
        raise SourceError(f"The Michigan Legislature's site sent {what} to another host; nothing is returned. "
                          f"Open {url}", r.status_code)
    if r.status_code in (301, 302, 303, 307, 308):
        raise SourceError(f"The Michigan Legislature's site redirected {what} instead of answering; nothing is "
                          f"returned. Open {url}", r.status_code)
    if r.status_code == 400:
        if _is_error_page(r.text):
            raise NotFound(f"{what}: the Michigan Legislature's site answered its error page (HTTP 400, \"An Error "
                           f"Occurred While Processing Your Request\", \"invalid search syntax\") for that id, which is "
                           f"how it answers an id it has no page for (it has no 404 page); the page says nothing "
                           f"else about the id. Check {url}")
        raise SourceError(f"The Michigan Legislature's site answered HTTP 400 for {what} in a form this adapter does "
                          f"not know; it cannot be told whether the id does not exist. Check {url}", 400)
    if r.status_code in (403, 429):
        raise SourceError(f"The Michigan Legislature's site refused {what} (HTTP {r.status_code}); its policy says "
                          "automated collection \"may be temporarily blocked or restricted without notice\". "
                          "Try again later.", r.status_code)
    if r.status_code != 200:
        raise SourceError(f"The Michigan Legislature's site failed for {what} (HTTP {r.status_code})", r.status_code)
    return r


def _doc(r, what: str, url: str):
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The Michigan Legislature's page for {what} could not be read (empty or not a web page); "
                          f"open {url}", r.status_code) from None


def _banner(doc) -> str:
    for el in doc.xpath("//span[contains(@class, 'desktop')]"):
        t = _norm(_http.text(el))
        if _BANNER.match(t):
            return t
    return ""


def _note(extra: str, banner: str) -> str:
    cur = (f"The page's banner reads \"{banner}\"." if banner else "The page showed no \"complete through\" banner.")
    return ((extra + " " if extra else "") + UNOFFICIAL + " " + TERMS + " " + cur + " Read live from legislature.mi.gov.")


def _rows(doc, odd: SourceError) -> list[tuple[str, str, str, str]]:
    """(link text, type, description, href) of the one contents table; anything else is the unknown layout."""
    tables = doc.xpath("//main//table")
    if len(tables) != 1:
        raise odd
    out = []
    for tr in tables[0].xpath(".//tr[td]"):
        cells = tr.xpath("./td")
        links = cells[0].xpath("./a")
        if len(cells) != 3 or len(links) != 1:
            raise odd
        out.append((_norm(_http.text(links[0])), _norm(_http.text(cells[1])), _norm(_http.text(cells[2])),
                    links[0].get("href", "")))
    return out


def _object(href: str) -> str:
    m = re.fullmatch(r"/Laws/MCL\?objectName=([A-Za-z0-9-]+)", href)
    return m[1] if m else ""


# --------------------------------------------------------------------------- provision
async def get_legislation_provision(id: str, provision: str) -> Provision:
    ch = _chapter(id)
    sec, sub = _section(provision, ch)
    num = f"{ch}.{sec}"
    url = _url(f"mcl-{ch}-{sec}")
    r = await _get(url, f"section {num}")
    doc = _doc(r, f"section {num}", url)
    odd = SourceError(f"The Michigan Legislature's page for section {num} is not in a layout this adapter knows; "
                      f"nothing is returned. Open {url}", r.status_code)
    try:
        title = _norm("".join(doc.xpath("//head/title//text()")))
        if title != f"MCL - Section {num} - Michigan Legislature":
            raise ValueError("title")
        wr = doc.xpath("//div[@class='sectionWrapper']")
        if len(wr) != 1:
            raise ValueError("wrapper")
        kids = [k for k in wr[0] if isinstance(k.tag, str)]
        if (len(kids) < 3 or kids[0].tag != "div" or kids[0].get("class") != "excerpt"
                or kids[1].tag != "br" or kids[2].tag != "h1" or kids[2].get("class") != "h4"):
            raise ValueError("head")
        h = [_norm(_flat(x)) for x in kids[0].xpath("./h1")]
        if len(h) != 2 or not h[0] or not re.fullmatch(r"Act \d{1,4} of \d{4}", h[1]):
            raise ValueError("act heading")
        act_title, act = h
        hm = _HEAD.match(_norm(_flat(kids[2])))
        if not hm or hm[1] != ch or hm[2] != sec:
            raise ValueError("heading number")
        caption = hm[3]
        paras, edit, secline, own = [], None, "", False
        for k in kids[3:]:
            cls = k.get("class", "")
            if edit is not None:
                raise ValueError("after editorials")
            if k.tag == "p":
                if any(d.tag not in _INLINE for d in k.iterdescendants()):
                    raise ValueError("nested element")
                t = _norm(_flat(k))
                if cls == "margin8Px" and not paras and not secline and t:
                    secline = t
                elif t:
                    paras.append(t)
            elif k.tag == "div" and cls == "editorials margin8Px":
                edit = k
            else:
                raise ValueError("element")
        gone = not paras
        if gone:
            if not caption.startswith("Repealed") or secline:
                raise ValueError("no text and not a repeal")
        else:
            sm = _SECLINE.match(secline)
            if not sm or (ch == "750" and sm[1] != sec):     # only the penal code's Sec. numbers are known to equal MCL's
                raise ValueError("sec line")
            own = sm[1] != sec
        notes = ""
        if gone and edit is not None:
            ps = edit.xpath("./p")
            if len(ps) != 1 or any(d.tag not in _INLINE for d in ps[0].iterdescendants()):
                raise ValueError("editorials")
            t = _norm(_flat(ps[0]))
            if not t.startswith("Compiler's Notes:"):
                raise ValueError("editorials label")
            notes = t
    except SourceError:
        raise
    except Exception:
        raise odd from None
    how = ""
    if gone:
        how = "The site shows this section as repealed; only its heading line and compiler's note are shown. "
    if own:
        how += (f"The page's \"{secline}\" line is the act's own numbering (it differs from the citation's {sec}); "
                f"the section is the one asked for by its address and heading {num}. ")
    if sub:
        how += f"The whole section {num} is returned; the subsection asked for ({sub}) was not isolated. "
    note = _note(how + f"This is the page's \"{act_title}\" ({act}) text. The history line, case annotations "
                 "(Constitutionality), Former Law and Compiler's Notes of a section in force are left out.", _banner(doc))
    body = list(paras)
    if notes:
        body.append(notes)
    return Provision(law_id=ch, law_title=f"Michigan Compiled Laws, Chapter {ch} ({act_title}, {act})", provision=num,
                     text=f"**{num} {caption}**" + ("\n\n" + "\n\n".join(body) if body else ""), url=url, as_of="",
                     note=note)


# --------------------------------------------------------------------------- toc
def _head_of(doc, kind: str, odd: SourceError):
    wr = doc.xpath(f"//div[@class='{kind}Wrapper']")
    if len(wr) != 1:
        raise odd
    return wr[0]


async def get_legislation_toc(id: str) -> Toc:
    ch = _chapter(id)
    url = _url(f"mcl-chap{ch}")
    r = await _get(url, f"chapter {ch}")
    doc = _doc(r, f"chapter {ch}", url)
    odd = SourceError(f"The Michigan Legislature's page for chapter {ch} is not in a layout this adapter knows; "
                      f"nothing is returned. Open {url}", r.status_code)
    try:
        wr = _head_of(doc, "chapter", odd)
        if [_norm(_http.text(e)) for e in wr.xpath(".//h1")] != [f"Chapter {ch}"]:
            raise odd
        names = [_norm(_http.text(e)) for e in wr.xpath(".//h2")]
        if len(names) != 1 or not names[0]:
            raise odd
        name = names[0]
        acts = []
        for label, typ, desc, href in _rows(doc, odd):
            m = re.fullmatch(r"mcl-Act-(\d{1,4})-of-(\d{4})", _object(href))
            if typ != "Statute" or not m or label != f"Act {m[1]} of {m[2]}" or not desc:
                raise odd
            acts.append((label, desc, _object(href)))
        if not acts:
            raise odd
    except SourceError:
        raise
    except Exception:
        raise odd from None
    banner = _banner(doc)
    entries: list[TocEntry] = []
    left = MAX_DIVISIONS
    skipped_acts = skipped_divs = 0
    for i, (label, desc, obj) in enumerate(acts):
        entries.append(TocEntry(f"{label} {desc}", 0, ""))
        if i >= MAX_ACTS:
            skipped_acts += 1
            continue
        aurl = _url(obj)
        ar = await _get(aurl, f"{label}")
        adoc = _doc(ar, label, aurl)
        aodd = SourceError(f"The Michigan Legislature's page for {label} is not in a layout this adapter knows; "
                           f"nothing is returned. Open {aurl}", ar.status_code)
        try:
            if [_norm(_http.text(e)) for e in _head_of(adoc, "statute", aodd).xpath(".//h2[@class='h3']")] != [label]:
                raise aodd
            arows = _rows(adoc, aodd)
            divs = []
            for lab, typ, d, href in arows:
                if typ == "Section":
                    m = re.fullmatch(rf"Section ({_CH})\.({_SEC})", lab)
                    if not m or _object(href) != f"mcl-{m[1]}-{m[2]}" or m[1] != ch:
                        raise aodd
                    entries.append(TocEntry(f"{m[1]}.{m[2]} {d}", 1, f"{m[1]}.{m[2]}"))
                elif typ == "Division":
                    if not _object(href).startswith("mcl-") or _object(href) != f"mcl-{lab}" or not d:
                        raise aodd
                    divs.append((lab, d))
                else:
                    raise aodd
        except SourceError:
            raise
        except Exception:
            raise aodd from None
        expand = bool(divs) and len(divs) <= left
        if divs and not expand:
            skipped_divs += len(divs)
        for lab, d in divs:
            entries.append(TocEntry(d, 1, ""))
            if not expand:
                continue
            left -= 1
            durl = _url(f"mcl-{lab}")
            dr = await _get(durl, f"division {lab}")
            ddoc = _doc(dr, f"division {lab}", durl)
            dodd = SourceError(f"The Michigan Legislature's page for division {lab} is not in a layout this adapter "
                               f"knows; nothing is returned. Open {durl}", dr.status_code)
            try:
                _head_of(ddoc, "division", dodd)
                for sl, typ, sd, href in _rows(ddoc, dodd):
                    m = re.fullmatch(rf"Section ({_CH})\.({_SEC})", sl)
                    if typ != "Section" or not m or _object(href) != f"mcl-{m[1]}-{m[2]}" or m[1] != ch:
                        raise dodd
                    entries.append(TocEntry(f"{m[1]}.{m[2]} {sd}", 2, f"{m[1]}.{m[2]}"))
            except SourceError:
                raise
            except Exception:
                raise dodd from None
    extra = (f"Each section's caption is the site's own. Divisions are the act's own chapters (Roman numerals), not "
             f"the MCL chapter {ch}. At most {MAX_ACTS} acts and {MAX_DIVISIONS} division pages are opened per request, "
             "one request per second at most by the site's policy.")
    if skipped_acts:
        extra += f" {skipped_acts} act(s) of this chapter are listed but not opened."
    if skipped_divs:
        extra += (f" {skipped_divs} division(s) are listed with their section ranges but not opened (too many for one "
                  "request); read a section by its number.")
    return Toc(id=ch, title=f"Michigan Compiled Laws, Chapter {ch} {name}", url=url, entries=entries,
               note=_note(extra, banner))
