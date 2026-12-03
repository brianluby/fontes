"""US state citations: parsing, and only exact section numbers count as a match (no network)."""
import pytest

from world_legal_mcp import lexifina, server, us_cite as C
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.jurisdictions import us_states as U


@pytest.mark.parametrize("cite,want", [
    ("Cal. Bus. & Prof. Code § 16600", ("california", ["business", "professions"], [], "16600")),
    ("Cal. Penal Code § 187(a)", ("california", ["penal"], [], "187")),
    ("N. Y. Penal Law § 125.25", ("new-york", ["penal"], [], "125.25")),
    ("720 ILCS 5/9-1", ("illinois", [], ["720", "5"], "9-1")),
    ("M.G.L. c. 265, § 1", ("massachusetts", [], ["265"], "1")),
    ("RCW 9A.32.030", ("washington", [], [], "9A.32.030")),
    ("Fla. Stat. § 776.012", ("florida", [], [], "776.012")),
    ("Art. 1 GG", None), ("42 U.S.C. § 1983", None), ("murder", None),
])
def test_parse(cite, want):
    assert C.parse(cite) == want


@pytest.mark.parametrize("heading,number,ok", [
    ("§ 18.2-32. First and second degree murder", "18.2-32", True),
    ("§ 18.2-32.1. Murder of a pregnant woman", "18.2-32", False),
    ("§ 16-5-19. Definitions.", "16-5-1", False),
    ("Sec. 5-9.1. Cancellation of registration", "9-1", False),
    ("N.J.S. 2C:11-3a. Adoption of rules", "2C:11-3", False),
    ("§21-701.7. Murder in the first degree.", "701.7", True),
    ("Section 1: Murder defined", "1", True),
])
def test_has_number(heading, number, ok):
    assert C.has_number(heading, number) is ok


async def test_near_miss_is_not_a_match(monkeypatch):
    async def call(tool, **a):
        return {"structuredContent": {"results": [
            {"path": "united-states/virginia/acts/title-18-2/018-002-032-1.md", "heading": "§ 18.2-32.1. Murder of"}]}}
    monkeypatch.setattr(lexifina, "call", call)
    assert await C.rows("virginia", [], [], "18.2-32") == []


async def test_statutes_need_a_state_and_a_state_id():
    j = U.UnitedStatesStates()
    with pytest.raises(BadRequest):
        await j.search_legislation("murder", limit=5, page=1, filters={})
    for bad in ("germany/bund/acts/grundgesetz", "united-states/federal/usc/title-42", "united-states/texas/acts/../x"):
        with pytest.raises(BadRequest):
            await j.get_legislation_toc(bad)


async def test_statutes_work_without_a_courtlistener_token(monkeypatch):
    monkeypatch.delenv(U.ENV, raising=False)
    j = U.UnitedStatesStates()
    assert j.supports("search_legislation")
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    # the record part is off; live state modules stay on, and record ids are refused
    with pytest.raises(BadRequest):
        U._act("united-states/texas/acts/penal-code")


async def test_missing_file_answered_as_success_is_not_a_hit(monkeypatch):
    async def call(tool, **a):
        return {"content": [], "structuredContent": {"text": None, "why": "not in this record at any date"}
                if tool == "read_law" else {"results": []}}
    monkeypatch.setattr(lexifina, "call", call)
    assert await C.rows("minnesota", [], [], "609.999") == []
    with pytest.raises(NotFound):
        await U.UnitedStatesStates().get_legislation_provision("united-states/virginia/acts/title-18-2", "18.2-32")


@pytest.mark.parametrize("cite,path,heading", [
    ("Cal. Civ. Code § 425.16", "united-states/california/statutes/ccp/425.16.md", "California Code of Civil Procedure § 425.16"),
    ("Cal. Ins. Code § 1256", "united-states/california/statutes/uic/1256.md", "California Unemployment Insurance Code § 1256"),
    ("N.Y. Gen. Bus. Law § 1104-a", "united-states/new-york/acts/business-corporation-law/sec-1104-a.md", ""),
    ("Tex. Gov't Code § 51.015", "united-states/texas/acts/local-government-code/sec-0051-015.md", "Sec. 51.015. X"),
    ("5 Del. C. § 636", "united-states/delaware/acts/title-11-chapter-005/sec-0636.md", "§ 636. Murder"),
])
async def test_another_code_or_title_with_that_number_is_not_the_answer(monkeypatch, cite, path, heading):
    async def call(tool, **a):
        return {"structuredContent": {"results": [{"path": path, "heading": heading}]}}
    monkeypatch.setattr(lexifina, "call", call)
    assert await C.rows(*C.parse(cite)) == []


async def test_foreign_citation_still_reaches_the_general_lookup(monkeypatch):
    async def call(tool, **a):
        hit = a.get("jurisdiction") is None
        return {"content": [], "structuredContent": {"results": [
            {"path": "united-kingdom/legislation/acts/x/1.md", "heading": "s 1"}] if hit else []}}
    monkeypatch.setattr(lexifina, "call", call)
    assert await server._lexifina_path("MCA 2005 s 1", None) == "united-kingdom/legislation/acts/x/1.md"


# A trailing number alone is not a citation (E)
@pytest.mark.parametrize("q", ["negligence 2024", "statute of limitations 6", "section 5", "contract 12", "tort law 2024"])
@pytest.mark.parametrize("slug", ["", "florida", "texas"])
def test_words_and_a_number_are_not_a_citation(q, slug):
    assert C.parse(q, slug) is None


@pytest.mark.parametrize("q,slug,want", [
    ("Fla. Stat. 95.11", "florida", "95.11"), ("Fla. Stat. 95.11", "", "95.11"),
    ("N.Y. Penal Law 125.25", "new-york", "125.25"), ("N.Y. Penal Law 125.25", "", "125.25"),
    ("Penal Code 19.02", "texas", "19.02"), ("Tex. Penal Code 19.02", "", "19.02"),
    ("§ 95.11", "florida", "95.11"), ("Florida Statutes 95.11(3)(a)", "florida", "95.11"),
    ("Civil Code 1950", "california", "1950"), ("Cal. Civ. Code § 1950", "", "1950"),
])
def test_recognisable_citations_still_parse(q, slug, want):
    got = C.parse(q, slug)
    assert got and got[3] == want


# Misses by number from the benchmark (B): the Maryland code name's short words were not expanded
@pytest.mark.parametrize("cite,slug,number", [
    ("Idaho Code § 28-2-201", "idaho", "28-2-201"), ("Iowa Code § 562A.12", "iowa", "562A.12"),
    ("N.H. Rev. Stat. Ann. § 540-A:6", "new-hampshire", "540-A:6")])
def test_benchmark_misses_that_parse_fine(cite, slug, number):
    assert C.parse(cite) == (slug, [], [], number)


def test_maryland_courts_and_judicial_proceedings_words():
    assert C.parse("Md. Code, Cts. & Jud. Proc. § 5-101") == ("maryland", ["courts", "judicial", "procedure"], [], "5-101")


async def test_maryland_cjp_row_is_found_by_its_code_name(monkeypatch):
    async def call(tool, **a):
        return {"structuredContent": {"results": [
            {"path": "united-states/maryland/acts/courts-and-judicial-proceedings/sec-5-101.md", "heading": "§5-101"}]}}
    monkeypatch.setattr(lexifina, "call", call)
    got = await C.rows(*C.parse("Md. Code, Cts. & Jud. Proc. § 5-101"))
    assert [r["path"].rsplit("/", 1)[-1] for r in got] == ["sec-5-101.md"]


# With a state given, a bare section number is a citation (R1b-3); a lone small integer or a word and a number is not
@pytest.mark.parametrize("q,slug,number", [
    ("95.11", "florida", "95.11"), ("§ 95.11", "florida", "95.11"), ("28-3-109", "tennessee", "28-3-109"),
    ("§28-3-109", "tennessee", "28-3-109"), ("18.2-32", "virginia", "18.2-32"), ("§ 18.2-32", "virginia", "18.2-32"),
    ("Section 95.11", "florida", "95.11"), ("section 95.11", "florida", "95.11"),
    ("section 28-3-109", "tennessee", "28-3-109"), ("section 540-A:6", "new-hampshire", "540-A:6"),
])
def test_section_number_alone_is_a_citation_with_a_state(q, slug, number):
    got = C.parse(q, slug)
    assert got and got[0] == slug and got[3] == number and got[1] == []


@pytest.mark.parametrize("q", ["95.11", "28-3-109", "Section 95.11", "section 95.11"])
def test_section_number_alone_needs_a_state(q):
    assert C.parse(q) is None


@pytest.mark.parametrize("q", ["section 5", "Section 5", "5", "2024", "negligence 2024", "tort law 2024",
                               "statute of limitations 6", "contract 12", "limitation 95.11", "Highway Law 5"])
def test_lone_integer_or_words_with_number_stay_a_word_search(q):
    assert C.parse(q, "florida") is None and C.parse(q, "new-york") is None


def test_highway_law_5_needs_the_full_form():
    # Not told apart from "tort law 2024" without a list of code names: leave it a word search.
    assert C.parse("Highway Law 5", "new-york") is None
    assert C.parse("Highway Law § 5", "new-york") == ("new-york", ["highway"], [], "5")


@pytest.mark.parametrize("q,slug", [
    ("RSA 540-A:6", "new-hampshire"), ("RSA 540-A:6", ""), ("N.H. RSA 540-A:6", "new-hampshire"),
    ("MCLA 750.316", "michigan"), ("MCLA 750.316", ""), ("V.A.M.S. 565.020", "missouri"), ("V.A.M.S. 565.020", ""),
    ("R.C. 2903.02", "ohio"), ("R.C. 2903.02", ""), ("F.S. 95.11", "florida"), ("F.S. 95.11", ""),
])
def test_short_forms_of_the_codes(q, slug):
    got = C.parse(q, slug)
    assert got and got[0] == (slug or got[0]) and got[1] == []
    assert got[0] == {"RSA": "new-hampshire", "MCL": "michigan", "V.A": "missouri", "R.C": "ohio", "F.S": "florida"}[
        next(k for k in ("RSA", "MCL", "V.A", "R.C", "F.S") if k in q)]


# Vermont: the record's files are title-<n>/sec-<4 digit number><letter>.md (probed 2026-12-01); a hit is only
# counted when the returned text's own heading carries the number asked for.
def _vt_record(files: dict, seen: list):
    """files: path -> first line of its text; a path not in it is answered as a success without text."""
    async def call(tool, **a):
        seen.append((tool, a))
        if tool == "read_law":
            line = files.get(a["path"])
            return {"content": [], "structuredContent": {"text": f"# {line}\nbody" if line else None}}
        return {"structuredContent": {"results": []}}
    return call


@pytest.mark.parametrize("cite,path,line", [
    ("9 V.S.A. § 2453", "united-states/vermont/acts/title-9/sec-2453.md", "§ 2453. Practices prohibited; antitrust"),
    ("12 V.S.A. § 1", "united-states/vermont/acts/title-12/sec-0001.md", "§ 1. Rules of pleading"),
    ("9 V.S.A. § 41a", "united-states/vermont/acts/title-9/sec-0041a.md", "§ 41a. Legal rates"),
    ("9A V.S.A. § 2", "united-states/vermont/acts/title-9a/sec-0002.md", "§ 2. Something"),
    ("13 V.S.A. § 1201", "united-states/vermont/acts/crimes/sec-1201.md", "§ 1201. Burglary"),
    ("11A V.S.A. § 3", "united-states/vermont/acts/corporations/sec-0003.md", "§ 3. Something"),
])
async def test_vermont_citation_reads_its_file_directly(monkeypatch, cite, path, line):
    seen = []
    monkeypatch.setattr(lexifina, "call", _vt_record({path: line}, seen))
    assert await C.rows(*C.parse(cite)) == [{"path": path, "heading": line}]
    assert seen[0][0] == "read_law" and seen[0][1]["path"] == path


async def test_vermont_section_ids_through_a_title_id(monkeypatch):
    seen = []
    path = "united-states/vermont/acts/title-9/sec-2453.md"
    monkeypatch.setattr(lexifina, "call", _vt_record({path: "§ 2453. Practices prohibited"}, seen))
    assert [r["path"] for r in await C.rows("vermont", [], [], "2453", "united-states/vermont/acts/title-9")] == [path]
    assert await C.rows("vermont", [], [], "2453", "united-states/vermont/acts/constitution") == []


async def test_vermont_absent_section_and_title_without_folder_are_nothing(monkeypatch):
    seen = []
    monkeypatch.setattr(lexifina, "call", _vt_record({}, seen))
    assert await C.rows(*C.parse("9 V.S.A. § 99999")) == []
    assert await C.rows(*C.parse("34 V.S.A. § 1")) == []
    with pytest.raises(NotFound):
        await U.UnitedStatesStates().get_legislation_provision("united-states/vermont/acts/title-9", "99999")


async def test_vermont_file_with_another_sections_text_is_not_a_hit(monkeypatch):
    seen = []
    monkeypatch.setattr(lexifina, "call", _vt_record(
        {"united-states/vermont/acts/title-9/sec-2453.md": "§ 2453a. Neighbour"}, seen))
    assert await C.rows(*C.parse("9 V.S.A. § 2453")) == []


async def test_vermont_hyphenated_number_is_mapped_or_nothing(monkeypatch):
    seen = []
    monkeypatch.setattr(lexifina, "call", _vt_record(
        {"united-states/vermont/acts/title-9a/sec-0001.md": "§ 1-101. Short title"}, seen))
    got = await C.rows(*C.parse("9A V.S.A. § 1-101"))
    assert got == [] or [r["path"] for r in got] == ["united-states/vermont/acts/title-9a/sec-0001.md"]


async def test_vermont_citation_without_a_title_is_not_guessed(monkeypatch):
    seen = []
    monkeypatch.setattr(lexifina, "call", _vt_record({"united-states/vermont/acts/title-9/sec-2453.md": "§ 2453. X"}, seen))
    assert await C.rows("vermont", [], [], "2453") == []
    assert not any(t == "read_law" for t, _ in seen)


async def test_vermont_provision_by_title_id_keeps_lexifina_as_source(monkeypatch):
    path = "united-states/vermont/acts/title-9/sec-2453.md"

    async def call(tool, **a):
        text = "# § 2453. Practices prohibited; antitrust and consumer protection\n(a) Unfair methods." if a.get("path") == path else None
        return {"content": [{"type": "text", "text": text or ""}], "structuredContent": {"text": text, "title": "Vermont Title 9, § 2453", "act": "Title 9"}}
    monkeypatch.setattr(lexifina, "call", call)
    p = await U.UnitedStatesStates().get_legislation_provision("united-states/vermont/acts/title-9", "2453")
    assert p.provision == "sec-2453" and p.url == lexifina.REPO     # no official_url in the record: Lexifina is the source url


async def test_vermont_provision_points_to_the_legislatures_page_when_the_record_names_it(monkeypatch):
    path = "united-states/vermont/acts/title-9/sec-2453.md"
    official = "https://legislature.vermont.gov/statutes/title/09"

    async def call(tool, **a):
        text = "# § 2453. Practices prohibited; antitrust and consumer protection\n(a) Unfair methods." if a.get("path") == path else None
        return {"content": [{"type": "text", "text": text or ""}], "structuredContent": {
            "text": text, "title": "Vermont Title 9, § 2453", "act": "Title 9", "cite": {"official_url": official}}}
    monkeypatch.setattr(lexifina, "call", call)
    p = await U.UnitedStatesStates().get_legislation_provision("united-states/vermont/acts/title-9", "2453")
    assert p.provision == "sec-2453" and p.url == official


def test_vermont_is_no_longer_listed_as_without_citation():
    assert "vermont" not in C.NO_CITATION and "maine" not in C.NO_CITATION


@pytest.mark.parametrize("cite,lead,section", [
    ("17-A MRSA 201", ["17-A"], "201"), ("17-A M.R.S.A. § 201", ["17-A"], "201"),
    ("17-A M.R.S. § 201", ["17-A"], "201"), ("17-A M.R.S. 201", ["17-A"], "201"),
    ("17 MRSA 3151", ["17"], "3151"), ("1 M.R.S.A. § 302", ["1"], "302"),
    ("17-A M.R.S.A. section 201", ["17-A"], "201"), ("5-B M.R.S.A. § 207-A", ["5-B"], "207-A"),
    ("17-A M.R.S.A. § 1711-C", ["17-A"], "1711-C"),
    ("Me. Rev. Stat. tit. 17-A, 201", ["17-A"], "201"), ("Maine 17-A 207-A", ["17-A"], "207-A"),
])
def test_maine_citations_parse_to_the_live_shape(cite, lead, section):
    assert C.parse(cite, "maine") == ("maine", [], lead, section)
    assert C.parse(cite) == ("maine", [], lead, section)


def test_maine_forms_do_not_leak_to_other_states():
    assert C.parse("17-A 201") is None and C.parse("17-A 201", "maine") is None
    assert C.parse("17-A MRSA 201", "massachusetts") is None
    assert C.parse("18 Pa.C.S. 2502") == ("pennsylvania", [], ["18"], "2502")
    assert C.parse("720 ILCS 5/9-1") == ("illinois", [], ["720", "5"], "9-1")
    assert C.parse("Miss. Code 97-3-19") == ("mississippi", [], [], "97-3-19")
    assert C.parse("M.G.L. c. 265, § 1") == ("massachusetts", [], ["265"], "1")


async def test_maine_mrsa_citation_reaches_the_live_module(monkeypatch):
    from world_legal_mcp import _http, us_law
    from world_legal_mcp.models import Provision

    def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    seen = []

    async def prov(id, provision):
        seen.append((id, provision))
        return Provision(law_id=id, law_title=f"maine {id}", provision=provision, text="x", url="https://example.gov/p")
    monkeypatch.setattr(us_law.LAW["maine"], "get_legislation_provision", prov)
    r = await U.UnitedStatesStates().search_legislation("17-A MRSA 201", limit=5, page=1, filters={"state": "ME"})
    assert seen == [("17-A", "201")] and r.items


def test_rigl_alias_routes_to_rhode_island_and_it_is_not_listed_as_without_citation():
    assert C.parse("RIGL 11-23-1") == ("rhode-island", [], [], "11-23-1")
    assert C.parse("R.I. Gen. Laws § 11-23-1") == ("rhode-island", [], [], "11-23-1")
    assert "rhode-island" not in C.NO_CITATION


@pytest.mark.parametrize("cite, words, lead, section", [
    ("M.G.L. c. 266, § 30", [], ["266"], "30"), ("G.L. c. 266, § 30", ["gl"], ["266"], "30"),
    ("Mass. Gen. Laws ch. 93A, § 2", [], ["93A"], "2"), ("M.G.L.A. c. 90, § 24L", ["mgla"], ["90"], "24L"),
    ("Massachusetts General Laws chapter 266 section 30", [], ["266"], "30")])
def test_massachusetts_citations_parse_to_the_live_shape(cite, words, lead, section):
    assert C.parse(cite, "massachusetts") == ("massachusetts", words, lead, section)


def test_massachusetts_chapter_is_not_a_second_section_but_two_sections_are():
    assert C.several("M.G.L. c. 266, § 30", True) is None and C.several("G.L. c. 90, § 24L", True) is None
    assert C.several("M.G.L. c. 266, §§ 30 and 31", True) == ("M.G.L. c. 266, §§ 30", "30", ["31"])

