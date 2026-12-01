import copy

import pytest
import yaml

from conftest import EXEMPLO, gravar
from validar_etica import ARQUIVO_ETICA, validar_diretorio


@pytest.fixture
def etica():
    return copy.deepcopy(yaml.safe_load((EXEMPLO / ARQUIVO_ETICA).read_text(encoding="utf-8")))


def rodar(proj, etica, catalogo):
    gravar(proj / ARQUIVO_ETICA, etica)
    return validar_diretorio(proj, catalogo)


def test_exemplo_aprovado_sem_avisos(projeto_exemplo, catalogo):
    rel = validar_diretorio(projeto_exemplo, catalogo)
    assert rel.aprovado and rel.contar("aviso") == 0, rel.para_dict()


def test_ausente(tmp_path, catalogo):
    assert validar_diretorio(tmp_path, catalogo).codigos("erro") == ["E-AUSENTE"]


def test_sem_risco_e_erro(projeto_exemplo, etica, catalogo):
    etica["risco"]["nivel"] = "nenhum"
    assert "E-SEM-RISCO" in rodar(projeto_exemplo, etica, catalogo).codigos("erro")


def test_adolescentes_exigem_tale(projeto_exemplo, etica, catalogo):
    etica["consentimento"]["termos"] = ["tcle"]
    assert "E-VULNERAVEL-SEM-TERMO" in rodar(projeto_exemplo, etica, catalogo).codigos("erro")


def test_sem_previsao_de_submissao(projeto_exemplo, etica, catalogo):
    etica["submissao_prevista"] = None
    assert "E-SEM-PREVISAO" in rodar(projeto_exemplo, etica, catalogo).codigos("erro")


def test_prazo_curto_ate_a_coleta(projeto_exemplo, etica, catalogo):
    etica["inicio_coleta_previsto"] = "2027-01-30"
    assert "E-PRAZO-CURTO" in rodar(projeto_exemplo, etica, catalogo).codigos("aviso")


def test_dispensa_exige_base_legal(projeto_exemplo, etica, catalogo):
    etica["comite"] = "dispensa"
    etica["dispensa"] = {"justificativa": "Questionário simples."}
    rel = rodar(projeto_exemplo, etica, catalogo)
    assert "E-DISPENSA-SEM-BASE" in rel.codigos("erro")
    assert "E-DISPENSA-DIVERGE" in rel.codigos("aviso")


def test_dispensa_valida_para_dados_publicos(projeto_exemplo, catalogo):
    e = {"versao": 1, "envolve": ["dados-secundarios"], "comite": "dispensa",
         "dispensa": {"base": "510-art1-V", "justificativa": "Microdados agregados do DATASUS, sem identificação."},
         "lgpd": {"dados_pessoais": False},
         "gestao_dados": {"repositorio": "Zenodo", "licenca": "CC BY 4.0", "guarda_anos": 5}}
    (projeto_exemplo / "desenho.yaml").unlink()
    rel = rodar(projeto_exemplo, e, catalogo)
    assert rel.aprovado and rel.contar("aviso") == 0, rel.para_dict()


def test_animais_exigem_ceua(projeto_exemplo, etica, catalogo):
    etica["envolve"] = ["seres-humanos", "animais"]
    assert "E-ANIMAIS-SEM-CEUA" in rodar(projeto_exemplo, etica, catalogo).codigos("erro")


def test_lgpd(projeto_exemplo, etica, catalogo):
    etica["lgpd"]["base_legal"] = "art. 7º, IV"
    etica["lgpd"]["protecao"] = ""
    rel = rodar(projeto_exemplo, etica, catalogo)
    assert "E-LGPD-SEM-PROTECAO" in rel.codigos("erro")
    assert "E-LGPD-SENSIVEIS" in rel.codigos("aviso")
    del etica["lgpd"]
    assert "E-SEM-LGPD" in rodar(projeto_exemplo, etica, catalogo).codigos("erro")


def test_guarda_menor_que_5_anos(projeto_exemplo, etica, catalogo):
    etica["gestao_dados"]["guarda_anos"] = 2
    assert "E-PGD-GUARDA" in rodar(projeto_exemplo, etica, catalogo).codigos("aviso")


def test_tcle_incompleto(projeto_exemplo, etica, catalogo):
    (projeto_exemplo / "planejamento" / "etica" / "tcle.md").write_text("# TCLE\nO objetivo é estudar telas. [PREENCHER]\n", encoding="utf-8")
    rel = rodar(projeto_exemplo, etica, catalogo)
    assert {"E-TCLE-INCOMPLETO", "E-TCLE-RASCUNHO"} <= set(rel.codigos("aviso"))


def test_modelo_de_tcle_cobre_os_elementos(tmp_path, catalogo):
    from _nucleo import Relatorio
    from conftest import RAIZ
    from validar_etica import checar_tcle
    rel = Relatorio("t")
    checar_tcle(RAIZ / "templates" / "documentos" / "tcle.md", catalogo, rel)
    assert "E-TCLE-INCOMPLETO" not in rel.codigos()


def test_ensaio_exige_registro(projeto_exemplo, etica, catalogo):
    d = yaml.safe_load((projeto_exemplo / "desenho.yaml").read_text(encoding="utf-8"))
    d["desenho"]["id"] = "ensaio-clinico-randomizado"
    gravar(projeto_exemplo / "desenho.yaml", d)
    assert "E-SEM-REGISTRO-ENSAIO" in rodar(projeto_exemplo, etica, catalogo).codigos("erro")
    etica["registro_ensaio"] = {"plataforma": "rebec"}
    assert "E-SEM-REGISTRO-ENSAIO" not in rodar(projeto_exemplo, etica, catalogo).codigos()
