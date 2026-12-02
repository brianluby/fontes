"""Offline tests for us_law/montana.py. The pages below are small invented stand-ins that copy the structure of
the Montana Legislature's MCA pages (class names, the em space after a number, the generic 404 page, the link
forms of the index pages); none of the text is statute text."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import montana as mt

FOOT = ('<footer class="mca-footer"><p><span class="text-bold">Disclaimer:</span> The Internet version of the '
        'Montana Code Annotated is provided as a research tool to users of the Code.</p></footer>')


def page(body: str) -> str:
    return ('<html><head><title>x, MCA</title><script src="/TSPD/abc?type=9"></script></head><body>'
            f'<div class="mca-content mca-toc"><h1>Montana Code Annotated 2025</h1>{body}</div>{FOOT}</body></html>')


CHAPTERS = page(
    '<div class="chapter-header"><h1 class="chapter-title-title"> TITLE 1. SAMPLE TITLE </h1></div>'
    '<div class="chapter-toc-content"><ul>'
    '<li class="line"><a href="./chapter_0010/parts_index.html">CHAPTER 1. FIRST CHAPTER</a></li>'
    '<li class="line"><span class="reserved">CHAPTERS 7 THROUGH 10 RESERVED</span></li>'
    '<li class="line"><a href="./chapter_0130/parts_index.html">CHAPTER 13. LAST CHAPTER (Repealed)</a></li>'
    '</ul></div>')

PARTS = page(
    '<div class="part-header"><h2 class="part-title-title"> TITLE 1. SAMPLE TITLE </h2>'
    '<h1 class="part-chapter-title"> CHAPTER 1. FIRST CHAPTER </h1></div>'
    '<div class="part-toc-content"><ul>'
    '<li class="heading"><a href="./part_0010/sections_index.html">Part 1. First Part</a></li>'
    '<li class="heading"><a href="./part_0020/sections_index.html">Part 2. Second Part</a></li>'
    '</ul></div>')

SECTIONS = page(
    '<div class="section-index-header"><h3 class="section-title-title"> TITLE 1. SAMPLE TITLE </h3>'
    '<h2 class="section-chapter-title"> CHAPTER 1. FIRST CHAPTER </h2>'
    '<h1 class="section-part-title"> Part 1. First Part </h1></div>'
    '<div class="section-toc-content"><ul>'
    '<li class="line"><a href="./section_0010/0010-0010-0010-0010.html"><span class="citation">1-1-101</span>&nbsp;Sample heading</a></li>'
    '<li class="line"><a href="./section_0020/0010-0010-0010-0020.html"><span class="citation">1-1-102</span>&nbsp;Second heading</a></li>'
    '<li class="line"><a href="./section_0030/0010-0010-0010-0030.html"><span class="citation">1-1-103</span>&nbsp;Repealed</a></li>'
    '<li class="line"><a href="./section_0040/0010-0010-0010-0040.html"><span class="citation">1-1-104</span>&nbsp;reserved</a></li>'
    '<li class="line"><a href="./section_0060/0010-0010-0010-0060.html"><span class="citation">1-1-106</span>&nbsp;through 1-1-110 reserved</a></li>'
    '</ul></div>')


def section(cite, catch, text, sid, extra=""):
    return (f'<html><body class="section-doc"><div class="mca-content mca-toc"><h1>Montana Code Annotated 2025</h1>'
            '<div class="section-header"><h4 class="section-title-title"> TITLE 1. SAMPLE TITLE </h4>'
            '<h3 class="section-chapter-title"> CHAPTER 1. FIRST CHAPTER </h3>'
            '<h2 class="section-part-title"> Part 1. First Part </h2><h1 class="section-section-title"> Heading </h1></div>'
            f'<div class="section-doc" id="mca_{sid}"><div class="section-content">'
            f'<p class="line-indent"><span class="catchline"><span class="citation">{cite}</span>.&#8195;{catch}</span> {text}</p>'
            f'{extra}</div></div><div class="history-doc" id="mca_{sid}_hist"><div class="history-content">'
            '<p class="line-indent"><span class="header">History:</span>&#8195;En. Sec. 9, Sample Code 1900.</p>'
            f'</div></div></div>{FOOT}</body></html>')


S101 = section("1-1-101", "Sample heading.", "First sample sentence.", "0010-0010-0010-0010",
               '<p class="line-indent">(2) Second paragraph.</p>')
S102 = section("1-1-102", "Second heading.", "Other sample text.", "0010-0010-0010-0020")
S103 = section("1-1-103", "Repealed.", "Sec. 1, Ch. 2, L. 1995.", "0010-0010-0010-0030")
NOT_FOUND = '<html><head><title>404</title></head><body><h1 class="heading mt-3 mb-0">404</h1></body></html>'
CHALLENGE = '<html><head><script src="/TSPD/abc?type=9"></script></head><body>Please enable JavaScript</body></html>'

P = "https://mca.legmt.gov/bills/mca/title_0010/"
ROUTES = {
    P + "chapters_index.html": CHAPTERS,
    P + "chapter_0010/parts_index.html": PARTS,
    P + "chapter_0010/part_0010/sections_index.html": SECTIONS,
    P + "chapter_0010/part_0010/section_0010/0010-0010-0010-0010.html": S101,
    P + "chapter_0010/part_0010/section_0020/0010-0010-0010-0020.html": S102,
    P + "chapter_0010/part_0010/section_0030/0010-0010-0010-0030.html": S103,
}


@pytest.fixture(autouse=True)
def _fresh_cache():
    mt._CACHE.clear()
    yield
    mt._CACHE.clear()


def serve(monkeypatch, routes=None, default=(404, NOT_FOUND), status=None):
    routes = ROUTES if routes is None else routes
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        code, body = (status, routes.get(url, default[1])) if status else (
            (200, routes[url]) if url in routes else default)
        return httpx.Response(code, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert mt.HOST == "mca.legmt.gov" and mt.MIN_INTERVAL[mt.HOST] >= 1
    assert mt.SOURCE.official and mt.SOURCE.auth == "none" and mt.SOURCE.terms_url.startswith("https://")
    assert "printed version will prevail" in mt.SOURCE.warning
    assert mt.SOURCE.commercial_use is None and mt.SOURCE.ai_use is None


def test_no_search_and_no_whole_chapter_text():
    assert not hasattr(mt, "search_legislation") and not hasattr(mt, "get_legislation_text")


async def test_index_chain_finds_the_link_and_reads_the_section(monkeypatch):
    seen = serve(monkeypatch)
    p = await mt.get_legislation_provision("1", "1-1-101")
    assert seen == [P + "chapters_index.html", P + "chapter_0010/parts_index.html",
                    P + "chapter_0010/part_0010/sections_index.html",
                    P + "chapter_0010/part_0010/section_0010/0010-0010-0010-0010.html"]
    assert p.provision == "1-1-101" and p.law_id == "1" and p.url == seen[-1]
    assert p.text.startswith("**1-1-101. Sample heading.** First sample sentence.")
    assert "(2) Second paragraph." in p.text
    assert "TITLE 1. SAMPLE TITLE" in p.law_title and "Part 1. First Part" in p.law_title
    assert "2025" in p.note and "printed version" in p.note and "prevail" in p.note


async def test_text_directly_inside_the_content_box_is_kept(monkeypatch):
    bare = S101.replace('<p class="line-indent">(2) Second paragraph.</p>',
                        'Loose sample words.<p class="line-indent">(2) Second paragraph.</p>')
    assert bare != S101
    serve(monkeypatch, {**ROUTES, P + "chapter_0010/part_0010/section_0010/0010-0010-0010-0010.html": bare})
    p = await mt.get_legislation_provision("1", "1-1-101")
    assert p.text == ("**1-1-101. Sample heading.** First sample sentence.\n\nLoose sample words.\n\n"
                      "(2) Second paragraph.")


async def test_history_is_left_out(monkeypatch):
    serve(monkeypatch)
    p = await mt.get_legislation_provision("1", "1-1-101")
    assert "History" not in p.text and "En. Sec. 9" not in p.text


async def test_second_section_of_the_same_part_costs_one_request(monkeypatch):
    seen = serve(monkeypatch)
    await mt.get_legislation_provision("1", "1-1-101")
    seen.clear()
    p = await mt.get_legislation_provision("1-1", "1-1-102 MCA")
    assert len(seen) == 1 and p.provision == "1-1-102" and "Other sample text." in p.text


async def test_repealed_section_is_returned_as_repealed(monkeypatch):
    serve(monkeypatch)
    p = await mt.get_legislation_provision("1-1-1", "1-1-103")
    assert p.text == "**1-1-103. Repealed.** Sec. 1, Ch. 2, L. 1995."
    assert "repealed" in p.note


@pytest.mark.parametrize("label, listed", [("1-1-104", "1-1-104 reserved"),
                                           ("1-1-106", "1-1-106 through 1-1-110 reserved"),
                                           ("1-1-108", "1-1-106 through 1-1-110 reserved"),
                                           ("1-1-110", "1-1-106 through 1-1-110 reserved")])
async def test_reserved_numbers_answer_from_the_index_without_a_page(monkeypatch, label, listed):
    seen = serve(monkeypatch)
    p = await mt.get_legislation_provision("1", label)
    assert len(seen) == 3 and all("section_" not in u for u in seen)
    assert p.text == listed and p.provision == label and p.url.endswith("sections_index.html")
    assert "reserved" in p.note and "no section page was fetched" in p.note


async def test_number_not_in_the_index_is_not_found_without_a_page_request(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound):
        await mt.get_legislation_provision("1", "1-1-111")
    assert all("section_" not in u for u in seen)


async def test_missing_title_is_not_found(monkeypatch):
    seen = serve(monkeypatch)
    with pytest.raises(NotFound):
        await mt.get_legislation_provision("99", "99-1-101")
    assert seen == ["https://mca.legmt.gov/bills/mca/title_0990/chapters_index.html"]


async def test_missing_chapter_part_and_reserved_chapter_are_not_found(monkeypatch):
    serve(monkeypatch)
    for label in ("1-2-101", "1-8-101", "1-1-301"):       # no chapter 2, reserved chapter 8, no part 3
        with pytest.raises(NotFound):
            await mt.get_legislation_provision("1", label)


async def test_missing_section_page_404_is_not_found(monkeypatch):
    routes = {k: v for k, v in ROUTES.items() if "0010-0010-0010-0010.html" not in k}
    serve(monkeypatch, routes)
    with pytest.raises(NotFound):
        await mt.get_legislation_provision("1", "1-1-101")


async def test_wrong_section_page_is_never_returned(monkeypatch):
    routes = dict(ROUTES)
    routes[P + "chapter_0010/part_0010/section_0010/0010-0010-0010-0010.html"] = S102     # another section's page
    serve(monkeypatch, routes)
    with pytest.raises(SourceError):
        await mt.get_legislation_provision("1", "1-1-101")


async def test_page_with_right_number_but_other_element_id_is_refused(monkeypatch):
    routes = dict(ROUTES)
    routes[P + "chapter_0010/part_0010/section_0010/0010-0010-0010-0010.html"] = section(
        "1-1-101", "Sample heading.", "Text.", "0010-0010-0010-0990")
    serve(monkeypatch, routes)
    with pytest.raises(SourceError):
        await mt.get_legislation_provision("1", "1-1-101")


@pytest.mark.parametrize("status, body", [(403, CHALLENGE), (403, "Request Rejected"), (200, CHALLENGE)])
async def test_bot_challenge_is_a_source_error_and_is_not_retried(monkeypatch, status, body):
    seen = serve(monkeypatch, {}, default=(status, body))
    with pytest.raises(SourceError) as e:
        await mt.get_legislation_provision("1", "1-1-101")
    assert "blocked automated access" in str(e.value) and len(seen) == 1


async def test_challenge_on_the_section_page_itself(monkeypatch):
    routes = dict(ROUTES)
    routes[P + "chapter_0010/part_0010/section_0010/0010-0010-0010-0010.html"] = CHALLENGE
    seen = serve(monkeypatch, routes)
    with pytest.raises(SourceError) as e:
        await mt.get_legislation_provision("1", "1-1-101")
    assert "blocked automated access" in str(e.value) and len(seen) == 4


async def test_server_error_is_a_source_error(monkeypatch):
    serve(monkeypatch, {}, default=(500, "boom"))
    with pytest.raises(SourceError) as e:
        await mt.get_legislation_provision("1", "1-1-101")
    assert e.value.status == 500


async def test_network_failure_is_reported(monkeypatch):
    async def fake(url, **kw):
        raise httpx.ConnectTimeout("t")
    monkeypatch.setattr(_http, "get", fake)
    with pytest.raises(SourceError):
        await mt.get_legislation_toc("1")


async def test_index_page_showing_another_unit_is_refused(monkeypatch):
    routes = dict(ROUTES)
    routes[P + "chapter_0010/parts_index.html"] = PARTS.replace("CHAPTER 1.", "CHAPTER 5.")
    serve(monkeypatch, routes)
    with pytest.raises(SourceError):
        await mt.get_legislation_provision("1", "1-1-101")


async def test_link_leaving_the_index_folder_is_refused(monkeypatch):
    routes = dict(ROUTES)
    routes[P + "chapters_index.html"] = CHAPTERS.replace("./chapter_0010/", "https://evil.example/x/")
    serve(monkeypatch, routes)
    with pytest.raises(SourceError):
        await mt.get_legislation_provision("1", "1-1-101")


async def test_toc_levels(monkeypatch):
    seen = serve(monkeypatch)
    t = await mt.get_legislation_toc("1")
    assert len(seen) == 1 and t.id == "1" and t.url == P + "chapters_index.html"
    assert [e.title for e in t.entries] == ["CHAPTER 1. FIRST CHAPTER [1-1]", "CHAPTERS 7 THROUGH 10 RESERVED",
                                            "CHAPTER 13. LAST CHAPTER (Repealed) [1-13]"]
    assert all(e.provision == "" for e in t.entries)
    seen.clear()
    mt._CACHE.clear()
    t = await mt.get_legislation_toc("1-1")
    assert len(seen) == 2 and t.id == "1-1"
    assert [e.title for e in t.entries] == ["Part 1. First Part [1-1-1]", "Part 2. Second Part [1-1-2]"]
    seen.clear()
    mt._CACHE.clear()
    t = await mt.get_legislation_toc("1-1-1")
    assert len(seen) == 3 and t.id == "1-1-1"
    assert [e.provision for e in t.entries] == ["1-1-101", "1-1-102", "1-1-103", "1-1-104", "1-1-106"]
    assert t.entries[0].title == "1-1-101 Sample heading" and "printed version" in t.note


async def test_toc_of_a_missing_title_is_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await mt.get_legislation_toc("99")


@pytest.mark.parametrize("ident, label", [
    ("abc", "1-1-101"), ("", "1-1-101"), ("1/../x", "1-1-101"), ("01", "1-1-101"), ("1-1-1-1", "1-1-101"),
    ("1", ""), ("1", "101"), ("1", "1-1"), ("1", "1-1-0"), ("1", "1-1-101/../x"), ("1", "x1-1-101"),
    ("1", "1-1-101a"), ("1", "1–11-101"), ("1", "１-1-101"), ("1", "1-1-1000000"),
])
async def test_bad_input_makes_no_request(monkeypatch, ident, label):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await mt.get_legislation_provision(ident, label)
    assert not seen


@pytest.mark.parametrize("ident", ["2", "1-2", "1-1-2"])
async def test_id_must_contain_the_section(monkeypatch, ident):
    seen = serve(monkeypatch)
    with pytest.raises(BadRequest):
        await mt.get_legislation_provision(ident, "1-1-101")
    assert not seen


async def test_toc_bad_id_makes_no_request(monkeypatch):
    seen = serve(monkeypatch)
    for bad in ("titles", "1-1-1-1", "", "x"):
        with pytest.raises(BadRequest):
            await mt.get_legislation_toc(bad)
    assert not seen


@pytest.mark.parametrize("label", ["Section 1-1-101", "§ 1-1-101", "1-1-101 MCA"])
async def test_label_forms(monkeypatch, label):
    serve(monkeypatch)
    assert (await mt.get_legislation_provision("1", label)).provision == "1-1-101"
