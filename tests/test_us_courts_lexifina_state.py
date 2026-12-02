"""Older US state court decisions from Lexifina's record: offline, with tiny fixtures shaped like the
answers read on 2026-12-01 (Illinois). No network."""
import re

import pytest

from world_legal_mcp import _http, lexifina
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_courts import lexifina_state as lx

SC = "united-states/illinois/caselaw/decisions/illinois-supreme-court"
P1 = f"{SC}/2007/226-Ill-2d-515.md"
P2 = f"{SC}/1895/157-Ill-9.md"
LISTING = {"structuredContent": {"corpora": [
    {"path": "united-states/illinois/acts", "name": "United States (Illinois)", "last_change_in_record": "2026-11-12"},
    {"path": "united-states/illinois/caselaw", "name": "Case law: United States, the Illinois Supreme Court",
     "record_starts": "1819-12-01", "last_change_in_record": "2019-07-29", "record_to": "2026-11-08",
     "complete_to": "2026-11-09", "provision_files": 51638}]}}
SEARCH = {"structuredContent": {
    "provision_count": 58, "matched_by": "index",
    "results": [{"path": P1, "line": 24, "text": "a claim for negligence based on res ipsa loquitur <b>"},
                {"path": P1, "line": 41, "text": "again"},
                {"path": P2, "line": 3, "text": "older"}],
    "matches": [{"path": P1, "title": "Heastie v. Roberts", "official_url": "https://static.case.law/x.json"}]}}
FRONT = ('---\ncourt: "Illinois Supreme Court"\ndocket: "102428"\ndecided: "2007-11-01"\n'
         'citations: ["226 Ill. 2d 515"]\nreporter: "ill-2d"\nsource_url: "https://static.case.law/x.json"\n---\n\n')
READ = {"structuredContent": {
    "text": FRONT + "OPINION TEXT", "last_change": {"in_force": "2007-11-01"},
    "cite": {"pincite": "Heastie v. Roberts, Case law: United States, the Illinois Supreme Court, as in force on 2026-12-01"},
    "text_part": {"chars": 12, "offset": 0, "next_offset": None}}}


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.delenv("WLM_LEXIFINA", raising=False)


def _fake(monkeypatch, search=SEARCH, read=READ, listing=LISTING):
    sent = []

    async def call(tool, **args):
        sent.append((tool, args))
        return {"search_law": search, "read_law": read, "list_jurisdictions": listing}[tool]

    monkeypatch.setattr(lexifina, "call", call)
    return sent


async def test_search_ids_titles_and_end_date(monkeypatch):
    sent = _fake(monkeypatch)
    r = await lx.search_caselaw("res ipsa loquitur", limit=10, page=2, filters={"state": "Illinois"})
    assert [h.id for h in r.items] == ["lexifina-court/illinois/illinois-supreme-court/2007/226-Ill-2d-515",
                                       "lexifina-court/illinois/illinois-supreme-court/1895/157-Ill-9"]
    assert r.items[0].title == "Heastie v. Roberts" and "file name" in r.items[1].title
    assert "&lt;b&gt;" in r.items[0].snippet and r.total == 58
    assert "2019-07-29" in r.note and "Lexifina" in r.note and "not the official publisher" in r.note
    assert "2026-11-08" not in r.note   # record_to is the day Lexifina last checked, not the end
    tool, args = sent[0]
    assert (tool, args["jurisdiction"], args["kind"], args["offset"]) == ("search_law", "united-states/illinois", "judgments", 10)
    assert sent[1][1]["jurisdiction"] == "united-states/illinois"   # the end date is read in the same call


async def test_court_filter_picks_the_sibling_corpus(monkeypatch):
    sent = _fake(monkeypatch)
    await lx.search_caselaw("x", filters={"state": "illinois", "court": "appellate"})
    assert sent[0][1]["jurisdiction"] == "united-states/illinois-appellate"


async def test_end_date_missing_is_said_not_guessed(monkeypatch):
    listing = {"structuredContent": {"corpora": [{"path": "united-states/illinois/caselaw", "name": "N",
                                                  "record_to": "2026-11-08", "complete_to": "2026-11-09"}]}}
    _fake(monkeypatch, listing=listing)
    r = await lx.search_caselaw("x", filters={"state": "illinois"})
    assert "NOT known" in r.note and "2026-11-0" not in r.note


async def test_partial_read_is_marked_incomplete(monkeypatch):
    s = {"structuredContent": {**SEARCH["structuredContent"], "case_law_read_in_part": ["x"]}}
    _fake(monkeypatch, search=s)
    r = await lx.search_caselaw("x", filters={"state": "illinois"})
    assert r.incomplete and "incomplete" in r.note


@pytest.mark.parametrize("filters", [None, {}, {"state": "IL"}, {"state": "guam"},
                                     {"state": "maine", "court": "appellate"}])
async def test_bad_filters(monkeypatch, filters):
    _fake(monkeypatch)
    with pytest.raises(BadRequest):
        await lx.search_caselaw("x", filters=filters)


async def test_empty_query_and_switch_off(monkeypatch):
    sent = _fake(monkeypatch)
    with pytest.raises(BadRequest):
        await lx.search_caselaw("  ", filters={"state": "illinois"})
    monkeypatch.setenv("WLM_LEXIFINA", "0")
    with pytest.raises(BadRequest):
        await lx.search_caselaw("x", filters={"state": "illinois"})
    with pytest.raises(BadRequest):
        await lx.get_decision("lexifina-court/illinois/illinois-supreme-court/2007/226-Ill-2d-515")
    assert sent == []


async def test_get_decision(monkeypatch):
    sent = _fake(monkeypatch)
    d = await lx.get_decision("lexifina-court/illinois/illinois-supreme-court/2007/226-Ill-2d-515")
    assert d.text == "OPINION TEXT" and d.title == "Heastie v. Roberts"
    assert (d.court, d.date, d.case_number) == ("Illinois Supreme Court", "2007-11-01", "102428")
    assert d.metadata["Citations"] == "226 Ill. 2d 515" and d.url == "https://static.case.law/x.json"
    assert "2019-07-29" in d.note and "not the official publisher" in d.note
    assert sent[0][1]["path"] == P1


async def test_get_decision_missing_is_not_found(monkeypatch):
    # Lexifina answers a missing path without an error: no text, no last change
    miss = {"structuredContent": {"text": None, "last_change": None, "summary": "is not in this record"}}
    sent = _fake(monkeypatch, read=miss)
    with pytest.raises(NotFound):
        await lx.get_decision("lexifina-court/illinois/illinois-supreme-court/2007/999-Ill-2d-999")
    assert [t for t, _ in sent] == ["read_law"]


@pytest.mark.parametrize("bad", [
    "2007/226-Ill-2d-515", "226-Ill-2d-515", "10348460", "us-court/illinois/2026 IL 132703",
    "lexifina-court/illinois/acts/x/2007/y", "lexifina-court/illinois", "lexifina-court/guam/a/2007/b",
    "lexifina-court/illinois/illinois-supreme-court/2007/..",
    "lexifina-court/illinois/illinois-supreme-court/2007/a..b",
    "lexifina-court/illinois/../2007/226", "lexifina-court/illinois/illinois-supreme-court/07/x"])
async def test_bad_ids_never_reach_lexifina(monkeypatch, bad):
    sent = _fake(monkeypatch)
    with pytest.raises(BadRequest):
        await lx.get_decision(bad)
    assert sent == []


def test_module_contract():
    assert lx.SOURCE.official is False and "Lexifina" in lx.SOURCE.warning
    assert "last_change_in_record" in lx.SOURCE.warning
    assert lx.MIN_INTERVAL == {lexifina.HOST: 1.0} and lx.PREFIX == "lexifina-court/"
    assert len(lx._CORPORA) == 51 and all("main" in c for c in lx._CORPORA.values())


@pytest.mark.parametrize("folder,label", [
    ("supreme-court-of-texas", "Supreme Court of Texas"),
    ("texas-court-of-criminal-appeals", "Texas Court of Criminal Appeals"),
    ("court-of-criminal-appeals-of-texas", "Court of Criminal Appeals of Texas"),
    ("appellate-division-supreme-court", "Appellate Division Supreme Court"),
    ("new-york-supreme-court-appellate-division", "New York Supreme Court Appellate Division"),
    ("illinois-appellate-court", "Illinois Appellate Court"),
    ("illinois-supreme-court", "Illinois Supreme Court"),
    ("us-court-of-appeals", "US Court of Appeals"),
    ("dc-court-of-appeals", "DC Court of Appeals")])
def test_court_name_from_folder(folder, label):
    assert lx.court_name(folder) == label


def test_unknown_folder_is_readable_and_not_invented():
    assert lx.court_name("zxq-borough-tribunal") == "Zxq Borough Tribunal"
    assert lx.court_name("of-the-thing") == "Of the Thing"
    # only the folder's own words come back: nothing added, nothing dropped
    for f in ("zxq-borough-tribunal", "supreme-court-of-texas", "court-of-a-b"):
        assert lx.court_name(f).lower().split() == f.split("-")


async def test_search_hit_court_is_a_name_not_a_folder(monkeypatch):
    _fake(monkeypatch)
    r = await lx.search_caselaw("x", filters={"state": "illinois"})
    assert [h.court for h in r.items] == ["Illinois Supreme Court"] * 2
    assert r.items[0].court == (await _decision(monkeypatch)).court   # same label as get_decision


async def _decision(monkeypatch):
    _fake(monkeypatch)
    return await lx.get_decision("lexifina-court/illinois/illinois-supreme-court/2007/226-Ill-2d-515")


async def test_get_decision_without_front_matter_court_uses_folder_name(monkeypatch):
    read = {"structuredContent": {**READ["structuredContent"],
                                  "text": FRONT.replace('court: "Illinois Supreme Court"\n', "") + "T"}}
    _fake(monkeypatch, read=read)
    d = await lx.get_decision("lexifina-court/illinois/illinois-supreme-court/2007/226-Ill-2d-515")
    assert d.court == "Illinois Supreme Court"


async def test_only_lexifina_host_is_requested(monkeypatch):
    """static.case.law (robots.txt: Disallow: /) is never fetched: source_url and official_url come
    back as text only. Everything that would leave the process goes through _http.request (what
    get and post call); it is patched to record hosts and to refuse any host but Lexifina's."""
    hosts = []

    async def post(method_or_url, *a, **k):
        url = a[0] if a else method_or_url
        hosts.append(re.match(r"https?://([^/]+)", url)[1])
        assert hosts[-1] == lexifina.HOST
        raise RuntimeError("stop: no network in tests")

    monkeypatch.setattr(_http, "request", post)   # get and post both end here
    # real lexifina.call, so its own request goes through the patched _http.post
    with pytest.raises(Exception):
        await lx.search_caselaw("x", filters={"state": "illinois"})
    assert hosts == [lexifina.HOST]
    # the links in the answer are text only (this is the host nothing may fetch)
    _fake(monkeypatch)
    r = await lx.search_caselaw("x", filters={"state": "illinois"})
    d = await lx.get_decision("lexifina-court/illinois/illinois-supreme-court/2007/226-Ill-2d-515")
    assert "static.case.law" in r.items[0].url and "static.case.law" in d.url
    assert len(hosts) == 1   # returning them fetched nothing


def test_no_case_law_host_in_module_settings():
    assert lx.HOST == "global-law.lexifina.com" and set(lx.MIN_INTERVAL) == {"global-law.lexifina.com"}
    assert "static.case.law" not in repr((lx.HOST, lx.MIN_INTERVAL))
    import inspect
    assert "static.case.law" not in inspect.getsource(lx)


_EMPTY = {"structuredContent": {"provision_count": 0, "matched_by": "index", "results": [], "matches": []}}


async def test_multi_word_query_is_one_phrase_and_said_so(monkeypatch):
    sent = _fake(monkeypatch)
    r = await lx.search_caselaw("res ipsa loquitur", filters={"state": "illinois"})
    assert r.items and "3 words as ONE exact phrase" in r.note
    assert sent[0][1]["query"] == "res ipsa loquitur"   # one call, the words as typed, none dropped
    assert [t for t, _ in sent].count("search_law") == 1


async def test_empty_multi_word_answer_is_not_a_finding_of_no_cases(monkeypatch):
    sent = _fake(monkeypatch, search=_EMPTY)
    r = await lx.search_caselaw('negligence "duty of care" landlord', filters={"state": "illinois"})
    assert r.items == []
    assert "5 words as ONE exact phrase" in r.note and "NOT a finding that no decision" in r.note
    assert "shorter phrase" in r.note and "Lexifina" in r.note and "not the official publisher" in r.note
    assert r.note.startswith("Lexifina searched")   # the disclosure comes first, not at the end
    assert sent[0][1]["query"] == 'negligence "duty of care" landlord'


async def test_single_word_answer_has_no_phrase_disclosure(monkeypatch):
    _fake(monkeypatch, search=_EMPTY)
    r = await lx.search_caselaw("negligence", filters={"state": "illinois"})
    assert "ONE exact phrase" not in r.note


async def test_single_word_empty_answer_is_not_a_finding_of_no_cases(monkeypatch):
    _fake(monkeypatch, search=_EMPTY)
    r = await lx.search_caselaw("negligence", filters={"state": "illinois"})
    assert r.items == [] and r.note.startswith("Nothing was found for that word.")
    assert "NOT a finding that no decision in this corpus deals with the subject" in r.note


async def test_count_wording_singular_plural_word_phrase(monkeypatch):
    one = {"structuredContent": {**SEARCH["structuredContent"], "provision_count": 1}}
    _fake(monkeypatch, search=one)
    r = await lx.search_caselaw("negligence", filters={"state": "illinois"})
    assert "1 decision in this corpus contains the word." in r.note
    r = await lx.search_caselaw("res ipsa loquitur", filters={"state": "illinois"})
    assert "1 decision in this corpus contains the phrase." in r.note
    _fake(monkeypatch)
    r = await lx.search_caselaw("res ipsa loquitur", filters={"state": "illinois"})
    assert "58 decisions in this corpus contain the phrase." in r.note
    r = await lx.search_caselaw("negligence", filters={"state": "illinois"})
    assert "58 decisions in this corpus contain the word." in r.note


def test_source_warning_says_exact_phrase():
    assert "ONE exact phrase" in lx.SOURCE.warning


@pytest.mark.parametrize("filters,bad_id", [({"state": "guam"}, None),
                                            ({"state": "maine", "court": "appellate"}, None),
                                            (None, "lexifina-court/guam/a/2007/b")])
async def test_unmapped_corpus_error_names_lexifina(monkeypatch, filters, bad_id):
    _fake(monkeypatch)
    with pytest.raises(BadRequest) as e:
        await (lx.get_decision(bad_id) if bad_id else lx.search_caselaw("x", filters=filters))
    assert "Lexifina" in str(e.value) and "not the official publisher" in str(e.value)


def _names(name):
    return {"structuredContent": {"corpora": [
        {"path": "united-states/texas/caselaw", "name": name, "last_change_in_record": "2018-01-01"}]}}


async def test_unfiltered_note_names_main_court_and_offers_filters(monkeypatch):
    _fake(monkeypatch)
    r = await lx.search_caselaw("x", filters={"state": "illinois"})
    assert "only the Illinois Supreme Court was searched" in r.note
    assert "(appellate, other-courts) were not" in r.note
    assert "court=appellate or court=other-courts" in r.note
    assert "Searched only" not in r.note


async def test_empty_answer_carries_the_same_sentence(monkeypatch):
    _fake(monkeypatch, search={"structuredContent": {"results": [], "matches": []}})
    r = await lx.search_caselaw("zzz", filters={"state": "illinois"})
    assert r.items == [] and "only the Illinois Supreme Court was searched" in r.note
    assert "court=appellate or court=other-courts" in r.note


async def test_appellate_note_says_appellate(monkeypatch):
    sent = _fake(monkeypatch)
    r = await lx.search_caselaw("x", filters={"state": "illinois", "court": "appellate"})
    assert sent[0][1]["jurisdiction"] == "united-states/illinois-appellate"
    assert "only the corpus 'appellate'" in r.note and "of Illinois was searched" in r.note
    assert "court=other-courts or court=main" in r.note


async def test_main_court_name_comes_from_listing_not_assumed(monkeypatch):
    _fake(monkeypatch, listing=_names("Case law: United States, the Texas Court of Criminal Appeals and 5 other courts of Texas"))
    r = await lx.search_caselaw("x", filters={"state": "texas"})
    assert ("only Lexifina's main corpus for Texas was searched "
            "(the Texas Court of Criminal Appeals and 5 other courts of Texas);") in r.note
    assert "Supreme Court" not in r.note.split("only Lexifina's")[1].split("were not")[0]
    _fake(monkeypatch, listing={"structuredContent": {"corpora": []}})
    r = await lx.search_caselaw("x", filters={"state": "texas"})
    assert "only the main (highest) court corpus was searched" in r.note


async def test_state_without_other_corpus_gets_no_false_filter_offer(monkeypatch):
    _fake(monkeypatch, listing=_names("Case law: United States, the Nevada Supreme Court"))
    r = await lx.search_caselaw("x", filters={"state": "nevada"})
    assert "only the" in r.note and "no court filter to offer" in r.note
    assert "court=" not in r.note


async def test_michigan_style_group_name_reads_as_one_corpus(monkeypatch):
    _fake(monkeypatch, listing={"structuredContent": {"corpora": [
        {"path": "united-states/michigan/caselaw", "last_change_in_record": "2018-01-01",
         "name": "Case law: United States, the Michigan Supreme Court and 53 other courts of Michigan"}]}})
    r = await lx.search_caselaw("x", filters={"state": "michigan"})
    assert ("only Lexifina's main corpus for Michigan was searched "
            "(the Michigan Supreme Court and 53 other courts of Michigan);") in r.note


async def test_single_court_name_keeps_plain_sentence(monkeypatch):
    _fake(monkeypatch)
    r = await lx.search_caselaw("x", filters={"state": "illinois"})
    assert "only the Illinois Supreme Court was searched;" in r.note


async def test_district_of_columbia_label_keeps_small_word_lower(monkeypatch):
    _fake(monkeypatch)
    r = await lx.search_caselaw("x", filters={"state": "district-of-columbia"})
    assert "District of Columbia" in r.note and "District Of Columbia" not in r.note


async def test_district_of_columbia_label_has_the(monkeypatch):
    _fake(monkeypatch)
    r = await lx.search_caselaw("x", filters={"state": "district-of-columbia"})
    assert "Lexifina corpus for the District of Columbia" in r.note or "corpora for the District of Columbia" in r.note
    assert "for District of Columbia" not in r.note and "of District of Columbia" not in r.note
    r = await lx.search_caselaw("x", filters={"state": "district-of-columbia", "court": "other-courts"})
    assert "of the District of Columbia was searched" in r.note
    r = await lx.search_caselaw("x", filters={"state": "illinois"})
    assert "the Illinois" in r.note and "for the Illinois" not in r.note


def test_rate_limit_leads_with_documented_figure():
    rl = lx.SOURCE.rate_limit
    assert rl.startswith("60 calls a minute and 10,000 a day per address, one at a time (Lexifina's hosted MCP "
                         "documentation, read 2026-11-27)")
    assert "10 a minute and 100 a day" in rl
    assert "Fontes waits 1 s between calls and does not retry after a 429 limit answer." in rl
