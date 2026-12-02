"""Offline tests for us_law/louisiana.py. The section page is the one saved from legis.la.gov on 2026-12-02 (RS 14:30,
tests/fixtures/us_la_rs_14_30.html); the citation form and the list of titles are small stand-ins in the shape of the
site's pages (field names as saved). No network."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import louisiana as la

FIX = Path(__file__).parent / "fixtures"
PAGE = (FIX / "us_la_rs_14_30.html").read_text(encoding="utf-8")
TOC = (FIX / "us_la_toc_titles.html").read_text(encoding="utf-8")
HIDDEN = {"__EVENTTARGET": "", "__EVENTARGUMENT": "", "__LASTFOCUS": "", "__VIEWSTATE": "VS", "__VIEWSTATEGENERATOR": "GEN",
          "__PREVIOUSPAGE": "PREV", "__EVENTVALIDATION": "EV"}
P = "ctl00$ctl00$PageBody$PageContent$"


def form_html(skip=()):
    inputs = "".join(f'<input type="hidden" name="{k}" id="{k}" value="{v}" />' for k, v in HIDDEN.items() if k not in skip)
    return f'<html><body><form>{inputs}<input name="{P}tbFirstNumber" type="text" value=" Title" /></form></body></html>'


def error_html(msg):
    return f'<html><body><span id="ctl00_ctl00_PageBody_PageContent_lViewLawError" style="color:#DD0000;">{msg}</span></body></html>'


getkw = []


def serve(monkeypatch, *, ids=None, pages=None, post=None, form=None, location=None):
    """ids: 'title:section' -> d; pages: d -> html; post: override (status, headers, body) for the POST."""
    seen, posted = [], []
    getkw.clear()
    ids, pages = ids or {}, pages or {}

    async def fake(method, url, **kw):
        seen.append((method, url))
        if method == "GET":
            getkw.append(kw.get("follow_redirects"))
        req = httpx.Request(method, url)
        if method == "GET" and url.endswith("/Legis/LawSearch.aspx"):
            return httpx.Response(200, text=form or form_html(), request=req)
        if method == "POST":
            posted.append((kw.get("data"), kw.get("follow_redirects")))
            if post:
                return httpx.Response(post[0], headers=post[1], text=post[2], request=req)
            d = kw["data"]
            key = f"{d[P + 'tbFirstNumber']}:{d[P + 'tbSecondNumber']}"
            if key in ids:
                return httpx.Response(302, headers={"location": location or f"/Legis/Law.aspx?d={ids[key]}"}, text="moved", request=req)
            return httpx.Response(200, text=error_html("* The law was not found."), request=req)
        if "Laws_Toc.aspx" in url:
            return httpx.Response(200, text=TOC, request=req)
        d = url.rsplit("d=", 1)[-1]
        if d in pages:
            return httpx.Response(200, text=pages[d], request=req)
        return httpx.Response(200, text="<html><body><div id='ctl00_PageBody_divError'>An Error Occurred on This Page</div></body></html>", request=req)

    monkeypatch.setattr(_http, "request", fake)
    return seen, posted


def test_interface():
    s = la.SOURCE
    assert la.HOST == "legis.la.gov" and la.MIN_INTERVAL == {la.HOST: 1.0}
    assert s.official is False and s.covers == ("legislation",) and s.commercial_use is None and s.ai_use is None
    assert s.auth == "none" and "Not stated" in s.licence and s.terms_url.endswith("/Disclaimer.aspx")
    assert "not official or authoritative per the site's own disclaimer" in s.warning
    assert not hasattr(la, "search_legislation")


async def test_provision_three_requests_text_and_unofficial_note(monkeypatch):
    seen, posted = serve(monkeypatch, ids={"14:30": "78397"}, pages={"78397": PAGE})
    p = await la.get_legislation_provision("14", "14:30")
    assert getkw == [False, False]
    assert [m for m, _ in seen] == ["GET", "POST", "GET"] and seen[-1][1] == "https://legis.la.gov/Legis/Law.aspx?d=78397"
    data, follow = posted[0]
    assert follow is False and data[P + "ddlLawBodies"] == "RS" and data[P + "btnViewLaw"] == "View"
    assert data[P + "tbFirstNumber"] == "14" and data[P + "tbSecondNumber"] == "30"
    assert {k: data[k] for k in HIDDEN} == HIDDEN
    assert p.law_id == "14" and p.provision == "14:30" and p.url == seen[-1][1]
    assert p.text.startswith("**§30. First degree murder**\n\nA. First degree murder is the killing of a human being:")
    assert "(1) When the offender has specific intent to kill or to inflict great bodily harm and is engaged in" in p.text
    assert "C.(1) If the district attorney seeks a capital verdict" in p.text
    assert "Amended by Acts" not in p.text and "Acts 2026" not in p.text and "\xa0" not in p.text
    assert "Louisiana Legislature website, not official or authoritative per the site's own disclaimer; check the " \
           "official print or the Secretary of State." in p.note
    assert "history line" in p.note and "no edition or currency date" in p.note and "no reuse terms" in p.note


async def test_citation_forms_and_bare_section(monkeypatch):
    seen, posted = serve(monkeypatch, ids={"14:30": "78397"}, pages={"78397": PAGE})
    for prov in ("La. R.S. 14:30", "LSA-R.S. 14:30", "R.S. 14:30", "RS 14:30(A)(1)", "§30", "30", "La. Rev. Stat. Ann. 14:30"):
        p = await la.get_legislation_provision("RS 14", prov)
        assert p.provision == "14:30"
    assert [d[P + "tbSecondNumber"] for d, _ in posted] == ["30"] * 7


async def test_suffix_section_is_sent_as_written(monkeypatch):
    seen, posted = serve(monkeypatch, ids={"14:30.1": "1"}, pages={"1": PAGE.replace("RS 14:30<", "RS 14:30.1<")})
    p = await la.get_legislation_provision("14", "14:30.1")
    assert p.provision == "14:30.1" and posted[0][0][P + "tbSecondNumber"] == "30.1"


async def test_missing_section_is_notfound_after_two_requests(monkeypatch):
    seen, _ = serve(monkeypatch)
    with pytest.raises(NotFound, match="not found"):
        await la.get_legislation_provision("14", "14:999")
    assert [m for m, _ in seen] == ["GET", "POST"]


async def test_wrong_citation_on_page_is_refused(monkeypatch):
    serve(monkeypatch, ids={"14:31": "78397"}, pages={"78397": PAGE})   # the page is RS 14:30
    with pytest.raises(SourceError, match="RS 14:30 instead of RS 14:31"):
        await la.get_legislation_provision("14", "14:31")


async def test_bad_d_page_and_odd_answers(monkeypatch):
    serve(monkeypatch, ids={"14:30": "5"})
    with pytest.raises(SourceError, match="not in a layout"):
        await la.get_legislation_provision("14", "14:30")
    serve(monkeypatch, post=(200, {}, error_html("* The Section must be a numeric value.")))
    with pytest.raises(SourceError, match="numeric value"):
        await la.get_legislation_provision("14", "14:30")
    serve(monkeypatch, post=(200, {}, "<html><body>nothing</body></html>"))
    with pytest.raises(SourceError, match="no law and no message"):
        await la.get_legislation_provision("14", "14:30")
    serve(monkeypatch, post=(500, {}, "oops"))
    with pytest.raises(SourceError):
        await la.get_legislation_provision("14", "14:30")
    serve(monkeypatch, form=form_html(skip=("__EVENTVALIDATION",)))
    with pytest.raises(SourceError, match="hidden fields"):
        await la.get_legislation_provision("14", "14:30")


@pytest.mark.parametrize("loc", ["https://evil.example/Legis/Law.aspx?d=1", "http://legis.la.gov/Legis/Law.aspx?d=1",
                                 "/Legis/Other.aspx?d=1", "/Legis/Law.aspx?d=abc", "/Legis/Law.aspx?d=1&x=2"])
async def test_redirect_only_to_the_law_page_on_https_legis_la_gov(monkeypatch, loc):
    seen, _ = serve(monkeypatch, ids={"14:30": "1"}, pages={"1": PAGE}, location=loc)
    with pytest.raises(SourceError, match="does not follow"):
        await la.get_legislation_provision("14", "14:30")
    assert [m for m, _ in seen] == ["GET", "POST"]


async def test_page_without_history_keeps_text(monkeypatch):
    short = ('<span id="ctl00_PageBody_LabelName">RS 9:1</span><span id="ctl00_PageBody_LabelDocument"><div id="WPMainDoc">'
             '<p>&sect;1.  Heading here</p><p>&#160;&#160;A.  Some body words.</p></div></span>')
    serve(monkeypatch, ids={"9:1": "7"}, pages={"7": short})
    p = await la.get_legislation_provision("9", "1")
    assert p.text == "**§1. Heading here**\n\nA. Some body words." and "No history line was recognised" in p.note


async def test_bad_inputs_make_no_request(monkeypatch):
    seen, _ = serve(monkeypatch)
    for id_, prov in (("abc", "1"), ("14", "x"), ("14", "15:30"), ("14", ""), ("14", "14:30:5"), ("999", "1"),
                      ("0", "1"), ("RS", "30"), ("RS", ""), ("\u0661\u0664", "30"), ("14", "\u0663\u0660")):
        with pytest.raises(BadRequest):
            await la.get_legislation_provision(id_, prov)
    with pytest.raises(BadRequest, match="title 15, not title 14"):
        await la.get_legislation_provision("14", "15:30")
    assert seen == []


async def test_toc_lists_titles_only(monkeypatch):
    seen, _ = serve(monkeypatch)
    t = await la.get_legislation_toc("RS")
    assert seen == [("GET", la.TOC_URL)] and t.id == "RS" and t.url == la.TOC_URL
    assert [e.title for e in t.entries] == ["Title 1 - General Provisions", "Title 2 - Aeronautics",
                                            "Title 3 - Agriculture and Forestry", "Title 4 - Amusements and Sports",
                                            "Title 16 - District Attorneys"]
    assert all(e.provision == "" and e.level == 0 for e in t.entries)
    assert "not official or authoritative per the site's own disclaimer" in t.note and "Only the titles" in t.note


async def test_toc_other_ids_are_refused_and_empty_page_fails(monkeypatch):
    seen, _ = serve(monkeypatch)
    with pytest.raises(BadRequest, match="use the id RS"):
        await la.get_legislation_toc("14")
    assert seen == []

    async def empty(method, url, **kw):
        return httpx.Response(200, text="<html><body></body></html>", request=httpx.Request(method, url))
    monkeypatch.setattr(_http, "request", empty)
    with pytest.raises(SourceError, match="no list of titles"):
        await la.get_legislation_toc("RS")


async def test_toc_id_works_as_provision_id(monkeypatch):
    seen, posted = serve(monkeypatch, ids={"14:30": "78397", "9:1": "7"}, pages={"78397": PAGE})
    t = await la.get_legislation_toc("RS")
    assert "id RS" in t.note and "14:30" in t.note
    for prov in ("14:30", "RS 14:30", "La. R.S. 14:30"):
        p = await la.get_legislation_provision(t.id, prov)
        assert p.law_id == "14" and p.provision == "14:30"
    assert [d[P + "tbFirstNumber"] for d, _ in posted] == ["14"] * 3
    n = len(seen)
    with pytest.raises(BadRequest, match="title"):
        await la.get_legislation_provision("RS", "30")      # no title anywhere
    assert len(seen) == n


async def test_leading_zero_title_only(monkeypatch):
    _, posted = serve(monkeypatch, ids={"14:030": "1"}, pages={"1": PAGE.replace("RS 14:30<", "RS 14:030<")})
    p = await la.get_legislation_provision("014", "014:030")
    assert p.provision == "14:030" and posted[0][0][P + "tbFirstNumber"] == "14" and posted[0][0][P + "tbSecondNumber"] == "030"


@pytest.mark.parametrize("which", ["form", "law", "toc"])
async def test_gets_do_not_follow_redirects_and_3xx_is_an_error(monkeypatch, which):
    seen, _ = serve(monkeypatch, ids={"14:30": "78397"}, pages={"78397": PAGE})
    inner = _http.request

    async def wrap(method, url, **kw):
        hit = (which == "form" and url.endswith("LawSearch.aspx") and method == "GET") or \
              (which == "law" and "Law.aspx?d=" in url) or (which == "toc" and "Laws_Toc" in url)
        if hit:
            assert kw.get("follow_redirects") is False
            return httpx.Response(302, headers={"location": "https://evil.example/x"}, request=httpx.Request(method, url))
        return await inner(method, url, **kw)
    monkeypatch.setattr(_http, "request", wrap)
    with pytest.raises(SourceError, match="HTTP 302"):
        await (la.get_legislation_toc("RS") if which == "toc" else la.get_legislation_provision("14", "14:30"))


async def test_answer_from_another_host_is_refused(monkeypatch):
    serve(monkeypatch, ids={"14:30": "78397"}, pages={"78397": PAGE})

    async def other(method, url, **kw):
        return httpx.Response(200, text=PAGE, request=httpx.Request(method, "https://evil.example/Legis/Law.aspx?d=1"))
    monkeypatch.setattr(_http, "request", other)
    with pytest.raises(SourceError, match="another address"):
        await la.get_legislation_toc("RS")


def _page(*paras, extra=""):
    ps = "".join(f"<p>{p}</p>" for p in paras)
    return ('<span id="ctl00_PageBody_LabelName">RS 9:1</span><span id="ctl00_PageBody_LabelDocument"><div id="WPMainDoc">'
            f"{ps}{extra}</div></span>")


@pytest.mark.parametrize("last,cut", [
    ("Amended by Acts 1973, No. 109, &sect;1; Acts 2002, 1st Ex. Sess., No. 128, &sect;2; Acts 2026, No. 120, &sect;1.", True),
    ("Acts 1987, No. 124, &sect;1, eff. Jan. 1, 1988.", True),
    ("Added by Acts 1980, No. 5.", True),
    ("Authorized by Acts 1999 this body text continues: the officer shall file within 30 days.", False),
    ("Transferred to the Department. Under the plan, Acts 2012 govern: the person shall pay.", False),
    ("Created by the legislature for the purposes in Acts 1999 of this chapter.", False),
    ("Acts 1999, No. 3 apply, and the person shall pay a fine.", False),
])
async def test_history_needs_the_real_shape(monkeypatch, last, cut):
    serve(monkeypatch, ids={"9:1": "7"}, pages={"7": _page("&sect;1.  Heading", "A.  Body words.", last)})
    p = await la.get_legislation_provision("9", "1")
    assert (("Acts" not in p.text) if cut else (p.text.endswith(last.replace("&sect;", "§")))) is True
    assert ("history line at the end" in p.note) is cut and ("No history line was recognised" in p.note) is not cut


async def test_text_outside_paragraphs_fails_closed(monkeypatch):
    serve(monkeypatch, ids={"9:1": "7"}, pages={"7": _page("&sect;1.  Heading", "A.  Body words.",
                                                          extra="<div>Repealed in part, see the note below.</div>")})
    with pytest.raises(SourceError, match="outside its paragraphs"):
        await la.get_legislation_provision("9", "1")
