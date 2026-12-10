"""Dated official text for France (`date`, Légifrance legiPart), with PISTE mocked at fr._call."""
import datetime

import pytest

from world_legal_mcp import server
from world_legal_mcp.jurisdictions import fr

TID = "LEGITEXT000006070721"


def ms(iso):
    return fr._epoch_ms(iso)


def article(aid, start, end, text, num="1240"):
    return {"id": aid, "num": num, "dateDebut": ms(start), "dateFin": ms(end), "intOrdre": 1,
            "content": f"<p>{text}</p>"}


def tree(vstart, vend, *arts):
    return {"id": f"{TID}_x", "title": "Code civil", "dateDebutVersion": ms(vstart),
            "dateFinVersion": ms(vend), "sections": [], "articles": list(arts)}


OLD = tree("2016-08-10", "2016-10-01", article("LEGIARTI_OLD", "1804-03-21", "2016-10-01", "texte ancien"))
NEW = tree("2016-10-01", "2999-01-01", article("LEGIARTI_NEW", "2016-10-01", "2999-01-01", "texte nouveau"))
FUTURE = tree("2029-01-01", "2999-01-01", article("LEGIARTI_FUT", "2029-01-01", "2999-01-01", "texte futur"))


class Resp:
    def __init__(self, status=200, data=None):
        self.status_code, self._d = status, data

    def json(self):
        return self._d


class Piste:
    def __init__(self):
        self.calls = []

    async def __call__(self, method, path, *, api, json=None, **kw):
        self.calls.append((path, json))
        if not path.endswith("legiPart"):
            return Resp(404)
        d = datetime.datetime.fromtimestamp(json["date"] / 1000, datetime.UTC).date().isoformat()
        if d < "1804-03-21":
            return Resp(400, {"message": "L'expression à valider est fausse."}) if d < "1800-01-01" \
                else Resp(200, {"id": f"{TID}_17-03-1804", "title": "Code civil"})   # empty skeleton
        if json["textId"].startswith("JORFTEXT"):
            return Resp(400)
        return Resp(200, FUTURE if d >= "2029-01-01" else NEW if d >= "2016-10-01" else OLD)


@pytest.fixture
def piste(monkeypatch):
    monkeypatch.setenv(fr.ENV_ID, "i")
    monkeypatch.setenv(fr.ENV_SECRET, "s")
    p = Piste()
    monkeypatch.setattr(fr, "_call", p)
    monkeypatch.setattr(fr, "_texts", {})
    monkeypatch.setattr(server, "_cache", {})
    return p


async def prov(date=None, tid=TID):
    return await server.get_legislation_provision("fr", tid, "Article 1240", **({"date": date} if date else {}))


async def test_proof_dates_exclusive_end_becomes_inclusive_last_day(piste):
    old, new = await prov("2016-09-30"), await prov("2016-10-01")
    assert "texte ancien" in old and "in force 1804-03-21 to 2016-09-30" in old and "LEGIARTI_OLD" in old
    assert "texte nouveau" in new and "in force from 2016-10-01, still current" in new
    assert "Asked for: 2016-09-30" in old


async def test_the_date_is_sent_as_epoch_ms_and_cached_per_date(piste):
    await prov("2016-09-30")
    await prov("2016-09-30")
    await prov("2016-10-01")
    sent = [c[1]["date"] for c in piste.calls]
    assert sent == [ms("2016-09-30"), ms("2016-10-01")]   # second call served from the dated cache


async def test_undated_still_asks_for_today_and_is_not_a_dated_cache_hit(piste):
    await prov("2016-09-30")
    out = await server.get_legislation_toc("fr", TID)
    assert "Version:" not in out
    assert piste.calls[-1][1]["date"] == ms(datetime.date.today().isoformat())


async def test_before_the_text_existed_400_and_empty_skeleton_are_both_not_found(piste):
    for d in ("1700-01-01", "1804-03-20"):
        out = await prov(d)
        assert out.startswith("Not found (fr)") and "no consolidated version of this text" in out, d


async def test_jorf_only_text_has_no_dated_versions_and_no_jorf_fallback(piste):
    out = await prov("2016-09-30", tid="JORFTEXT000000000001")
    assert out.startswith("Not found (fr)")
    assert not any(c[0].endswith("/consult/jorf") for c in piste.calls)


async def test_future_date_marks_scheduled_text(piste):
    out = await prov("2030-01-01")
    assert "texte futur" in out and "scheduled and not yet in force today" in out


async def test_article_missing_on_that_date(piste):
    out = await server.get_legislation_provision("fr", TID, "Article 9999", date="2016-09-30")
    assert out.startswith("Not found (fr)") and "on 2016-09-30" in out


async def test_toc_and_text_carry_the_text_version(piste):
    toc = await server.get_legislation_toc("fr", TID, date="2016-09-30")
    assert "in force 2016-08-10 to 2016-09-30" in toc
    text = await server.get_legislation_text("fr", TID, date="2016-09-30")
    assert "texte ancien" in text and "in force 2016-08-10 to 2016-09-30" in text


async def test_text_as_of_is_the_version_start_when_dated(piste):
    text = await server.get_legislation_text("fr", TID, date="2016-09-30")
    assert "Text as of: 2016-08-10" in text and f"Text as of: {datetime.date.today()}" not in text


async def test_no_article_version_covering_the_date_is_not_found_not_the_first_one(piste, monkeypatch):
    odd = tree("2016-08-10", "2016-10-01", article("LEGIARTI_LATER", "2020-01-01", "2999-01-01", "texte du futur"))

    async def call(method, path, *, api, json=None, **kw):
        return Resp(200, odd)

    monkeypatch.setattr(fr, "_call", call)
    out = await prov("2016-09-30")
    assert out.startswith("Not found (fr)") and "LEGIARTI_LATER" in out and "from 2020-01-01" in out
    assert "texte du futur" not in out
