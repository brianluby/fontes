"""Offline tests for us_law/minnesota.py. The pages are small invented stand-ins in the shape of the Revisor's pages
(div#xtend.statute, div.section with h1.shn, div.subd, div.history, div.sr for a repealed section, the 404 page);
none of the text is statute text."""
import httpx
import pytest

from world_legal_mcp import _http, lexifina
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.jurisdictions import us_states as U
from world_legal_mcp.models import Results
from world_legal_mcp.us_law import LAW, MIN_INTERVALS, minnesota as mn

WRAP = ('<html><body><h1>\n 2026 Minnesota Statutes\n </h1><main>{}</main>'
        '<p>Official Publication of the State of Minnesota</p></body></html>')


def page(inner):
    return WRAP.format(f'<div xmlns="http://www.w3.org/1999/xhtml" id="xtend" class="statute">{inner}</div>')


PLAIN = page('<div class="section" id="stat.1.01"><h1 class="shn">1.01 SAMPLE HEADING.</h1><p>Sample sentence one.</p>'
             '</div><div class="history" id="stat.1.01.history"><h2>History: </h2>'
             '<p class="first">(<a href="/x">1</a>) HISTORYMARK 1984 c 628</p></div>')

SUBDS = page('<div class="section" id="stat.609.02"><h1 class="shn">609.02 SAMPLE DEFINITIONS.</h1>'
             '<div class="subd" id="stat.609.02.1"><a class="permalink" href="#x">&#167;</a>'
             '<h2 class="subd_no">Subdivision 1.<span class="headnote">Alpha.</span></h2><p>Alpha means first.</p></div>'
             '<div class="subd" id="stat.609.02.2a"><a class="permalink" href="#y">&#167;</a>'
             '<h2 class="subd_no">Subd. 2a.</h2><p>MS 1998 [Repealed, <a href="/laws/1999/0/194/">1999 c 194 s 11</a>]</p></div>'
             '<div class="subd" id="stat.609.02.5"><a class="permalink" href="#z">&#167;</a>'
             '<h2 class="subd_no">Subd. 5.<span class="headnote">Beta.</span></h2><p>Beta means any of:</p>'
             '<p>(1) one; or</p><p>(2) two.</p></div></div>'
             '<div class="history" id="stat.609.02.history"><h2>History: </h2><p class="first">HISTORYMARK</p></div>')

REPEALED = page('<div class="sr" id="stat.5.31"><b>5.31</b> MS 2024 [Repealed, <a href="/laws/2026/0/102/">2026 c 102 s 18</a>]</div>')
RENUMBERED = page('<div class="sr" id="stat.1.18"><b>1.18</b> MS 2024 [Renumbered <a href="/statutes/cite/1.049">1.049</a>]</div>')

MISSING = ('<html><body><h1>\n </h1><div><h1>Minnesota Statutes</h1><p>Statute could not be found.</p></div></body></html>')

CHAPTER = page('<div class="row"><h2 class="chapter_title">CHAPTER 1. SAMPLE CHAPTER</h2><div id="chapter_analysis">'
               '<table><caption>Table of Sections</caption><thead><tr><th>Section</th><th>Headnote</th></tr></thead><tbody>'
               '<tr><td><a href="/statutes/cite/1.01">1.01</a></td><td>EXTENT.</td></tr>'
               '<tr><td><a href="/statutes/cite/1.0431">1.0431</a></td><td>RETROCESSION.</td></tr>'
               '<tr><td><a href="/statutes/cite/1.14">1.14</a></td><td class="inactive"> [Repealed, <a href="/laws/1961/0/561/">1961 c 561 s 17</a>]</td></tr>'
               '</tbody></table></div></div>')


def serve(monkeypatch, pages, status=200):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        body = pages(url) if callable(pages) else pages
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert mn.HOST == "www.revisor.mn.gov" and mn.MIN_INTERVAL == {mn.HOST: _http.DEFAULT_INTERVAL}
    s = mn.SOURCE
    assert s.auth == "none" and s.terms_url.startswith("https://") and s.commercial_use is None and s.ai_use is None
    assert "not the official version" in s.warning and "authenticated PDFs" in s.warning
    assert "not claiming copyright" in s.licence and "Preface" in s.licence and "No terms-of-use page" in s.licence


def test_no_search_and_no_whole_text():
    assert not hasattr(mn, "search_legislation") and not hasattr(mn, "get_legislation_text")


async def test_live_section_and_history_left_out(monkeypatch):
    seen = serve(monkeypatch, PLAIN)
    p = await mn.get_legislation_provision("1", "1.01")
    assert seen == ["https://www.revisor.mn.gov/statutes/cite/1.01"] and p.url == seen[0]
    assert p.provision == "1.01" and p.law_id == "1"
    assert p.text == "**1.01 SAMPLE HEADING.**\n\nSample sentence one."
    assert "HISTORYMARK" not in p.text and "History" not in p.text
    assert "2026 Minnesota Statutes" in p.note and "not the official version" in p.note
    assert "printed and bound paper edition" in p.note and "authenticated PDFs" in p.note
    assert p.as_of == ""


async def test_section_with_subdivisions(monkeypatch):
    serve(monkeypatch, SUBDS)
    p = await mn.get_legislation_provision("609", "Minn. Stat. 609.02")
    assert p.text.startswith("**609.02 SAMPLE DEFINITIONS.**")
    assert "**Subdivision 1. Alpha.**\n\nAlpha means first." in p.text
    assert "**Subd. 2a.**\n\nMS 1998 [Repealed, 1999 c 194 s 11]" in p.text    # repealed subdivision stays as shown
    assert "(1) one; or" in p.text and "(2) two." in p.text
    assert "HISTORYMARK" not in p.text and "§" not in p.text


async def test_subdivision_asked_returns_whole_section_with_note(monkeypatch):
    serve(monkeypatch, SUBDS)
    p = await mn.get_legislation_provision("609", "609.02 subd. 5")
    assert p.provision == "609.02" and "You asked for subdivision 5 of section 609.02" in p.note
    assert "no such subdivision" not in p.note
    assert "Beta means any of:" in p.text


@pytest.mark.parametrize("label, sub", [("609.02 subd. 99", "99"), ("609.02 subd. 3", "3")])
async def test_subdivision_not_on_the_page_is_said_so(monkeypatch, label, sub):
    serve(monkeypatch, SUBDS)
    p = await mn.get_legislation_provision("609", label)
    assert p.provision == "609.02" and "Beta means any of:" in p.text
    assert f"The page has no subdivision {sub} of section 609.02; the whole section is returned." in p.note
    assert "You asked for" not in p.note


async def test_subdivision_with_letter_is_found(monkeypatch):
    serve(monkeypatch, SUBDS)
    p = await mn.get_legislation_provision("609", "609.02 subd. 2a")
    assert "You asked for subdivision 2a of section 609.02" in p.note and "no subdivision" not in p.note


@pytest.mark.parametrize("body", ["", "   \n\t ", "\x00\x00"])
async def test_empty_or_unparsable_body_is_a_source_error(monkeypatch, body):
    serve(monkeypatch, body)
    with pytest.raises(SourceError, match="Revisor.s page for"):
        await mn.get_legislation_provision("1", "1.01")
    with pytest.raises(SourceError, match="Revisor.s page for"):
        await mn.get_legislation_toc("1")


def test_official_wording_is_not_a_spliced_quote():
    for s in (mn.OFFICIAL_NOTE, mn.SOURCE.warning):
        assert "\"Two versions" not in s and "and online" not in s and "the online, authenticated" not in s
        assert "https://www.revisor.mn.gov/statutes/info" in s


async def test_repealed_section(monkeypatch):
    serve(monkeypatch, REPEALED)
    p = await mn.get_legislation_provision("5", "5.31")
    assert p.provision == "5.31" and p.text.startswith("**5.31 Repealed.**")
    assert "MS 2024 [Repealed, 2026 c 102 s 18]" in p.text and "is Repealed" in p.note


async def test_renumbered_section_is_not_called_repealed(monkeypatch):
    serve(monkeypatch, RENUMBERED)
    p = await mn.get_legislation_provision("1", "1.18")
    assert "[Renumbered 1.049]" in p.text and "**1.18 Repealed" not in p.text and "no longer in the statutes" in p.note


async def test_missing_section_404(monkeypatch):
    serve(monkeypatch, MISSING, status=404)
    with pytest.raises(NotFound):
        await mn.get_legislation_provision("1", "1.9999")


async def test_missing_text_on_200_is_also_not_found(monkeypatch):
    serve(monkeypatch, MISSING)
    with pytest.raises(NotFound):
        await mn.get_legislation_provision("1", "1.9999")


@pytest.mark.parametrize("html", [PLAIN, REPEALED, SUBDS])
async def test_wrong_section_page_is_never_returned(monkeypatch, html):
    serve(monkeypatch, html)
    with pytest.raises(SourceError, match="nothing is returned"):
        await mn.get_legislation_provision("1", "1.02" if html is PLAIN else "1.05" if html is REPEALED else "1.03")


async def test_server_error_is_a_source_error(monkeypatch):
    serve(monkeypatch, "boom", status=503)
    with pytest.raises(SourceError):
        await mn.get_legislation_provision("1", "1.01")


async def test_toc(monkeypatch):
    seen = serve(monkeypatch, CHAPTER)
    t = await mn.get_legislation_toc("1")
    assert seen == ["https://www.revisor.mn.gov/statutes/cite/1"] and t.id == "1"
    assert t.title == "Minnesota Statutes, CHAPTER 1. SAMPLE CHAPTER"
    assert [e.provision for e in t.entries] == ["1.01", "1.0431", "1.14"]
    assert t.entries[0].title == "1.01 EXTENT." and t.entries[2].title == "1.14 [Repealed, 1961 c 561 s 17]"
    assert "2026 Minnesota Statutes" in t.note and "not the official version" in t.note


async def test_toc_of_another_chapter_is_never_returned(monkeypatch):
    serve(monkeypatch, CHAPTER)
    with pytest.raises(SourceError, match="nothing is returned"):
        await mn.get_legislation_toc("2")


async def test_toc_missing_chapter(monkeypatch):
    serve(monkeypatch, MISSING, status=404)
    with pytest.raises(NotFound):
        await mn.get_legislation_toc("999")


@pytest.mark.parametrize("ident", ["", "abc", "609.02", "1234", "6-09", "../1", "A609"])
async def test_bad_chapter_ids_make_no_request(monkeypatch, ident):
    seen = serve(monkeypatch, PLAIN)
    with pytest.raises(BadRequest):
        await mn.get_legislation_toc(ident)
    assert seen == []


@pytest.mark.parametrize("label", ["", "609", "609.", "609.02.1", "609-02", "609.02a", "../609.02", "1.01?x=1",
                                   "https://example.com/609.02"])
async def test_bad_section_shapes_make_no_request(monkeypatch, label):
    seen = serve(monkeypatch, PLAIN)
    with pytest.raises(BadRequest):
        await mn.get_legislation_provision("609", label)
    assert seen == []


async def test_section_of_another_chapter_make_no_request(monkeypatch):
    seen = serve(monkeypatch, PLAIN)
    with pytest.raises(BadRequest, match="chapter 1, not chapter 609"):
        await mn.get_legislation_provision("609", "1.01")
    assert seen == []


@pytest.mark.parametrize("label, url", [("§ 609.02", "609.02"), ("Minnesota Statutes 1.0431", "1.0431"),
                                        ("sec. 1.01(a)(1)", "1.01"), ("103a.01", "103A.01")])
async def test_label_forms(monkeypatch, label, url):
    seen = serve(monkeypatch, PLAIN.replace("1.01 SAMPLE", f"{url} SAMPLE"))
    ch = url.split(".")[0]
    p = await mn.get_legislation_provision(ch, label)
    assert seen == ["https://www.revisor.mn.gov/statutes/cite/" + url] and p.provision == url


# wiring (offline)

def test_minnesota_is_wired():
    assert LAW["minnesota"] is mn and MIN_INTERVALS[mn.HOST] == mn.MIN_INTERVAL[mn.HOST]
    j = U.UnitedStatesStates()
    assert mn.SOURCE in j.sources and j.min_interval[mn.HOST] == mn.MIN_INTERVAL[mn.HOST]


@pytest.fixture
def no_record(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("the record was called")
    monkeypatch.setattr(lexifina, "call", boom)

    async def rows(*a):
        return []
    monkeypatch.setattr(U.us_cite, "rows", rows)


def _fake_site(monkeypatch):
    calls = []

    async def prov(id, provision):
        calls.append((id, provision))
        from world_legal_mcp.models import Provision
        return Provision(law_id=id, law_title=f"Minnesota Statutes chapter {id}", provision=provision, text="x",
                         url="https://example.gov/" + provision)
    monkeypatch.setattr(mn, "get_legislation_provision", prov)
    return calls


@pytest.mark.parametrize("q, chapter", [("Minn. Stat. 609.02", "609"), ("Minnesota Statutes 1.0431", "1"),
                                        ("Minn. Stat. § 168A.01", "168A"), ("Minn. Stat. 13D.01", "13D")])
async def test_minnesota_citation_routes_to_the_live_module(monkeypatch, no_record, q, chapter):
    calls = _fake_site(monkeypatch)
    r = await U.UnitedStatesStates().search_legislation(q, limit=10, page=1, filters={"state": "MN"})
    assert [h.id for h in r.items] == [f"us-live/minnesota/{chapter}"] and calls[0][0] == chapter
    assert "web copy, not always the official version" in r.note and "Official source" not in r.note


async def test_non_minnesota_code_word_is_not_answered_live(monkeypatch, no_record):
    calls = _fake_site(monkeypatch)
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    with pytest.raises(BadRequest):
        await U.UnitedStatesStates().search_legislation("Minnesota Penal Code 609.02", limit=10, page=1,
                                                        filters={"state": "MN"})
    assert calls == []


async def test_subdivision_citation_is_not_answered_live_with_a_wrong_section(monkeypatch, no_record):
    calls = _fake_site(monkeypatch)
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    with pytest.raises(BadRequest):
        await U.UnitedStatesStates().search_legislation("Minn. Stat. 609.02 subd. 2", limit=10, page=1,
                                                        filters={"state": "MN"})
    assert calls == []


async def test_bare_chapter_citation_is_not_answered_live(monkeypatch, no_record):
    calls = _fake_site(monkeypatch)
    monkeypatch.setattr(lexifina, "enabled", lambda: False)
    with pytest.raises(BadRequest):
        await U.UnitedStatesStates().search_legislation("Minn. Stat. ch. 609", limit=10, page=1, filters={"state": "MN"})
    assert calls == []
