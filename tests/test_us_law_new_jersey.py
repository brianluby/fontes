"""Offline tests for us_law/new_jersey.py. The pages are small invented stand-ins in the shape of the Legislature's
Folio NXT answers (XML node lists from f=xmlcontents, HTML from document-frame.htm); none of the text is statute text."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import new_jersey as nj

XML = '<?xml version="1.0" encoding="UTF-8" ?><toc><command>getchildren</command><basepathid>{}</basepathid><nodes>{}</nodes></toc>'
ROOT = XML.format("statutes/1",
    '<n ct="application/folder" hc="y" id="statutes/1/2" n="2" t="TITLE 1         ACTS, LAWS AND STATUTES">'
    '<n ct="text/xml" id="statutes/1/2/3" n="3" t="1:1-1.  Sample one"/></n>'
    '<n ct="application/folder" hc="y" id="statutes/1/50" n="50" t="TITLE 2C      THE SAMPLE CODE"/>'
    '<n ct="application/folder" hc="y" id="statutes/1/90" n="90" t="TITLE 14A     SAMPLE CORPORATIONS, GENERAL"/>'
    '<n ct="application/folder" hc="y" id="statutes/1/95" n="95" t="TITLE 39        SAMPLE MOTOR VEHICLES"/>'
    '<n ct="application/folder" hc="y" id="statutes/1/99" n="99" t="APPENDIX A  SAMPLE EMERGENCY ACTS">'
    '<n ct="application/morenode" d="1" id="statutes/1/99/100" n="100"/></n>')
T2C = XML.format("statutes/1/50",
    '<n ct="text/xml" id="statutes/1/50/51" n="51" t="2C:1-4.  Sample classes"/>'
    '<n ct="text/xml" id="statutes/1/50/52" n="52" t="2C:1-4.1  Sample crime, construing"/>'
    '<n ct="text/xml" id="statutes/1/50/53" n="53" t="2C:11-3  Sample murder."/>'
    '<n ct="text/xml" id="statutes/1/50/54" n="54" t="2C:11-3a.  Sample adoption of rules"/>'
    '<n ct="text/xml" id="statutes/1/50/55" n="55" t="2C:11-4.   Sample manslaughter &amp; more"/>'
    '<n ct="text/xml" id="statutes/1/50/56" n="56" t="2C:35-10b1 Sample enforcement"/>'
    '<n ct="text/xml" id="statutes/1/50/57" n="57" t="2C:36-1(1). Sample with a bracket number"/>'
    '<n ct="text/xml" id="statutes/1/50/58" n="58" t="THE SECTION PREVIOUSLY ALLOCATED HAS BEEN SAMPLED"/>')
TMORE = XML.format("statutes/1/95", '<n ct="text/xml" id="statutes/1/95/96" n="96" t="39:4-50.  Sample"/>'
                   '<n ct="application/morenode" d="1" id="statutes/1/95/97" n="97"/>')
TDUP = XML.format("statutes/1/90", '<n ct="text/xml" id="statutes/1/90/91" n="91" t="14A:2-3.  Sample"/>'
                  '<n ct="text/xml" id="statutes/1/90/92" n="92" t="14A:2-3  Sample again"/>')


def doc(head, body, hist="amended 1979, c.178, s.21; HISTORYMARK 2017, c.150."):
    return ('<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.0//EN"><html><head><script>function x(){}</script></head>'
            '<body style="margin-left: 0.25in"><div class="Headnotes"><span class="heading_text"></span>'
            f'<div>{head}</div>\n</div><div class="Normal-Level"><div>   {body}<br> <br>   {hist}<br></div></div></body></html>')


D_MURDER = doc("2C:11-3  Sample murder.", "2C:11-3.   Sample murder.<br><br>   a.   First sample line;<br> <br>   (1)   Alpha &amp; beta.")
D_ADOPT = doc("2C:11-3a  Sample adoption of rules", "2C:11-3a.   Sample adoption.<br><br>   Only sentence.")
D_REPEALED = doc("2C:11-4  Sample manslaughter &amp; more", "2C:11-4.   Repealed by L.2020, c.1.")


def serve(monkeypatch, pages):
    """pages: dict from a marker in the URL to (status, body)."""
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        for marker, (status, body) in pages.items():
            if marker in url:
                return httpx.Response(status, text=body, request=httpx.Request("GET", url))
        raise AssertionError("unexpected request " + url)
    monkeypatch.setattr(_http, "get", fake)
    return seen


LIST_URL = "f=xmlcontents&command=getchildren&basepathid=statutes%2F1&"
T2C_KEY = "basepathid=statutes%2F1%2F50&"
DOC = "https://lis.njleg.state.nj.us/nxt/gateway.dll/statutes/1/50/{}?f=templates&fn=document-frame.htm&vid=Publish:10.1048/Enu"


def murder_site(monkeypatch, d=D_MURDER):
    return serve(monkeypatch, {LIST_URL: (200, ROOT), T2C_KEY: (200, T2C), "/statutes/1/50/53?": (200, d),
                               "/statutes/1/50/54?": (200, D_ADOPT), "/statutes/1/50/55?": (200, D_REPEALED)})


def test_interface():
    assert nj.HOST == "lis.njleg.state.nj.us" and nj.MIN_INTERVAL == {nj.HOST: _http.DEFAULT_INTERVAL}
    s = nj.SOURCE
    assert s.auth == "none" and s.terms_url == "https://www.njleg.gov/disclaimer" and s.official is False
    assert s.commercial_use is None and s.ai_use is None
    assert "free of charge to the public" in s.licence and "All rights reserved" in s.licence
    assert "does not say" in s.warning and "official" in s.warning
    assert not hasattr(nj, "search_legislation") and not hasattr(nj, "get_legislation_text")


async def test_section_read(monkeypatch):
    seen = murder_site(monkeypatch)
    p = await nj.get_legislation_provision("2C", "N.J.S.A. 2C:11-3")
    assert len(seen) == 3 and seen[2] == DOC.format(53) and p.url == seen[2]
    assert "basepathid=statutes%2F1&" in seen[0] and T2C_KEY in seen[1]
    assert p.provision == "2C:11-3" and p.law_id == "2C" and p.law_title == "New Jersey Statutes, Title 2C: THE SAMPLE CODE"
    assert p.text.startswith("**2C:11-3 Sample murder.**\n\n2C:11-3. Sample murder.")
    assert "a. First sample line;" in p.text and "(1) Alpha & beta." in p.text and "<br" not in p.text
    assert "HISTORYMARK" in p.text            # the page's own source line stays
    assert "unannotated" in p.note and "does not say it is the official version" in p.note and p.as_of == ""


async def test_letter_suffix_is_its_own_section(monkeypatch):
    seen = murder_site(monkeypatch)
    p = await nj.get_legislation_provision("2C", "§ 2C:11-3a")
    assert seen[2] == DOC.format(54) and p.provision == "2C:11-3a" and "Only sentence." in p.text


async def test_decimal_section(monkeypatch):
    seen = serve(monkeypatch, {LIST_URL: (200, ROOT), T2C_KEY: (200, T2C),
                               "/50/52?": (200, doc("2C:1-4.1  Sample crime, construing", "2C:1-4.1  Sample."))})
    p = await nj.get_legislation_provision("2c", "2C:1-4.1")
    assert seen[2] == DOC.format(52) and p.provision == "2C:1-4.1"


async def test_subsection_asked_returns_whole_section_with_note(monkeypatch):
    murder_site(monkeypatch)
    p = await nj.get_legislation_provision("2C", "N.J. Stat. Ann. § 2C:11-3(a)(1)")
    assert p.provision == "2C:11-3" and "a)(1)" in p.note and "whole section" in p.note


async def test_repealed_text_is_shown_as_the_page_gives_it(monkeypatch):
    murder_site(monkeypatch)
    p = await nj.get_legislation_provision("2C", "2C:11-4")
    assert "Repealed by L.2020, c.1." in p.text


async def test_missing_section_is_not_found_after_two_requests(monkeypatch):
    seen = murder_site(monkeypatch)
    with pytest.raises(NotFound):
        await nj.get_legislation_provision("2C", "2C:11-99")
    assert len(seen) == 2


async def test_prefix_of_a_section_is_not_that_section(monkeypatch):
    murder_site(monkeypatch)
    with pytest.raises(NotFound):
        await nj.get_legislation_provision("2C", "2C:11-3b")
    with pytest.raises(NotFound):
        await nj.get_legislation_provision("2C", "2C:1-4.2")


async def test_missing_title_is_not_found(monkeypatch):
    seen = serve(monkeypatch, {LIST_URL: (200, ROOT)})
    with pytest.raises(NotFound):
        await nj.get_legislation_provision("77", "77:1-1")
    with pytest.raises(NotFound):
        await nj.get_legislation_toc("77")
    assert all(LIST_URL in u for u in seen)


async def test_wrong_section_page_is_never_returned(monkeypatch):
    murder_site(monkeypatch, d=D_ADOPT)          # the page behind 2C:11-3 shows 2C:11-3a
    with pytest.raises(SourceError, match="nothing is returned"):
        await nj.get_legislation_provision("2C", "2C:11-3")


@pytest.mark.parametrize("body", ["", "  ", "<html><body><p>nothing</p></body></html>"])
async def test_unexpected_document_is_a_source_error(monkeypatch, body):
    murder_site(monkeypatch, d=body)
    with pytest.raises(SourceError):
        await nj.get_legislation_provision("2C", "2C:11-3")


async def test_duplicate_label_is_a_source_error(monkeypatch):
    serve(monkeypatch, {LIST_URL: (200, ROOT), "basepathid=statutes%2F1%2F90&": (200, TDUP)})
    with pytest.raises(SourceError, match="more than one"):
        await nj.get_legislation_provision("14A", "14A:2-3")


@pytest.mark.parametrize("bad", ["<toc><nodes>", "", "not xml at all"])
async def test_unreadable_list_is_a_source_error(monkeypatch, bad):
    serve(monkeypatch, {LIST_URL: (200, bad)})
    with pytest.raises(SourceError):
        await nj.get_legislation_provision("2C", "2C:11-3")


async def test_server_error(monkeypatch):
    serve(monkeypatch, {LIST_URL: (503, "boom")})
    with pytest.raises(SourceError):
        await nj.get_legislation_provision("2C", "2C:11-3")


async def test_toc(monkeypatch):
    seen = serve(monkeypatch, {LIST_URL: (200, ROOT), T2C_KEY: (200, T2C)})
    t = await nj.get_legislation_toc("2C")
    assert len(seen) == 2 and t.id == "2C" and t.title == "New Jersey Statutes, Title 2C: THE SAMPLE CODE"
    assert [e.provision for e in t.entries] == ["2C:1-4", "2C:1-4.1", "2C:11-3", "2C:11-3a", "2C:11-4", "2C:35-10b1", "", ""]
    assert t.entries[2].title == "2C:11-3 Sample murder." and t.entries[4].title == "2C:11-4 Sample manslaughter & more"
    assert t.entries[6].title == "2C:36-1(1). Sample with a bracket number"    # not a plain section: a heading only
    assert t.url.startswith("https://lis.njleg.state.nj.us/")


async def test_toc_that_is_cut_off_is_never_returned_as_complete(monkeypatch):
    serve(monkeypatch, {LIST_URL: (200, ROOT), "basepathid=statutes%2F1%2F95&": (200, TMORE)})
    with pytest.raises(SourceError, match="cut off"):
        await nj.get_legislation_toc("39")


async def test_section_absent_from_cut_off_list_is_a_source_error_not_not_found(monkeypatch):
    serve(monkeypatch, {LIST_URL: (200, ROOT), "basepathid=statutes%2F1%2F95&": (200, TMORE)})
    with pytest.raises(SourceError, match="cut off") as e:
        await nj.get_legislation_provision("39", "39:9-99")
    assert not isinstance(e.value, NotFound)


async def test_section_present_in_cut_off_list_is_returned(monkeypatch):
    serve(monkeypatch, {LIST_URL: (200, ROOT), "basepathid=statutes%2F1%2F95&": (200, TMORE),
                        "/statutes/1/95/96?": (200, doc("39:4-50  Sample", "39:4-50.   Sample.<br><br>   Only sentence."))})
    p = await nj.get_legislation_provision("39", "39:4-50")
    assert p.provision == "39:4-50" and "Only sentence." in p.text


@pytest.mark.parametrize("ident", ["", "abc", "2C:11-3", "2CC1", "123", "../2C", "2c c", "App.A"])
async def test_bad_title_ids_make_no_request(monkeypatch, ident):
    seen = serve(monkeypatch, {})
    with pytest.raises(BadRequest):
        await nj.get_legislation_toc(ident)
    assert seen == []


@pytest.mark.parametrize("label", ["", "2C", "2C:11", "11-3", "2C:11-", "2C:11-3-4", "2C-11-3", "../2C:11-3",
                                   "2C:11-3?x=1", "https://example.com/2C:11-3", "2C:11-3 and 2C:11-4"])
async def test_bad_section_shapes_make_no_request(monkeypatch, label):
    seen = serve(monkeypatch, {})
    with pytest.raises(BadRequest):
        await nj.get_legislation_provision("2C", label)
    assert seen == []


async def test_section_of_another_title_makes_no_request(monkeypatch):
    seen = serve(monkeypatch, {})
    with pytest.raises(BadRequest, match="Title 39, not Title 2C"):
        await nj.get_legislation_provision("2C", "39:4-50")
    assert seen == []


@pytest.mark.parametrize("label, token", [("N.J.S.A. 39:4-50", "39:4-50"), ("NJSA 14A:2-3", "14A:2-3"),
                                          ("N.J.S. 2c:11-3", "2C:11-3"), ("Section 2C:11-3A", "2C:11-3a")])
def test_label_forms(label, token):
    assert nj._section(label)[0] == token


async def test_section_with_digit_after_letter_and_unfetchable_rows(monkeypatch):
    seen = serve(monkeypatch, {LIST_URL: (200, ROOT), T2C_KEY: (200, T2C),
                               "/50/56?": (200, doc("2C:35-10b1 Sample enforcement", "2C:35-10b1 Sample."))})
    p = await nj.get_legislation_provision("2C", "2C:35-10B1")
    assert seen[2] == DOC.format(56) and p.provision == "2C:35-10b1"
    with pytest.raises(NotFound):
        await nj.get_legislation_provision("2C", "2C:36-1")      # only "2C:36-1(1)" exists, and it is not fetched
