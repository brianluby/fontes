from world_legal_mcp.jurisdictions import al


def test_amending_act_is_flagged():
    a = {"title": "PËR DISA SHTESA DHE NDRYSHIME NË LIGJIN NR.7850, DATË 29.7.1994, “KODI CIVIL”"}
    assert "AMENDING" in al._amending_warning(a)
    assert al._amending_warning({"title": "Kodi i Procedurave Administrative"}) == ""


def test_generic_unifying_words_known():
    assert {"unifikues", "njesues"} <= al._GENERIC


def test_base_code_query_points_to_real_id():
    assert "122412" in al._base_law_note("Kodi Civil")
    assert "122412" in al._base_law_note("ligj 7850")
    assert "123442" in al._base_law_note("Kushtetuta")
    assert "122686" in al._base_law_note("kodi penal")
    assert "122665" in al._base_law_note("Kodi i Punës")
    assert "NOT AVAILABLE" not in al._base_law_note("Kodi Civil")
    assert "122665" not in al._base_law_note("Kodi Civil")
    assert al._base_law_note("Kodi i Procedurave Administrative") == ""


def test_amending_warning_points_to_base_id_and_keeps_warning():
    a = {"title": "PËR DISA SHTESA DHE NDRYSHIME NË LIGJIN NR.7850, DATË 29.7.1994, “KODI CIVIL”"}
    w = al._amending_warning(a)
    assert "AMENDING" in w and "122412" in w and "not in QBZ" not in w
    other = al._amending_warning({"title": "Për disa ndryshime në ligjin nr. 9901, datë 14.4.2008"})
    assert "AMENDING" in other and "id " not in other


def test_jurisdiction_text_has_no_stale_missing_claim():
    j = al.Albania
    assert "missing" not in j.notes.split("Case law")[0]
    assert not any("not in QBZ" in g for g in j.gaps)


def test_act_rank_puts_base_law_before_amending_order():
    q = al._fold("Për mbrojtjen e të dhënave personale")
    law = {"type": "Ligj", "number": "124", "date": "2024-12-19", "kind": "Akt bazë",
           "title": "Për mbrojtjen e të dhënave personale"}
    order = {"type": "Urdhër", "number": "35", "date": "2021-03-31", "kind": "Akt ndryshues",
             "title": "Për një ndryshim ... Mbrojtjen e të Dhënave Personale"}
    assert sorted([order, law], key=lambda a: al._act_rank(a, q))[0] is law
