from catalogo import validar_catalogo


def test_catalogo_integro(catalogo):
    rel = validar_catalogo(catalogo)
    assert rel.aprovado, rel.para_dict()
    assert rel.contar("aviso") == 0, rel.para_dict()


def test_catalogo_tem_as_tres_abordagens(catalogo):
    abordagens = {d["classificacao"]["abordagem"] for d in catalogo.desenhos.values()}
    assert abordagens == {"quantitativa", "qualitativa", "mista"}


def test_perfil_geral_cobre_todos_os_desenhos(catalogo):
    assert set(catalogo.perfis["geral"]["desenhos_tipicos"]) == set(catalogo.desenhos)
