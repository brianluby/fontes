"""Rhode Island Supreme Court opinions, read from the court's own site (www.courts.ri.gov).

Source and what was checked (2026-12-02):
  * robots.txt on www.courts.ri.gov is "User-agent: * / Disallow: /*AllItems.aspx / Disallow: /Lists/":
    no Crawl-delay; the opinion PDFs and the opinions page are not disallowed.
  * No terms of use, disclaimer or copyright page was found: the site footer is a SharePoint list
    that the page does not render for us, and /Pages/disclaimer.aspx answers 404. So no written
    permission or prohibition on automated access was found; nothing here claims one.
  * Every opinion PDF carries the court's notice: "This opinion is subject to formal revision before
    publication in the Rhode Island Reporter". Every answer says so.
  * The court has no keyless search or archive listing we could use. Its page
    /Courts/SupremeCourt/Pages/opinions-orders.aspx lists only the most recent items (about 10,
    opinions mixed with orders). Older opinions are reachable only by their docket number, because
    the PDF file name is Opinions/Supreme-YY-N.pdf.

Ids (the part after "us-court/rhode-island/"): the Supreme Court docket number, "2024-219"
(also accepted as "2024-0219-Appeal", "No. 2024-219" or "Supreme-24-219"). It is the number the
court prints on the opinion ("No. 2024-219-Appeal") and in the PDF file name. The PDF's own header
must show the same number, otherwise nothing is returned. A docket with no opinion PDF is NotFound.
Title and date come only from the court's recent list; for an older opinion they are left blank
(the PDF carries no filing date).
"""
from __future__ import annotations

import re
import time

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, NotFound, Source, SourceError
from ..models import Decision, DecisionHit, Results

HOST = "www.courts.ri.gov"
HOSTS = [HOST]
PAGE = f"https://{HOST}/Courts/SupremeCourt/Pages/opinions-orders.aspx"
PDF = f"https://{HOST}/Opinions/Supreme-{{yy}}-{{n}}.pdf"
MIN_INTERVAL = {HOST: 1.0}
COURT = "Supreme Court of Rhode Island"
_LIST_TTL = 3600.0
_MAX_PDF = 5 * 2**20

SOURCE = Source(
    name="Rhode Island Judiciary: Supreme Court opinions",
    url=PAGE,
    covers=("caselaw",),
    auth="none",
    rate_limit=("robots.txt sets no Crawl-delay; we wait 1 s between requests (our own choice, "
                "checked 2026-12)"),
    terms_url=PAGE,
    commercial_use=None,
    warning=("Opinions as posted by the court: subject to formal revision before publication in the "
             "Rhode Island Reporter. Only the Supreme Court (Rhode Island has no intermediate appellate "
             "court). Search covers only the court's short list of recent items (case names and docket "
             "numbers), never the text of opinions; any opinion can be read by its docket number. An "
             "older opinion that is not on the court's recent list comes back with the title "
             "\"No. <docket>\" and no date. No "
             "terms-of-use page was found on courts.ri.gov, so no permission for automated use or "
             "re-use is claimed."),
    official=True,
)

_ID = re.compile(r"^\s*(?:no\.?\s*)?(?:supreme-)?(\d{2}|\d{4})\s*-\s*0*(\d{1,5})(?:\s*-\s*[\w.]+)?\.?(?:\.pdf)?\s*$", re.I)
_HEAD = re.compile(r"No\.\s*(\d{4})\s*-\s*0*(\d+)", re.I)
_LISTED = re.compile(r"/Opinions/Supreme-(\d{2})-(\d+)\.pdf$", re.I)

_list: tuple[float, list[dict]] | None = None


def _key(year: str, n: str) -> str:
    y = int(year)
    y = y + 2000 if y < 100 else y
    return f"{y}-{int(n)}"


def _pdf_url(key: str) -> str:
    y, n = key.split("-")
    return PDF.format(yy=f"{int(y) % 100:02d}", n=n)


def _parse_list(data: bytes) -> list[dict]:
    root = lhtml.fromstring(data)
    out = []
    for tr in root.iter("tr"):
        tds = tr.findall("td")
        a = tds[0].find(".//a") if tds else None
        if len(tds) < 4 or a is None:
            continue
        m = _LISTED.search((a.get("href") or "").strip())
        if not m:   # orders, executive and administrative orders are not opinions
            continue
        raw_date = tds[2].text_content().split(";")[-1][:10]
        out.append({"key": _key(m.group(1), m.group(2)), "title": _http.clean(tds[1].text_content()),
                    "date": raw_date if re.fullmatch(r"\d{4}-\d\d-\d\d", raw_date) else "",
                    "docket": _http.clean(tds[3].text_content()).rstrip("."),
                    "url": _pdf_url(_key(m.group(1), m.group(2)))})
    return out


async def _items() -> list[dict]:
    global _list
    if _list and time.monotonic() - _list[0] < _LIST_TTL:
        return _list[1]
    r = await _http.get_or_raise(PAGE, "Rhode Island opinions page", max_bytes=3 * 2**20)
    items = _parse_list(r.content)
    _list = (time.monotonic(), items)
    return items


def _note() -> str:
    return ("Opinion as posted by the Rhode Island Supreme Court: subject to formal revision before "
            "publication in the Rhode Island Reporter. Title and date appear only for opinions on the "
            "court's list of recent items; the PDF carries no filing date.")


async def get_decision(id: str) -> Decision:
    m = _ID.match(id or "")
    if not m:
        raise BadRequest("Rhode Island ids are Supreme Court docket numbers like 2024-219 "
                         "(also 2024-0219-Appeal or Supreme-24-219).")
    key = _key(m.group(1), m.group(2))
    if not 1990 <= int(key[:4]) <= 2100:
        raise BadRequest(f"Rhode Island: {key} is not a plausible docket year.")
    url = _pdf_url(key)
    r = await _http.get_or_raise(url, f"Rhode Island opinion {key}", max_bytes=_MAX_PDF)
    if not r.content.startswith(b"%PDF"):
        raise NotFound(f"Rhode Island: no opinion PDF for docket {key}.")
    try:
        text = _http.pdf_text(r.content)
    except Exception as e:
        raise SourceError(f"Rhode Island opinion PDF could not be read ({type(e).__name__}); open "
                          f"{url} directly.", "format") from e
    if not text:
        raise SourceError(f"The PDF has no text layer; open {url} directly.", "format")
    head = _HEAD.findall(text[:1500])
    if not any(_key(y, n) == key for y, n in head):
        raise SourceError(f"The PDF at {url} does not show docket No. {key} in its own header; nothing "
                          f"is returned. Open it to check.", "mismatch")
    listed = None
    try:
        listed = next((i for i in await _items() if i["key"] == key), None)
    except SourceError:
        pass   # title and date are extras: the opinion itself was verified above
    dm = re.search(r"No\.\s*\d{4}\s*-\s*\d+\s*-\s*([\w.]+?)\.?\s*(?:\n|$)", text[:1500])
    docket = f"{key}-{dm.group(1)}" if dm else key
    return Decision(
        id=key, title=listed["title"] if listed else f"No. {docket}", text=text, url=url, court=COURT,
        date=listed["date"] if listed else "", case_number=docket,
        metadata={"Source file": url,
                  "Text status": "Opinion from the court's site; subject to formal revision before "
                                 "publication in the Rhode Island Reporter"},
        note=_note())


async def search_caselaw(query: str, *, limit: int = 10, page: int = 1, filters: dict | None = None) -> Results:
    items = await _items()
    words = _http.fold_ascii_ws(query).split()
    hits = [i for i in items if all(w in _http.fold_ascii_ws(f"{i['title']} {i['docket']} {i['key']}")
                                    for w in words)]
    start = (max(page, 1) - 1) * limit
    out = [DecisionHit(id=i["key"], title=i["title"], court=COURT, date=i["date"],
                       case_number=i["docket"], url=i["url"]) for i in hits[start:start + limit]]
    note = (f"Rhode Island has no search the court offers us. This matches case names and docket numbers "
            f"among the {len(items)} opinions on the court's short list of recent items, not the text of "
            f"opinions and not older opinions; read any opinion by docket number (for example 2024-219).")
    if not hits:
        note += " Nothing matched. This is NOT a finding that no opinion deals with the subject."
    return Results(items=out, total=len(hits), incomplete=True, note=note)
