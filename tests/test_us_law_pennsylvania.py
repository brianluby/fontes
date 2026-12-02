"""Offline tests for us_law/pennsylvania.py. The pages are tiny invented stand-ins in the shape of the
General Assembly's section pages (head with a revised meta and a title, hidden Comment markers, one <p> per
paragraph); the bodies are not statute text."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import pennsylvania as pa

P = ('<p style="text-align:left;padding-left:0.0000in;text-indent:0.3035in;font-weight:&#xA;   none&#xA;  ;">{}</p>\n')


def page(t="18", n="2502", d=None, name="CRIMES AND OFFENSES", title=None, marker=None, head=None, body=None,
         revised="2026-11-23 04:40:32 PM"):
    num = f"{n}.{d}" if d else n
    title = title if title is not None else f"Section {n}.{d or 0} - Title {t} - {name}"
    marker = marker if marker is not None else f"{t}c{num}s"
    head = head if head is not None else f"<b>&#167; {num}. &nbsp;Sample heading.</b>"
    body = body if body is not None else (
        P.format("<b>(a) &nbsp;First part.--</b>Sample first text\n            continued &amp; ended.")
        + P.format("(1) &nbsp;Item one.") + '<div class="Comment">%sv</div>' % (t + "c" + num)
        + P.format("(Jan. 1, 1900, P.L.1, No.1, eff. imd.)") + P.format("&nbsp;")
        + P.format("<b>Cross References.</b> &nbsp;Section %s is referred to in section 9 of this title." % num))
    return ('<!DOCTYPE html PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN"><html><head>'
            '<meta http-equiv="Content-Type" content="text/html; charset=UTF-8">'
            f'<meta name="revised" content="{revised}"><meta name="generator" content="Statute Update ">'
            f'<title>{title}</title><style type="text/css">.Comment {{ display:none; }}</style></head>'
            f'<body><div class="BodyContainer"><div class="Comment">{marker}</div>' + P.format(head) + body +
            "</div></body></html>")


SOFT404 = ('<!DOCTYPE html><html lang="en"><head><title>Title 18 - The Official Website of the Pennsylvania '
           'General Assembly</title></head><body><div>The document you have requested could not be found.<br />'
           "Please go back and verify Chapter and Section numbers. <span class='float-end'>Error VS-8</span>"
           "</div></body></html>")


def serve(monkeypatch, pages, status=200, headers=None):
    seen = []

    async def fake(url, **kw):
        seen.append((url, kw))
        body = pages(url) if callable(pages) else pages
        return httpx.Response(status, text=body, headers=headers or {}, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def url(t, ch, sec, sub):
    return (f"https://www.palegis.us/statutes/consolidated/view-statute?35&iFrame=true&txtType=HTM&ttl={t}"
            f"&div=0&chpt={ch}&sctn={sec}&subsctn={sub}")


def test_interface_and_source():
    assert pa.HOST == "www.palegis.us" and pa.MIN_INTERVAL == {"www.palegis.us": 2.0}
    s = pa.SOURCE
    assert s.official and s.auth == "none" and s.commercial_use is None and s.ai_use is None
    assert "not intended to replace official versions" in s.warning and "AS IS" in s.warning
    assert "not stated" in s.licence.lower() and s.terms_url == "https://www.palegis.us/legal"
    assert not hasattr(pa, "search_legislation") and not hasattr(pa, "get_legislation_text")
    assert "meta name" in s.licence and "footer" not in s.licence.lower()
    assert "privacy policy and the site credits" in s.licence and "no webmaster page was read" in s.licence
    assert "788" not in pa.__doc__ and "footer reads" not in pa.__doc__ and "742 section links" in pa.__doc__
    assert len(pa.TITLES) == 74 and 18 in pa.TITLES and 42 in pa.TITLES
    for absent in (0, 19, 21, 41, 55, 56):
        assert absent not in pa.TITLES


async def test_provision_parse_and_text(monkeypatch):
    seen = serve(monkeypatch, page())
    p = await pa.get_legislation_provision("18", "2502")
    assert [u for u, _ in seen] == [url("18", 25, 2, 0)]
    assert seen[0][1].get("follow_redirects") is False
    assert p.provision == "2502" and p.law_id == "18" and p.url == url("18", 25, 2, 0)
    assert p.text.startswith("§ 2502. Sample heading.")
    assert "(a) First part.--Sample first text continued & ended." in p.text
    assert p.text.index("(1) Item one.") < p.text.index("(Jan. 1, 1900") < p.text.index("Cross References.")
    assert "2502v" not in p.text and "<" not in p.text and "\xa0" not in p.text
    assert "CRIMES AND OFFENSES" in p.law_title
    assert p.as_of == "" and "page revised 2026-11-23 04:40:32 PM" in p.note
    assert "in force" not in p.note.lower().replace("not an in-force", "")


@pytest.mark.parametrize("t, label, want", [
    ("18", "2502", ("18", 25, 2, 0)), ("18", "2702.1", ("18", 27, 2, 1)), ("42", "5524", ("42", 55, 24, 0)),
    ("1", "§ 101", ("01", 1, 1, 0)), ("18", "Section 9999", ("18", 99, 99, 0)), ("018", "2502", ("18", 25, 2, 0)),
    ("18", "§2502", ("18", 25, 2, 0)),
])
async def test_number_mapping(monkeypatch, t, label, want):
    seen = serve(monkeypatch, SOFT404)
    with pytest.raises(NotFound):
        await pa.get_legislation_provision(t, label)
    assert [u for u, _ in seen] == [url(*want)]


async def test_decimal_section(monkeypatch):
    serve(monkeypatch, page(n="2702", d="1", head="<b>&#167; 2702.1. &nbsp;Sample.</b>"))
    p = await pa.get_legislation_provision("18", "2702.1")
    assert p.provision == "2702.1" and p.text.startswith("§ 2702.1. Sample.")


async def test_title_one_marker_may_be_unpadded_or_padded(monkeypatch):
    serve(monkeypatch, page(t="1", n="101", name="GENERAL PROVISIONS", head="<b>&#167; 101. &nbsp;Sample.</b>"))
    assert (await pa.get_legislation_provision("1", "101")).provision == "101"
    serve(monkeypatch, page(t="1", n="101", name="GENERAL PROVISIONS", marker="01c101s", head="<b>&#167; 101. &nbsp;Sample.</b>"))
    assert (await pa.get_legislation_provision("01", "101")).provision == "101"


@pytest.mark.parametrize("label", ["99", "5", "10000", "10001", "100000", "62A01", "2502A", "2502.", ".1", "25.02.1", "2502.1.1"])
async def test_refused_numbers_make_no_request(monkeypatch, label):
    seen = serve(monkeypatch, page())
    with pytest.raises(BadRequest) as e:
        await pa.get_legislation_provision("18", label)
    assert not seen
    if label in ("99", "5", "10000", "10001", "100000"):
        assert "unverified" in str(e.value).lower()


@pytest.mark.parametrize("t", ["19", "21", "41", "55", "56", "0", "80", "100", "", "x", "1 8", "18/1", "titles"])
async def test_titles_not_in_the_contents_are_refused(monkeypatch, t):
    seen = serve(monkeypatch, page())
    with pytest.raises(BadRequest):
        await pa.get_legislation_provision(t, "2502")
    assert not seen


@pytest.mark.parametrize("t, label", [
    ("１８", "2502"), ("18", "２５０２"), ("18", "2502٣"), ("١٨", "2502"), ("18", "25٠2"),
    ("18", "2502​"), ("18", "2502 ?x=1"), ("18", "2502&sctn=3"),
    ("18", "../2502"), ("18", "2502%00"), ("18", "²502"), ("1٨", "2502"), ("18", "𝟚502"),
])
async def test_hostile_ids_and_unicode_digits(monkeypatch, t, label):
    seen = serve(monkeypatch, page())
    with pytest.raises(BadRequest):
        await pa.get_legislation_provision(t, label)
    assert not seen


async def test_soft_404_is_not_found(monkeypatch):
    serve(monkeypatch, SOFT404)
    with pytest.raises(NotFound):
        await pa.get_legislation_provision("18", "2599")


async def test_silent_fallback_is_not_found(monkeypatch):
    # asked 2502.7: the site answers with the page of 2502 (title says 2502.0)
    seen = serve(monkeypatch, page())
    with pytest.raises(NotFound):
        await pa.get_legislation_provision("18", "2502.7")
    assert [u for u, _ in seen] == [url("18", 25, 2, 7)]


@pytest.mark.parametrize("bad", [
    page(n="2503"),                                   # other section than asked
    page(t="42"),                                     # other title
    page(n="2502", d="7"),                            # a decimal page for a plain ask
    page(title="Title 18 - Something else"),         # not a section title
    page(title="Section 2502 - Title 18 - X"),       # no decimal in the title
    page(marker="18c2503s"),                          # marker of another section
    page(marker="42c2502s"),
    page(marker="18c2502.1s"),
    page(marker=""),
    page(head="<b>&#167; 2503. &nbsp;Other.</b>"),   # body of another section
    page(head="<b>2502. &nbsp;No sign.</b>"),
    page(head="<b>&#167; 25020. &nbsp;Longer number.</b>"),
    page(body="") .replace("Sample heading.", "Sample heading.").replace('<div class="Comment">18c2502s</div>', ""),
    "<html><head><title>x</title></head><body>hello</body></html>",
    "",
])
async def test_wrong_page_is_a_source_error_never_text(monkeypatch, bad):
    serve(monkeypatch, bad)
    with pytest.raises(SourceError):
        await pa.get_legislation_provision("18", "2502")


async def test_decimal_asked_page_of_other_decimal_is_a_source_error(monkeypatch):
    serve(monkeypatch, page(n="2702", d="2", head="<b>&#167; 2702.2. &nbsp;S.</b>"))
    with pytest.raises(SourceError):
        await pa.get_legislation_provision("18", "2702.1")


@pytest.mark.parametrize("status", [301, 302, 307, 308])
async def test_redirect_is_refused_without_the_location(monkeypatch, status):
    seen = serve(monkeypatch, "", status=status, headers={"Location": "https://evil.example/?key=SECRET123"})
    with pytest.raises(SourceError) as e:
        await pa.get_legislation_provision("18", "2502")
    assert "SECRET123" not in str(e.value) and "evil.example" not in str(e.value) and len(seen) == 1


@pytest.mark.parametrize("status", [403, 404, 429, 500, 503])
async def test_other_statuses_are_source_errors(monkeypatch, status):
    serve(monkeypatch, "x", status=status)
    with pytest.raises(SourceError):
        await pa.get_legislation_provision("18", "2502")


async def test_network_error_is_a_source_error(monkeypatch):
    async def boom(url, **kw):
        raise httpx.ConnectError("no")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(SourceError):
        await pa.get_legislation_provision("18", "2502")


async def test_revised_stamp_is_checked_before_it_is_shown(monkeypatch):
    serve(monkeypatch, page(revised="<script>x</script>"))
    p = await pa.get_legislation_provision("18", "2502")
    assert "script" not in p.note and "page revised" not in p.note


async def test_toc_lists_titles_without_a_request(monkeypatch):
    seen = serve(monkeypatch, page())
    for i in ("titles", ""):
        t = await pa.get_legislation_toc(i)
        assert len(t.entries) == 74 and t.entries[0].title.startswith("Title 1.") and "GENERAL PROVISIONS" in t.entries[0].title
        assert any(e.title.startswith("Title 18.") and "CRIMES AND OFFENSES" in e.title for e in t.entries)
        assert not any(e.title.startswith(("Title 19.", "Title 21.")) for e in t.entries)
        assert t.url == "https://www.palegis.us/statutes/consolidated" and "not offered" in t.note
    assert not seen


@pytest.mark.parametrize("i", ["18", "18/25", "42", "19", "x"])
async def test_toc_of_a_title_is_a_clear_error(monkeypatch, i):
    seen = serve(monkeypatch, page())
    with pytest.raises(BadRequest) as e:
        await pa.get_legislation_toc(i)
    if i in ("18", "42"):
        assert "over the 5 MB" in str(e.value) and "get_legislation_provision" in str(e.value)
    assert not seen


SUBCH = ('<div class="Comment">18c2502h</div>' + P.format("<b>SUBCHAPTER B</b>") + P.format("2502. Sample heading.")
         + P.format("2503. Other."))


def lead(p, extra):
    # put extra markup (a subchapter heading and contents) before the section marker, as the site does
    return p.replace('<div class="BodyContainer">', '<div class="BodyContainer">' + extra, 1)


async def test_heading_marker_before_section_marker_is_accepted(monkeypatch):
    serve(monkeypatch, lead(page(), SUBCH))
    p = await pa.get_legislation_provision("18", "2502")
    assert p.text.startswith("§ 2502. Sample heading.") and "SUBCHAPTER" not in p.text
    assert "Repealed" not in p.note


async def test_heading_marker_only_is_a_source_error(monkeypatch):
    serve(monkeypatch, lead(page(marker="18c2502h"), SUBCH).replace("18c2502h</div><p", "x</div><p"))
    with pytest.raises(SourceError):
        await pa.get_legislation_provision("18", "2502")


async def test_heading_marker_then_other_section_marker_is_a_source_error(monkeypatch):
    serve(monkeypatch, lead(page(marker="18c2503s"), SUBCH))
    with pytest.raises(SourceError):
        await pa.get_legislation_provision("18", "2502")


async def test_repealed_section_is_returned_with_a_note(monkeypatch):
    serve(monkeypatch, lead(page(head="<b>&#167; 2502.Sample heading (Repealed).</b>"), SUBCH))
    p = await pa.get_legislation_provision("18", "2502")
    assert p.text.startswith("§ 2502.Sample heading (Repealed).") and "SUBCHAPTER" not in p.text
    assert "says Repealed" in p.note


async def test_second_section_marker_for_another_section_is_a_source_error(monkeypatch):
    extra = '<div class="Comment">18c2503s</div>' + P.format("&#167; 2503. Other heading.") + P.format("SECOND BODY")
    serve(monkeypatch, page().replace("</div></body>", extra + "</div></body>"))
    with pytest.raises(SourceError) as e:
        await pa.get_legislation_provision("18", "2502")
    assert "SECOND BODY" not in str(e.value)
