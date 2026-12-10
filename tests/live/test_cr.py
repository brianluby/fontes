"""Live smoke tests against SINALEVI (sinalevi.go.cr). Needs network."""
from world_legal_mcp import server


async def test_cr_search_by_number_and_filters():
    out = await server.search_legislation("cr", "7472", filters={"type": "L"}, limit=5)
    assert "26481" in out and "Promoción de la Competencia" in out and "1994-12-20" in out
    bad = await server.search_legislation("cr", "ley", filters={"type": "XX"})
    assert bad.startswith("Bad request (cr)")


async def test_cr_provision_label_variants():
    for label in ("16 bis", "Artículo 16 BIS", "art. 16 bis"):
        out = await server.get_legislation_provision("cr", "26481", label)
        assert "Artículo 16 bis" in out, label
    for label in ("Transitorio I", "transitorio 1", "1 transitorio"):
        out = await server.get_legislation_provision("cr", "26481", label)
        assert "Transitorio I.-" in out, label


async def test_cr_id_variants_and_unknown():
    url = "https://pgrweb.go.cr/scij/Busqueda/Normativa/Normas/nrm_texto_completo.aspx?nValor1=1&nValor2=871"
    out = await server.get_legislation_provision("cr", url, "1")
    assert "Costa Rica es una República democrática" in out
    missing = await server.get_legislation_toc("cr", "99999999")
    assert "not found" in missing.lower()
    bad = await server.get_legislation_toc("cr", "Ley 7472")
    assert bad.startswith("Bad request (cr)")


async def test_cr_dated_codigo_penal_art57_in_2010_differs_from_today_and_before_the_first_version():
    old = await server.get_legislation_provision("cr", "5027", "57", date="2010-06-15")
    now = await server.get_legislation_provision("cr", "5027", "57")
    assert "Version 34 of" in old and "Text as of: 2010-05-12" in old and "Asked for: 2010-06-15" in old
    assert "inhabilitación absoluta" in old.lower() and old.split("###", 1)[1] != now.split("###", 1)[1]
    early = await server.get_legislation_provision("cr", "5027", "57", date="1960-01-01")
    assert early.startswith("Not found (cr)") and "1970-05-04" in early
