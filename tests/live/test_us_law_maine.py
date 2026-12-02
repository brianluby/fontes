"""Live checks of us_law/maine.py against the Maine Legislature's statutes pages (8 requests to
legislature.maine.gov when the whole file runs; run only this file, and stop at the first 403 or challenge page).

Requests: test_provision 1 (17-A 201), test_title_one 1 (1 section 1), test_repealed_section 1 (17-A 205),
test_wrong_section_never_returned 1 (17-A 202), test_missing_section 1 (1 section 99999), test_toc_chapter 1,
test_toc_title 1, test_toc_titles 1. The bad-shape and note tests make no request. Limit: 15 per host per file.
Spacing is the project default (robots.txt has no Crawl-delay), set below.

Phrases come from the pages saved on 2026-12-02 (title 17-A section 201, section 205, chapter 9 contents, title 17-A
contents, list of titles, title 1 section 1) and from the disclaimer page. A missing section answered HTTP 404 (title 1
section 99999). UNVERIFIED (never seen live): the page of 17-A section 202 (only its line "Felony murder" on the chapter
contents page is saved), so that test checks structure and that no text of 201 is returned; the runner confirms.
The site's "SECTION HISTORY" text and the extraction line change when the site is refreshed; the tests check the
words "SECTION HISTORY" and "Data for this page extracted on", not the date.
"""
from datetime import datetime, timezone

import pytest

from world_legal_mcp import _http
from world_legal_mcp.base import BadRequest, NotFound
from world_legal_mcp.us_law import maine as me

_http.set_min_interval(me.HOST, me.MIN_INTERVAL[me.HOST])


@pytest.fixture(autouse=True)
def _log_requests(monkeypatch):
    """Print one line per request (UTC time just before sending, URL, status) to show the spacing.
    Never prints a header, a body or a key."""
    for name in ("get", "post"):
        real = getattr(_http, name)

        def wrap(url, *a, _real=real, **k):
            async def run():
                t = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
                try:
                    r = await _real(url, *a, **k)
                except Exception as e:
                    print(f"REQ {t} {url} -> {type(e).__name__}")
                    raise
                print(f"REQ {t} {url} -> {r.status_code}")
                return r
            return run()
        monkeypatch.setattr(_http, name, wrap)


def _rights(x):
    assert me.RESERVATION in x.note and me.UNCERTIFIED in x.note


async def test_provision():
    p = await me.get_legislation_provision("17-A", "201")
    assert p.provision == "201" and p.law_id == "17-A"
    assert p.text.startswith("**§201. Murder**")
    assert "A person is guilty of murder if the person:" in p.text
    assert "Intentionally or knowingly causes the death of another human being;" in p.text
    assert "SECTION HISTORY" in p.text
    assert p.url == "https://legislature.maine.gov/statutes/17-A/title17-Asec201.html"
    assert "MAINE CRIMINAL CODE" in p.law_title and "Chapter 9: OFFENSES AGAINST THE PERSON" in p.law_title
    assert p.as_of[:2] == "20" and "Data for this page extracted on" in p.note
    _rights(p)


async def test_title_one():
    p = await me.get_legislation_provision("1", "1")
    assert p.text.startswith("**§1. Extent of sovereignty and jurisdiction**")
    assert "The jurisdiction and sovereignty of the State extend to all places within its boundaries" in p.text
    assert "SECTION HISTORY" in p.text
    _rights(p)


async def test_repealed_section():
    p = await me.get_legislation_provision("17-A/9", "205")
    assert p.text.startswith("**§205. Criminal homicide in the 5th degree**") and "(REPEALED)" in p.text
    assert "repealed" in p.note
    _rights(p)


async def test_wrong_section_never_returned():
    p = await me.get_legislation_provision("17-A", "202")
    assert p.provision == "202" and p.text.startswith("**§202.")
    assert p.url.endswith("/17-A/title17-Asec202.html")
    assert "§201. Murder" not in p.text and "A person is guilty of murder if the person:" not in p.text


async def test_missing_section():
    with pytest.raises(NotFound):
        await me.get_legislation_provision("1", "99999")


async def test_toc_chapter():
    t = await me.get_legislation_toc("17-A/9")
    assert t.id == "17-A/9" and "OFFENSES AGAINST THE PERSON" in t.title
    assert t.entries[0].provision == "201" and t.entries[0].title == "17-A §201. Murder"
    assert {"201", "202", "205", "207-A"} <= {e.provision for e in t.entries}
    assert any(e.title == "17-A §205. Criminal homicide in the 5th degree (REPEALED)" for e in t.entries)
    _rights(t)


async def test_toc_title():
    t = await me.get_legislation_toc("17-A")
    assert t.id == "17-A" and t.title == "Maine Revised Statutes, Title 17-A: MAINE CRIMINAL CODE"
    assert any(e.title == "Part 2: SUBSTANTIVE OFFENSES" for e in t.entries)
    assert any(e.title == "Chapter 9: OFFENSES AGAINST THE PERSON §201 - §213 [17-A/9]" for e in t.entries)
    _rights(t)


async def test_toc_titles():
    t = await me.get_legislation_toc("titles")
    assert "TITLE 1: GENERAL PROVISIONS [1]" in [e.title for e in t.entries]
    assert "TITLE 17-A: MAINE CRIMINAL CODE [17-A]" in [e.title for e in t.entries]
    _rights(t)


def test_source_quotes_the_rights_reservation():
    assert me.RESERVATION in me.SOURCE.warning and me.RESERVATION in me.SOURCE.licence
    assert "has not been officially certified by the Secretary of State" in me.SOURCE.warning


@pytest.mark.parametrize("id_, label", [("17-A", "201 x"), ("17-A", "../201"), ("17-A", ""), ("17A", "201"),
                                        ("", "201"), ("17-A/9/1", "201"), ("titles", "201")])
async def test_bad_shapes_make_no_request(monkeypatch, id_, label):
    async def boom(*a, **k):
        raise AssertionError("a request was made")
    monkeypatch.setattr(_http, "get", boom)
    with pytest.raises(BadRequest):
        await me.get_legislation_provision(id_, label)
