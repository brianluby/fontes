"""Code of Virginia adapter, offline: the answers below are tiny hand-made copies of the API's shape."""
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import virginia as va


class _R:
    def __init__(self, data, status=200):
        self.data, self.status_code = data, status

    def json(self):
        if isinstance(self.data, Exception):
            raise self.data
        return self.data


def _detail(num="1-200", title="1", chapter="2.1", body="<p>The common law shall continue.</p>"):
    return {"TitleNumber": title, "TitleName": "General Provisions", "ChapterList": [
        {"ChapterNum": chapter, "ChapterName": "Common Law", "SectionNumber": num,
         "SectionTitle": "The common law", "Body": body}]}


LIST = {"TitleNumber": "1", "TitleName": "General Provisions", "ChapterNum": "2.1", "ChapterName": "Common Law",
        "ArticleList": [{"ArticleNum": "1", "ArticleName": "Acts", "SubPartList": [
            {"SubPartNum": "", "SubPartName": "", "SectionList": [
                {"SectionNumber": "1-200", "SectionTitle": "The common law"},
                {"SectionNumber": "1-200.1", "SectionTitle": "Other"}]}]}]}
EMPTY_DETAIL = {"TitleNumber": None, "TitleName": None, "ChapterList": []}


@pytest.fixture
def fake(monkeypatch):
    calls, answers = [], {}

    async def get(url, **kw):
        calls.append(url)
        return answers[url.split("/api/")[1]]

    monkeypatch.setattr(_http, "get", get)
    return calls, answers


def test_registered_interval_and_source():
    assert va.MIN_INTERVAL == {"law.lis.virginia.gov": 10.0}
    assert va.SOURCE.official and va.SOURCE.auth == "none" and "Crawl-delay 10" in va.SOURCE.rate_limit
    assert va.SOURCE.terms_url.startswith("https://law.lis.virginia.gov/")
    assert not hasattr(va, "search_legislation") and not hasattr(va, "get_legislation_text")


async def test_provision(fake):
    calls, ans = fake
    ans["CoVSectionsGetSectionDetailsJson/1-200/"] = _R(_detail())
    p = await va.get_legislation_provision("1/2.1", "§ 1-200")
    assert calls == ["https://law.lis.virginia.gov/api/CoVSectionsGetSectionDetailsJson/1-200/"]
    assert p.provision == "1-200" and p.law_id == "1/2.1"
    assert p.text.startswith("**§ 1-200. The common law**") and "common law shall continue" in p.text
    assert p.url == "https://law.lis.virginia.gov/vacode/title1/chapter2.1/section1-200/"


async def test_missing_section_is_not_found(fake):
    _, ans = fake
    ans["CoVSectionsGetSectionDetailsJson/1-9999/"] = _R(EMPTY_DETAIL)
    with pytest.raises(NotFound):
        await va.get_legislation_provision("1/2.1", "1-9999")


async def test_wrong_section_never_returned(fake):
    _, ans = fake
    ans["CoVSectionsGetSectionDetailsJson/1-200/"] = _R(_detail("1-201"))
    with pytest.raises(SourceError):
        await va.get_legislation_provision("1/2.1", "1-200")
    ans["CoVSectionsGetSectionDetailsJson/1-200/"] = _R(_detail(title="2"))
    with pytest.raises(SourceError):
        await va.get_legislation_provision("1/2.1", "1-200")


async def test_chapter_mismatch_and_title_mismatch(fake):
    _, ans = fake
    ans["CoVSectionsGetSectionDetailsJson/1-200/"] = _R(_detail())
    with pytest.raises(BadRequest):
        await va.get_legislation_provision("1/5", "1-200")
    with pytest.raises(BadRequest):
        await va.get_legislation_provision("2.2/37", "1-200")


@pytest.mark.parametrize("bad", ["", "abc", "1/2/3", "1-200", "../x", "1/2.1?x=1", "9999/1"])
async def test_bad_ids(bad, fake):
    with pytest.raises(BadRequest):
        await va.get_legislation_provision(bad, "1-200")


@pytest.mark.parametrize("bad", ["", "200", "1-", "1-200/../x", "1-200?a=1", "a-1", "1-200 or 1=1"])
async def test_bad_sections(bad, fake):
    with pytest.raises(BadRequest):
        await va.get_legislation_provision("1/2.1", bad)
    assert not fake[0]


async def test_empty_body_and_non_json(fake):
    _, ans = fake
    ans["CoVSectionsGetSectionDetailsJson/1-200/"] = _R(_detail(body=""))
    with pytest.raises(SourceError):
        await va.get_legislation_provision("1/2.1", "1-200")
    ans["CoVSectionsGetSectionDetailsJson/1-200/"] = _R(ValueError("x"))
    with pytest.raises(SourceError):
        await va.get_legislation_provision("1/2.1", "1-200")
    ans["CoVSectionsGetSectionDetailsJson/1-200/"] = _R({}, 503)
    with pytest.raises(SourceError):
        await va.get_legislation_provision("1/2.1", "1-200")


async def test_toc_chapter(fake):
    _, ans = fake
    ans["CoVSectionsGetListOfJson/1/2.1/"] = _R(LIST)
    t = await va.get_legislation_toc("1/2.1")
    assert t.id == "1/2.1" and [e.provision for e in t.entries] == ["", "1-200", "1-200.1"]
    assert t.entries[1].title == "§ 1-200. The common law" and t.entries[1].level == 1


async def test_toc_title_and_missing(fake):
    _, ans = fake
    ans["CoVChaptersGetListOfJson/1/"] = _R({"TitleNumber": "1", "TitleName": "General Provisions",
                                            "ChapterList": [{"ChapterNum": "2.1", "ChapterName": "COMMON LAW"}]})
    t = await va.get_legislation_toc("1")
    assert t.entries[0].title == "Chapter 2.1. COMMON LAW [1/2.1]" and t.entries[0].provision == ""
    ans["CoVChaptersGetListOfJson/99/"] = _R({"TitleNumber": None, "TitleName": None, "ChapterList": []})
    with pytest.raises(NotFound):
        await va.get_legislation_toc("99")
    ans["CoVSectionsGetListOfJson/1/999/"] = _R({"TitleNumber": None, "ArticleList": []})
    with pytest.raises(NotFound):
        await va.get_legislation_toc("1/999")


async def test_toc_wrong_chapter_answer(fake):
    _, ans = fake
    ans["CoVSectionsGetListOfJson/1/5/"] = _R(LIST)
    with pytest.raises(SourceError):
        await va.get_legislation_toc("1/5")


async def test_colon_section_is_quoted(fake):
    calls, ans = fake
    ans["CoVSectionsGetSectionDetailsJson/18.2-308.2%3A1/"] = _R(_detail("18.2-308.2:1", "18.2", "7"))
    p = await va.get_legislation_provision("18.2/7", "18.2-308.2:1")
    assert p.provision == "18.2-308.2:1" and calls[0].endswith("18.2-308.2%3A1/")


async def test_non_ascii_digits_are_refused_without_a_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom, raising=False)
    for id_, prov in (("1/2.1", "1-2٣"), ("1/２.1", "1-200"), ("１/2.1", "1-200")):
        with pytest.raises(BadRequest):
            await va.get_legislation_provision(id_, prov)


# Non-ASCII letters that str.upper() turns into ASCII (dotless i U+0131, long s U+017F, Kelvin sign U+212A)
# must be refused before upper-casing, with no request made.
_ODD_SECTIONS = ["1-200ı", "1-200ſ", "1-200K", "1-200.1ı", "1-200é", "1-200ß", "1-２00", "ſection 1-200",
                 "1-200 ", "§ 1-200ı", "1-200aı"]
_ODD_IDS = ["1/2.1ı", "1/2.1ſ", "1/2.1K", "1ı/2.1", "1/2.1é", "ſ", "2.2/37K", "1/2.1ıK"]


@pytest.mark.parametrize("bad", _ODD_SECTIONS)
async def test_non_ascii_letters_in_provision_make_no_request(bad, monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom, raising=False)
    with pytest.raises(BadRequest):
        await va.get_legislation_provision("1/2.1", bad)


@pytest.mark.parametrize("bad", _ODD_IDS)
async def test_non_ascii_letters_in_id_make_no_request(bad, monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom, raising=False)
    with pytest.raises(BadRequest):
        await va.get_legislation_provision(bad, "1-200")
    with pytest.raises(BadRequest):
        await va.get_legislation_toc(bad)


async def test_toc_skips_non_ascii_section_numbers_from_source(fake):
    calls, ans = fake
    d = {"TitleNumber": "1", "ChapterNum": "2.1", "ChapterName": "X", "TitleName": "T", "ArticleList": [
        {"SubPartList": [{"SectionList": [{"SectionNumber": "1-200ı", "SectionTitle": "bad"},
                                          {"SectionNumber": "1-200", "SectionTitle": "ok"}]}]}]}
    ans["CoVSectionsGetListOfJson/1/2.1/"] = _R(d)
    t = await va.get_legislation_toc("1/2.1")
    assert [e.provision for e in t.entries if e.provision] == ["1-200"]


async def test_normal_and_lowercase_ids_still_pass(fake):
    calls, ans = fake
    ans["CoVSectionsGetSectionDetailsJson/1-200/"] = _R(_detail())
    ans["CoVSectionsGetSectionDetailsJson/18.2-308.2%3A1/"] = _R(_detail("18.2-308.2:1", "18.2", "7"))
    assert (await va.get_legislation_provision("1/2.1", "1-200")).provision == "1-200"
    assert (await va.get_legislation_provision("1/2.1", "sec. 1-200")).provision == "1-200"
    assert (await va.get_legislation_provision("1/2.1", "§ 1-200")).provision == "1-200"
    assert (await va.get_legislation_provision("18.2/7", "18.2-308.2:1")).provision == "18.2-308.2:1"


@pytest.mark.parametrize("hostile", ["../../evil?x=1#", "2.1ı", "١", "2.1/x", ""])
@pytest.mark.parametrize("ident", ["1", "1/2.1"])
async def test_hostile_chapter_num_from_site_is_a_source_error(ident, hostile, fake):
    _, ans = fake
    ans["CoVSectionsGetSectionDetailsJson/1-200/"] = _R(_detail(chapter=hostile))
    with pytest.raises(SourceError) as e:
        await va.get_legislation_provision(ident, "1-200")
    assert not isinstance(e.value, (NotFound, BadRequest)) and "evil" not in str(e.value)


async def test_dotless_i_from_site_does_not_match_ascii_section(fake):
    _, ans = fake
    ans["CoVSectionsGetSectionDetailsJson/1-200I/"] = _R(_detail("1-200ı"))
    with pytest.raises(SourceError):
        await va.get_legislation_provision("1/2.1", "1-200I")
    ans["CoVSectionsGetSectionDetailsJson/1-200/"] = _R(_detail(title="1ı"))
    with pytest.raises(SourceError):
        await va.get_legislation_provision("1/2.1", "1-200")


async def test_toc_skips_non_ascii_chapter_article_and_subpart_numbers(fake):
    _, ans = fake
    ans["CoVChaptersGetListOfJson/1/"] = _R({"TitleNumber": "1", "TitleName": "T", "ChapterList": [
        {"ChapterNum": "١", "ChapterName": "bad"}, {"ChapterNum": "../x", "ChapterName": "bad2"},
        {"ChapterNum": "2.1", "ChapterName": "ok"}]})
    t = await va.get_legislation_toc("1")
    assert [e.title for e in t.entries] == ["Chapter 2.1. ok [1/2.1]"]
    ans["CoVSectionsGetListOfJson/1/2.1/"] = _R({"TitleNumber": "1", "TitleName": "T", "ChapterNum": "2.1",
        "ChapterName": "C", "ArticleList": [
            {"ArticleNum": "١", "ArticleName": "badart", "SubPartList": [
                {"SubPartNum": "٢", "SubPartName": "badsub", "SectionList": [
                    {"SectionNumber": "1-200", "SectionTitle": "ok"}]}]}]})
    t = await va.get_legislation_toc("1/2.1")
    # an unrecognised article or subpart number keeps a generic heading line, so the levels stay consistent
    assert [(e.title, e.level) for e in t.entries] == [
        ("Unrecognised unit", 0), ("Unrecognised unit", 1), ("\u00a7 1-200. ok", 2)]


# --- turned on (2026-12-01): redirects, throttle through the registry, SOURCE facts ---

def _mock_site(monkeypatch, handler):
    import httpx
    seen = []

    def h(request):
        seen.append(request)
        return handler(request)
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(h), follow_redirects=True))
    monkeypatch.setattr(_http, "_intervals", {va.HOST: 0})
    monkeypatch.setattr(_http, "_last_call", {})
    return seen


@pytest.mark.parametrize("location", ["https://evil.example/api/CoVSectionsGetSectionDetailsJson/1-200?key=SECRETKEY",
                                      "https://law.lis.virginia.gov/api/CoVSectionsGetSectionDetailsJson/1-200/",
                                      "/api/elsewhere"])
@pytest.mark.parametrize("status", [301, 302, 308])
async def test_redirect_is_never_followed_to_any_host(monkeypatch, location, status):
    import httpx
    seen = _mock_site(monkeypatch, lambda r: httpx.Response(status, headers={"Location": location}))
    with pytest.raises(SourceError) as e:
        await va.get_legislation_provision("1/2.1", "1-200")
    assert len(seen) == 1 and seen[0].url.host == va.HOST
    assert f"HTTP {status}" in str(e.value) and "not followed" in str(e.value)
    assert "SECRETKEY" not in str(e.value) and "evil.example" not in str(e.value)


async def test_redirect_on_a_contents_list_is_refused_too(monkeypatch):
    import httpx
    seen = _mock_site(monkeypatch, lambda r: httpx.Response(301, headers={"Location": "https://evil.example/x"}))
    for ident in ("1/2.1", "1"):
        with pytest.raises(SourceError):
            await va.get_legislation_toc(ident)
    assert [r.url.host for r in seen] == [va.HOST, va.HOST]


async def test_plain_answer_through_the_real_client_path_has_no_redirect_and_one_request(monkeypatch):
    import httpx
    seen = _mock_site(monkeypatch, lambda r: httpx.Response(200, json=_detail()))
    p = await va.get_legislation_provision("1/2.1", "1-200")
    assert p.provision == "1-200" and len(seen) == 1
    assert str(seen[0].url) == "https://law.lis.virginia.gov/api/CoVSectionsGetSectionDetailsJson/1-200/"


def test_registering_the_us_states_jurisdiction_sets_the_ten_second_delay_for_the_host(monkeypatch):
    from world_legal_mcp import registry
    from world_legal_mcp.jurisdictions import us_states as U
    monkeypatch.setattr(registry, "_all", {})
    monkeypatch.setattr(registry, "_aliases", {})
    monkeypatch.setattr(_http, "_intervals", {})
    registry.register(U.UnitedStatesStates())
    assert _http._intervals[va.HOST] == 10.0


def test_source_states_facts_not_permission():
    s = va.SOURCE
    assert s.licence.startswith("Not stated") and s.commercial_use is None and s.ai_use is None
    assert not s.needs_permission and s.official and s.auth == "none"
    for fact in ("not copyrighted material", "annotations", "30-147", "as the Commission may direct",
                 "30-34.10:3", "for resale without first applying", "state no terms of use",
                 "LIS API Terms of Service", "The Services are offered for your personal and non-commercial use only",
                 "apply to APIs that link or refer to the Terms", "carry no link to those Terms"):
        assert fact in s.licence
    assert "Crawl-delay 10" in s.rate_limit and "GPTBot" in s.rate_limit
    assert not {"real", "quiet"} & set(s.licence.lower().split())
    assert not any(c in s.licence + s.rate_limit for c in "→·")


# --- fixes after the check (D1, D2, D4) ---

def _toc_with(art, sections):
    return {"TitleNumber": "1", "TitleName": "T", "ChapterNum": "2.1", "ChapterName": "C",
            "ArticleList": [dict(art, SubPartList=[{"SubPartNum": "", "SubPartName": "", "SectionList": sections}])]}


async def test_unrecognised_article_number_keeps_a_plain_heading(fake):
    _, ans = fake
    ans["CoVSectionsGetListOfJson/1/2.1/"] = _R(_toc_with(
        {"ArticleNum": "7-X", "ArticleName": "Odd"}, [{"SectionNumber": "1-200", "SectionTitle": "ok"}]))
    t = await va.get_legislation_toc("1/2.1")
    assert [(e.title, e.level, e.provision) for e in t.entries] == [
        ("Article 7-X. Odd", 0, ""), ("\u00a7 1-200. ok", 1, "1-200")]


@pytest.mark.parametrize("num", ["../../x?k=1", "\u0661", "A" * 40, "<b>", "1/2"])
async def test_unsafe_unit_numbers_become_a_generic_line(num, fake):
    _, ans = fake
    ans["CoVSectionsGetListOfJson/1/2.1/"] = _R(_toc_with(
        {"ArticleNum": num, "ArticleName": "N"}, [{"SectionNumber": "1-200", "SectionTitle": "ok"}]))
    t = await va.get_legislation_toc("1/2.1")
    assert t.entries[0].title == "Unrecognised unit" and t.entries[0].level == 0
    assert t.entries[1].level == 1 and t.entries[1].provision == "1-200"
    assert num not in "".join(e.title for e in t.entries)


async def test_unrecognised_subpart_number_keeps_a_heading_and_levels(fake):
    _, ans = fake
    d = _toc_with({"ArticleNum": "1", "ArticleName": "A"}, [])
    d["ArticleList"][0]["SubPartList"] = [{"SubPartNum": "Q#", "SubPartName": "S", "SectionList": [
        {"SectionNumber": "1-200", "SectionTitle": "ok"}]}]
    ans["CoVSectionsGetListOfJson/1/2.1/"] = _R(d)
    t = await va.get_legislation_toc("1/2.1")
    assert [(e.title, e.level) for e in t.entries] == [
        ("Article 1. A", 0), ("Unrecognised unit", 1), ("\u00a7 1-200. ok", 2)]


async def test_toc_leaves_out_section_of_another_title_and_says_so(fake):
    _, ans = fake
    ans["CoVSectionsGetListOfJson/1/2.1/"] = _R(_toc_with(
        {"ArticleNum": "1", "ArticleName": "A"},
        [{"SectionNumber": "1-200", "SectionTitle": "ok"}, {"SectionNumber": "18.2-32", "SectionTitle": "other"},
         {"SectionNumber": "2.2-3700", "SectionTitle": "other2"}]))
    t = await va.get_legislation_toc("1/2.1")
    assert [e.provision for e in t.entries if e.provision] == ["1-200"]
    assert "2 entries were left out because their number does not belong to this title" in t.note
    ans["CoVSectionsGetListOfJson/1/2.1/"] = _R(_toc_with(
        {"ArticleNum": "1", "ArticleName": "A"}, [{"SectionNumber": "1-200", "SectionTitle": "ok"}]))
    assert "left out" not in (await va.get_legislation_toc("1/2.1")).note


NULL_DETAIL = {"TitleNumber": None, "TitleName": None, "ChapterList": None}
NULL_ROW = {"TitleNumber": None, "TitleName": None, "ChapterList": [
    {"ChapterNum": None, "ChapterName": None, "SectionNumber": None, "SectionTitle": None, "Body": None}]}


async def test_nonexistent_section_all_three_possible_answers_are_safe(monkeypatch):
    # unverified live: what .../CoVSectionsGetSectionDetailsJson/1-9999 answers. Each possible answer must end
    # in NotFound or SourceError, never in text.
    import httpx
    for body, exc in ((EMPTY_DETAIL, NotFound), (NULL_DETAIL, NotFound), (NULL_ROW, SourceError)):
        _mock_site(monkeypatch, lambda r, b=body: httpx.Response(200, json=b))
        with pytest.raises(exc) as e:
            await va.get_legislation_provision("1/2.1", "1-9999")
        assert (exc is NotFound) == isinstance(e.value, NotFound)
    _mock_site(monkeypatch, lambda r: httpx.Response(404))
    with pytest.raises(NotFound):
        await va.get_legislation_provision("1/2.1", "1-9999")
    loc = "https://law.lis.virginia.gov/api/CoVSectionsGetSectionDetailsJson/1-9999/other/"
    seen = _mock_site(monkeypatch, lambda r: httpx.Response(301, headers={"Location": loc}))
    with pytest.raises(SourceError) as e:
        await va.get_legislation_provision("1/2.1", "1-9999")
    assert not isinstance(e.value, NotFound) and len(seen) == 1 and "other" not in str(e.value)


async def test_live_shape_for_missing_section_is_not_found(monkeypatch):
    # seen live 2026-12-01 (va-paths.txt, request 4): 200 with null title and an empty chapter list
    import httpx
    seen = _mock_site(monkeypatch, lambda r: httpx.Response(
        200, text='{"TitleNumber":null,"TitleName":null,"ChapterList":[]}',
        headers={"content-type": "application/json; charset=utf-8"}))
    with pytest.raises(NotFound):
        await va.get_legislation_provision("1/2.1", "1-9999")
    assert len(seen) == 1 and str(seen[0].url).endswith("/1-9999/")


async def test_slashless_form_is_never_requested_and_a_301_on_the_slash_form_is_refused(monkeypatch):
    import httpx
    loc = "https://law.lis.virginia.gov/api/CoVSectionsGetSectionDetailsJson/1-200//"
    seen = _mock_site(monkeypatch, lambda r: httpx.Response(301, headers={"Location": loc}))
    with pytest.raises(SourceError) as e:
        await va.get_legislation_provision("1/2.1", "1-200")
    assert len(seen) == 1 and str(seen[0].url).endswith("/1-200/") and "HTTP 301" in str(e.value)
    assert "//" not in str(e.value).replace("https://", "")


async def test_every_request_url_has_trailing_slash_https_one_host_clean_segments(monkeypatch):
    import httpx
    from urllib.parse import unquote
    seen = _mock_site(monkeypatch, lambda r: httpx.Response(404))
    calls = [(va.get_legislation_provision, ("1/2.1", "1-200")),
             (va.get_legislation_provision, ("18.2/7", "18.2-308.2:1")),
             (va.get_legislation_toc, ("2.2",)), (va.get_legislation_toc, ("2.2/37",))]
    for fn, args in calls:
        with pytest.raises(NotFound):
            await fn(*args)
    assert len(seen) == len(calls)
    for r in seen:
        u = str(r.url)
        assert u.startswith("https://law.lis.virginia.gov/api/") and u.endswith("/") and r.url.scheme == "https"
        assert r.url.host == va.HOST and not r.url.query and not r.url.fragment
        segs = u[len("https://law.lis.virginia.gov/api/"):-1].split("/")
        assert all(sg and sg.isascii() and sg == _http.clean(sg) and "." != sg and ".." != sg for sg in segs)
        assert all(unquote(sg).isascii() and "/" not in unquote(sg) for sg in segs)


def test_docstring_claims_only_what_the_saved_logs_show():
    doc = va.__doc__
    assert "13 requests" not in doc and "13 requests" not in va.SOURCE.rate_limit
    assert "a 200 came back for each" not in doc and "(no 404)" not in doc
    for fact in ("va-check.txt", "va-paths.txt", "11 requests", "CoVTitlesGetListOfJson", "not used", "unverified",
                 "1-9999", "30-149", "Document Moved", "trailing slash", "varies"):
        assert fact in doc
    assert not {"real", "quiet"} & set(doc.lower().split())
    assert not any(c in doc for c in "\u2192\u00b7")
