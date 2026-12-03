"""NZ case law via OpenLaw NZ: offline, with small made-up payloads (no judgment text)."""
import json

import httpx
import pytest

from world_legal_mcp import _http, nz_cases as N
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.jurisdictions.nz import NewZealand

KEY = "sk-test-SECRET-123"
SLUG = "2020NZSC122"


def _case(**kw):
    c = {"id": "jdo_doc_x.pdf", "caseName": "A v B [2020] NZSC 122", "caseDate": "2020-11-13",
         "courtId": "supreme-court", "isValid": True, "conversionEngine": "pdfjs", "parsersVersion": "1.0.2",
         "lastModified": "2024-01-28", "courtFilingNumber": "1/2020", "caseText": "Made-up text.\n\n\n\nMore.",
         "pdf": {"pdfProvider": "jdo", "pdfUrl": "https://example.test/x.pdf"},
         "caseCitations": [{"id": SLUG, "citation": "[2020] NZSC 122"}]}
    c.update(kw)
    return c


class Fake:
    """Replaces the HTTP client: records requests, answers from a function."""
    def __init__(self, answer):
        self.answer, self.seen = answer, []
        self.client = httpx.AsyncClient(transport=httpx.MockTransport(self._h))

    def _h(self, req):
        self.seen.append(req)
        r = self.answer(req, json.loads(req.content))
        return r if isinstance(r, httpx.Response) else httpx.Response(200, json=r)


@pytest.fixture
def net(monkeypatch):
    monkeypatch.setenv(N.ENV, KEY)
    monkeypatch.setitem(_http._intervals, N.HOST, 0)
    made = []

    def install(answer):
        f = Fake(answer)
        made.append(f)
        monkeypatch.setattr(_http, "_client", f.client)
        return f
    yield install


def _case_answer(case=None, citation_id=SLUG, top=True, rel=None):
    def f(req, body):
        q = body["query"]
        if "casesCitedsByCaseOrigin" in q:
            return {"data": {"sc": rel if rel is not None else {"id": SLUG, "case": {"out": [], "inn": []}}}}
        return {"data": {"ca": ({"id": citation_id, "caseId": "x", "case": case if case is not None else _case()}
                                if top else None)}}
    return f


async def test_get_decision_ok_and_key_only_in_header(net):
    f = net(_case_answer(rel={"id": SLUG, "case": {
        "out": [{"caseByCaseCited": {"caseName": "C", "caseCitations": [{"citation": "[2019] NZHC 1", "id": "2019NZHC1"}]}}],
        "inn": [{"caseByCaseOrigin": {"caseName": "D v E", "caseCitations": []}}]}}))
    d = await N.get("[2020] NZSC 122")
    assert d.id == "nzol:2020NZSC122" and d.court == "Supreme Court" and d.date == "2020-11-13"
    assert d.url == "https://www.openlaw.nz/case/2020NZSC122"
    assert d.metadata["PDF (link as given by OpenLaw)"] == "https://example.test/x.pdf"
    assert d.metadata["Cases cited (automatic, may be incomplete)"] == "[2019] NZHC 1"
    assert d.metadata["Later cases citing it (automatic, may be incomplete)"] == "D v E"
    assert "automatically by OpenLaw and may be incomplete" in d.note and "Unofficial" in d.note
    assert "Clean Slate" in d.note and "Ministry of Justice" in d.note and "not legal advice" in d.note
    assert "January 2024" in d.note and "17 January 2024" in d.note and "21 August 2019" in d.note
    assert "non-commercial use unless it agrees otherwise" in d.note and "suppression" in d.note
    assert "2026-12-01" not in d.note and "1 December 2026" in d.note
    assert "\n\n\n" not in d.text
    for r in f.seen:   # key: header only, to api.openlaw.nz over https, nowhere else
        assert str(r.url) == N.URL and r.headers["x-api-key"] == KEY
        assert KEY not in str(r.url) and KEY not in r.content.decode()
    assert len(f.seen) == 2
    # the same id works back
    assert (await N.get(d.id)).id == d.id and (await N.get("2020NZSC122")).id == d.id


async def test_get_decision_no_key_is_off(monkeypatch):
    monkeypatch.delenv(N.ENV, raising=False)
    j = NewZealand()
    assert not j.supports("get_decision") and not j.supports("search_caselaw")
    with pytest.raises(SourceError):
        await N.get("[2020] NZSC 122")
    with pytest.raises(SourceError):
        await N.search("[2020] NZSC 122", limit=5, page=1)


def test_with_key_caselaw_on_and_flagged_unofficial(monkeypatch):
    monkeypatch.setenv(N.ENV, KEY)
    j = NewZealand()
    assert j.supports("get_decision") and j.supports("search_caselaw")
    src = [s for s in j.sources if "caselaw" in s.covers]
    assert len(src) == 1 and src[0].official is False and src[0].commercial_use is False
    assert N.ENV in src[0].auth and KEY not in repr(src)


async def test_wrong_citation_is_not_found(net):
    net(_case_answer(case=_case(caseCitations=[{"id": "2020NZSC999", "citation": "[2020] NZSC 999"}])))
    with pytest.raises(NotFound):
        await N.get("[2020] NZSC 122")
    net(_case_answer(citation_id="2021NZSC1"))
    with pytest.raises(NotFound):
        await N.get("[2020] NZSC 122")
    net(_case_answer(case=_case(caseCitations=[{"id": SLUG, "citation": "[2020] NZSC 123"}])))
    with pytest.raises(NotFound):
        await N.get("[2020] NZSC 122")


async def test_missing_citation_null(net):
    net(_case_answer(top=False))
    with pytest.raises(NotFound):
        await N.get("[1900] NZSC 1")


@pytest.mark.parametrize("bad", ["[2021] NZFLR 270", "openlaw-abc.pdf", "COACA4992012", "", "2020-nzsc-122",
                                 '[2020] NZSC 1"} x'])
def test_bad_ids(bad):
    with pytest.raises(BadRequest):
        N.parse_id(bad)


def test_bad_and_impossible_dates():
    assert N._date("2107-12-19") == ("", N._date("2107-12-19")[1]) and "impossible" in N._date("2107-12-19")[1]
    assert N._date("13/11/2020")[0] == "" and N._date("2020-02-30")[0] == "" and N._date(None) == ("", "")
    assert N._date("2020-11-13") == ("2020-11-13", "")


async def test_decision_unknown_date_invalid_and_notice_kept(net):
    txt = "NOTE: PUBLICATION OF NAME OR IDENTIFYING PARTICULARS PROHIBITED.\n\nMade-up."
    net(_case_answer(case=_case(caseDate="2107-12-19", isValid=False, caseText=txt)))
    d = await N.get("[2020] NZSC 122")
    assert d.date == "" and "impossible" in d.note
    assert "OpenLaw marks this record isValid=false and doesn't document what that means" in d.note
    assert d.text.startswith("NOTE: PUBLICATION OF NAME") and "publication or suppression notice" in d.note


async def test_valid_case_not_flagged_invalid(net):
    net(_case_answer(case=_case(isValid=True)))
    assert "invalid" not in (await N.get("[2020] NZSC 122")).note


async def test_unsafe_pdf_url_not_linked(net):
    net(_case_answer(case=_case(pdf={"pdfUrl": "http://insecure.test/x.pdf"})))
    d = await N.get("[2020] NZSC 122")
    assert "PDF (link as given by OpenLaw)" not in d.metadata


async def test_related_failure_does_not_lose_decision(net):
    def ans(req, body):
        if "casesCited" in body["query"]:
            return httpx.Response(500, json={})
        return _case_answer()(req, body)
    net(ans)
    d = await N.get("[2020] NZSC 122")
    assert "could not be read" in d.note and d.text


@pytest.mark.parametrize("status,word", [(400, "rejected the query"), (401, "refused the key"),
                                         (403, "refused the key"), (500, "request failed"),
                                         (302, "redirected")])
async def test_http_errors_never_leak_key(net, status, word):
    net(lambda req, body: httpx.Response(status, text=f"echo {KEY}", headers={"location": "https://evil.test/"}))
    with pytest.raises(SourceError) as e:
        await N.get("[2020] NZSC 122")
    assert word in str(e.value) and KEY not in str(e.value)


async def test_429_and_redirect_not_followed(net, monkeypatch):
    f = net(lambda req, body: httpx.Response(429, text="slow", headers={"Retry-After": "0"}))
    monkeypatch.setattr(_http.asyncio, "sleep", lambda s: _noop())
    with pytest.raises(SourceError) as e:
        await N.get("[2020] NZSC 122")
    assert "rate-limiting" in str(e.value) and e.value.status == 429
    f = net(lambda req, body: httpx.Response(307, headers={"location": "https://evil.test/graphql"}))
    with pytest.raises(SourceError):
        await N.get("[2020] NZSC 122")
    assert [str(r.url) for r in f.seen] == [N.URL]


async def _noop():
    return None


async def test_graphql_errors_and_bad_json(net):
    net(lambda req, body: {"errors": [{"message": f"boom {KEY}"}]})
    with pytest.raises(SourceError) as e:
        await N.get("[2020] NZSC 122")
    assert KEY not in str(e.value)
    net(lambda req, body: httpx.Response(200, text="<html>"))
    with pytest.raises(SourceError):
        await N.get("[2020] NZSC 122")


async def test_bad_key_value_not_echoed(monkeypatch):
    monkeypatch.setenv(N.ENV, "TOPSECRET zzqq\"")
    with pytest.raises(SourceError) as e:
        await N.get("[2020] NZSC 122")
    assert "TOPSECRET" not in str(e.value) and "zzqq" not in str(e.value)


async def test_search_by_citation(net):
    f = net(lambda req, body: {"data": {"caseCitations": [
        {"id": SLUG, "citation": "[2020] NZSC 122", "case": {"caseName": "A v B", "caseDate": "2020-11-13",
                                                             "courtId": "supreme-court", "isValid": False}},
        {"id": "2020NZSC1", "citation": "[2020] NZSC 1", "case": {"caseName": "other"}}]}})
    r = await N.search("[2020] nzsc 122", limit=10, page=1)
    assert [h.id for h in r.items] == ["nzol:2020NZSC122"] and r.total == 1
    assert "isValid=false" in r.items[0].snippet and "Unofficial" in r.note
    assert 'citation:"[2020] NZSC 122"' in json.loads(f.seen[0].content)["query"]


async def test_search_by_citation_past_page_one_is_empty_not_a_repeat(net):
    net(lambda req, body: {"data": {"caseCitations": [
        {"id": SLUG, "citation": "[2020] NZSC 122", "case": {"caseName": "A v B", "caseDate": "2020-11-13"}}]}})
    r1 = await N.search("[2020] NZSC 122", limit=3, page=1)
    r2 = await N.search("[2020] NZSC 122", limit=3, page=2)
    assert len(r1.items) == 1 and r2.items == [] and r2.total == 1 and "no more results" in r2.note.lower()


async def test_search_by_citation_not_found_is_zero_not_error(net):
    net(lambda req, body: {"data": {"caseCitations": []}})
    r = await N.search("[1900] NZSC 1", limit=10, page=1)
    assert r.items == [] and r.total == 0 and "not a finding" in r.note


def _row(cid, cite, date, **kw):
    case = {"id": cid, "caseName": f"N {cite}", "caseDate": date, "isValid": True, "courtId": "high-court",
            "court": {"name": "High Court"}, "caseCitations": [{"citation": cite, "id": cite.replace("[", "").replace("] ", "").replace(" ", "")}]}
    case.update(kw)
    return {"caseId": cid, "count": "2", "section": "48", "extractionConfidence": 0, "case": case}


def _act(rows):
    return {"data": {"a": {"id": "care-of-children-act-2004", "title": "Care of Children Act 2004",
                           "legislationToCases": rows}}}


async def test_search_by_act_section_sorted_capped_and_unknown_last(net):
    rows = [_row("c1", "[2017] NZHC 3146", "2107-12-19"), _row("c2", "[2021] NZHC 831", "2021-04-20"),
            _row("c3", "[2016] NZCA 459", "2016-09-28"),
            {"caseId": "c4", "count": "1", "section": "48", "case": {
                "id": "c4", "caseName": "H HC AK CIV", "caseDate": "2007-10-01",
                "caseCitations": [{"citation": "openlaw-x.pdf", "id": "openlaw-xpdf"}]}},
            {"caseId": "c5", "count": "1", "section": "48", "case": {
                "id": "c5", "caseName": "law report only", "caseDate": "2015-01-01",
                "caseCitations": [{"citation": "[2016] NZFLR 763", "id": "2016NZFLR763"}]}},
            _row("c2", "[2021] NZHC 831", "2021-04-20")]   # duplicate row
    f = net(lambda req, body: _act(rows))
    r = await N.search("Care of Children Act 2004 s 48", limit=2, page=1)
    assert [h.case_number for h in r.items] == ["[2021] NZHC 831", "[2016] NZCA 459"] and r.total == 3
    assert "5 cases" in r.note and "2 of the 5 cases have no citation that can be opened" in r.note and "newest first" in r.note
    r2 = await N.search("section 48 of the Care of Children Act 2004", limit=2, page=2)
    assert [h.case_number for h in r2.items] == ["[2017] NZHC 3146"] and r2.items[0].date == ""
    assert "impossible" in r2.items[0].snippet
    q = json.loads(f.seen[0].content)["query"]
    assert 'legislation(title:"Care of Children Act 2004")' in q and 'section:"48"' in q


async def test_section_text_is_exact(net):
    f = net(lambda req, body: _act([]))
    await N.search("Care of Children Act 2004 s 48(1)", limit=5, page=1)
    assert 'section:"48(1)"' in json.loads(f.seen[0].content)["query"]


async def test_unknown_act_title_is_not_found(net):
    net(lambda req, body: {"data": {"a": None}})
    with pytest.raises(NotFound):
        await N.search("Care of Children Act s 48", limit=5, page=1)


@pytest.mark.parametrize("q", ["negligence", "duty of care damages", "", "privacy act", 'Act 2004 s 4"} {x'])
async def test_keyword_query_refused_without_any_request(net, q):
    f = net(lambda req, body: pytest.fail("no request expected"))
    with pytest.raises((BadRequest, NotFound, SourceError)) as e:
        await N.search(q, limit=5, page=1)
    if isinstance(e.value, BadRequest) and q.strip() and "Act 2004" not in q:
        m = str(e.value)
        assert "no keyword search" in m and "neutral citation" in m and "https://www.openlaw.nz/" in m
        assert "search?q=" in m
    assert f.seen == []


async def test_search_link_encodes_the_words(net):
    net(lambda req, body: pytest.fail("no request"))
    with pytest.raises(BadRequest) as e:
        await N.search("duty & care?", limit=5, page=1)
    assert "https://www.openlaw.nz/search?q=duty%20%26%20care%3F" in str(e.value)


def test_module_only_names_the_api_host():
    import inspect
    src = inspect.getsource(N)
    assert "courtsofnz" not in src and "justice.govt.nz" not in src
    assert N.URL == "https://api.openlaw.nz/graphql"


async def test_only_api_host_is_requested(net):
    f = net(_case_answer())
    await N.get("[2020] NZSC 122")
    assert {r.url.host for r in f.seen} == {"api.openlaw.nz"}


def test_key_never_in_module_text_or_repr():
    import inspect
    assert KEY not in inspect.getsource(N)


@pytest.mark.parametrize("c", ["[2020] NZEmpC 5", "[2020] NZFC 5"])
async def test_other_courts_refused_naming_covered_ones(net, c):
    f = net(lambda req, body: pytest.fail("no request"))
    for call in (N.get(c), N.search(c, limit=5, page=1)):
        with pytest.raises(BadRequest) as e:
            await call
        assert "NZSC" in str(e.value) and "NZHC" in str(e.value) and "not covered" in str(e.value)
    assert f.seen == []


async def test_acc_citation_accepted_only_if_returned_citation_matches(net):
    net(_case_answer(citation_id="2019NZACC101", case=_case(caseCitations=[{"id": "2019NZACC101", "citation": "[2019] NZACC 101"}])))
    assert (await N.get("[2019] NZACC 101")).id == "nzol:2019NZACC101"
    net(_case_answer(case=_case(caseCitations=[{"id": "2019NZACC102", "citation": "[2019] NZACC 102"}])))
    with pytest.raises(NotFound):
        await N.get("[2019] NZACC 101")


async def test_section_passed_through_unchanged(net):
    f = net(lambda req, body: _act([]))
    for q, want in (("Care of Children Act 2004 s 48", "48"), ("Care of Children Act 2004 section 48(1)", "48(1)"),
                    ("s 7A of the Care of Children Act 2004", "7A")):
        await N.search(q, limit=5, page=1)
        assert f'section:"{want}"' in json.loads(f.seen[-1].content)["query"]


async def test_cited_citing_failure_is_said_not_shown_empty(net):
    def ans(req, body):
        return httpx.Response(500, json={}) if "casesCited" in body["query"] else _case_answer()(req, body)
    net(ans)
    d = await N.get("[2020] NZSC 122")
    assert "missing from this answer, not empty" in d.note
    assert not any("Cases cited" in k or "citing" in k for k in d.metadata)


# ---- run 3: checker findings ------------------------------------------------
def _rel_answer(sc):
    def f(req, body):
        if "casesCitedsByCaseOrigin" in body["query"]:
            return {"data": {"sc": sc}}
        return _case_answer()(req, body)
    return f


async def test_get_not_found_is_not_a_finding_and_gives_end_of_copy(net):
    net(_case_answer(top=False))
    with pytest.raises(NotFound) as e:
        await N.get("[2020] NZSC 122")
    m = str(e.value)
    assert "not a finding" in m and "January 2024" in m and "High Court" in m and "Supreme Court" in m


@pytest.mark.parametrize("data", [{}, {"zz": None}])
async def test_missing_expected_key_is_source_error(net, data):
    net(lambda req, body: {"data": data})
    for call in (N.get("[2020] NZSC 122"), N.search("[2020] NZSC 122", limit=5, page=1),
                 N.search("Care of Children Act 2004 s 48", limit=5, page=1)):
        with pytest.raises(SourceError):
            await call


@pytest.mark.parametrize("sc", [None, {"id": "2019NZSC9", "case": {"out": [], "inn": []}},
                                {"id": SLUG, "case": None}, {"id": SLUG, "case": {"out": [], "inn": None}},
                                {"id": SLUG, "case": {"out": ["x"], "inn": []}}])
async def test_related_unreadable_is_not_none_listed(net, sc):
    net(_rel_answer(sc))
    d = await N.get("[2020] NZSC 122")
    assert "could not be read" in d.note and "lists none" not in d.note and "missing from this answer" in d.note


async def test_related_empty_lists_for_right_case_is_none_listed(net):
    net(_rel_answer({"id": SLUG, "case": {"out": [], "inn": []}}))
    assert "lists none" in (await N.get("[2020] NZSC 122")).note


async def test_related_key_absent_from_reply_is_unreadable(net):
    def f(req, body):
        if "casesCitedsByCaseOrigin" in body["query"]:
            return {"data": {}}
        return _case_answer()(req, body)
    net(f)
    assert "could not be read" in (await N.get("[2020] NZSC 122")).note


_BAD = {
    "citations strings": {"caseCitations": ["x"]}, "citations number": {"caseCitations": 5},
    "citation number": {"caseCitations": [{"id": SLUG, "citation": 5}]},
    "text number": {"caseText": 123}, "pdf string": {"pdf": "x"}, "date int": {"caseDate": 20200101},
}


@pytest.mark.parametrize("name", list(_BAD))
async def test_malformed_get_shapes_are_clean_source_errors(net, name):
    net(_case_answer(case=_case(**_BAD[name])))
    with pytest.raises(SourceError):
        await N.get("[2020] NZSC 122")


@pytest.mark.parametrize("ca", ["str", {"id": SLUG, "case": [1]}, {"id": SLUG, "case": "x"}])
async def test_malformed_ca_is_source_error(net, ca):
    net(lambda req, body: {"data": {"ca": ca}})
    with pytest.raises(SourceError):
        await N.get("[2020] NZSC 122")


@pytest.mark.parametrize("rows", [["x"], [{"caseId": ["a"], "case": _case()}],
                                  [{"caseId": "1", "case": _case(court="x")}],
                                  [{"caseId": "1", "case": _case(caseDate=20200101)}], "x"])
async def test_malformed_section_rows_are_source_errors(net, rows):
    net(lambda req, body: _act(rows))
    with pytest.raises(SourceError):
        await N.search("Care of Children Act 2004 s 48", limit=5, page=1)


async def test_malformed_citation_rows_are_source_errors(net):
    net(lambda req, body: {"data": {"caseCitations": ["x"]}})
    with pytest.raises(SourceError):
        await N.search("[2020] NZSC 122", limit=5, page=1)


async def test_no_context_left_on_network_and_json_errors(net):
    def boom(req, body):
        raise httpx.ConnectError("boom " + KEY)
    net(boom)
    with pytest.raises(SourceError) as e:
        await N.get("[2020] NZSC 122")
    assert e.value.__context__ is None and e.value.__cause__ is None
    net(lambda req, body: httpx.Response(200, text="<html>"))
    with pytest.raises(SourceError) as e:
        await N.get("[2020] NZSC 122")
    assert e.value.__context__ is None and e.value.__cause__ is None


async def test_key_echoed_by_server_is_redacted_everywhere(net):
    case = _case(caseName="T " + KEY, caseText="body " + KEY + " end",
                 pdf={"pdfUrl": "https://example.test/" + KEY + ".pdf"})
    net(_case_answer(case=case))
    d = await N.get("[2020] NZSC 122")
    assert KEY not in repr(d)
    net(lambda req, body: _act([_row("c1", "[2021] NZHC 831", "2021-04-20")]
                               if False else [dict(_row("c1", "[2021] NZHC 831", "2021-04-20"))]))
    f = lambda req, body: _act([{**_row("c1", "[2021] NZHC 831", "2021-04-20"),
                                 "case": {**_row("c1", "[2021] NZHC 831", "2021-04-20")["case"],
                                          "caseName": "N " + KEY}}])
    net(f)
    r = await N.search("Care of Children Act 2004 s 48", limit=5, page=1)
    assert KEY not in repr(r)


def test_via_lexifina_not_claimed_for_case_law_with_only_openlaw_key(monkeypatch):
    from world_legal_mcp.jurisdictions.nz import OPENLAW
    monkeypatch.delenv("WLM_NZ_LEGISLATION_KEY", raising=False)
    monkeypatch.setenv(N.ENV, KEY)
    j = NewZealand()
    assert j.via_lexifina is False and j.lexifina_legislation is True
    monkeypatch.delenv(N.ENV)
    assert j.via_lexifina is True
    assert not OPENLAW.auth.lower().startswith("needs")


async def test_http_status_not_doubled_through_server(net):
    from world_legal_mcp import server
    net(lambda req, body: httpx.Response(500, json={}))
    server._cache.clear()
    out = await server.get_decision("nz", "[2020] NZSC 122")
    assert out.count("HTTP 500") == 1, out


async def test_first_line_of_note_gives_header_counts(net):
    rows = [_row(f"c{i}", f"[2021] NZHC {i}", "2021-04-20") for i in range(1, 4)]
    rows += [{"caseId": "x1", "count": "1", "section": "48", "case": {
        "id": "x1", "caseName": "no cite", "caseDate": "2015-01-01", "caseCitations": []}}]
    net(lambda req, body: _act(rows))
    r = await N.search("Care of Children Act 2004 s 48", limit=2, page=1)
    first = r.note.split(". ")[0]
    assert "3 decisions" in first and "4 cases" in first
