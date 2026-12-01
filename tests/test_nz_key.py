"""New Zealand: the PCO key is handled safely and the XML is read correctly (offline, dummy key)."""
import httpx
import pytest

from world_legal_mcp import _http, registry
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.jurisdictions import nz

KEY = "dummy-nz-key-0123456789"
WID = "act_public_2001_7"
XML_URL = "https://www.legislation.govt.nz/act/public/2001/7/en/latest.xml"
XML = """<?xml version="1.0"?>
<act date.as.at="2026-01-02"><cover><title>Test Act 2001</title></cover><front><long-title><para><text>An Act to test things</text></para></long-title><preamble><heading>Preamble</heading><preamble-block><para><text>Whereas testing is wise:</text></para></preamble-block></preamble><pursuant><para><text>This is made under the Enabling Act.</text></para></pursuant></front><body><crosshead>Opening matters</crosshead>
<prov><label>1</label><heading>Title</heading><prov.body><subprov><label>1</label><para><text>This is the Test Act 2001.</text></para></subprov></prov.body></prov>
<prov><label>2</label><heading>Live two</heading><prov.body><subprov><label>1</label><para><text>A person must do the thing if&#8212;</text>
<label-para><label>a</label><para><text>it is red; or</text></para></label-para><label-para><label>b</label><para><text>it is blue.</text></para></label-para></para></subprov></prov.body></prov>
<prov deletion-status="repealed"><label>2</label><heading>Old two</heading><history><history-note>Section 2: repealed, on 1 January 2010, by section 9 of the Other Act 2009.</history-note></history></prov>
<prov><label>3</label><heading>Amends another Act</heading><prov.body><subprov><label>1</label><para><text>Section 5 of the Other Act is amended by inserting—</text></para>
<amend><prov><label>5A</label><heading>Quoted</heading><prov.body><subprov><para><text>QUOTED WORDING OF ANOTHER ACT</text></para></subprov></prov.body></prov></amend></subprov></prov.body></prov>
</body><schedule.group><schedule><label>1</label><heading>Forms</heading><schedule.provisions><para><text>Form text.</text></para></schedule.provisions></schedule></schedule.group></act>"""
VERSION = {"work_id": WID, "version_id": WID + "_en_2026-01-02", "title": "Test Act 2001",
           "formats": [{"type": "xml", "url": XML_URL},
                       {"type": "html", "url": "https://www.legislation.govt.nz/act/public/2001/7/en/latest/"}]}


class Pco:
    def __init__(self, key=KEY, waf=False, redirect=False, version=VERSION):
        self.key, self.waf, self.redirect, self.version, self.seen = key, waf, redirect, version, []

    def __call__(self, req: httpx.Request):
        self.seen.append(req)
        if self.waf:
            return httpx.Response(202, headers={"x-amzn-waf-action": "captcha"})
        if self.redirect:
            return httpx.Response(302, headers={"location": "https://evil.example/x"})
        if req.headers.get("x-api-key") != self.key:
            return httpx.Response(401, json={"error": "Invalid API key"})
        if req.url.path.startswith("/v0/versions/"):
            return httpx.Response(200, json=self.version)
        if req.url.path.endswith("/versions/"):
            return httpx.Response(200, json={"results": [self.version] if "2999" not in req.url.path else []})
        if req.url.path == "/v0/works/":
            return httpx.Response(200, json={"total": 1, "results": [{
                "work_id": WID, "act_type": "public", "act_status": "in_force",
                "latest_matching_version": {**self.version, "is_latest_version": True}}]})
        if req.url.host == "www.legislation.govt.nz":
            return httpx.Response(200, content=XML.encode(), headers={"content-type": "application/xml"})
        return httpx.Response(404)


async def pco_no_wait(url):
    pass


@pytest.fixture
def pco(monkeypatch):
    monkeypatch.setenv(nz.ENV, KEY)
    nz._docs.clear()
    m = Pco()
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(m)))

    async def no_wait(url):
        pass
    monkeypatch.setattr(_http, "_throttle", no_wait)
    return m


def use(monkeypatch, handler):
    nz._docs.clear()
    monkeypatch.setattr(_http, "_throttle", pco_no_wait)
    monkeypatch.setattr(_http, "_client", httpx.AsyncClient(transport=httpx.MockTransport(handler)))


def test_without_a_key_it_is_still_lexifina(monkeypatch):
    monkeypatch.delenv(nz.ENV, raising=False)
    j = registry.get("nz")
    assert type(j) is nz.NewZealand and j.via_lexifina and j.lexifina_legislation
    assert "Lexifina" in j.sources[0].name and "Lexifina" in j.notes and not j.samples
    assert not j.legislation_filters and any("Live official source" in g for g in j.gaps)


def test_with_a_key_it_is_official(monkeypatch):
    monkeypatch.setenv(nz.ENV, KEY)
    j = registry.get("nz")
    assert not j.via_lexifina and not j.lexifina_legislation and j.sources[0].name.startswith("New Zealand Legislation")
    assert j.samples["law_id"] == "act_public_2020_31" and "type" in j.legislation_filters
    assert KEY not in repr([j.sources, j.notes, j.gaps, j.samples])


async def test_key_goes_in_the_header_to_the_two_hosts_only(pco):
    j = registry.get("nz")
    await j.get_legislation_toc(WID)
    assert pco.seen and all(r.headers["x-api-key"] == KEY for r in pco.seen)
    assert {r.url.host for r in pco.seen} == {"api.legislation.govt.nz", "www.legislation.govt.nz"}
    assert all(KEY not in str(r.url) and r.url.scheme == "https" for r in pco.seen)
    assert not [r for r in pco.seen if r.url.host == "www.legislation.govt.nz" and r.url.query]


@pytest.mark.parametrize("url", [
    "http://api.legislation.govt.nz/v0/works/", "https://evil.example/v0/works/",
    "https://api.legislation.govt.nz.evil.example/x", "https://evilapi.legislation.govt.nz/x",
    "https://sub.api.legislation.govt.nz/x", "https://api.legislation.govt.nz@evil.example/x",
    "https://user:pw@api.legislation.govt.nz/x", "https://api.legislation.govt.nz:8443/x",
    "https://www.legislation.govt.nz/act/public/2001/7/en/latest.xml?x=1",
    "https://www.legislation.govt.nz/items/1", "https://api.legislation.govt.nz\\@evil.example/x"])
async def test_key_is_never_sent_elsewhere(pco, url):
    with pytest.raises(SourceError):
        await nz._get(url)
    assert not pco.seen


async def test_redirect_is_not_followed(monkeypatch, pco):
    m = Pco(redirect=True)
    use(monkeypatch, m)
    with pytest.raises(SourceError, match="redirected") as e:
        await registry.get("nz").get_legislation_toc(WID)
    assert len(m.seen) == 1 and KEY not in str(e.value)


async def test_wrong_key_names_the_variable(monkeypatch, pco):
    monkeypatch.setenv(nz.ENV, "wrong-key-value")
    with pytest.raises(SourceError, match=nz.ENV) as e:
        await registry.get("nz").search_legislation("tax", limit=5, page=1, filters={})
    assert "wrong-key-value" not in str(e.value) and KEY not in str(e.value)


async def test_waf_answer_is_an_error_without_retry(monkeypatch, pco):
    m = Pco(waf=True)
    use(monkeypatch, m)
    with pytest.raises(SourceError, match="firewall"):
        await registry.get("nz").get_legislation_toc(WID)
    assert len(m.seen) == 1 and m.seen[0].headers["user-agent"] == _http.get_client().headers["user-agent"]


async def test_toc_and_live_section_for_a_reused_number(pco):
    j = registry.get("nz")
    toc = await j.get_legislation_toc(WID)
    assert [e.provision for e in toc.entries if e.provision] == ["1", "2", "2 (repealed)", "3", "Schedule 1"]
    assert "As at 2026-01-02" in toc.note and "QUOTED" not in str(toc)
    p = await j.get_legislation_provision(WID, "s 2")
    assert "Live two" in p.text and "Old two" not in p.text and "(a) it is red; or" in p.text
    assert "not marked repealed" in p.note and p.as_of == "2026-01-02"
    old = await j.get_legislation_provision(WID, "2 (repealed)")
    assert "repealed, on 1 January 2010" in old.text
    sch = await j.get_legislation_provision(WID, "Schedule 1")
    assert "Form text." in sch.text


async def test_quoted_amendment_is_not_the_laws_own_section(pco):
    j = registry.get("nz")
    toc = await j.get_legislation_toc(WID)
    assert not any("5A" in e.title or "Quoted" in e.title for e in toc.entries)
    with pytest.raises(NotFound):
        await j.get_legislation_provision(WID, "5A")
    p = await j.get_legislation_provision(WID, "3")
    assert "> QUOTED WORDING OF ANOTHER ACT" in p.text   # shown as a quotation inside section 3
    assert "QUOTED WORDING" not in (await j.get_legislation_text(WID)).text.replace("> QUOTED WORDING", "")


async def test_as_at_comes_from_the_xml_and_is_checked_against_the_version_id(monkeypatch):
    monkeypatch.setenv(nz.ENV, KEY)
    use(monkeypatch, Pco(version={**VERSION, "version_id": WID + "_en_2025-05-05"}))
    p = await registry.get("nz").get_legislation_provision(WID, "1")
    assert p.as_of == "2026-01-02" and "version id says 2025-05-05" in p.note


async def test_agency_link_is_shown_not_fetched(monkeypatch):
    monkeypatch.setenv(nz.ENV, KEY)
    wid = "secondary-legislation_agency-drafted_2025_1"
    rec = {"work_id": wid, "title": "Agency Rules 2025", "formats": [{"type": "pdf", "url": "https://agency.example/rules.pdf"}]}
    m = Pco(version=rec)
    use(monkeypatch, m)
    with pytest.raises(SourceError, match="clause 8") as e:
        await registry.get("nz").get_legislation_toc(wid)
    assert "https://agency.example/rules.pdf" in str(e.value)
    assert all(r.url.host != "agency.example" for r in m.seen)


AGENCY = "secondary-legislation_agency-drafted_2025_1"


@pytest.mark.parametrize("ident", [AGENCY, AGENCY + "_en_2025-05-05"])
@pytest.mark.parametrize("call", ["toc", "text", "provision"])
async def test_agency_text_on_the_agencys_own_site_is_never_read(monkeypatch, ident, call):
    monkeypatch.setenv(nz.ENV, KEY)
    rec = {"work_id": AGENCY, "version_id": AGENCY + "_en_2025-05-05", "title": "Agency Rules 2025",
           "formats": [{"type": "xml", "url": "https://agency.example/rules.xml"}]}
    m = Pco(version=rec)
    use(monkeypatch, m)
    j = registry.get("nz")
    with pytest.raises(SourceError, match="does not read"):
        if call == "toc":
            await j.get_legislation_toc(ident)
        elif call == "text":
            await j.get_legislation_text(ident)
        else:
            await j.get_legislation_provision(ident, "1")
    assert all(r.url.host in ("api.legislation.govt.nz",) for r in m.seen)


async def test_agency_text_on_the_pco_site_is_read_with_the_warning(monkeypatch):
    monkeypatch.setenv(nz.ENV, KEY)
    rec = {**VERSION, "work_id": AGENCY, "formats": [{"type": "xml", "url": XML_URL}]}
    use(monkeypatch, Pco(version=rec))
    t = await registry.get("nz").get_legislation_text(AGENCY)
    assert "clause 8" in t.note and "This is the Test Act 2001." in t.text


@pytest.mark.parametrize("wid, number", [
    ("act_public_2020_31", "2020/31"),
    ("secondary-legislation_pco-drafted_2020_194", "2020/194"),
    ("secondary-legislation_pco-drafted_2023_~162", "2023/162"),
])
async def test_search_number_is_year_and_number_only(monkeypatch, wid, number):
    monkeypatch.setenv(nz.ENV, KEY)

    def handler(req):
        return httpx.Response(200, json={"total": 1, "results": [{
            "work_id": wid, "act_type": "public", "act_status": "in_force",
            "latest_matching_version": {**VERSION, "work_id": wid, "is_latest_version": True}}]})
    use(monkeypatch, handler)
    r = await registry.get("nz").search_legislation("x", limit=5, page=1, filters={"type": "act"})
    assert r.items[0].number == number   # no "SR " or "No " prefix: the API gives none


async def test_search_defaults_to_acts_and_secondary_and_unknown_id(pco):
    j = registry.get("nz")
    r = await j.search_legislation("test", limit=5, page=1, filters={})
    kinds = [q.url.params["legislation_type"] for q in pco.seen if q.url.path == "/v0/works/"]
    assert "act" in kinds and "secondary_legislation" in kinds and "bill" not in kinds
    assert r.items[0].id == WID and "Bills" in r.note
    with pytest.raises(NotFound):
        await j.get_legislation_toc("act_public_2999_1")
    with pytest.raises(BadRequest):
        await j.get_legislation_toc("../etc/passwd")
    with pytest.raises(BadRequest):
        await j.search_legislation("x", limit=5, page=1, filters={"type": "bill"})


async def test_text_has_front_matter_crossheads_and_unlabelled_parts(monkeypatch, pco):
    t = (await registry.get("nz").get_legislation_text(WID)).text
    for want in ("An Act to test things", "Whereas testing is wise:", "This is made under the Enabling Act.",
                 "**Opening matters**"):
        assert want in t, want
    toc = await registry.get("nz").get_legislation_toc(WID)
    assert "Opening matters" in [e.title for e in toc.entries]


async def test_missing_label_or_heading_does_not_crash(monkeypatch):
    xml = ('<act date.as.at="2026-01-02"><body><part><prov><prov.body><subprov><para><text>No label.</text></para>'
           '</subprov></prov.body></prov></part></body></act>')
    monkeypatch.setenv(nz.ENV, KEY)
    m = Pco()
    use(monkeypatch, lambda req: httpx.Response(200, content=xml.encode(), headers={"content-type": "application/xml"})
        if req.url.host == "www.legislation.govt.nz" else m(req))
    t = await registry.get("nz").get_legislation_text(WID)
    assert "No label." in t.text


@pytest.mark.parametrize("bad", ["key with space", "kéy-non-ascii", "tab\tkey", "line\nkey", "ключ"])
async def test_bad_characters_in_the_key_give_a_clean_error(monkeypatch, pco, bad):
    monkeypatch.setenv(nz.ENV, bad)
    m = pco
    with pytest.raises(SourceError, match=nz.ENV) as e:
        await registry.get("nz").search_legislation("tax", limit=5, page=1, filters={})
    shown = str(e.value)
    assert not m.seen and bad not in shown and repr(bad) not in shown
    assert "letters, digits" in shown
