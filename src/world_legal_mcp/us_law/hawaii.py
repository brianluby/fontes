"""Hawaii Revised Statutes (HRS), live from the Legislature's data site (data.capitol.hawaii.gov). A web copy.

Checked 2026-12-02 (the saved pages tests/fixtures/us_law/hi_*.html are the evidence; 12 or fewer requests to the host
during this build, 2 s apart, plus an earlier research pass):
  * Decision. Built on the user's rule "a government site with no written terms and a robots.txt that allows it is
    usable", still obeying robots.txt. Requests go only to data.capitol.hawaii.gov (_get refuses any other host).
    ehawaii.gov and www.capitol.hawaii.gov are never fetched: the State's Terms of Use on portal.ehawaii.gov forbid
    "automated means (including, but not limited to, use of scripts, web crawlers or screen scrapers)" for "the State
    of Hawai'i's ... web sites" and it is not settled whether they bind the Legislature's host; www.capitol.hawaii.gov
    answered the research pass with a Cloudflare challenge. This module does not claim those terms do not apply.
  * robots.txt (https://data.capitol.hawaii.gov/robots.txt, 200, read again through _http on 2026-12-02): the "*" group
    says "Allow: /" and disallows only "/*.axd" and the WebResource/ScriptResource files; a separate SiteimproveBot
    group disallows "/*.htm$" and is not ours. No Crawl-delay. The section pages (.htm under /hrscurrent/) are allowed.
    The default spacing of the repo (2 s) is kept.
  * Terms. NO terms found on this host as of 2026-12-02: the footer links (Contact, Privacy Policy, Accessibility,
    ADA), /privacy.aspx, /faq.aspx and /leginfo.aspx hold no terms of use, copyright, reuse or automated-access
    sentence, and the section pages have no header or footer at all. The only scope sentence names the host (read
    2026-12-02, https://data.capitol.hawaii.gov/privacy.aspx): "This privacy statement applies to the Hawaiʻi State
    Legislature Website, www.capitol.hawaii.gov, and its related sites, including search.capitol.hawaii.gov and
    data.capitol.hawaii.gov (together, the "Website"), operated jointly by the Hawaiʻi State Senate and House of
    Representatives. The Website is designed to promote open access to information and records of the Hawaiʻi State
    Legislature and its members." That is a statement of purpose, not a licence; licence, commercial use and AI use
    stay None. Answers say "no terms found on this host as of 2026-12-02", never "allowed by the terms".
  * Official or not. The pages say nothing about it: no official/unofficial disclaimer, no printed-HRS statement, no
    edition or date on a section page. The only edition text is the heading "Hawaii Revised Statutes 2025" on
    https://data.capitol.hawaii.gov/hrsall/ (read 2026-12-02). Following West Virginia and Washington, SOURCE.official
    is True (the Legislature's own site, not a third party) and every answer says it is the Legislature's web copy,
    that the host does not say whether it is official, and that it should be checked against the official HRS.
  * Files (GET, no key, plain HTML exported from Word, no challenge or rate limit seen):
      /hrscurrent                                   IIS listing of the 14 volume folders ("Vol14_Ch0701-0853"); read on
                                                    every call, never hard-coded, because the ranges move with editions
      /hrscurrent/<Vol>/HRS<chapter>/HRS_<chapter>-.htm            the chapter's table of contents
      /hrscurrent/<Vol>/HRS<chapter>/HRS_<chapter>-<section>.htm   one section
    <chapter> is 4 digits plus any letters (0707, 0103D, 0042F); <section> is 4 digits, and a decimal section "701.5"
    is "0701_0005" (every decimal in the listings read, ".1" to ".8", is one digit; a two-digit decimal such as ".25"
    has no pattern seen and is refused, not guessed). "707-701" is Vol14_Ch0701-0853/HRS0707/HRS_0707-0701.htm.
  * Colon-numbered sections ("431:1-101", insurance code; "490:", UCC) have the file shape HRS_0431-0001-0101.htm in
    the chapter 431 listing, but no such page was read here, so they are refused with a pointer to the record.
  * A missing section, chapter or volume answers a plain HTTP 404 (IIS "File or directory not found"), a real status,
    not a soft 404. A repealed section can have a page of its own: "§707-723  REPEALED.  L 1981, c 171, §3."; the
    answer returns it as shown and says it is repealed. Other repealed numbers are only listed in the chapter's
    table of contents ("707-723 to 725 Repealed").
  * A section page holds the statute (a bold catchline, then paragraphs, the history in square brackets at the end of
    the last paragraph) and then annotation blocks (Cross References, Attorney General Opinions, commentary, case
    notes). Only the statute and its history are returned; the annotations are left out and the note says so.
  * Search: /hrsall's search is a script on search.capitol.hawaii.gov (another host, not used), so search_legislation
    is left out (the record answers word queries). get_legislation_text answers one section only.

Ids: a chapter "707" or "103D" (as get_legislation_toc shows it) or a section "707-701". A provision is a section
number such as "707-701" or "707-701.5" (a leading "HRS", "H.R.S.", "Haw. Rev. Stat.", "Hawaii Revised Statutes",
a section sign and trailing sub-paragraphs "(1)(a)" are accepted; the sub-paragraphs are cut, the whole section is
returned and the note says so) and must lie inside the id.

Requests per call: a section 2 (volume listing, the section), a chapter table of contents 2. Nothing is kept between
calls.
"""
from __future__ import annotations

import re
from urllib.parse import urlsplit

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import LawText, Provision, Toc, TocEntry

HOST = "data.capitol.hawaii.gov"
MIN_INTERVAL = {HOST: 2.0}
BASE = f"https://{HOST}"
ROOT = "/hrscurrent"
MAX_BYTES = 5 * 2**20

PRIVACY_URL = "https://data.capitol.hawaii.gov/privacy.aspx"
EDITION_URL = "https://data.capitol.hawaii.gov/hrsall/"
OFFICIAL_NOTE = ("Hawaii State Legislature web copy of the Hawaii Revised Statutes (data.capitol.hawaii.gov; its HRS "
                 "index is headed \"Hawaii Revised Statutes 2025\", read 2026-12-02). The pages do not say whether "
                 "this copy is official or unofficial and give no edition date; check the official HRS before relying "
                 "on it. The host publishes no terms of use (no terms found on this host as of 2026-12-02).")
ANNOTATION_NOTE = ("The page's annotations (cross references, commentary, opinions, case notes) are not included; "
                   "open the URL for them.")

SOURCE = Source(
    "Hawaii Revised Statutes, web copy (Hawaii State Legislature)", f"https://{HOST}/", covers=("legislation",),
    licence="Not stated: no terms found on data.capitol.hawaii.gov as of 2026-12-02. Its privacy statement "
            f"({PRIVACY_URL}) says the Website \"is designed to promote open access to information and records of the "
            "Hawaiʻi State Legislature and its members\" (a purpose, not a licence); nothing read speaks to reuse, "
            "commercial use or AI use",
    commercial_use=None, ai_use=None, auth="none",
    rate_limit="no limit stated; robots.txt has no Crawl-delay; 2 s spacing here, no 429 seen in the requests of the "
               "2026-12-02 check",
    terms_url="",
    warning="Hawaii State Legislature web copy of the HRS; the pages do not say whether it is official or unofficial, "
            "give no edition date (the HRS index is headed \"Hawaii Revised Statutes 2025\"), and the host "
            "publishes no terms of use (no terms found as of 2026-12-02). Check the official HRS before relying on "
            "it. This source has no word search.",
    official=True)

_CH = r"[0-9]{1,3}[A-Za-z]{0,2}"
_NUM = r"[0-9]{1,4}(?:\.[1-9])?"
_CHAPTER = re.compile(_CH)
_SECTION = re.compile(rf"({_CH})-({_NUM})")
_PARENS = re.compile(r"(?:\s*\([0-9A-Za-z]{1,4}\)){1,6}$")
_HEAD = re.compile(rf"[\s\ufeff\u200b]*§\s*({_CH})-([0-9]{{1,4}}(?:\.[0-9]+)?)(?![0-9A-Za-z.])")
_PREFIX = re.compile(r"(?i)^(?:h\.?\s?r\.?\s?s\.?|haw(?:\.|aii)?\s+rev(?:\.|ised)?\s+stat(?:\.|utes)?(?:\s+ann\.?)?)\s*")


def _canon(ch: str, sec: str) -> str:
    return f"{ch.upper()}-{_num(sec)}"


def _num(sec: str) -> str:
    whole, _, dec = sec.partition(".")
    return (whole.lstrip("0") or "0") + (f".{dec}" if dec else "")


def _ident(id_: str) -> tuple[str, ...]:
    """(chapter,) or (chapter, section), letters normalised."""
    s = _http.clean(id_)
    s = re.sub(r"(?i)^(chapter|ch\.?|§+)\s*", "", s).strip()
    if _CHAPTER.fullmatch(s):
        return (s.upper().lstrip("0") or "0",)
    m = _SECTION.fullmatch(s)
    if m:
        return (m[1].upper().lstrip("0") or "0", _num(m[2]))
    raise BadRequest("A Hawaii Revised Statutes id is a chapter such as 707 or 103D, or a section such as 707-701 "
                     f"(as the table of contents shows them); got {id_!r}.")


def _section(label: str) -> tuple[str, str, bool]:
    """(chapter, section number, sub-paragraphs were cut off) from a citation or section number."""
    s = _http.clean(label)
    s = _PREFIX.sub("", s)
    s = re.sub(r"(?i)^(section|sec\.?|s\.|ss\.|§+)\s*", "", s).strip()
    cut = False
    m = _PARENS.search(s)
    if m:
        s, cut = s[:m.start()].strip(), True
    m = _SECTION.fullmatch(s)
    if m:
        return m[1].upper().lstrip("0") or "0", _num(m[2]), cut
    if _CHAPTER.fullmatch(s):
        raise BadRequest(f"'{s}' is a chapter, not a section. A provision is a section number such as 707-701; for "
                         "the list of sections use get_legislation_toc with the chapter id such as 707.")
    if re.fullmatch(rf"{_CH}-[0-9]{{1,4}}\.[0-9]{{2,}}", s):
        raise BadRequest(f"'{s}' has a decimal with two or more digits; the Legislature's file names were read only "
                         "for one-digit decimals such as 707-701.5, so it is not looked up here. Open the chapter's "
                         "table of contents with get_legislation_toc.")
    if re.fullmatch(rf"{_CH}:[0-9A-Za-z]+-[0-9]{{1,4}}(?:\.[0-9]+)?", s):
        raise BadRequest(f"'{s}' is a colon-numbered section (insurance code, UCC); those pages were not read here, "
                         "so it is not looked up live.")
    raise BadRequest(f"A Hawaii Revised Statutes provision is a section number such as 707-701 or 707-701.5 "
                     f"(chapter-section); got {label!r}.")


def _inside(ident: tuple[str, ...], ch: str, sec: str) -> bool:
    return ident == (ch, sec)[:len(ident)]


def _chkey(ch: str) -> tuple[int, str]:
    m = re.fullmatch(r"0*([0-9]+)([A-Za-z]*)", ch)
    return int(m[1]), m[2].upper()


def _ch4(ch: str) -> str:
    n, suf = _chkey(ch)
    return f"{n:04d}{suf}"


def _file(ch: str, sec: str | None) -> str:
    if sec is None:
        return f"HRS_{_ch4(ch)}-.htm"
    whole, _, dec = sec.partition(".")
    return f"HRS_{_ch4(ch)}-{int(whole):04d}{f'_000{dec}' if dec else ''}.htm"


async def _get(url: str, what: str):
    if urlsplit(url).hostname != HOST:
        raise SourceError(f"Refusing to fetch {url}: only {HOST} is used.", "host")
    try:
        return await _http.get(url, max_bytes=MAX_BYTES)
    except SourceError:
        raise
    except Exception as e:
        raise SourceError(f"The Hawaii Legislature's data site could not be reached for {what} "
                          f"({type(e).__name__}); try again shortly", "network") from None


async def _folder(ch: str) -> str:
    """The volume folder holding the chapter, from the live /hrscurrent listing."""
    r = await _get(BASE + ROOT, "the list of volumes")
    if r.status_code != 200:
        raise SourceError(f"The Hawaii Legislature's data site failed for the list of volumes (HTTP {r.status_code})",
                          r.status_code)
    vols = re.findall(r"/hrscurrent/(Vol[0-9]{2}_Ch([0-9]{4}[A-Za-z]{0,2})-([0-9]{4}[A-Za-z]{0,2}))/", r.text)
    if not vols:
        raise SourceError(f"The Hawaii Legislature's list of volumes is in a layout this adapter does not know; "
                          f"open {BASE}{ROOT}", 200)
    k = _chkey(ch)
    for name, lo, hi in vols:
        if _chkey(lo) <= k <= _chkey(hi):
            return name
    raise NotFound(f"No volume of the Hawaii Revised Statutes holds chapter {ch}; see {EDITION_URL} for the "
                   "list of chapters.")


async def _page(ch: str, sec: str | None, what: str):
    url = f"{BASE}{ROOT}/{await _folder(ch)}/HRS{_ch4(ch)}/{_file(ch, sec)}"
    r = await _get(url, what)
    if r.status_code == 404:
        raise NotFound(f"{what}: the Legislature's data site has no page for it (it may be repealed, renumbered or "
                       f"never have existed). Check {url}")
    if r.status_code != 200:
        raise SourceError(f"The Hawaii Legislature's data site failed for {what} (HTTP {r.status_code})", r.status_code)
    try:
        return lhtml.fromstring(r.text), url
    except Exception:
        raise SourceError(f"The Legislature's page for {what} could not be read (empty or not a web page); "
                          f"open {url}", r.status_code) from None


def _paragraphs(doc) -> list:
    return doc.xpath("//div[contains(concat(' ', normalize-space(@class), ' '), ' WordSection1 ')]/p")


def _cls(p) -> str:
    return p.get("class") or ""


def _read_section(doc, ch: str, sec: str, url: str):
    """(text, heading, repealed) of the section the page shows, only if it is the one asked for."""
    ps = _paragraphs(doc)
    if not ps:
        raise SourceError(f"The Legislature's page for section {_canon(ch, sec)} is not in a layout this adapter "
                          f"knows (no WordSection1 paragraphs); open {url}", 200)
    first = bold = None
    for p in ps:
        for b in p.xpath("./b"):
            if _http.clean(_http.text(b).replace("\ufeff", "").replace("\u200b", "")).startswith("§"):
                first, bold = p, b
                break
        if first is not None:
            break
    if first is None:
        raise SourceError(f"The Legislature's page for section {_canon(ch, sec)} shows no section heading; nothing "
                          f"is returned. Open {url}", 200)
    head = _http.clean(_http.text(bold).replace("\ufeff", "").replace("\u200b", ""))
    m = _HEAD.match(head)
    if not m or _canon(m[1], m[2]) != _canon(ch, sec):
        raise SourceError(f"The Legislature's page for section {_canon(ch, sec)} showed "
                          f"{head or 'no section heading'} instead; nothing is returned. Open {url}", 200)
    whole = _http.clean(_http.text(first).replace("\ufeff", ""))
    body = [whole[len(head):].strip()] if whole.startswith(head) and whole[len(head):].strip() else []
    for p in ps[ps.index(first) + 1:]:
        if _cls(p).startswith("XNotes"):
            break
        t = _http.text(p)
        if t:
            body.append(t)
    repealed = bool(re.search(r"\brepealed\b", head, re.I))
    return "\n\n".join([f"**{head}**", *body]), head, repealed


async def _section_doc(ch: str, sec: str):
    what = f"section {_canon(ch, sec)}"
    doc, url = await _page(ch, sec, f"Hawaii Revised Statutes {what}")
    return doc, url, *_read_section(doc, ch, sec, url)


def _note(*extra: str) -> str:
    return " ".join(x for x in (*extra, OFFICIAL_NOTE) if x)


async def get_legislation_provision(id: str, provision: str) -> Provision:
    ident = _ident(id)
    ch, sec, cut = _section(provision)
    if not _inside(ident, ch, sec):
        raise BadRequest(f"Section {_canon(ch, sec)} is not inside '{'-'.join(ident)}'. Use the id {ch} for it, or "
                         f"a section inside '{'-'.join(ident)}'.")
    doc, url, text, head, repealed = await _section_doc(ch, sec)
    notes = []
    if repealed:
        notes.append("The page says this section is repealed.")
    if cut:
        notes.append("The sub-paragraphs you added were not looked for; the whole section is returned.")
    notes.append(ANNOTATION_NOTE)
    return Provision(law_id="-".join(ident), law_title=f"Hawaii Revised Statutes, chapter {ch}",
                     provision=_canon(ch, sec), text=text, url=url, as_of="", note=_note(*notes))


async def get_legislation_text(id: str) -> LawText:
    ident = _ident(id)
    if len(ident) < 2:
        raise BadRequest("The Legislature's data site has no page with a whole chapter, only a table of contents. "
                         "Read a chapter's sections with get_legislation_toc (id such as 707), then each one with "
                         "get_legislation_provision or get_legislation_text with a section id such as 707-701.")
    ch, sec = ident
    doc, url, text, head, repealed = await _section_doc(ch, sec)
    return LawText(id=_canon(ch, sec), title=f"Hawaii Revised Statutes, chapter {ch}: {head}", text=text, url=url,
                   as_of="", metadata={"sections": "1"},
                   note=_note("The page says this section is repealed." if repealed else "", ANNOTATION_NOTE))


def _indent(p) -> int:
    t = "".join(p.itertext()).replace("\xa0", " ").replace("\ufeff", "")
    return len(t) - len(t.lstrip(" \t\r\n"))


async def get_legislation_toc(id: str) -> Toc:
    ident = _ident(id)
    if len(ident) == 2:
        raise BadRequest(f"'{_canon(*ident)}' is a section; read it with get_legislation_provision. A table of "
                         f"contents is for a chapter such as {ident[0]}.")
    ch = ident[0]
    doc, url = await _page(ch, None, f"Hawaii Revised Statutes chapter {ch}")
    ps = _paragraphs(doc)
    stop = next((i for i, p in enumerate(ps) if _cls(p).startswith("XNotes")), len(ps))   # notes follow the list
    lines = [(_indent(p), _http.clean(_http.text(p).replace("\ufeff", ""))) for p in ps[:stop]]
    lines = [(i, t) for i, t in lines if t]
    if len(lines) < 3 or not re.fullmatch(rf"CHAPTER\s+{re.escape(ch)}", lines[0][1], re.I):
        raise SourceError(f"The Legislature's page for chapter {ch} showed {lines[0][1] if lines else 'nothing'} "
                          f"instead of its table of contents; nothing is returned. Open {url}", 200)
    title = f"Hawaii Revised Statutes, CHAPTER {ch} {lines[1][1]}"
    entries: list[TocEntry] = []
    for ind, t in lines[2:]:
        if t.lower() == "section":
            continue
        m = re.match(rf"({_CH}-[0-9]{{1,4}}(?:\.[0-9]+)?)\s+(?!(?:to|and)\s)\S", t)      # not a range
        if m:
            sm = _SECTION.fullmatch(m[1])
            entries.append(TocEntry(t, 1, _canon(sm[1], sm[2]) if sm else ""))
        elif re.match(rf"{_CH}-[0-9]", t):                       # "707-723 to 725 Repealed", "707-739, 740 Repealed"
            entries.append(TocEntry(t, 1, ""))
        elif ind >= 8 and entries and not re.match(r"(?i)part\b", t):
            e = entries[-1]
            entries[-1] = TocEntry(f"{e.title} {t}", e.level, e.provision)
        else:
            entries.append(TocEntry(t, 0, ""))
    if not any(e.provision for e in entries):
        raise SourceError(f"The Legislature's page for chapter {ch} has no list of sections in a layout this adapter "
                          f"knows; open {url}", 200)
    return Toc(id=ch, title=title, url=url, entries=entries,
               note=_note("Rows marked Repealed, and ranges such as \"707-723 to 725 Repealed\", are listed as the "
                          "page shows them."))
