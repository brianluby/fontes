"""Offline tests for us_law/florida.py. The pages below are small invented stand-ins that copy the
structure of Online Sunshine's pages (class names, the em space after a number, the 200 answer for a
missing section); none of the text is statute text."""
import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import florida as fl

WRAP = ('<html><body><h2>The 2026 Florida Statutes</h2><div id="statutes"><font>{}</font></div>'
        '</body></html>')

SECTION = WRAP.format(
    '<html><body><div class="Section"><sup><a href="#1">1</a></sup>'
    '<span class="SectionNumber">768.81&#x2003;</span>'
    '<span class="Catchline"><span class="CatchlineText">Example heading.</span>'
    '<span class="EmDash">&#x2014;</span></span><span class="SectionBody">'
    '<div class="Subsection"><span class="Number">(1)&#x2003;</span>'
    '<span class="Text">FIRST.<span class="EmDash">&#x2014;</span>First sample sentence.</span>'
    '<div class="Paragraph"><span class="Number">(a)&#x2003;</span><span class="Text">Sample item.</span></div></div>'
    '<div class="Subsection"><span class="Number">(2)&#x2003;</span><span class="Text">Second sample.</span></div>'
    '</span><div class="History"><span class="HistoryTitle">History.</span><span class="EmDash">&#x2014;</span>'
    '<span class="HistoryText">s. 1, ch. 00-000.</span></div>'
    '<div class="Note"><span class="NoteTitle">Note.</span><span class="EmDash">&#x2014;</span>'
    '<p class="Indent">A.&#x2003;Sample note.</p></div></div></body></html>')

MISSING = WRAP.format("Select Year: The Florida Statutes The 2026 Florida Statutes "
                      "The statute you have selected cannot be found.")

CHAPTER = WRAP.format(
    '<div class="Chapter"><div class="ChapterTitle"><div class="ChapterNumber">CHAPTER 768</div>'
    '<div class="ChapterName">SAMPLE</div></div>'
    '<div class="PartIndex"><div class="IndexItem"><div class="PartNumber">PART I</div></div></div>'
    '<div class="Part"><div class="PartTitle"><div class="PartNumber">PART I</div>'
    '<span class="PartTitle">FIRST PART</span></div>'
    '<div class="Section"><span class="SectionNumber">768.041&#x2003;</span><span class="Catchline">'
    '<span class="CatchlineText">One.</span><span class="EmDash">&#x2014;</span></span>'
    '<span class="SectionBody"><span class="Text">Body one.</span></span></div>'
    '<div class="Section"><span class="SectionNumber">768.0415&#x2003;</span><span class="Catchline">'
    '<span class="CatchlineText">Two.</span><span class="EmDash">&#x2014;</span></span>'
    '<span class="SectionBody"><span class="Text">Body two.</span></span></div></div>'
    '<div class="Part"><div class="PartTitle"><div class="PartNumber">PART II</div>'
    '<span class="PartTitle">SECOND PART</span></div>'
    '<div class="Section"><span class="SectionNumber">768.71&#x2003;</span><span class="Catchline">'
    '<span class="CatchlineText">Three.</span><span class="EmDash">&#x2014;</span></span>'
    '<span class="SectionBody"><span class="Text">Body three.</span></span></div></div></div>')

SEARCH = ('<html><body><b>Search Results for: "x"<br>(84 returns)</b> - 10 returns per page<table>'
          '<tr valign="top"><td>1. <b><a href="index.cfm?mode=View%20Statutes&SubMenu=1&App_mode=Display_Statute'
          '&Search_String=x&URL=0700-0799/0768/Sections/0768.81.html"><b> 768.81 f.s.</b></a></b></td>'
          '<td><b>Abstract:</b> F.S. 768.81 1 768.81 Example heading.—(1) Sample words here<br></td></tr>'
          '<tr valign="top"><td>2. <b><a href="index.cfm?mode=View%20Statutes&SubMenu=1&App_mode=Display_Statute'
          '&Search_String=x&URL=0000-0099/0020/Sections/0020.055.html"><b> 20.055 f.s.</b></a></b></td>'
          '<td><b>Abstract:</b> F.S. 20.055 20.055 Cut off at the ed</td></tr></table></body></html>')


def serve(monkeypatch, pages, status=200):
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        body = pages(url) if callable(pages) else pages
        return httpx.Response(status, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert fl.HOST == "www.leg.state.fl.us" and fl.MIN_INTERVAL[fl.HOST] >= 1
    assert fl.SOURCE.official and fl.SOURCE.auth == "none" and fl.SOURCE.terms_url.startswith("https://")


async def test_provision(monkeypatch):
    seen = serve(monkeypatch, SECTION)
    p = await fl.get_legislation_provision("768", "s. 768.81")
    assert seen == ["https://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute"
                    "&URL=0700-0799/0768/Sections/0768.81.html"]
    assert p.provision == "768.81" and p.law_id == "768" and p.url == seen[0]
    assert p.text.startswith("**768.81 Example heading.—**")
    assert "(1) FIRST.—First sample sentence." in p.text and "(a) Sample item." in p.text
    assert "History.—s. 1, ch. 00-000." in p.text and "A. Sample note." in p.text
    assert "2026" in p.note


@pytest.mark.parametrize("ident, label, url_part", [
    ("20", "20.055", "0000-0099/0020/Sections/0020.055.html"),
    ("1", "Section 1.01", "0000-0099/0001/Sections/0001.01.html"),
    ("1002", "1002.01", "1000-1099/1002/Sections/1002.01.html"),
    ("627", "0627.4133 F.S.", "0600-0699/0627/Sections/0627.4133.html"),
])
async def test_urls(monkeypatch, ident, label, url_part):
    seen = serve(monkeypatch, MISSING)
    with pytest.raises(NotFound):
        await fl.get_legislation_provision(ident, label)
    assert seen[0].endswith("URL=" + url_part)


async def test_missing_section_is_not_found(monkeypatch):
    serve(monkeypatch, MISSING)
    with pytest.raises(NotFound):
        await fl.get_legislation_provision("768", "768.9999")


async def test_wrong_section_never_returned(monkeypatch):
    serve(monkeypatch, SECTION)   # the page shows 768.81 whatever is asked
    with pytest.raises(SourceError):
        await fl.get_legislation_provision("768", "768.82")


async def test_unknown_layout_is_an_error_not_not_found(monkeypatch):
    serve(monkeypatch, WRAP.format("something else"))
    with pytest.raises(SourceError):
        await fl.get_legislation_provision("768", "768.81")


@pytest.mark.parametrize("ident, label", [
    ("abc", "768.81"), ("", "768.81"), ("768/../x", "768.81"), ("0", "768.81"), ("768", "768"),
    ("768", "768.81/../x"), ("768", "768.8"), ("768", "x768.81"), ("768", "769.81"), ("768", ""),
])
async def test_bad_input_makes_no_request(monkeypatch, ident, label):
    seen = serve(monkeypatch, SECTION)
    with pytest.raises(BadRequest):
        await fl.get_legislation_provision(ident, label)
    assert not seen


async def test_source_failure_is_reported(monkeypatch):
    serve(monkeypatch, "boom", status=500)
    with pytest.raises(SourceError) as e:
        await fl.get_legislation_provision("768", "768.81")
    assert e.value.status == 500


async def test_network_failure_is_reported(monkeypatch):
    async def fake(url, **kw):
        raise httpx.ConnectTimeout("t")
    monkeypatch.setattr(_http, "get", fake)
    with pytest.raises(SourceError):
        await fl.get_legislation_toc("768")


async def test_toc_with_parts(monkeypatch):
    seen = serve(monkeypatch, CHAPTER)
    t = await fl.get_legislation_toc("768")
    assert seen == ["https://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute"
                    "&URL=0700-0799/0768/0768.html"]
    assert t.title == "Florida Statutes, CHAPTER 768 SAMPLE"
    assert [(e.level, e.provision) for e in t.entries] == [
        (0, ""), (1, "768.041"), (1, "768.0415"), (0, ""), (1, "768.71")]
    assert t.entries[1].title == "768.041 One.—" or t.entries[1].title.startswith("768.041 One.")


async def test_toc_rejects_a_chapter_holding_other_sections(monkeypatch):
    serve(monkeypatch, CHAPTER)
    with pytest.raises(SourceError):
        await fl.get_legislation_toc("769")


async def test_chapter_missing(monkeypatch):
    serve(monkeypatch, MISSING)
    with pytest.raises(NotFound):
        await fl.get_legislation_toc("999")


async def test_text(monkeypatch):
    serve(monkeypatch, CHAPTER)
    t = await fl.get_legislation_text("768")
    assert "## PART I" in t.text and "Body three." in t.text and t.metadata["sections"] == "3"
    assert t.text.index("Body one.") < t.text.index("Body three.")


async def test_search(monkeypatch):
    seen = serve(monkeypatch, SEARCH)
    r = await fl.search_legislation("comparative fault", limit=10, page=3)
    assert "Search_String=comparative+fault" in seen[0] and "Start=21" in seen[0]
    assert r.total == 84 and [h.number for h in r.items] == ["768.81", "20.055"]
    assert [h.id for h in r.items] == ["768", "20"]
    assert r.items[0].title == "768.81 Example heading"
    assert r.items[1].title == "20.055"          # abstract cut off: no catchline is guessed
    assert r.items[1].url.endswith("0000-0099/0020/Sections/0020.055.html")


async def test_search_input(monkeypatch):
    seen = serve(monkeypatch, SEARCH)
    for q, f in (("", None), ("x" * 101, None), ("x", {"year": "2020"})):
        with pytest.raises(BadRequest):
            await fl.search_legislation(q, filters=f)
    assert not seen


async def test_search_unknown_layout(monkeypatch):
    serve(monkeypatch, WRAP.format("nothing"))
    with pytest.raises(SourceError):
        await fl.search_legislation("x")


def test_fullwidth_digits_are_refused_without_a_request():
    from world_legal_mcp.us_law import florida as F
    with pytest.raises(BadRequest):
        F._chapter("７６８")
    with pytest.raises(BadRequest):
        F._section("768.８１")


@pytest.mark.parametrize("label", ["Fla. Stat. 768.81", "Fla Stat 768.81",
                                   "F.S. 768.81", "Florida Statutes 768.81", "s. 768.81", "768.81", "§ 768.81"])
async def test_provision_accepts_the_citation_forms_the_search_accepts(monkeypatch, label):
    seen = serve(monkeypatch, SECTION)
    p = await fl.get_legislation_provision("768", label)
    assert p.provision == "768.81" and seen[0].endswith("Sections/0768.81.html")


async def test_trailing_subsection_reads_the_whole_section_and_says_so(monkeypatch):
    serve(monkeypatch, SECTION)
    p = await fl.get_legislation_provision("768", "Fla. Stat. 768.81(1)(a)")
    assert p.provision == "768.81" and "(1) FIRST." in p.text
    assert "subsection (1)(a) of section 768.81" in p.note and "whole section" in p.note


@pytest.mark.parametrize("label", ["768.81(", "768.81()", "768.81(1)x", "768.8(1)", "(1)", "Fla. Stat. 768", "768.81/../x(1)"])
async def test_malformed_subsection_or_section_is_refused_without_a_request(monkeypatch, label):
    seen = serve(monkeypatch, SECTION)
    with pytest.raises(BadRequest):
        await fl.get_legislation_provision("768", label)
    assert not seen


# Online Sunshine's abstract shows the number twice ("F.S. 120.536 120.536 Rulemaking..."), a footnote digit may sit between
def _hit_page(*abstracts, header="(84 returns)"):
    rows = "".join(
        f'<tr valign="top"><td>{i}. <b><a href="index.cfm?mode=View%20Statutes&SubMenu=1&App_mode=Display_Statute'
        f'&Search_String=x&URL={d}/{c:04d}/Sections/{c:04d}.{f}.html"><b> {c}.{f} f.s.</b></a></b></td>'
        f'<td><b>Abstract:</b> {a}<br></td></tr>' for i, (d, c, f, a) in enumerate(abstracts, 1))
    return f'<html><body><b>Search Results for: "x"<br>{header}</b> - 10 returns per page<table>{rows}</table></body></html>'


@pytest.mark.parametrize("d, ch, frac, abstract, catch, snippet", [
    ("0100-0199", 120, "536", "F.S. 120.536 120.536 Rulemaking authority; repeal; challenge.—(1) A grant of rulemaking",
     "Rulemaking authority; repeal; challenge", "Rulemaking authority; repeal; challenge.—(1) A grant of rulemaking"),
    ("0000-0099", 1, "01", "F.S. 1.01 1.01 Definitions.—In construing these statutes",
     "Definitions", "Definitions.—In construing these statutes"),
    ("0000-0099", 95, "11", "F.S. 95.11 1 95.11 Limitations other than for the recovery of real property.—Actions",
     "Limitations other than for the recovery of real property", "Limitations other than for the recovery of real property.—Actions"),
    ("0600-0699", 627, "4133", "F.S. 627.4133 627.4133 Notice of cancellation.—(1)", "Notice of cancellation",
     "Notice of cancellation.—(1)"),
    ("0000-0099", 20, "055", "F.S. 20.055 20.055 Cut off at the ed", "", "Cut off at the ed"),
    ("0000-0099", 20, "055", "F.S. 20.055 20.055", "", ""),
])
async def test_search_snippet_keeps_the_heading_words_and_the_number_once(monkeypatch, d, ch, frac, abstract, catch, snippet):
    serve(monkeypatch, _hit_page((d, ch, frac, abstract)))
    h = (await fl.search_legislation("x", limit=10)).items[0]
    assert h.number == f"{ch}.{frac}" and h.snippet == snippet
    assert h.title == (f"{ch}.{frac} {catch}".strip())


def test_the_head_is_stripped_only_from_the_front():
    assert fl._strip_abstract_head("F.S. 5.1 5.1 Sections 5.1 and 5.12 apply", "5.1") == "Sections 5.1 and 5.12 apply"
    assert fl._strip_abstract_head("F.S. 5.1 5.12 Other", "5.1") == "5.12 Other"      # another number is not stripped


async def test_total_of_1000_is_reported_as_the_site_limit_not_a_precise_count(monkeypatch):
    serve(monkeypatch, _hit_page(("0000-0099", 95, "11", "F.S. 95.11 95.11 A.—x"), header="(1000 returns)"))
    r = await fl.search_legislation("repealed by s.", limit=10)
    assert r.total == 1000 and "lists no more than 1000" in r.note and "may be larger" in r.note and "not verified" in r.note
    serve(monkeypatch, _hit_page(("0000-0099", 95, "11", "F.S. 95.11 95.11 A.—x"), header="(999 returns)"))
    assert "may be larger" not in (await fl.search_legislation("x", limit=10)).note


@pytest.mark.parametrize("label", ["768", "Fla. Stat. 768", "F.S. 768", "s. 768"])
async def test_a_chapter_as_provision_says_what_to_use(monkeypatch, label):
    seen = serve(monkeypatch, SECTION)
    with pytest.raises(BadRequest) as e:
        await fl.get_legislation_provision("768", label)
    assert "chapter" in str(e.value) and "get_legislation_toc" in str(e.value) and not seen


@pytest.mark.parametrize("label,shown,ok", [("768", "768", True), ("0768", "768", True), ("2000", "2000", False), ("0", "0", False)])
def test_chapter_only_provision_message_strips_zeros_and_checks_range(label, shown, ok):
    with pytest.raises(BadRequest) as e:
        fl._section(label)
    m = str(e.value)
    assert f"'{shown}' is a chapter" in m and (f"such as {shown}.81" in m) is ok and ("out of range" in m) is not ok
