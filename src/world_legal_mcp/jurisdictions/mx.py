"""Mexico: federal legislation only (no case law), from the Chamber of Deputies' "Leyes Federales
Vigentes" library, verified 2026-12-03.

  * Index: https://www.diputados.gob.mx/LeyesBiblio/index.htm (ISO-8859-1, ~318 federal laws, codes,
    regulations and the budget/revenue laws). One table row per law: number, title (link to
    /LeyesBiblio/ref/<slug>.htm), "DOF dd/mm/yyyy" (publication date, sometimes a note such as
    "(Abrogado en un plazo ...)" or "(Declaratoria de Invalidez de la Ley DOF ...)"), the last reform
    ("DOF dd/mm/yyyy", "Sin reforma", or a Supreme Court ruling) and the text-vigente links.
  * Full text exists only as a PDF with a text layer: /LeyesBiblio/pdf/<NAME>.pdf (the name in the index
    row: CPEUM.pdf, CCF.pdf, or a bare number such as 79.pdf). There is no HTML text (/LeyesBiblio/htm/
    answers 404). Every page repeats a header (title, "CÁMARA DE DIPUTADOS DEL H. CONGRESO DE LA UNIÓN",
    "Secretaría General", "Secretaría de Servicios Parlamentarios", "Última Reforma DOF ...", "N de M"),
    which is removed. The id is the ref slug ("cpeum"); the PDF stem and both URLs are accepted too.
  * Articles are cut from the extracted text at lines "Artículo N." / "Artículo 2o.-A" / "Artículo 7 Bis.-";
    a body ends at the next article, a Libro/Título/Capítulo/Sección line, or "Transitorios". The
    Chamber's own reform notes ("Párrafo reformado DOF ...") stay in the text. pypdf sometimes splits a
    word with a stray space ("de recho"); the provision and text carry a note saying so.
  * The CPEUM PDF (416 pages) takes ~17 s to extract, so the text is read in a worker thread and cached.

Terms and robots.txt (2026-12-03):
  * https://www.diputados.gob.mx/robots.txt answers 404 ("The requested URL /robots.txt was not found on
    this server."): no rules, no Crawl-delay. No terms-of-use page found: /aviso_legal.htm and
    /aviso_privacidad.htm answer 404 and the index footer carries only "© 2024 Honorable Cámara de
    Diputados". Crawl pace not stated: 0.25 s between requests.
  * Copyright: Ley Federal del Derecho de Autor art. 14 fr. VIII (the Chamber's own copy,
    /LeyesBiblio/pdf/LFDA.pdf, read 2026-12-03) says legislative texts "así como sus traducciones
    oficiales" are not protected as works; the same article protects "concordancias, interpretaciones,
    estudios comparativos, anotaciones, comentarios y demás trabajos similares". Whether the Chamber's
    consolidation and its notes are covered is not stated anywhere we found: unverified.

Not used:
  * Supreme Court (scjn.gob.mx, sjf2.scjn.gob.mx, bj.scjn.gob.mx): Incapsula bot wall; not passed.
    So no case law.
  * Diario Oficial de la Federación (dof.gob.mx): original publications, not consolidated; not built.
  * State laws: the Chamber's library is federal only.
"""
from __future__ import annotations

import asyncio
import re
import time
from urllib.parse import unquote

from lxml import html as lhtml

from .. import _http
from ..base import BadRequest, Jurisdiction, NotFound, Source, SourceError
from ..models import LawHit, LawText, Provision, Results, Toc, TocEntry

HOST = "www.diputados.gob.mx"
BASE = f"https://{HOST}/LeyesBiblio/"
INDEX_URL = BASE + "index.htm"
NAME = "Cámara de Diputados"
INDEX_TTL = 6 * 3600
EXTRACT_NOTE = ("Text extracted from the Chamber's PDF: a word can be split by a stray space "
                "(e.g. 'de recho'); check the PDF before quoting.")

_index_cache: dict = {}
_cache: dict = {}


# --------------------------------------------------------------------------- index

def _capitalise(title: str) -> str:
    w = title.split(" ", 1)
    return (w[0].capitalize() + (" " + w[1] if len(w) > 1 else "")) if w[0].isupper() and len(w[0]) > 1 else title


def _dof(s: str) -> str:
    m = re.search(r"DOF\s+(\d{2}/\d{2}/\d{4})", s)
    return _http.iso_date(m[1]) if m else ""


def _parse_index(content: bytes) -> list[dict]:
    doc = lhtml.fromstring(content.decode("cp1252", errors="replace"))
    rows = []
    for tr in doc.xpath("//tr[td]"):
        tds = tr.xpath("./td")
        if len(tds) != 4 or not re.fullmatch(r"\d{3}", _http.clean(tds[0].text_content())):
            continue
        a = tds[1].xpath('.//a[starts-with(@href, "ref/")]')
        pdf = [h for h in tds[3].xpath(".//a/@href") if re.match(r"pdf/[^/]+\.pdf$", h)]
        if not a or not pdf:
            continue
        slug = a[0].get("href")[4:].rsplit(".", 1)[0].lower()
        title = _capitalise(_http.clean(a[0].text_content()))
        cell = _http.clean(tds[1].text_content())
        rest = cell[len(_http.clean(a[0].text_content())):]
        rest = re.sub(r"DOF\s+\d{2}/\d{2}/\d{4}", "", rest, count=1)
        rest = _http.clean(rest.replace("Nueva reforma", "")).strip(" ()")
        status = "in force" if not rest else (f"in force; {rest}" if rest.startswith("Abrogado") else rest)
        last = _http.clean(tds[2].text_content())
        rows.append({"id": slug, "title": title, "date": _dof(cell), "last": _dof(last) if last.startswith("DOF") else "",
                     "last_note": last, "status": status, "url": f"{BASE}ref/{slug}.htm", "pdf": BASE + pdf[0]})
    return rows


async def _index() -> list[dict]:
    hit = _index_cache.get("rows")
    if hit and time.monotonic() - hit[0] < INDEX_TTL:
        return hit[1]
    r = await _http.get(INDEX_URL)
    if r.status_code != 200:
        raise SourceError(_http.error(NAME, "law index failed", r.status_code), r.status_code)
    rows = _parse_index(r.content)
    if not rows:
        raise SourceError(f"Error ({NAME}): the law index no longer has the expected layout. Open {INDEX_URL}.")
    _index_cache["rows"] = (time.monotonic(), rows)
    return rows


def _norm_id(id: str) -> str:
    s = unquote((id or "").strip())
    m = ".." not in s and re.fullmatch(r"(?:.*/)?(?:(?:ref|pdf)/)?([A-Za-z0-9_]{1,40})(?:\.(?:htm|pdf))?", s)
    if not m:
        raise BadRequest("A law id is the short name from search_legislation, e.g. 'cpeum' (the "
                         "diputados.gob.mx/LeyesBiblio/ref/cpeum.htm link also works).")
    return m[1].lower()


async def _row(id: str) -> dict:
    lid = _norm_id(id)
    rows = await _index()
    for r in rows:
        if r["id"] == lid or r["pdf"].rsplit("/", 1)[-1][:-4].lower() == lid:
            return r
    raise NotFound(f"No law '{lid}' in the Chamber of Deputies' federal law list. Use search_legislation for ids.")


# --------------------------------------------------------------------------- text structure

_ORD = (r"(?:pr[ií]mer[oa]?|segund[oa]|tercer[oa]?|cuart[oa]|quint[oa]|sext[oa]|s[eé]ptim[oa]|octav[oa]|"
        r"noven[oa]|d[eé]cim[oa]|und[eé]cim[oa]|duod[eé]cim[oa]|vig[eé]sim[oa]|[uú]nic[oa]|preliminar|"
        r"bis|ter|qu[aá]ter)")
_TOK = rf"(?:[IVXLC]+|\d{{1,3}}|{_ORD})"
_STRUCT = re.compile(rf"^(libro|t[ií]tulo|cap[ií]tulo|secci[oó]n|subsecci[oó]n)\s+{_TOK}(?:\s+{_TOK}){{0,2}}\.?$", re.I)
_LEVEL = {"libro": 0, "título": 0, "titulo": 0, "capítulo": 1, "capitulo": 1, "sección": 2, "seccion": 2,
          "subsección": 3, "subseccion": 3}
_TRANS = re.compile(r"^(?:art[ií]culos?\s+)?(?:t\s?r\s?a\s?n\s?s\s?i\s?t\s?o\s?r\s?i\s?o\s?s?|disposiciones\s+transitorias)"
                    r"(?:\s+de\s+decretos\s+de\s+reforma)?\.?$", re.I)
_WORDART = re.compile(r"^art[ií]culo\s+(?:primer|segund|tercer|cuart|quint|sext|s[eé]ptim|octav|noven|d[eé]cim|"
                      r"vig[eé]sim|[uú]nic)\w*\b", re.I)
_NOTE = re.compile(r"^(?:p[aá]rrafos?|art[ií]culos?|fracci[oó]n(?:es)?|incisos?|apartados?|denominaci[oó]n|cap[ií]tulo|"
                   r"t[ií]tulo|secci[oó]n|libro|ep[ií]grafe|numerales?|bases?|fe de erratas|nota|texto|r[uú]brica|"
                   r"subsecci[oó]n|disposici[oó]n|reglas?|p[aá]gina)\b[^\n]{0,140}?DOF\s+\d{2}-\d{2}-\d{4}[\d\s,\-yal.]*$", re.I)
_FRACTION = re.compile(r"^(?:[IVXLC]{1,6}|[A-Z]|\d{1,2})\.(?:\s|-)|^[a-z]\)\s")
_END = re.compile(r"(?:(?<!\d[oº°])(?<!\b[Aa]rt)(?<!\b[Ff]racc)(?<!\b[Nn]úm)\.|[;:!?”»])$")
_HDR = (re.compile(r"^CÁMARA DE DIPUTADOS DEL H\. CONGRESO DE LA UNIÓN$"), re.compile(r"^Secretaría General$"),
        re.compile(r"^Secretaría de Servicios Parlamentarios$"), re.compile(r"^Última Reforma DOF \d\d-\d\d-\d{4}$"),
        re.compile(r"^\d+ de \d+$"))
_BIS = r"(bis|ter|qu[aá]ter|quinquies|sexies|septies|octies|nonies|decies)"


def _heading(line: str):
    """(label, title) for an article heading line ('Artículo 2o.-A.- ...'), else None.

    A cross reference at the start of a wrapped line ('Artículo 73 de esta ...') has no '.' or '-'
    after the number, so it is not a heading."""
    m = re.match(r"(?i)art[ií]culo\s+(\d{1,4})", line)
    if not m:
        return None
    n, rest = m[1], line[m.end():]
    rest = re.sub(r"^\s*[oº°](?![A-Za-zÁ-ú])", "", rest)
    label = n
    sm = re.match(rf"(?i)\s*-?\s*{_BIS}\b", rest)
    if sm:
        rest = rest[sm.end():]
        label += " " + sm[1].capitalize()
        xm = re.match(r"\s+(\d{1,2}|[A-Z])(?=\s*[.\-–])", rest)
        if xm:
            rest = rest[xm.end():]
            label += " " + xm[1]
    else:
        lm = re.match(r"\s*\.?\s*-([A-Z])(?=\s*[.\-–:]|\s*$)", rest)
        if lm:
            rest = rest[lm.end():]
            label += "-" + lm[1]
    if not re.match(r"\s*[.\-–]", rest):
        return None
    return label, f"Artículo {label}"


def _label(p: str) -> str:
    s = _http.fold_marks(_http.clean(p))
    s = re.sub(r"^(?:articulo|art\.?)\s*", "", s).strip(" .-–:")
    m = re.fullmatch(rf"(\d{{1,4}})\s*[oº°]?\.?\s*(?:-\s*)?(?:([a-z])\b)?\s*(?:{_BIS}(?:\s*(\d{{1,2}}|[a-z]))?)?", s)
    if not m:
        raise BadRequest(f"Provision '{p}' not understood. Use an article number: '5', 'Artículo 1o.', "
                         "'27-A' or '5 Bis'.")
    out = m[1] + (f"-{m[2].upper()}" if m[2] else "")
    if m[3]:
        out += " " + m[3].capitalize() + (f" {m[4].upper()}" if m[4] else "")
    return out


def _clean_pages(text: str) -> list[str]:
    pages = text.split("\n\n")
    head = text.split("\n", 1)[0]
    lines: list[str] = []
    for i, pg in enumerate(pages):
        pl = pg.split("\n")
        if i > 0 and pl and pl[0] == head:
            pl = pl[1:]
        for j, ln in enumerate(pl):
            if any(h.match(ln) for h in _HDR):
                continue
            if i == 0 and j > 0 and ln == head and j < 9:
                continue
            lines.append(ln)
    return lines


def _build(text: str) -> dict:
    """Paragraphs of the cleaned text, each with a kind, plus article and contents lists.

    kinds: art (article heading and body), label (Título/Capítulo/...), desc (the heading's name),
    note (the Chamber's reform note), trans (Transitorios and word-numbered articles), text."""
    paras: list[str] = []
    kinds: list[str] = []
    for ln in _clean_pages(text):
        if _heading(ln):
            kind = "art"
        elif _STRUCT.match(ln):
            kind = "label"
        elif _TRANS.match(ln) or _WORDART.match(ln):
            kind = "trans"
        elif _NOTE.match(ln) and len(ln) < 200:
            kind = "note"
        else:
            kind = ""
        start = bool(kind) or not paras or kinds[-1] in ("label", "note", "trans") or _END.search(paras[-1]) \
            or _FRACTION.match(ln)
        if kinds and kinds[-1] == "label" and not kind:
            kind = "desc"
        if start:
            paras.append(ln)
            kinds.append(kind or "text")
        else:
            paras[-1] += " " + ln
    arts: list[tuple[int, str, str]] = []
    toc: list[tuple[int, str, str]] = []
    seen: set[str] = set()
    depth = -1
    i = 0
    while i < len(paras):
        k = kinds[i]
        if k == "label":
            parts = []
            level = _LEVEL[paras[i].split()[0].lower()]
            while i < len(paras) and kinds[i] == "label":
                parts.append(paras[i].rstrip("."))
                i += 1
            if i < len(paras) and kinds[i] == "desc":
                parts.append(paras[i])
                i += 1
            toc.append((level, " – ".join(parts), ""))
            depth = level
            continue
        if k == "art":
            label, title = _heading(paras[i])
            if label not in seen:
                seen.add(label)
                arts.append((i, label, title))
                toc.append((depth + 1, title, label))
        i += 1
    return {"paras": paras, "kinds": kinds, "arts": arts, "toc": toc}


def _slice(law: dict, label: str) -> str:
    for i, lab, _ in law["arts"]:
        if lab == label:
            end = i + 1
            while end < len(law["paras"]) and law["kinds"][end] in ("text", "note", "desc"):
                end += 1
            return "\n\n".join(law["paras"][i:end])
    raise NotFound(f"No article {label} in this law. Use get_legislation_toc for the article labels.")


async def _law(id: str) -> dict:
    row = await _row(id)
    if row["id"] in _cache:
        return _cache[row["id"]]
    r = await _http.get(row["pdf"])
    if r.status_code != 200 or not r.content.startswith(b"%PDF"):
        raise SourceError(_http.error(NAME, "PDF download failed", r.status_code), r.status_code)
    try:
        text = await asyncio.to_thread(_http.pdf_text, r.content)
    except Exception as e:  # pypdf raises many types on a damaged file
        raise SourceError(f"Error ({NAME}): the PDF could not be read ({type(e).__name__}). Open {row['pdf']}.")
    if not text.strip():
        raise SourceError(f"Error ({NAME}): this PDF has no text layer (a scan). Open it directly: {row['pdf']}")
    law = {**row, **_build(text)}
    return _http.lru_put(_cache, row["id"], law, 6)


def _note(law: dict) -> str:
    n = EXTRACT_NOTE
    if "Sentencia" in law["last_note"]:
        n += f" The Chamber lists a Supreme Court ruling for this law ('{law['last_note']}'); the text may not reflect it."
    return n


# --------------------------------------------------------------------------- adapter

class Mexico(Jurisdiction):
    code = "mx"
    name = "Mexico"
    languages = ("es",)
    aliases = ("mexico", "méxico", "mex", "estados unidos mexicanos")
    sources = (
        Source(
            name="Cámara de Diputados: Leyes Federales Vigentes (diputados.gob.mx/LeyesBiblio)",
            url=INDEX_URL,
            covers=("legislation",),
            licence="No terms page found (robots.txt and /aviso_legal.htm answer 404; footer '© 2024 Honorable "
                    "Cámara de Diputados'). Legislative texts are excluded from copyright protection by "
                    "Ley Federal del Derecho de Autor art. 14 fr. VIII, but whether that covers the Chamber's "
                    "consolidation and notes is unverified.",
            commercial_use=None,
            ai_use=None,
            auth="none",
            rate_limit="unknown; 0.25 s spacing, no 429 seen (2026-12)",
            terms_url="https://www.diputados.gob.mx/",
            warning="Consolidated federal text read from the Chamber of Deputies' PDFs, which can split words "
                    "with stray spaces; the Diario Oficial de la Federación is the official publication of each reform.",
        ),
    )
    legislation_filters = {}
    min_interval = {HOST: 0.25}
    notes = ("Legislation only: ~318 federal laws, codes, regulations of Congress and the annual budget "
             "laws, current consolidated text (Constitution, Código Civil Federal, Código de Comercio, ...). "
             "Search matches the title. No case law (the Supreme Court's sites sit behind a bot wall) and no "
             "state laws.")
    gaps = (
        "Case law (Suprema Corte de Justicia de la Nación, Semanario Judicial de la Federación): bot wall "
        "(Incapsula) on scjn.gob.mx and sjf2.scjn.gob.mx; not passed",
        "State and municipal laws: the Chamber of Deputies' library is federal only",
        "Past versions of a law and original Diario Oficial texts (dof.gob.mx): not built",
    )
    samples = {
        "legislation_query": "Constitución Política",
        "law_id": "cpeum",
        "provision": "1",
    }

    async def search_legislation(self, query, *, limit, page, filters):
        rows = await _index()
        words = _http.fold_ascii(_http.clean(query)).split()
        phrase = " ".join(words)
        hay = [(_http.fold_ascii(r["title"]), r) for r in rows]
        hits = [(t, r) for t, r in hay if all(w in t or w in r["id"] for w in words)]
        hits.sort(key=lambda tr: 0 if phrase and phrase in tr[0] else 1)  # stable: index order within a rank
        limit = max(1, int(limit))
        start = (max(1, int(page)) - 1) * limit
        kinds = {"constitucion", "codigo", "ley", "reglamento", "ordenanza", "presupuesto"}
        items = []
        for t, r in hits[start:start + limit]:
            first = t.split(" ", 1)[0]
            snip = f"Published DOF {r['date']}" if r["date"] else ""
            if r["last"]:
                snip += f"; last reform DOF {r['last']}"
            items.append(LawHit(id=r["id"], title=r["title"], type=r["title"].split(" ", 1)[0] if first in kinds else "",
                                date=r["date"], status=r["status"], snippet=snip.strip("; "), url=r["url"]))
        note = ("Federal laws only (Chamber of Deputies' library of laws in force). The query is matched against "
                "the law's title and short name (e.g. 'cpeum', 'ccf'), every word required, accents ignored.")
        if not hits:
            note += (" No title matched: a law's subject is often not in its title, and state laws and "
                     "case law are not in this source.")
        return Results(items=items, total=len(hits), note=note)

    async def get_legislation_text(self, id):
        law = await _law(id)
        meta = {"Published": f"DOF {law['date']}" if law["date"] else "", "Last reform": law["last_note"]}
        return LawText(id=law["id"], title=law["title"], text="\n\n".join(law["paras"]), url=law["url"],
                       as_of=law["last"] or law["date"], metadata={k: v for k, v in meta.items() if v},
                       note=_note(law))

    async def get_legislation_toc(self, id):
        law = await _law(id)
        if len(law["arts"]) < 2:
            raise NotFound(f"No article structure found in '{law['id']}'. Use get_legislation_text.")
        return Toc(id=law["id"], title=law["title"], url=law["url"],
                   entries=[TocEntry(title=t, level=lv, provision=lab) for lv, t, lab in law["toc"]],
                   note="Articles in the order of the text; transitory articles are not listed (use get_legislation_text).")

    async def get_legislation_provision(self, id, provision):
        want = _label(provision)
        law = await _law(id)
        return Provision(law_id=law["id"], law_title=law["title"], provision=want, text=_slice(law, want),
                         url=law["url"], as_of=law["last"] or law["date"], note=_note(law))
