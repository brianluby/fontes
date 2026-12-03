"""Offline tests for us_law/michigan.py. The fixtures in tests/fixtures/us_law/mi_*.html are the saved
legislature.mi.gov pages of 2026-12-03 cut down to the banner, the heading block, the first paragraphs of the text, a
shortened history block and a few contents rows (section 750.316, repealed section 750.319, chapter 750, Act 328 of 1931,
its division XLV, the 400 error page). No network."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import michigan as mi

FIX = Path(__file__).parent / "fixtures" / "us_law"
B = "https://legislature.mi.gov/Laws/MCL?objectName="


def page(name):
    return (FIX / name).read_text(encoding="utf-8")


PAGES = {"objectName=mcl-750-316": "mi_sec_750_316.html", "objectName=mcl-750-319": "mi_sec_750_319.html", "objectName=mcl-15-231": "mi_sec_15_231.html",
         "objectName=mcl-750-317a": "mi_sec_750_317a.html",
         "objectName=mcl-chap750": "mi_chap_750.html", "objectName=mcl-Act-328-of-1931": "mi_act_328.html",
         "objectName=mcl-328-1931-I": "mi_div_xlv.html", "objectName=mcl-328-1931-XLV": "mi_div_xlv.html",
         "objectName=mcl-328-1931-LXXXVIII": "mi_div_xlv.html"}


def serve(monkeypatch, pages=None, override=None):
    seen = []
    pages = dict(PAGES, **(pages or {}))

    async def fake(url, **kw):
        seen.append(url)
        assert kw.get("follow_redirects") is False
        if override:
            return override(url)
        for key, name in pages.items():
            if url.endswith(key):
                return httpx.Response(200, text=page(name), request=httpx.Request("GET", url))
        return httpx.Response(400, text=page("mi_error_400.html"), request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def reply(status, text="x", url="https://legislature.mi.gov/x"):
    return lambda u: httpx.Response(status, text=text, request=httpx.Request("GET", url if url else u))


def test_interface():
    assert mi.HOST == "legislature.mi.gov" and mi.MIN_INTERVAL == {mi.HOST: 2.0}
    s = mi.SOURCE
    assert s.covers == ("legislation",) and s.official is False and s.auth == "none"
    assert s.commercial_use is None and s.ai_use is None and s.licence.startswith("Not stated")
    assert "not intended to replace official versions" in s.warning
    assert "Automated collection of data from the Michigan Legislature Website is permitted subject to the following" in s.warning
    assert "Uptime is not guaranteed" in s.warning and "US VPN" in s.warning
    assert s.terms_url == "https://legislature.mi.gov/Home/AutomatedDataCollectionPolicy"
    assert not hasattr(mi, "search_legislation")


async def test_provision_text_and_editorials_cut(monkeypatch):
    seen = serve(monkeypatch)
    p = await mi.get_legislation_provision("750", "316")
    assert seen == [B + "mcl-750-316"]
    assert p.provision == "750.316" and p.law_id == "750" and p.url == B + "mcl-750-316"
    assert p.text.startswith("**750.316 First degree murder; incarceration order upon conviction; penalty; definitions.**\n\n(1) Except as provided")
    assert "(a) Murder perpetrated by means of poison, lying in wait, or any other willful, deliberate, and premeditated killing." in p.text
    assert "\n\n(2) Immediately following a conviction" in p.text
    for gone in ("History", "Eff. Sept. 18, 1931", "Constitutionality", "People v Hall", "Former Law", "Sec. 316", "\xa0"):
        assert gone not in p.text
    assert "THE MICHIGAN PENAL CODE (EXCERPT)" in p.law_title and "Act 328 of 1931" in p.law_title
    assert "Complete Through PA 114 of 2026" in p.note and "not intended to replace official versions" in p.note
    assert "Uptime is not guaranteed" in p.note and "US VPN" not in p.note and "left out" in p.note
    assert p.as_of == ""


async def test_repealed_section_is_a_stub_with_its_compilers_note(monkeypatch):
    serve(monkeypatch)
    p = await mi.get_legislation_provision("750", "750.319")
    assert p.text == ("**750.319 Repealed. 2015, Act 210, Eff. Mar. 14, 2016.**\n\n"
                      "Compiler's Notes: The repealed section pertained to death as a result of duel.")
    assert "repealed" in p.note


@pytest.mark.parametrize("lab", ["316", "750.316", "MCL 750.316", "mcl 750.316", "§ 750.316", "Sec. 316",
                                 "Mich. Comp. Laws 750.316", "MCL § 750.316"])
async def test_label_variants(monkeypatch, lab):
    serve(monkeypatch)
    assert (await mi.get_legislation_provision("750", lab)).provision == "750.316"


async def test_subsection_is_disclosed(monkeypatch):
    serve(monkeypatch)
    p = await mi.get_legislation_provision("750", "MCL 750.316(1)(a)")
    assert p.provision == "750.316" and "(1)(a)" in p.note and "(1) Except as provided" in p.text


async def test_lettered_section_builds_a_lowercase_address(monkeypatch):
    seen = serve(monkeypatch, override=lambda u: httpx.Response(400, text=page("mi_error_400.html"),
                                                                request=httpx.Request("GET", u)))
    with pytest.raises(NotFound):
        await mi.get_legislation_provision("750", "317A")
    assert seen == [B + "mcl-750-317a"]


async def test_lettered_section_page_read_live(monkeypatch):
    serve(monkeypatch)           # mi_sec_750_317a.html: page saved 2026-12-03, "Sec. 317a."
    p = await mi.get_legislation_provision("750", "317A")
    assert p.provision == "750.317a" and p.text.startswith("**750.317a Delivery of schedule 1 or 2")
    assert "act's own numbering" not in p.note


async def test_act_with_its_own_numbering(monkeypatch):
    """MCL 15.231 (Freedom of Information Act) reads "Sec. 1." on the page: the act's own number, not the MCL suffix."""
    serve(monkeypatch)
    p = await mi.get_legislation_provision("15", "231")
    assert p.provision == "15.231" and p.text.startswith("**15.231 Short title; public policy.**")
    assert "freedom of information act" in p.text
    assert "\"Sec. 1.\"" in p.note and "act's own numbering" in p.note


@pytest.mark.parametrize("edit", [
    lambda h: h.replace("<p class=\"margin8Px\">Sec. 1.</p>", ""),                     # Sec. line gone
    lambda h: h.replace("Sec. 1.", "Sec. one"),                                         # unknown form
    lambda h: h.replace("15.231 Short", "15.232 Short"),                                # h1 number must equal the asked one
])
async def test_own_numbering_still_fails_closed(monkeypatch, edit):
    html = edit(page("mi_sec_15_231.html"))
    assert html != page("mi_sec_15_231.html")
    serve(monkeypatch, override=lambda u: httpx.Response(200, text=html, request=httpx.Request("GET", u)))
    with pytest.raises(SourceError, match="not in a layout"):
        await mi.get_legislation_provision("15", "231")


async def test_penal_code_sec_line_must_still_equal_the_suffix(monkeypatch):
    html = page("mi_sec_750_317a.html").replace("Sec. 317a.", "Sec. 1.")
    serve(monkeypatch, override=lambda u: httpx.Response(200, text=html, request=httpx.Request("GET", u)))
    with pytest.raises(SourceError, match="not in a layout"):
        await mi.get_legislation_provision("750", "317a")


@pytest.mark.parametrize("edit", [
    lambda h: h.replace("750.316 First", "750.317 First"),                      # heading number
    lambda h: h.replace("MCL - Section 750.316", "MCL - Section 750.317"),      # title
    lambda h: h.replace("Sec. 316.", "Sec. 317."),                              # Sec. line
    lambda h: h.replace('<p class="margin8Px">Sec. 316.</p>', ""),              # Sec. line gone with text
    lambda h: h.replace('<h1 class="h4"', '<h2 class="h4"'),                     # heading element
    lambda h: h.replace("</p>\n  <div class=\"editorials", "</p><table><tr><td>x</td></tr></table>\n  <div class=\"editorials", 1),
    lambda h: h.replace("</p>\n  <div class=\"editorials", "</p><div>x</div>\n  <div class=\"editorials", 1),
    lambda h: h.replace("(2) Immediately", "(2) <table>x</table> Immediately", 1),         # nested element in a paragraph
    lambda h: h.replace("<div class=\"sectionWrapper\">", "<div class=\"sectionWrapper2\">"),
    lambda h: h.replace("</div>\n</div>\n        </div>", "</div><p>after</p></div>\n        </div>", 1),  # text after editorials
    lambda h: h.replace("(2) Immediately", "(2) <span style=\"text-decoration:line-through\">Immediately</span>", 1),
    lambda h: h.replace("(2) Immediately", "(2) <span style=\"font-weight:bold;color:red\">Immediately</span>", 1),
    lambda h: h.replace("(2) Immediately", "(2) 10<sup>5</sup> Immediately", 1),
    lambda h: h.replace("(2) Immediately", "(2) H<sub>2</sub>O Immediately", 1),
    lambda h: h.replace("(2) Immediately", "(2) <s>Immediately</s>", 1),
    lambda h: h.replace("(2) Immediately", "(2) <del>Immediately</del>", 1),
    lambda h: h.replace("(2) Immediately", "(2) <strike>Immediately</strike>", 1),
    lambda h: h.replace("First degree murder;", "First <span style=\"text-decoration:line-through\">degree</span> murder;", 1),
    lambda h: h.replace("THE MICHIGAN PENAL CODE (EXCERPT)", "THE MICHIGAN <sup>x</sup> PENAL CODE (EXCERPT)", 1),
])
async def test_wrong_or_unknown_section_layouts_fail_closed(monkeypatch, edit):
    html = edit(page("mi_sec_750_316.html"))
    assert html != page("mi_sec_750_316.html")
    serve(monkeypatch, override=lambda u: httpx.Response(200, text=html, request=httpx.Request("GET", u)))
    with pytest.raises(SourceError, match="not in a layout"):
        await mi.get_legislation_provision("750", "316")


@pytest.mark.parametrize("edit", [
    lambda h: h.replace("Repealed.  2015", "Transferred.  2015"),
    lambda h: h.replace('<p class="margin8Px">\n  </p>\n  <p class="margin8Px">\n  </p>',
                        '<p class="margin8Px">Sec. 319.</p>\n  <p>(1) Some text.</p>', 1),
    lambda h: h.replace("750.319 Repealed", "750.320 Repealed"),
    lambda h: h.replace("Compiler's Notes:", "Constitutionality:"),
])
async def test_repealed_stub_layouts_fail_closed(monkeypatch, edit):
    html = edit(page("mi_sec_750_319.html"))
    assert html != page("mi_sec_750_319.html")
    serve(monkeypatch, override=lambda u: httpx.Response(200, text=html, request=httpx.Request("GET", u)))
    if "Sec. 319" in html:           # text with a Sec. line is a normal section whose heading says Repealed: allowed
        p = await mi.get_legislation_provision("750", "319")
        assert "(1) Some text." in p.text
        return
    with pytest.raises(SourceError, match="not in a layout"):
        await mi.get_legislation_provision("750", "319")


async def test_missing_section_is_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound, match="HTTP 400") as e:
        await mi.get_legislation_provision("750", "99999")
    assert "invalid search syntax" in str(e.value) and "does not exist" not in str(e.value)


async def test_missing_chapter_is_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await mi.get_legislation_toc("999")


@pytest.mark.parametrize("body", ["x", "<html><body><main><h1>Other</h1></main></body></html>",
                                  page("mi_error_400.html").replace("Error Code: 400", "Error Code: 401")])
async def test_unknown_400_is_a_source_error(monkeypatch, body):
    serve(monkeypatch, override=reply(400, body))
    with pytest.raises(SourceError, match="HTTP 400") as e:
        await mi.get_legislation_provision("750", "316")
    assert not isinstance(e.value, NotFound)


@pytest.mark.parametrize("status", [403, 429, 500, 503])
async def test_http_errors(monkeypatch, status):
    serve(monkeypatch, override=reply(status))
    with pytest.raises(SourceError, match=f"HTTP {status}") as e:
        await mi.get_legislation_provision("750", "316")
    assert not isinstance(e.value, NotFound)
    if status in (403, 429):
        assert "temporarily blocked or restricted" in str(e.value)


async def test_404_is_not_called_not_found(monkeypatch):
    serve(monkeypatch, override=reply(404))
    with pytest.raises(SourceError, match="HTTP 404") as e:
        await mi.get_legislation_provision("750", "316")
    assert not isinstance(e.value, NotFound)


async def test_redirects_and_other_hosts_are_refused(monkeypatch):
    serve(monkeypatch, override=lambda u: httpx.Response(302, headers={"location": "https://example.com/"},
                                                         request=httpx.Request("GET", u)))
    with pytest.raises(SourceError, match="redirected"):
        await mi.get_legislation_provision("750", "316")
    serve(monkeypatch, override=reply(200, "x", "https://example.com/p"))
    with pytest.raises(SourceError, match="another host"):
        await mi.get_legislation_provision("750", "316")


async def test_unreachable_names_the_vpn_limit(monkeypatch):
    async def boom(url, **kw):
        raise httpx.ConnectError("refused")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(SourceError, match="could not be reached") as e:
        await mi.get_legislation_provision("750", "316")
    assert "US VPN" in str(e.value)


@pytest.mark.parametrize("exc", [httpx.ReadTimeout("slow"), httpx.ConnectError("refused"), OSError("reset"),
                                 TimeoutError("t")])
async def test_network_errors_get_the_network_message(monkeypatch, exc):
    async def boom(url, **kw):
        raise exc
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(SourceError, match="could not be reached") as e:
        await mi.get_legislation_provision("750", "316")
    assert "US VPN" in str(e.value)


@pytest.mark.parametrize("exc", [ValueError("bug"), KeyError("k"), AttributeError("a")])
async def test_bugs_propagate_and_are_not_called_network_errors(monkeypatch, exc):
    async def boom(url, **kw):
        raise exc
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(type(exc)):
        await mi.get_legislation_provision("750", "316")


async def test_bad_shapes_make_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest, match="chapter 600, not chapter 750"):
        await mi.get_legislation_provision("750", "600.101")
    for bad in ("", "abc", "750.", "316.1.2", "../316", "316 x"):
        with pytest.raises(BadRequest):
            await mi.get_legislation_provision("750", bad)
    for bad in ("abc", "", "1234", "750.316"):
        with pytest.raises(BadRequest):
            await mi.get_legislation_toc(bad)


def test_forms():
    assert mi._section("MCL 750.317A", "750") == ("317a", "")
    assert mi._section("750.316(1)(A)", "750") == ("316", "(1)(a)")
    assert mi._chapter("Chapter 007") == "7"


# --- table of contents
async def test_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await mi.get_legislation_toc("750")
    assert seen == [B + "mcl-chap750", B + "mcl-Act-328-of-1931", B + "mcl-328-1931-I", B + "mcl-328-1931-XLV",
                    B + "mcl-328-1931-LXXXVIII"]
    assert t.id == "750" and t.url == B + "mcl-chap750" and t.title == "Michigan Compiled Laws, Chapter 750 MICHIGAN PENAL CODE"
    assert t.entries[0].title == "Act 328 of 1931 THE MICHIGAN PENAL CODE (750.1-750.569)" and t.entries[0].level == 0
    assert [(e.level, e.provision) for e in t.entries[:3]] == [(0, ""), (1, "750.1"), (1, "750.4")]
    assert t.entries[1].title == "750.1 Michigan penal code; short title."
    divs = [e for e in t.entries if e.level == 1 and not e.provision]
    assert divs[0].title.startswith("CHAPTER I DEFINITIONS (750.5") and len(divs) == 3
    secs = [e.provision for e in t.entries if e.level == 2]
    assert secs[:4] == ["750.316", "750.317a", "750.319", "750.329a"]
    assert any(e.title == "750.319 Repealed. 2015, Act 210, Eff. Mar. 14, 2016." for e in t.entries)
    assert "not intended to replace official versions" in t.note and "Complete Through PA 114 of 2026" in t.note
    assert "VPN" not in t.note
    assert "At most 4 acts and 8 division pages" in t.note


async def test_toc_division_cap_lists_ranges_only(monkeypatch):
    monkeypatch.setattr(mi, "MAX_DIVISIONS", 2)
    seen = serve(monkeypatch)
    t = await mi.get_legislation_toc("750")
    assert seen == [B + "mcl-chap750", B + "mcl-Act-328-of-1931"]
    assert not [e for e in t.entries if e.level == 2] and len([e for e in t.entries if e.level == 1 and not e.provision]) == 3
    assert "3 division(s) are listed with their section ranges but not opened" in t.note


async def test_toc_act_cap(monkeypatch):
    monkeypatch.setattr(mi, "MAX_ACTS", 0)
    seen = serve(monkeypatch)
    t = await mi.get_legislation_toc("750")
    assert seen == [B + "mcl-chap750"] and len(t.entries) == 1
    assert "1 act(s) of this chapter are listed but not opened" in t.note


@pytest.mark.parametrize("name,edit", [
    ("mi_chap_750.html", lambda h: h.replace("Chapter 750</h1>", "Chapter 751</h1>")),
    ("mi_chap_750.html", lambda h: h.replace("<td>Statute</td>", "<td>Constitution</td>")),
    ("mi_chap_750.html", lambda h: h.replace("Act 328 of 1931</a>", "Act 329 of 1931</a>")),
    ("mi_chap_750.html", lambda h: h.replace("<table ", "<table class=x></table><table ", 1)),
    ("mi_act_328.html", lambda h: h.replace("<td>Division</td>", "<td>Part</td>", 1)),
    ("mi_act_328.html", lambda h: h.replace("mcl-750-4\">Section 750.4", "mcl-750-5\">Section 750.4")),
    ("mi_act_328.html", lambda h: h.replace("Section 750.4<", "Section 751.4<").replace("mcl-750-4\"", "mcl-751-4\"")),
    ("mi_act_328.html", lambda h: h.replace("<h2 class=\"h3\">Act 328 of 1931</h2>", "<h2 class=\"h3\">Act 329 of 1931</h2>")),
    ("mi_div_xlv.html", lambda h: h.replace("<td>Section</td>", "<td>Article</td>", 1)),
    ("mi_div_xlv.html", lambda h: h.replace("Section 750.316<", "Section 750.317<", 1)),
])
async def test_toc_unknown_layouts_fail_closed(monkeypatch, name, edit):
    html = edit(page(name))
    assert html != page(name)
    custom = dict(PAGES)
    pages = {k: v for k, v in custom.items()}

    def over(u):
        for key, n in pages.items():
            if u.endswith(key):
                return httpx.Response(200, text=html if n == name else page(n), request=httpx.Request("GET", u))
        return httpx.Response(400, text=page("mi_error_400.html"), request=httpx.Request("GET", u))
    serve(monkeypatch, override=over)
    with pytest.raises(SourceError, match="not in a layout"):
        await mi.get_legislation_toc("750")
