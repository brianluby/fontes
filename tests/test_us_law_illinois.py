"""Offline tests for us_law/illinois.py. Fixtures in tests/fixtures/us_law/il_*: the saved ftp.ilga.gov files of
2026-12-03 (the pages for 720 ILCS 5/9-1 and 5/9-3.1, the IIS 404 page, the readme) and the 720 ILCS 5 directory
listing cut down to 15 rows. No network."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import illinois as il

FIX = Path(__file__).parent / "fixtures" / "us_law"
D = "https://ftp.ilga.gov/ILCS/Ch%200720/Act%200005/"
U91 = D + "072000050K9-1.html"
U931 = D + "072000050K9-3.1.html"
FULL = FIX / "il_act_720_5_full_listing.html"
ROUTES = {U91: "il_720_5_9-1.html", U931: "il_720_5_9-3.1.html", D: "il_act_720_5_listing.html",
          il.README: "il_readme.txt"}


def raw(name):
    return (FIX / name).read_bytes()


@pytest.fixture(autouse=True)
def _fresh_cache():
    il._README_CACHE.clear()
    il._LISTING.clear()
    yield
    il._README_CACHE.clear()
    il._LISTING.clear()


def resp(url, status=200, content=b"", headers=None):
    return httpx.Response(status, content=content, headers=headers or {}, request=httpx.Request("GET", url))


def serve(monkeypatch, override=None):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        assert kw.get("follow_redirects") is False
        if override:
            r = override(url)
            if r is not None:
                return r
        if url not in ROUTES:
            return resp(url, 404, raw("il_404.html"))
        return resp(url, 200, raw(ROUTES[url]))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert il.HOST == "ftp.ilga.gov" and il.MIN_INTERVAL == {il.HOST: 10.0}     # robots.txt Crawl-delay: 10
    s = il.SOURCE
    assert s.covers == ("legislation",) and s.official is False and s.auth == "none"
    assert s.commercial_use is None and s.ai_use is None and s.licence.startswith("Not stated")
    for phrase in ("The only official copy of the law is the printed copy maintained by the Secretary of State\u2019s office.",
                   "NOT in any sense the \"official\" text", "should not be cited as an official or authoritative source",
                   "a static copy", "generally updated in the Fall of each year", "All Rights Reserved",
                   "https://www.ilga.gov/Disclaimers", "silent", "1 January 1993", "US VPN", "no word search",
                   "Crawl-delay"):
        assert phrase in s.warning, phrase
    assert not hasattr(il, "search_legislation")


async def test_provision_text(monkeypatch):
    seen = serve(monkeypatch)
    p = await il.get_legislation_provision("720 ILCS 5", "9-1")
    assert seen == [U91, il.README]
    assert p.provision == "9-1" and p.law_id == "720 ILCS 5" and p.law_title.endswith("720 ILCS 5")
    assert p.url == U91 and p.as_of == "2026-10-30"
    assert p.text.startswith("**Sec. 9-1. First degree murder.**\n\n(a) A person who kills an individual")
    # the wrapped line is joined back into one paragraph
    assert ("\n\n(1) he or she either intends to kill or do great bodily harm to that individual or another, or knows "
            "that such acts will cause death to that individual or another; or\n\n(2) ") in p.text
    assert "harm to that individual or another; or\n\n(3)" in p.text and "(b-5) (Blank)." in p.text
    assert "(Source:" not in p.text and "(from Ch. 38" not in p.text
    for phrase in ("The history line is (Source: P.A. 103-51, eff. 1-1-24; 103-605, eff. 7-1-24.)",
                   "(720 ILCS 5/9-1) (from Ch. 38, par. 9-1)", "It was updated on 10/30/2026", "104-854",
                   "NOT in any sense the \"official\" text", "generally updated in the Fall", "All Rights Reserved",
                   "1 January 1993", "indentation"):
        assert phrase in p.note, phrase


async def test_renumbered_stub(monkeypatch):
    serve(monkeypatch)
    p = await il.get_legislation_provision("720 ILCS 5", "9-3.1")
    assert p.provision == "9-3.1" and p.text == "**Sec. 9-3.1. (Renumbered).**"
    assert "stub" in p.note and "Renumbered by P.A. 96-710, eff. 1-1-10." in p.note


async def test_id_and_label_variants(monkeypatch):
    serve(monkeypatch)
    for i, lab in (("720 ILCS 5", "720 ILCS 5/9-1"), ("720 ILCS 5/", "Sec. 9-1"), ("720/5", "§ 9-1"),
                   ("ch. 720 5", "section 9-1"), ("0720 ILCS 0005", "9-1")):
        assert (await il.get_legislation_provision(i, lab)).provision == "9-1", (i, lab)
    p = await il.get_legislation_provision("720 ILCS 5", "9-1(a)(1)")
    assert p.provision == "9-1" and "was not isolated" in p.note


async def test_padding_by_rule(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound):
        await il.get_legislation_provision("35 ILCS 5", "1-101")
    assert seen == ["https://ftp.ilga.gov/ILCS/Ch%200035/Act%200005/003500050K1-101.html"]
    seen.clear()
    with pytest.raises(NotFound):
        await il.get_legislation_provision("820 ILCS 305", "1.1")
    assert seen == ["https://ftp.ilga.gov/ILCS/Ch%200820/Act%200305/082003050K1.1.html"]


async def test_missing_section_not_found_and_disclosed(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound) as e:
        await il.get_legislation_provision("720 ILCS 5", "9-99")
    m = str(e.value)
    assert seen == [D + "072000050K9-99.html"]                   # no readme request for a missing section
    assert "HTTP 404" in m and "1 January 1993" in m and "never existed" in m and "720 ILCS 105" in m and "should appear" in m


@pytest.mark.parametrize("bad_id", ["", "720", "7205", "hello", "720 ILCS", "0 ILCS 5", "1000 ILCS 5", "720 ILCS 0",
                                    "720 ILCS 10000", "720 ILCS 5.5", "720 ILCS 5/../x"])
async def test_bad_ids(monkeypatch, bad_id):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await il.get_legislation_provision(bad_id, "9-1")
    assert seen == []


async def test_decimal_act_refused_with_reason(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest, match="decimal"):
        await il.get_legislation_provision("5 ILCS 5.5", "1")
    assert seen == []


@pytest.mark.parametrize("bad", ["", "-1", "9-1/../x", "9-1 a", "Art. 3", "9-1?x", "9-1%2f", "x9-1", "9-"])
async def test_bad_sections(monkeypatch, bad):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await il.get_legislation_provision("720 ILCS 5", bad)
    assert seen == []


async def test_cite_for_other_act_refused(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest, match="not 720 ILCS 5"):
        await il.get_legislation_provision("720 ILCS 5", "720 ILCS 600/9-1")
    assert seen == []


async def test_heading_guard_wrong_page_never_returned(monkeypatch):
    # the server answers the 9-1 address with the page of 9-3.1: the cite line differs, so nothing is returned
    serve(monkeypatch, lambda u: resp(u, 200, raw("il_720_5_9-3.1.html")) if u == U91 else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await il.get_legislation_provision("720 ILCS 5", "9-1")


async def test_second_line_number_guard(monkeypatch):
    html = raw("il_720_5_9-1.html").replace(b"Sec. 9-1. ", b"Sec. 9-2. ")
    serve(monkeypatch, lambda u: resp(u, 200, html) if u == U91 else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await il.get_legislation_provision("720 ILCS 5", "9-1")


@pytest.mark.parametrize("edit", [
    lambda b: b.replace(b"(Source: P.A. 103-51, eff. 1-1-24; 103-605, eff. 7-1-24.)", b"(k) (Blank)."),   # cut off
    lambda b: b.replace(b'<div align="justify">', b'<div align="left">', 1),
    lambda b: b.replace(b"<br>", b"<br><img src=x>", 1),
    lambda b: b.replace(b"<code>", b"<code><b>", 1).replace(b"</code>", b"</b></code>", 1),
    lambda b: b"<html><body>Maintenance</body></html>",
    lambda b: b"",
    lambda b: b.replace(b"</table></body>", b"</table><table></table></body>"),
])
async def test_unknown_layout_fails_closed(monkeypatch, edit):
    html = edit(raw("il_720_5_9-1.html"))
    serve(monkeypatch, lambda u: resp(u, 200, html) if u == U91 else None)
    with pytest.raises(SourceError, match="not in a layout|could not"):
        await il.get_legislation_provision("720 ILCS 5", "9-1")


async def test_redirect_and_other_host_and_errors(monkeypatch):
    serve(monkeypatch, lambda u: resp(u, 302, b"", {"location": "https://www.ilga.gov/"}) if u == U91 else None)
    with pytest.raises(SourceError, match="redirected"):
        await il.get_legislation_provision("720 ILCS 5", "9-1")
    serve(monkeypatch, lambda u: resp(u, 500) if u == U91 else None)
    with pytest.raises(SourceError, match="HTTP 500"):
        await il.get_legislation_provision("720 ILCS 5", "9-1")

    serve(monkeypatch, lambda u: httpx.Response(200, content=b"x", request=httpx.Request("GET", "https://example.org/")))
    with pytest.raises(SourceError, match="another host"):
        await il.get_legislation_provision("720 ILCS 5", "9-1")

    async def boom(url, **kw):
        raise httpx.ConnectTimeout("t")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(SourceError, match="could not be reached.*VPN"):
        await il.get_legislation_provision("720 ILCS 5", "9-1")


async def test_readme_unreadable_gives_empty_as_of_and_says_so(monkeypatch):
    serve(monkeypatch, lambda u: resp(u, 404, b"") if u == il.README else None)
    p = await il.get_legislation_provision("720 ILCS 5", "9-1")
    assert p.as_of == "" and "could not be read" in p.note and "no \"as of\" date" in p.note
    il._README_CACHE.clear()
    serve(monkeypatch, lambda u: resp(u, 200, b"nothing here") if u == il.README else None)
    p = await il.get_legislation_provision("720 ILCS 5", "9-1")
    assert p.as_of == "" and "could not be read" in p.note


async def test_readme_read_once(monkeypatch):
    seen = serve(monkeypatch)
    await il.get_legislation_provision("720 ILCS 5", "9-1")
    await il.get_legislation_provision("720 ILCS 5", "9-3.1")
    assert seen == [U91, il.README, U931]


async def test_toc(monkeypatch):
    seen = serve(monkeypatch)
    t = await il.get_legislation_toc("720 ILCS 5")
    assert seen == [D, il.README] and t.id == "720 ILCS 5" and t.url == D
    assert [e.provision for e in t.entries] == ["1-1", "9-1", "9-3", "9-3.1", "9-3.2", "10-1", "10-2", "10-3", "10-3.1",
                                                "10-10"]
    assert t.entries[1].title == "Sec. 9-1" and all(e.level == 0 for e in t.entries)
    n = t.note
    assert "without captions" in n and "3 article-heading files" in n and "not always the statute's own order" in n
    assert "KB" in n and "static copy" in n and "104-854" in n
    await il.get_legislation_toc("720 ILCS 5")
    assert seen == [D, il.README]                                  # listing and readme are kept


@pytest.mark.parametrize("edit", [
    lambda b: b.replace(b"</html>", b""),                                          # cut off
    lambda b: b.replace(b"/Act 0005/", b"/Act 0006/", 1),                          # wrong directory in the title
    lambda b: b.replace(b"/ILCS/Ch%200720/Act%200005/072000050K9-1.html", b"/elsewhere/x.html"),
    lambda b: b.replace(b"072000050K9-1.html", b"072000050X9-1.html"),            # unknown file kind
    lambda b: b.replace(b"072000050K9-1.html", b"072000050K9 1.html"),             # section name not a section
    lambda b: b.replace(b"0720", b"0721", 1),
    lambda b: b"<html><body>Maintenance</body></html>",
    lambda b: b"<html><head><title>ftp.ilga.gov - /ILCS/Ch 0720/Act 0005/</title></head><body><pre></pre></body></html>",
])
async def test_toc_unknown_layout_fails_closed(monkeypatch, edit):
    html = edit(raw("il_act_720_5_listing.html"))
    serve(monkeypatch, lambda u: resp(u, 200, html) if u == D else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await il.get_legislation_toc("720 ILCS 5")


async def test_toc_missing_act_not_found(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound, match="1 January 1993"):
        await il.get_legislation_toc("720 ILCS 105")
    assert seen == ["https://ftp.ilga.gov/ILCS/Ch%200720/Act%200105/"]


# --------------------------------------------------------------------------- checker fixes (wave 4)
BLANK = b"(b-5) (Blank). "


@pytest.mark.parametrize("line", [b"(Source: P.A. 1-1, eff. 1-1-01.)", b"(Text of Section from P.A. 99-1)",
                                  b"Sec. 9-2. Second degree murder."])
async def test_multi_version_body_fails_closed(monkeypatch, line):
    html = raw("il_720_5_9-1.html").replace(BLANK, line + b" ", 1)
    assert html != raw("il_720_5_9-1.html")
    serve(monkeypatch, lambda u: resp(u, 200, html) if u == U91 else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await il.get_legislation_provision("720 ILCS 5", "9-1")


async def test_section_page_decoded_as_cp1252(monkeypatch):
    html = raw("il_720_5_9-1.html").replace(BLANK, b"(b-5) \xa7 it\x92s. ", 1)
    serve(monkeypatch, lambda u: resp(u, 200, html) if u == U91 else None)
    p = await il.get_legislation_provision("720 ILCS 5", "9-1")
    assert "(b-5) \u00a7 it\u2019s." in p.text and "\ufffd" not in p.text


async def test_section_page_replacement_char_fails_closed(monkeypatch):
    html = raw("il_720_5_9-1.html").replace(BLANK, b"(b-5) \x81. ", 1)       # undefined in cp1252
    serve(monkeypatch, lambda u: resp(u, 200, html) if u == U91 else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await il.get_legislation_provision("720 ILCS 5", "9-1")


async def test_listing_replacement_char_fails_closed(monkeypatch):
    html = raw("il_act_720_5_listing.html").replace(b"<hr>", b"<hr>\x81", 1)
    serve(monkeypatch, lambda u: resp(u, 200, html) if u == D else None)
    with pytest.raises(SourceError, match="not in a layout"):
        await il.get_legislation_toc("720 ILCS 5")


async def test_note_quotes_the_readme_form_of_the_date(monkeypatch):
    serve(monkeypatch)
    p = await il.get_legislation_provision("720 ILCS 5", "9-1")
    assert "\"2026-10-30\"" not in p.note and "\"was updated on 2026-10-30\"" not in p.note
    assert "\u201cIt was updated on 10/30/2026 with all Public Acts through 104-854.\u201d" in p.note
    assert p.as_of == "2026-10-30"


@pytest.mark.parametrize("date", ["02/31/2026", "13/01/2026", "0/5/2026", "4/31/2026"])
async def test_impossible_readme_date_gives_empty_as_of(monkeypatch, date):
    body = raw("il_readme.txt").replace(b"10/30/2026", date.encode())
    serve(monkeypatch, lambda u: resp(u, 200, body) if u == il.README else None)
    p = await il.get_legislation_provision("720 ILCS 5", "9-1")
    assert p.as_of == "" and "could not be read" in p.note


def test_quotes_are_byte_exact_against_the_saved_readme():
    import re
    readme = " ".join(raw("il_readme.txt").decode("cp1252").split())
    assert "State\u2019s office" in readme
    n = 0
    for text in (il.UNOFFICIAL, il.STATIC):
        for q in re.findall("\u201c(.+?)\u201d(?=[ ,.;)]|$)", text):
            n += 1
            assert q.rstrip(".") in readme, q
    assert n >= 5
    assert "State\u2019s office" in il.UNOFFICIAL and "the \"official\" text" in il.UNOFFICIAL
    assert "'official'" not in il.SOURCE.warning


def test_terms_and_robots_claims_are_honest():
    w = il.SOURCE.warning
    assert "apply only to the Illinois General Assembly website" in w and "ftp.ilga.gov" in w
    assert "nothing" in il.TERMS and "ties" in il.TERMS
    doc = " ".join(il.__doc__.split())
    assert "(610 bytes)" in doc and "(828 bytes)" in doc and "are not identical" in doc and "(identical)" not in doc
    assert "sub-strings" in il.__doc__


def test_repealed_claims_are_what_the_readme_says():
    w = il.SOURCE.warning
    assert "should appear" in il.REPEALED
    assert "720 ILCS 105" in il.REPEALED and "repealed Acts are not in the repository at all" not in w
    assert "Repealed ACTS are not in the repository at all" not in il.__doc__


def test_second_request_disclosed():
    assert "second request" in il.SOURCE.warning and "10 second" in il.SOURCE.warning


async def test_readme_failure_is_not_cached(monkeypatch):
    seen = serve(monkeypatch, lambda u: resp(u, 500) if u == il.README else None)
    p = await il.get_legislation_provision("720 ILCS 5", "9-1")
    assert p.as_of == "" and seen == [U91, il.README]
    seen = serve(monkeypatch)                                       # the readme works now: asked again, then kept
    p = await il.get_legislation_provision("720 ILCS 5", "9-1")
    assert p.as_of == "2026-10-30" and seen == [U91, il.README]
    await il.get_legislation_provision("720 ILCS 5", "9-1")
    assert seen == [U91, il.README, U91]


async def test_readme_exception_is_not_cached(monkeypatch):
    async def boom(url, **kw):
        if url == il.README:
            raise httpx.ConnectTimeout("t")
        return resp(url, 200, raw("il_720_5_9-1.html"))
    monkeypatch.setattr(_http, "get", boom)
    assert (await il.get_legislation_provision("720 ILCS 5", "9-1")).as_of == ""
    assert not il._README_CACHE


def test_sort_key_orders_decimals_as_decimals():
    secs = ["12-3.1", "12-3.05", "12-3", "12-30", "12-3.2", "12-3.10", "12-3.15", "12-3.9", "12-3.9a", "9-3.5", "9-3.15"]
    assert sorted(secs, key=il._key) == ["9-3.15", "9-3.5", "12-3", "12-3.05", "12-3.1", "12-3.10", "12-3.15",
                                         "12-3.2", "12-3.9", "12-3.9a", "12-30"]


async def test_full_listing_parses_799_sections_in_decimal_order(monkeypatch):
    serve(monkeypatch, lambda u: resp(u, 200, FULL.read_bytes()) if u == D else None)
    t = await il.get_legislation_toc("720 ILCS 5")
    provs = [e.provision for e in t.entries]
    assert len(provs) == 799 and len(set(provs)) == 799
    i = provs.index("12-3")
    assert provs[i:i + 4] == ["12-3", "12-3.05", "12-3.1", "12-3.2"]
    assert "12-3.05" not in provs[provs.index("12-3.1"):]
    assert "123 article-heading" not in t.note and "12-3.05 may sort after 12-3.1" not in t.note


@pytest.mark.parametrize("old,new,name", [(b"072000050K9-1.html", b"072000050K9 1.html", "072000050K9 1.html"),
                                           (b"072000050K9-1.html", b"072000050X9-1.html", "072000050X9-1.html")])
async def test_listing_error_names_the_offending_file(monkeypatch, old, new, name):
    html = raw("il_act_720_5_listing.html").replace(old, new)
    serve(monkeypatch, lambda u: resp(u, 200, html) if u == D else None)
    with pytest.raises(SourceError, match="not in a layout") as e:
        await il.get_legislation_toc("720 ILCS 5")
    assert name in str(e.value)
