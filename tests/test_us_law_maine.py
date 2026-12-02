"""Offline tests for us_law/maine.py. The fixtures in tests/fixtures/us_law/maine_*.html are small invented stand-ins
that copy the structure of the Maine Legislature's statute pages (class names, footer line, IIS 404 page); none of
the text is statute text."""
from pathlib import Path

import httpx
import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound, SourceError
from world_legal_mcp.us_law import maine as me

FIX = Path(__file__).parent / "fixtures" / "us_law"
B = "https://legislature.maine.gov/statutes/"


def fx(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


ROUTES = {
    B + "17-A/title17-Asec201.html": fx("maine_sec_17A_201.html"),
    B + "17-A/title17-Asec205.html": fx("maine_sec_17A_205_repealed.html"),
    B + "17-A/title17-Ach9sec0.html": fx("maine_ch_17A_9.html"),
    B + "17-A/title17-Ach0sec0.html": fx("maine_title_17A.html"),
    B + "homepage.html": fx("maine_homepage.html"),
}
NOT_FOUND = fx("maine_missing_404.html")


def serve(monkeypatch, routes=None, default=(404, NOT_FOUND)):
    routes = ROUTES if routes is None else routes
    seen = []

    async def fake(url, **kw):
        seen.append(url)
        code, body = (200, routes[url]) if url in routes else default
        return httpx.Response(code, text=body, request=httpx.Request("GET", url))
    monkeypatch.setattr(_http, "get", fake)
    return seen


def test_interface():
    assert me.HOST == "legislature.maine.gov" and me.HOST in me.MIN_INTERVAL
    s = me.SOURCE
    assert s.official and s.auth == "none" and s.terms_url.endswith("/ros/LawsOfMaine/App/views/help.html")
    assert s.commercial_use is None and s.ai_use is None
    for quote in (me.RESERVATION, "has not been officially certified by the Secretary of State",
                  "Refer to the Maine Revised Statutes Annotated and supplements for certified text"):
        assert quote in s.warning
    assert me.RESERVATION == "All copyrights and other rights to statutory text are reserved by the State of Maine."
    assert me.RESERVATION in s.licence


def test_no_search_and_no_whole_text():
    assert not hasattr(me, "search_legislation") and not hasattr(me, "get_legislation_text")


async def test_section_parsed(monkeypatch):
    seen = serve(monkeypatch)
    p = await me.get_legislation_provision("17-A", "201")
    assert seen == [B + "17-A/title17-Asec201.html"] and p.url == seen[0]
    assert p.provision == "201" and p.law_id == "17-A"
    assert p.text.startswith("**§201. Sample heading**")
    assert "1. A person does a sample thing if the person:" in p.text
    assert "A. Does the first sample act;" in p.text and "[PL 2001, c. 1, §1 (AMD).]" in p.text
    assert "2. See chapter 63." in p.text
    assert "SECTION HISTORY" in p.text and "PL 1975, c. 499, §1 (NEW)." in p.text
    assert p.text.index("2. See") < p.text.index("SECTION HISTORY")
    assert p.law_title == ("Maine Revised Statutes, Title 17-A: SAMPLE CODE, Part 2: SAMPLE PART, "
                           "Chapter 9: SAMPLE CHAPTER")
    assert p.as_of == "2026-10-05"
    assert "Data for this page extracted on 10/05/2026 17:28:28." in p.note


async def test_rights_reservation_and_uncertified_are_in_every_answer_note(monkeypatch):
    serve(monkeypatch)
    for t in (await me.get_legislation_provision("17-A", "201"), await me.get_legislation_provision("17-A", "205"),
              await me.get_legislation_toc("17-A"), await me.get_legislation_toc("17-A/9"),
              await me.get_legislation_toc("titles")):
        assert me.RESERVATION in t.note and me.UNCERTIFIED in t.note


@pytest.mark.parametrize("label", ["201", "§201", "§ 201", "17-A MRSA 201", "17-A MRSA §201", "sec. 201", " 201. "])
async def test_provision_label_forms(monkeypatch, label):
    seen = serve(monkeypatch)
    p = await me.get_legislation_provision("17-a", label)
    assert seen == [B + "17-A/title17-Asec201.html"] and p.provision == "201"


async def test_chapter_id_accepted_when_section_is_in_it(monkeypatch):
    serve(monkeypatch)
    p = await me.get_legislation_provision("17-A/9", "201")
    assert p.provision == "201"


async def test_chapter_id_with_other_chapter_is_refused(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(BadRequest):
        await me.get_legislation_provision("17-A/11", "201")


async def test_repealed_section(monkeypatch):
    serve(monkeypatch)
    p = await me.get_legislation_provision("17-A", "205")
    assert p.text.startswith("**§205. Sample repealed**") and "(REPEALED)" in p.text
    assert "PL 1977, c. 510, §42 (RP)." in p.text
    assert "repealed" in p.note


async def test_missing_section_is_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await me.get_legislation_provision("17-A", "99999")


async def test_wrong_section_page_is_never_returned(monkeypatch):
    routes = {**ROUTES, B + "17-A/title17-Asec201.html": ROUTES[B + "17-A/title17-Asec205.html"]}
    serve(monkeypatch, routes)
    with pytest.raises(SourceError):
        await me.get_legislation_provision("17-A", "201")


async def test_page_of_another_title_is_refused(monkeypatch):
    other = ROUTES[B + "17-A/title17-Asec201.html"].replace("Title 17-A: SAMPLE CODE", "Title 17: OTHER")
    serve(monkeypatch, {**ROUTES, B + "17-A/title17-Asec201.html": other})
    with pytest.raises(SourceError):
        await me.get_legislation_provision("17-A", "201")


@pytest.mark.parametrize("body", ["<html><body>Please enable JavaScript</body></html>", ""])
async def test_page_not_in_the_expected_shape_is_a_source_error(monkeypatch, body):
    serve(monkeypatch, {B + "17-A/title17-Asec201.html": body})
    with pytest.raises(SourceError):
        await me.get_legislation_provision("17-A", "201")


@pytest.mark.parametrize("status", [403, 500, 301])
async def test_other_statuses_are_source_errors_and_not_retried(monkeypatch, status):
    seen = serve(monkeypatch, {}, default=(status, "x"))
    with pytest.raises(SourceError) as e:
        await me.get_legislation_provision("17-A", "201")
    assert e.value.status == status and len(seen) == 1


async def test_network_failure_is_reported(monkeypatch):
    async def fake(url, **kw):
        raise httpx.ConnectTimeout("t")
    monkeypatch.setattr(_http, "get", fake)
    with pytest.raises(SourceError):
        await me.get_legislation_toc("17-A")


@pytest.mark.parametrize("id_, label", [("17-A", "201 x"), ("17-A", "20/1"), ("17-A", ""), ("17-A", "../201"),
                                        ("17-A", "17 MRSA 201"), ("17-A", "abc"), ("17-A", "1-"),
                                        ("17A", "201"), ("", "201"), ("17-A/", "201"), ("17-A/9/1", "201"),
                                        ("../1", "1"), ("1-a-b", "1"), ("titles", "201"), ("123", "1")])
async def test_bad_shapes_make_no_request(monkeypatch, id_, label):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await me.get_legislation_provision(id_, label)


@pytest.mark.parametrize("id_", ["", "17A", "../1", "17-A/9/1", "1/", "x", "17-A/../1"])
async def test_bad_toc_ids_make_no_request(monkeypatch, id_):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await me.get_legislation_toc(id_)


async def test_toc_titles(monkeypatch):
    seen = serve(monkeypatch)
    t = await me.get_legislation_toc("titles")
    assert seen == [B + "homepage.html"]
    assert [e.title for e in t.entries] == ["TITLE 1: GENERAL PROVISIONS [1]", "TITLE 17-A: SAMPLE CODE [17-A]"]


async def test_toc_title(monkeypatch):
    seen = serve(monkeypatch)
    t = await me.get_legislation_toc("17-a")
    assert seen == [B + "17-A/title17-Ach0sec0.html"] and t.id == "17-A"
    assert t.title == "Maine Revised Statutes, Title 17-A: SAMPLE CODE"
    assert [(e.title, e.level) for e in t.entries] == [
        ("Part 1: SAMPLE PART ONE", 0), ("Chapter 1: PRELIMINARY §1 - §19-A [17-A/1]", 1),
        ("Part 2: SAMPLE PART TWO", 0), ("Chapter 9: SAMPLE CHAPTER §201 - §213 [17-A/9]", 1)]


async def test_toc_chapter(monkeypatch):
    seen = serve(monkeypatch)
    t = await me.get_legislation_toc("17-A/9")
    assert seen == [B + "17-A/title17-Ach9sec0.html"] and t.id == "17-A/9"
    assert [e.provision for e in t.entries] == ["201", "205", "207-A"]
    assert t.entries[1].title == "17-A §205. Sample repealed (REPEALED)"


async def test_toc_missing_title_is_not_found(monkeypatch):
    serve(monkeypatch)
    with pytest.raises(NotFound):
        await me.get_legislation_toc("99")


async def test_toc_link_leaving_the_folder_is_refused(monkeypatch):
    bad = ROUTES[B + "17-A/title17-Ach9sec0.html"].replace("./title17-Asec201.html", "https://evil.example/x.html")
    serve(monkeypatch, {**ROUTES, B + "17-A/title17-Ach9sec0.html": bad})
    with pytest.raises(SourceError):
        await me.get_legislation_toc("17-A/9")
