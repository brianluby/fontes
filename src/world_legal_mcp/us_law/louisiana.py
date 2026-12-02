"""Louisiana Revised Statutes (RS only), live from the Louisiana Legislature's website (legis.la.gov). UNOFFICIAL.

Checked 2026-12-02 (15 requests to legis.la.gov; the saved pages are the evidence):
  * robots.txt: HTTP 404, so no rule and no Crawl-delay. No terms-of-use, copyright or reuse page was found among the pages read
    (the home menu links LegisInfo, Disclaimer, HowDoI, APA, Contacts, OtherGovSites and Sign-Up; only Disclaimer and
    LawSearch were read, so LegisInfo, HowDoI, APA, Contacts, OtherGovSites and Sign-Up are unread and may hold terms).
    Licence not stated: commercial_use and ai_use stay None.
  * The site says its laws are not official. LawSearch.aspx: "These provisions and annotations have not been edited for
    publication and are not official or authoritative." Disclaimer.aspx: "made available as an informational public
    service", "no warranty of, nor assumes any legal liability or responsibility for, the accuracy, completeness, or
    usefulness of any information". So SOURCE.official is False and every answer says so.
  * There is no GET lookup by citation (Law.aspx?law=RS&section=14:30 answers 200 "The Document ID parameter ('d') is
    missing or invalid"). The only lookup is the site's own form, three requests:
      1. GET  /Legis/LawSearch.aspx           the hidden fields __VIEWSTATE, __EVENTVALIDATION, __VIEWSTATEGENERATOR,
                                              __PREVIOUSPAGE (and the empty __EVENTTARGET, __EVENTARGUMENT, __LASTFOCUS)
      2. POST /Legis/LawSearch.aspx           those fields plus ctl00$ctl00$PageBody$PageContent$ddlLawBodies=RS,
                                              ...$tbFirstNumber=<title>, ...$tbSecondNumber=<section>, ...$btnViewLaw=View
                                              answers 302 to /Legis/Law.aspx?d=<id>; a missing citation answers 200 with
                                              span ...lViewLawError "* The law was not found."
      3. GET  /Legis/Law.aspx?d=<id>          span ctl00_PageBody_LabelName "RS 14:30"; span ctl00_PageBody_LabelDocument
                                              holds div#WPMainDoc, one <p> per paragraph, the first "§30.  First degree
                                              murder", the last the history ("Amended by Acts 1973, No. 109, §1; ...").
    A bad d= is a 200 page with "An Error Occurred on This Page" (div ctl00_PageBody_divError).
  * Laws_Toc.aspx?folder=75&level=Parent lists only the titles ("TITLE 14" / "Criminal Law") as postback links; the
    levels below need postbacks, so the contents list here is the list of titles and nothing deeper.
  * Not seen, so not guessed: a section number with a decimal or letter suffix (14:30.1, 14:95.1) typed into the second
    box (it is sent as written; the page's own citation must equal the one asked, and any other error text from the
    form is reported as it is), a repealed or reserved section, how long an id lives, the Civil Code and other codes
    (the form answered "The Article must be a numeric value" to the two tries, so they are not offered), and the
    word search (not used). This module has no search.
"""
from __future__ import annotations

import re
from urllib.parse import urljoin, urlsplit

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Provision, Toc, TocEntry

HOST = "legis.la.gov"
# The research only proved gaps of about 2.6 s between requests (no 429 seen, no Crawl-delay published); nothing was
# tried faster. 1.0 s is a cautious choice, not a measured limit. One provision is 3 requests (form GET, POST, law GET).
MIN_INTERVAL = {HOST: 1.0}
BASE = f"https://{HOST}"
FORM_URL = f"{BASE}/Legis/LawSearch.aspx"
TOC_URL = f"{BASE}/Legis/Laws_Toc.aspx?folder=75&level=Parent"
MAX_BYTES = 5 * 2**20
_PREFIX = "ctl00$ctl00$PageBody$PageContent$"
_REQUIRED = ("__VIEWSTATE", "__EVENTVALIDATION", "__VIEWSTATEGENERATOR", "__PREVIOUSPAGE")

UNOFFICIAL = ("Louisiana Legislature website, not official or authoritative per the site's own disclaimer; check the "
              "official print or the Secretary of State.")

SOURCE = Source(
    "Louisiana Revised Statutes (Louisiana Legislature website, unofficial)", f"{BASE}/Legis/LawSearch.aspx",
    covers=("legislation",), official=False,
    licence="Not stated: no terms of use, copyright or reuse page was found. The site's disclaimer says the information "
            "is an informational public service with no warranty, and that the provisions are not official or authoritative",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="unknown; no robots.txt (404) and no Crawl-delay; spacing is 1.0 s (the check only proved about 2.6 s gaps), "
               "three requests per provision; no 429 seen in the 15 requests of the 2026-12 check",
    terms_url=f"{BASE}/legis/Disclaimer.aspx",
    warning=UNOFFICIAL + " The site gives no reuse terms. Only the Revised Statutes are read, by citation; this "
            "source has no word search.")

_TITLE = re.compile(r"0*\d{1,2}", re.A)
_SECTION = re.compile(r"\d{1,5}(?:\.\d{1,3}){0,2}[A-Za-z]{0,2}", re.A)
_CITE = re.compile(r"(?i)^(?:(?:la\.?\s*|lsa-?\s*)?(?:r\.?\s*s\.?|rev\.?\s*stat\.?(?:\s*ann\.?)?)|revised\s+statutes)\s*")
# The history paragraph as saved (RS 14:30 and a Civil Code page): an optional verb ("Amended by", "Amended and
# reenacted by"), then Acts items split by ";" -- each "Acts <year>[, <session>], No. <n>[, §.. / eff. ..]".
_HIST_VERB = re.compile(r"^[A-Z][a-z-]+(?:\s+(?:and|or)\s+[a-z-]+)*(?:\s+by)?\s+(?=Acts?\s+\d{4},)")
_HIST_ITEM = re.compile(r"Acts?\s+\d{4},\s+(?:[^;,]{1,25},\s+)?No\.\s*\d+[A-Za-z]?(?:,\s*(?:§|eff\.)[^;]*)?\.?", re.A)


def _is_history(s: str) -> bool:
    s = _HIST_VERB.sub("", s, count=1)
    return all(_HIST_ITEM.fullmatch(i.strip()) for i in s.split(";"))


# --------------------------------------------------------------------------- inputs
def _title(id_: str, provision: str = "") -> str:
    """The title number from the id (14, RS 14, title 14); the bare id RS (the id the contents list carries) takes the
    title from a provision written as title:section."""
    s = _http.clean(id_)
    s = re.sub(r"(?i)^(?:la\.?\s*)?(?:rs|r\.s\.|title)\s*", "", s).strip()
    if not s and re.fullmatch(r"(?i)(?:la\.?\s*)?(?:rs|r\.s\.)", _http.clean(id_)):
        cut = _CITE.sub("", _http.clean(provision))
        m = re.match(r"§*\s*(\d{1,2})\s*:", cut, re.A)
        if not m:
            raise BadRequest("The id RS names the whole Louisiana Revised Statutes, so the provision must carry its title, "
                             f"as 14:30 (got {provision!r}); or use the title as the id, 14, with the provision 30.")
        s = m[1]
    if not _TITLE.fullmatch(s) or int(s) == 0:
        raise BadRequest(f"A Louisiana Revised Statutes law id is a title number such as 14 or 40, or RS with a "
                         f"provision like 14:30 (got {id_!r}).")
    return str(int(s))


def _section(label: str, title: str) -> str:
    s = _http.clean(label)
    s = _CITE.sub("", s)
    s = re.sub(r"^§+\s*", "", s)
    s = re.sub(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$", "", s)
    m = re.fullmatch(r"(0*\d{1,2})\s*:\s*(\S+)", s, re.A)
    if m:
        if str(int(m[1])) != title:
            raise BadRequest(f"Section {m[1]}:{m[2]} is in title {int(m[1])}, not title {title}. "
                             f"Use id {int(m[1])} for it, or a section of title {title}.")
        s = m[2]
    if not _SECTION.fullmatch(s):
        raise BadRequest(f"A Louisiana Revised Statutes provision is a section number such as 30 or 14:30 "
                         f"(a decimal or letter suffix such as 30.1 is sent to the site as written); got {label!r}.")
    return s.upper()


# --------------------------------------------------------------------------- fetching
async def _call(method: str, url: str, what: str, **kw):
    try:
        return await _http.request(method, url, max_bytes=MAX_BYTES, **kw)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Louisiana Legislature's site could not be reached for {what} ({type(e).__name__}); "
                          "try again shortly", "network") from None


def _doc(r, what: str, url: str):
    try:
        return lhtml.fromstring(r.text)
    except Exception:
        raise SourceError(f"The Louisiana Legislature's page for {what} could not be read (empty or not a web page); "
                          f"open {url}", r.status_code) from None


def _ok(r, what: str):
    if r.url.host != HOST:
        raise SourceError(f"The answer for {what} came from another address ({r.url.host}); nothing is returned.", r.status_code)
    if 300 <= r.status_code < 400:
        raise SourceError(f"The Louisiana Legislature's site redirected {what} (HTTP {r.status_code}); redirects on "
                          "these pages are not followed and nothing is returned", r.status_code)
    if r.status_code != 200:
        raise SourceError(f"The Louisiana Legislature's site failed for {what} (HTTP {r.status_code})", r.status_code)
    return r


def _note(extra: str = "") -> str:
    return ((extra + " " if extra else "") + "Louisiana Revised Statutes from the Louisiana Legislature website "
            f"(legis.la.gov). {UNOFFICIAL} The page carries no edition or currency date. The site states no reuse "
            "terms for the text.")


async def _law_id(title: str, section: str) -> str:
    """The d= number of RS title:section, through the site's own form (a GET for its hidden fields, then a POST)."""
    form = _ok(await _call("GET", FORM_URL, "the Louisiana citation form", follow_redirects=False), "the Louisiana citation form")
    doc = _doc(form, "the Louisiana citation form", FORM_URL)
    data = {i.get("name"): i.get("value") or "" for i in doc.xpath("//input[@type='hidden'][@name]")}
    if any(k not in data for k in _REQUIRED):
        raise SourceError("The Louisiana Legislature's citation form no longer has the hidden fields this adapter "
                          f"fills in; nothing is returned. Open {FORM_URL}", form.status_code)
    data.update({_PREFIX + "ddlLawBodies": "RS", _PREFIX + "tbFirstNumber": title,
                 _PREFIX + "tbSecondNumber": section, _PREFIX + "btnViewLaw": "View"})
    what = f"RS {title}:{section}"
    r = await _call("POST", FORM_URL, what, data=data, follow_redirects=False)
    if r.status_code in (301, 302, 303, 307, 308):
        loc = urlsplit(urljoin(FORM_URL, r.headers.get("location", "")))
        m = re.fullmatch(r"d=(\d{1,9})", loc.query)
        if loc.scheme != "https" or loc.hostname != HOST or loc.path.lower() != "/legis/law.aspx" or not m:
            raise SourceError(f"The Louisiana Legislature's form sent {what} to an address this adapter does not follow; "
                              f"nothing is returned. Open {FORM_URL}", r.status_code)
        return m[1]
    _ok(r, what)
    err = _doc(r, what, FORM_URL).xpath("//span[contains(@id,'lViewLawError')]")
    msg = _http.clean(_http.text(err[0])) if err else ""
    if "not found" in msg.lower():
        raise NotFound(f"{what}: the Louisiana Legislature's site says the law was not found. "
                       f"Check the citation at {FORM_URL}")
    raise SourceError(f"The Louisiana Legislature's form answered {what} with "
                      f"{'the message ' + repr(msg) if msg else 'no law and no message'}; nothing is returned. "
                      f"Open {FORM_URL}", r.status_code)


async def get_legislation_provision(id: str, provision: str) -> Provision:
    title = _title(id, provision)
    section = _section(provision, title)
    cite = f"RS {title}:{section}"
    d = await _law_id(title, section)
    url = f"{BASE}/Legis/Law.aspx?d={d}"
    r = _ok(await _call("GET", url, cite, follow_redirects=False), cite)
    doc = _doc(r, cite, url)
    name = doc.xpath("//span[@id='ctl00_PageBody_LabelName']")
    body = doc.xpath("//span[@id='ctl00_PageBody_LabelDocument']")
    odd = SourceError(f"The Louisiana Legislature's page for {cite} is not in a layout this adapter knows; nothing is "
                      f"returned. Open {url}", r.status_code)
    if not name or not body:
        raise odd
    got = _http.clean(_http.text(name[0]))
    if got.upper() != cite.upper():
        raise SourceError(f"The Louisiana Legislature's page showed {got or 'no citation'} instead of {cite}; nothing "
                          f"is returned. Open {FORM_URL}", r.status_code)
    paras = [p for p in (_http.clean("".join(p.itertext())) for p in body[0].xpath(".//p")) if p]
    if not paras:
        raise odd
    # Fail closed on text the <p> walk would drop (a list, table or bare text inside the document span).
    if re.sub(r"\s+", "", _http.text(body[0])) != re.sub(r"\s+", "", "".join(paras)):
        raise SourceError(f"The Louisiana Legislature's page for {cite} has text outside its paragraphs, which this adapter "
                          f"does not read; nothing is returned. Open {url}", r.status_code)
    cut = ""
    if len(paras) > 1 and _is_history(paras[-1]):
        paras.pop()
        cut = "The history line at the end (the Acts that enacted and amended the section) is left out. "
    elif len(paras) > 1:
        cut = ("No history line was recognised at the end, so the text is kept as read and may end with it. ")
    head, rest = paras[0], paras[1:]
    sub = re.search(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}\s*$", provision)
    how = (f"The whole section is returned; the subsection asked for ({sub[0].strip()}) was not isolated. "
           if sub else "")
    return Provision(law_id=title, law_title=f"Louisiana Revised Statutes, Title {title}", provision=f"{title}:{section}",
                     text=f"**{head}**" + ("\n\n" + "\n\n".join(rest) if rest else ""), url=url, as_of="",
                     note=_note(how + cut + "Paragraph indents are not kept; read the lettering (A., (1)) inside the text."))


# --------------------------------------------------------------------------- toc
async def get_legislation_toc(id: str) -> Toc:
    if _http.clean(id).upper().replace(".", "") not in ("RS", "LA RS", "REVISED STATUTES", "LOUISIANA REVISED STATUTES"):
        raise BadRequest("The only contents list this source gives is the list of titles of the Louisiana Revised "
                         "Statutes: use the id RS. The sections under a title are not listed here (the site needs a "
                         "form postback for them); read a section by its citation, for example id RS with provision 14:30, or id 14 with provision 30.")
    r = _ok(await _call("GET", TOC_URL, "the list of titles", follow_redirects=False), "the list of titles")
    doc = _doc(r, "the list of titles", TOC_URL)
    entries = []
    for a in doc.xpath("//a[contains(@id,'ListViewTOC1_ctrl') and substring(@id, string-length(@id) - 11) = 'LinkButton1a']"):
        num = _http.clean(_http.text(a))
        b = doc.xpath(f"//a[@id='{a.get('id')[:-1]}b']")
        m = re.fullmatch(r"TITLE (\d{1,2})", num)
        if not m or not b:
            raise SourceError("The Louisiana Legislature's list of titles held a row this adapter does not know; "
                              f"nothing is returned. Open {TOC_URL}", r.status_code)
        entries.append(TocEntry(f"Title {m[1]} - {_http.clean(_http.text(b[0]))}", 0, ""))
    if not entries:
        raise SourceError(f"The Louisiana Legislature's page has no list of titles in a layout this adapter knows; "
                          f"open {TOC_URL}", r.status_code)
    return Toc(id="RS", title="Louisiana Revised Statutes: titles", url=TOC_URL, entries=entries,
               note=_note("Only the titles are listed: the site shows the sections below a title through a form postback, "
                          "which this adapter does not use. To read a section, ask for its citation: id RS with the "
                          "provision 14:30, or the title as the id (14) with the provision 30."))
