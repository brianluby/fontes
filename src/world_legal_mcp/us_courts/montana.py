"""Montana Supreme Court opinions, read from the court's own site (courts.mt.gov and juddocumentservice.mt.gov).

Source and what was checked (2026-12-02):
  * robots.txt: courts.mt.gov/robots.txt and juddocumentservice.mt.gov/robots.txt do not exist
    (the first answers 404; the second answers with the site's app page, not a robots file); mt.gov
    answers 404 too. So nothing is disallowed and no Crawl-delay is set.
  * Coverage, measured 2026-12-02: the current-year page lists 111 entries for the 193 opinions numbered so
    far in 2026; the older-summaries page holds 2021 to 2025 only (about 744 entries). An entry whose
    citation is mistyped on the court's page ("2026 MT 9A") is skipped, never guessed.
  * The court's "Published Opinion Summaries" page (courts.mt.gov/courts/supreme/Summaries/) lists the
    current year's published opinions as "2026 MT 193", a case name linked to the opinion PDF
    (juddocumentservice.mt.gov/getDocByCTrackId?DocId=...), and a short summary. The "Older Opinion
    Summaries" page (.../Summaries/archives) lists earlier years the same way. It says: "The Case
    Summaries ... are provided as a courtesy to the public ... are not a part of the published
    Opinions or official records of the Montana Supreme Court ... Each Case Summary includes a
    publicly accessible link to the official, published Opinion".
  * Terms: the court site's footer links only "Privacy & Security" (mt.gov/1240-X06.pdf, the State's
    Internet Privacy and Security Policy). Read in full: it says nothing about automated access,
    copying or re-use; it says attempts to compromise the hosting systems "could be subject to legal
    action". No other terms or copyright page was found on either host.
  * A DocId the court does not have answers 500 with a JSON error, not 404, so ids here are only the
    citations found in the court's own listing, and the PDF's own header must show the same citation.

Ids (the part after "us-court/montana/"):
  "2026-MT-193"           the neutral citation (also accepted as "2026 MT 193")
  "2024-MT-155@493129"    when the listing shows the same citation for two documents, the DocId picks one.
"""
from __future__ import annotations

import html as _html
import re
import time

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "courts.mt.gov"
DOC_HOST = "juddocumentservice.mt.gov"
HOSTS = [HOST, DOC_HOST]
PAGE = f"https://{HOST}/courts/supreme/Summaries/"
ARCHIVE = f"https://{HOST}/courts/supreme/Summaries/archives"
DOC_URL = f"https://{DOC_HOST}/getDocByCTrackId?DocId="
MIN_INTERVAL = {HOST: 1.0, DOC_HOST: 1.0}
COURT = "Supreme Court of Montana"
_LIST_TTL = 3600.0
_MAX_PDF = 5 * 2**20
_MAX_PAGE = 4 * 2**20

_PRIVACY = "http://mt.gov/1240-X06.pdf"

SOURCE = Source(
    name="Montana Supreme Court: published opinions",
    url=PAGE,
    covers=("caselaw",),
    auth="none",
    rate_limit=("no robots.txt on courts.mt.gov, juddocumentservice.mt.gov or mt.gov, so no Crawl-delay; "
                "we wait 1 s between requests (our own choice, checked 2026-12)"),
    terms_url=_PRIVACY,
    commercial_use=None,
    warning=("Opinion PDFs as posted by the Montana Supreme Court. Only the Supreme Court, and only the "
             "opinions the court's summaries pages list: the current year and 2021 to 2025, and only "
             "opinions the court wrote a summary for (the 2026 page lists 111 of the 193 opinions numbered "
             "so far, checked 2026-12-02). Other opinions are not reachable here. Search covers case names, citations and the "
             "court's short summaries, not the text of opinions; the summaries are the court's courtesy "
             "and are not part of the opinions. No terms of use or copyright page was found on the court's "
             "sites; the State's Internet Privacy and Security Policy (the only footer link) says nothing "
             "about automated access or re-use."),
    official=True,
)

_CITE_END = re.compile(r"(\d{4})\s*MT\s*(\d+)\s*$")
_CITE = re.compile(r"(\d{4})\s*MT\s*(\d+)\b")
_ID = re.compile(r"^\s*(\d{4})[\s-]*MT[\s-]*(\d+)\s*(?:@\s*(\d+))?\s*$", re.I)
_ANCHOR = re.compile(r'<a\s[^>]*href="[^"]*getDocByCTrackId\?DocId=(\d+)"[^>]*>(.*?)</a>', re.S | re.I)
_TAGS = re.compile(r"<[^>]+>")

_list: tuple[float, list[dict]] | None = None


def _canon(year: str, num: str) -> str:
    return f"{year}-MT-{int(num)}"


def _text(s: str) -> str:
    return _http.clean(_html.unescape(_TAGS.sub(" ", s)))


def _parse_list(page: str) -> list[dict]:
    items = []
    anchors = list(_ANCHOR.finditer(page))
    for k, a in enumerate(anchors):
        m = _CITE_END.search(_text(page[max(0, a.start() - 160):a.start()]).replace(" ", ""))
        if not m:
            continue   # never invent a citation: an entry without one is not addressable
        end = anchors[k + 1].start() if k + 1 < len(anchors) else len(page)
        tail = page[a.end():end]
        hr = re.search(r"<hr", tail, re.I)
        summary = _text(tail[:hr.start()] if hr else tail[:3000])
        summary = re.sub(r"\s*Points of Interest:\s*", " Points of interest: ", summary)
        items.append({"cite": f"{m.group(1)} MT {int(m.group(2))}", "key": _canon(m.group(1), m.group(2)),
                      "name": _text(a.group(2)), "doc": a.group(1), "summary": summary[:2500]})
    return items


async def _items() -> list[dict]:
    global _list
    if _list and time.monotonic() - _list[0] < _LIST_TTL:
        return _list[1]
    items, seen = [], set()
    for url, what in ((PAGE, "Montana current-year opinion summaries"), (ARCHIVE, "Montana older opinion summaries")):
        r = await _http.get_or_raise(url, what, max_bytes=_MAX_PAGE)
        for i in _parse_list(r.text):
            if i["doc"] not in seen:
                seen.add(i["doc"])
                items.append(i)
    if not items:
        raise SourceError("Montana summaries pages: no opinions found in them", "format")
    _list = (time.monotonic(), items)
    return items


def _dup_keys(items: list[dict]) -> set[str]:
    seen, dup = set(), set()
    for i in items:
        (dup if i["key"] in seen else seen).add(i["key"])
    return dup


def _hit_id(i: dict, dups: set[str]) -> str:
    return f"{i['key']}@{i['doc']}" if i["key"] in dups else i["key"]


def _url(i: dict) -> str:
    return DOC_URL + i["doc"]


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Montana ids look like 2026-MT-193 (the neutral citation, 2026 MT 193); for a "
                         "citation the court's lists show twice, 2024-MT-155@493129.")
    key, doc = _canon(m.group(1), m.group(2)), m.group(3)
    items = await _items()
    found = [i for i in items if i["key"] == key]
    if not found:
        raise NotFound(f"Montana: {m.group(1)} MT {int(m.group(2))} is not on the court's opinion summaries "
                       f"pages (current year and the older years it lists; other years are not reachable here).")
    if doc:
        found = [i for i in found if i["doc"] == doc]
        if not found:
            raise NotFound(f"Montana: no {key} with DocId {doc} on the court's summaries pages.")
    elif len(found) > 1:
        opts = ", ".join(f"{i['name']} ({_hit_id(i, {key})})" for i in found)
        raise BadRequest(f"Montana: the court's pages list {found[0]['cite']} more than once; pick one by id: {opts}.")
    i = found[0]
    url = _url(i)
    r = await _http.get_or_raise(url, "Montana opinion PDF", max_bytes=_MAX_PDF)
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:
        raise SourceError(f"Montana opinion PDF could not be read ({type(e).__name__}); open {url} directly.",
                          "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {url} directly.", "format")
    head = _CITE.findall(text[:1500])
    if not any(_canon(y, n) == key for y, n in head):
        raise SourceError(f"The court's list gives {i['cite']} for this PDF but the PDF's own header does not "
                          f"show that citation; nothing is returned. Open {url} to check.", "mismatch")
    first = text.split("\n", 1)[0].strip()
    case_no = first if re.fullmatch(r"[A-Z]{2}\s*\d{2}-\d{3,5}(?:\s*,\s*[A-Z]{2}\s*\d{2}-\d{3,5})*", first) else ""
    date = ""
    dm = re.search(r"Decided:\s*([A-Z][a-z]+)\s+(\d{1,2}),\s*(\d{4})", text[:3000])
    if dm:
        date = _http.en_date(dm.group(0).split(":", 1)[1])
    meta = {"Citation": i["cite"], "Source file": url}
    return Decision(id=_hit_id(i, _dup_keys(items)), title=i["name"], text=text, url=url, court=COURT,
                    date=date, case_number=case_no, summary="", metadata=meta,
                    note="Opinion PDF as posted by the Montana Supreme Court; the date is the 'Decided' date printed in it.")


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    items = await _items()
    dups = _dup_keys(items)
    words = _http.fold_ascii_ws(query).split()
    hits = [i for i in items if all(w in _http.fold_ascii_ws(f"{i['name']} {i['cite']} {i['summary']}") for w in words)]
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=_hit_id(i, dups), title=i["name"], court=COURT, date="", case_number=i["cite"],
                       url=_url(i), snippet=i["summary"][:300]) for i in hits[start:start + limit]]
    note = (f"Opinions the Montana Supreme Court lists on its summaries pages ({len(items)} found). This matches "
            f"case names, citations and the court's short summaries (a courtesy, not part of the opinions), not "
            f"the text of the opinions. Only the current year and 2021 to 2025 are listed, and only opinions with a court summary; the rest are not reachable here. "
            f"Hits carry no date; get_decision shows the decision date from the PDF.")
    if not hits:
        note += (" Nothing matched. This is NOT a finding that no opinion deals with the subject: only names, "
                 "citations and summaries were searched, not the text of opinions.")
    return Results(items=out, total=len(hits), incomplete=True, note=note)
