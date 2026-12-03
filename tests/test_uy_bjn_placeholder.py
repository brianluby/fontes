import asyncio
from pathlib import Path

import pytest

import world_legal_mcp.jurisdictions.uy as m
from world_legal_mcp.base import SourceError

PAGE = (Path(__file__).parent / "fixtures" / "uy_bjn_placeholder.html").read_text()


def test_placeholder_page_says_bjn_is_being_replaced(monkeypatch):
    class R:
        status_code = 200
        text = PAGE

    async def get(url, **kw):
        return R()
    monkeypatch.setattr(m._http, "get", get)
    with pytest.raises(SourceError, match="new BJN"):
        asyncio.run(m._bjn_open())
