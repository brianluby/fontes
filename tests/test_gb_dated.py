"""Dated official text for the United Kingdom (`date`), with legislation.gov.uk mocked."""
import datetime

import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import gb

TODAY = datetime.date.today().isoformat()
NS = ('xmlns="http://www.legislation.gov.uk/namespaces/legislation" '
      'xmlns:ukm="http://www.legislation.gov.uk/namespaces/metadata" '
      'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dct="http://purl.org/dc/terms/"')
# (first day, printed end = the next version's start or "", text)
VERSIONS = [
    ("1991-02-01", "1991-02-02", "text of 1991"),
    ("2009-12-17", "2010-01-12", "text of 2010"),
    ("2026-11-18", "", "text of today"),
]
EFFECTS = "<ukm:UnappliedEffects><ukm:UnappliedEffect/><ukm:UnappliedEffect/></ukm:UnappliedEffects>"


def clml(path: str, ident_date: str, v, effects=EFFECTS) -> bytes:
    start, end, body = v
    end_attr = f' RestrictEndDate="{end}"' if end else ""
    # the Body and the section can carry other ranges: they must not be used
    return (f'<Legislation {NS} RestrictStartDate="{start}"{end_attr}>'
            f'<ukm:Metadata><dc:title>Road Traffic Act 1988</dc:title>'
            f'<dc:identifier>http://www.legislation.gov.uk/{path}/{ident_date}</dc:identifier>'
            f'<dct:valid>2026-12-02</dct:valid>{effects}</ukm:Metadata>'
            f'<Primary><Body RestrictStartDate="1900-01-01" RestrictEndDate="2999-01-01">'
            f'<P1group RestrictStartDate="1900-01-01"><Title>Heading</Title>'
            f'<P1><Pnumber>6</Pnumber><P1para><Text>{body}</Text></P1para></P1></P1group>'
            f'</Body></Primary><Contents><ContentsItem DocumentURI="http://www.legislation.gov.uk/ukpga/1988/52/section/6">'
            f'<ContentsNumber>6</ContentsNumber><ContentsTitle>Heading</ContentsTitle></ContentsItem></Contents>'
            f'</Legislation>').encode()


class Resp:
    def __init__(self, status, url, content=b""):
        self.status_code, self.url, self.content = status, url, content


class Site:
    """legislation.gov.uk for ukpga/1988/52 s 6 (first dated version 1991-02-01; the law is from 1988)."""

    def __init__(self):
        self.calls = []

    async def __call__(self, url, **kw):
        self.calls.append(url)
        assert url.endswith("/data.xml")
        parts = url[len("https://www.legislation.gov.uk/"):-len("/data.xml")].split("/")
        date = parts[-1] if len(parts[-1]) == 10 and parts[-1][4] == "-" else ""
        path = "/".join(parts[:-1] if date else parts)
        if path.startswith("ukpga/1988/52/contents") or path.startswith("ukpga/1988/52/section/6"):
            pass
        elif path.startswith("uksi/1986/1078"):   # exists today; no dated text before 2005
            if date:
                return Resp(404, url, b"<html>not found</html>")
        elif path.startswith("ukpga/1988/52"):
            pass
        else:
            return Resp(404, url, b"<html>not found</html>")
        if not date:
            return Resp(200, url, clml(path, "", VERSIONS[-1]))
        if date < "1988-11-15":
            return Resp(404, url, b"<html>not found</html>")
        if date < "1991-02-01":   # the site's 307 to the first version
            return Resp(200, f"https://www.legislation.gov.uk/{path}/1991-02-01/data.xml",
                        clml(path, "1991-02-01", VERSIONS[0]))
        v = [x for x in VERSIONS if x[0] <= date][-1]
        return Resp(200, url, clml(path, date, v))


@pytest.fixture
def site(monkeypatch):
    s = Site()
    monkeypatch.setattr(gb, "get", s)
    monkeypatch.setattr(gb, "_xml_cache", {})
    monkeypatch.setattr(gb, "_dated_cache", {})
    monkeypatch.setattr(server, "_cache", {})
    return s


async def prov(date=None, law="ukpga/1988/52"):
    return await server.get_legislation_provision("gb", law, "s.6", **({"date": date} if date else {}))


async def test_dated_provision_is_the_version_in_force_with_the_sites_range(site):
    out = await prov("2010-01-01")
    assert "text of 2010" in out and "text of 1991" not in out
    assert "Version: Point-in-time version (ukpga/1988/52/2009-12-17), in force 2009-12-17 to 2010-01-11" in out
    assert "(dates of the whole law's version; this provision may not have changed)" in out
    assert "- Asked for: 2010-01-01" in out
    assert "- Text as of: 2009-12-17" in out
    assert "- Version page: https://www.legislation.gov.uk/ukpga/1988/52/section/6/2009-12-17" in out
    assert "Source: https://www.legislation.gov.uk/ukpga/1988/52/section/6/2010-01-01" in out
    assert site.calls == ["https://www.legislation.gov.uk/ukpga/1988/52/section/6/2010-01-01/data.xml"]


async def test_the_printed_end_is_the_next_start_so_the_last_day_is_one_earlier(site):
    # the site answers 2010-01-11 with the version printed 2009-12-17..2010-01-12 and 2010-01-12 with the next
    VERSIONS.insert(2, ("2010-01-12", "2026-11-18", "text of 2010b"))
    try:
        a = await prov("2010-01-11")
        b = await prov("2010-01-12")
    finally:
        VERSIONS.pop(2)
    assert "in force 2009-12-17 to 2010-01-11" in a and "text of 2010b" not in a
    assert "in force 2010-01-12 to 2026-11-17" in b and "text of 2010b" in b


async def test_the_one_day_version_at_the_basedate(site):
    out = await prov("1991-02-01")
    assert "text of 1991" in out and "in force 1991-02-01 to 1991-02-01" in out


async def test_the_unapplied_changes_are_flagged(site):
    out = await prov("2010-01-01")
    assert "legislation.gov.uk lists 2 changes to this law that its editors have not applied" in out


async def test_no_note_when_nothing_is_unapplied(site, monkeypatch):
    orig = site.__call__

    async def bare(url, **kw):
        r = await orig(url, **kw)
        r.content = r.content.replace(b"<ukm:UnappliedEffect/>", b"")
        return r
    monkeypatch.setattr(gb, "get", bare)
    assert "have not applied" not in await prov("2010-01-01")


async def test_before_the_basedate_is_not_found_not_the_redirected_text(site):
    out = await prov("1990-01-01")
    assert out.startswith("Not found (gb): The source holds no version of this law for 1990-01-01")
    assert "the first point-in-time version, from 1991-02-01" in out
    assert "text of 1991" not in out
    toc = await server.get_legislation_toc("gb", "ukpga/1988/52", date="1990-12-31")
    assert toc.startswith("Not found (gb)") and "from 1991-02-01" in toc


async def test_an_instrument_that_answers_404_for_early_dates_is_not_found(site):
    out = await prov("1999-01-01", law="uksi/1986/1078")
    assert out.startswith("Not found (gb): The source holds no version of this law for 1999-01-01")
    assert "did not exist yet" in out


async def test_before_the_law_existed_is_not_found(site):
    out = await prov("1985-01-01")
    assert out.startswith("Not found (gb): The source holds no version of this law for 1985-01-01")


async def test_a_wrong_law_id_is_the_usual_not_found_not_a_dated_one(site):
    out = await prov("2010-01-01", law="ukpga/1900/999")
    assert out.startswith("Not found (gb): legislation.gov.uk has no")
    assert "holds no version" not in out


async def test_a_start_after_the_date_asked_is_never_returned(site, monkeypatch):
    async def clamped(url, **kw):   # an instrument whose first version starts after the date asked
        return Resp(200, url, clml("uksi/1998/1833/regulation/4", "1998-09-30", ("1998-10-01", "", "first")))
    monkeypatch.setattr(gb, "get", clamped)
    out = await prov("1998-09-30", law="uksi/1998/1833")
    assert out.startswith("Not found (gb)") and "from 1998-10-01" in out and "first" not in out.split("from 1998-10-01")[-1]


async def test_a_future_date_is_todays_text_in_force_never_scheduled(site):
    out = await prov("2099-01-01")
    assert "text of today" in out
    assert "in force from 2026-11-18, still current" in out
    assert "scheduled" not in out
    assert f"2099-01-01 is after today ({TODAY}); this is the text in force today" in out


async def test_the_regulation_path_loses_the_date_the_identifier_ends_in(site):
    out = await prov("2010-01-01")
    assert "# Road Traffic Act 1988: section/6" in out and "section/6/2010-01-01" not in out.split("\n")[0]


async def test_toc_and_text_take_the_date(site):
    toc = await server.get_legislation_toc("gb", "ukpga/1988/52", date="2010-01-01")
    assert "Version: Point-in-time version (ukpga/1988/52/2009-12-17), in force 2009-12-17 to 2010-01-11" in toc
    assert "(dates of the whole law's version" not in toc
    assert "https://www.legislation.gov.uk/ukpga/1988/52/contents/2010-01-01/data.xml" in site.calls
    text = await server.get_legislation_text("gb", "ukpga/1988/52", date="2010-01-01")
    assert "text of 2010" in text and "Asked for: 2010-01-01" in text
    assert "https://www.legislation.gov.uk/ukpga/1988/52/2010-01-01/data.xml" in site.calls


async def test_a_dated_call_never_gets_the_undated_parse_and_the_reverse(site):
    today = await prov()
    dated = await prov("2010-01-01")
    again = await prov()
    assert "text of today" in today and "text of 2010" in dated and again == today
    assert "Version:" not in today


async def test_undated_calls_do_not_ask_for_a_date(site):
    await prov()
    assert site.calls == ["https://www.legislation.gov.uk/ukpga/1988/52/section/6/data.xml"]
