from conftest import gravar
from validar_projeto import validar_diretorio


def test_exemplo_aprovado(projeto_exemplo, catalogo):
    rel = validar_diretorio(projeto_exemplo, exigir_desenho=True, cat=catalogo)
    assert rel.aprovado, rel.para_dict()
    assert rel.contar("aviso") == 0


def _com_desenho(proj, desenho):
    gravar(proj / "desenho.yaml", desenho)
    return proj


def test_desenho_ausente_quando_exigido(projeto_exemplo, catalogo):
    (projeto_exemplo / "desenho.yaml").unlink()
    assert validar_diretorio(projeto_exemplo, cat=catalogo).aprovado
    rel = validar_diretorio(projeto_exemplo, exigir_desenho=True, cat=catalogo)
    assert "DS-AUSENTE" in rel.codigos("erro")


def test_area_invalida(projeto_exemplo, catalogo):
    import yaml
    p = yaml.safe_load((projeto_exemplo / "projeto.yaml").read_text(encoding="utf-8"))
    p["area"] = "astrologia"
    gravar(projeto_exemplo / "projeto.yaml", p)
    assert "PJ-AREA" in validar_diretorio(projeto_exemplo, cat=catalogo).codigos("erro")


def test_desenho_desconhecido(projeto_exemplo, desenho_exemplo, catalogo):
    desenho_exemplo["desenho"]["id"] = "inventado"
    rel = validar_diretorio(_com_desenho(projeto_exemplo, desenho_exemplo), cat=catalogo)
    assert "DS-ID-DESCONHECIDO" in rel.codigos("erro")


def test_personalizado_exige_descricao(projeto_exemplo, desenho_exemplo, catalogo):
    desenho_exemplo["desenho"]["id"] = "personalizado"
    rel = validar_diretorio(_com_desenho(projeto_exemplo, desenho_exemplo), cat=catalogo)
    assert "DS-PERSONALIZADO-SEM-DESCRICAO" in rel.codigos("erro")


def test_ameaca_sem_mitigacao(projeto_exemplo, desenho_exemplo, catalogo):
    desenho_exemplo["ameacas_validade"][0]["mitigacao"] = ""
    rel = validar_diretorio(_com_desenho(projeto_exemplo, desenho_exemplo), cat=catalogo)
    assert "DS-AMEACA-SEM-MITIGACAO" in rel.codigos("erro")


def test_ameacas_tipicas_ausentes_avisam(projeto_exemplo, desenho_exemplo, catalogo):
    desenho_exemplo["ameacas_validade"] = desenho_exemplo["ameacas_validade"][:1]
    rel = validar_diretorio(_com_desenho(projeto_exemplo, desenho_exemplo), cat=catalogo)
    assert rel.aprovado
    assert "DS-AMEACAS-TIPICAS-AUSENTES" in rel.codigos("aviso")


def test_classificacao_fora_do_vocabulario(projeto_exemplo, desenho_exemplo, catalogo):
    desenho_exemplo["classificacao"]["procedimentos"] = ["observacional", "achismo"]
    desenho_exemplo["classificacao"]["natureza"] = ["basica", "aplicada"]
    erros = validar_diretorio(_com_desenho(projeto_exemplo, desenho_exemplo), cat=catalogo).codigos("erro")
    assert "DS-CLASSIFICACAO-INVALIDA" in erros and "DS-CLASSIFICACAO-MULTIPLA" in erros


def test_abordagem_divergente(projeto_exemplo, desenho_exemplo, catalogo):
    desenho_exemplo["classificacao"]["abordagem"] = "qualitativa"
    rel = validar_diretorio(_com_desenho(projeto_exemplo, desenho_exemplo), cat=catalogo)
    assert "DS-ABORDAGEM-DIVERGENTE" in rel.codigos("aviso")


def test_diretriz_desconhecida(projeto_exemplo, desenho_exemplo, catalogo):
    desenho_exemplo["diretriz_relato"] = "ABNT"
    rel = validar_diretorio(_com_desenho(projeto_exemplo, desenho_exemplo), cat=catalogo)
    assert "DS-DIRETRIZ-DESCONHECIDA" in rel.codigos("erro")


def test_desenho_vazio_do_template_nao_reprova_o_inicio(tmp_path, catalogo):
    import shutil

    from conftest import TEMPLATE
    from validar_projeto import validar_diretorio
    proj = tmp_path / "p"
    shutil.copytree(TEMPLATE, proj)
    (proj / "projeto.yaml").write_text((proj / "projeto.yaml").read_text().replace('titulo: ""', 'titulo: "T"'))
    rel = validar_diretorio(proj, cat=catalogo)
    assert rel.aprovado and "DS-NAO-PREENCHIDO" in rel.codigos("info")
    assert not validar_diretorio(proj, exigir_desenho=True, cat=catalogo).aprovado
