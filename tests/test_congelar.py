import datetime as dt

import yaml

from conftest import gravar
from congelar import ARQ_CONG, congelar, diferencas, itens_registrados, verificar
from exportar_preregistro import exportar


def _matriz(proj):
    return yaml.safe_load((proj / "matriz.yaml").read_text(encoding="utf-8"))


def test_exemplo_congelado_confere(projeto_exemplo):
    rel = verificar(projeto_exemplo)
    assert rel.aprovado and "PR-SEM-DESVIOS" in rel.codigos("info")


def test_mudanca_sem_registro_e_erro(projeto_exemplo):
    m = _matriz(projeto_exemplo)
    m["hipoteses"][0]["texto"] = "Outra hipótese."
    m["amostra"]["tamanho"]["n"] = 1500
    gravar(projeto_exemplo / "matriz.yaml", m)
    rel = verificar(projeto_exemplo)
    locais = {a.local for a in rel.achados if a.codigo == "PR-DESVIO-NAO-REGISTRADO"}
    assert locais == {"H1", "amostra.tamanho"}
    assert "PR-CONFIRMATORIA-ALTERADA" in rel.codigos("aviso")


def test_mudanca_registrada_passa(projeto_exemplo):
    m = _matriz(projeto_exemplo)
    m["amostra"]["tamanho"]["n"] = 1500
    gravar(projeto_exemplo / "matriz.yaml", m)
    log = projeto_exemplo / "registro" / "desvios.log"
    hoje = dt.date.today().isoformat()
    log.write_text(log.read_text(encoding="utf-8") + f"{hoje} | coleta | amostra | n 1426→1500 | escola extra | nenhum\n", encoding="utf-8")
    rel = verificar(projeto_exemplo)
    assert rel.aprovado and "PR-DESVIO-REGISTRADO" in rel.codigos("info")


def test_copia_congelada_editada_e_detectada(projeto_exemplo):
    arq = projeto_exemplo / "pre-registro" / "matriz-congelada.yaml"
    m = yaml.safe_load(arq.read_text(encoding="utf-8"))
    m["hipoteses"][0]["texto"] = "Editada."
    gravar(arq, m)
    assert "PR-COPIA-ALTERADA" in verificar(projeto_exemplo).codigos("erro")


def test_congelar_duas_vezes_exige_emenda(projeto_exemplo):
    assert "PR-JA-CONGELADO" in congelar(projeto_exemplo, "Orientador").codigos("erro")
    rel = congelar(projeto_exemplo, "Orientador", emenda="Inclusão de desfecho secundário", hoje=dt.date(2027, 3, 1))
    assert rel.aprovado
    cong = yaml.safe_load((projeto_exemplo / ARQ_CONG).read_text(encoding="utf-8"))
    assert len(cong["emendas"]) == 1 and (projeto_exemplo / "pre-registro" / "congelamento-v1.yaml").is_file()
    assert "emenda" in (projeto_exemplo / "registro" / "desvios.log").read_text(encoding="utf-8")


def test_congelar_exige_matriz_aprovada(projeto_exemplo):
    (projeto_exemplo / ARQ_CONG).unlink()
    m = _matriz(projeto_exemplo)
    del m["plano_analise"]
    gravar(projeto_exemplo / "matriz.yaml", m)
    rel = congelar(projeto_exemplo, "Orientador")
    assert not rel.aprovado and "A-SEM-PLANO-ESTATISTICO" in rel.codigos("erro")
    assert not (projeto_exemplo / ARQ_CONG).is_file()


def test_diferencas_item_a_item():
    a = {"variaveis": [{"id": "V1", "nome": "x"}], "plano_analise": {"alfa": 0.05}}
    b = {"variaveis": [{"id": "V1", "nome": "y"}, {"id": "V2"}], "plano_analise": {"alfa": 0.01}}
    assert diferencas(a, b) == [("V1", "alterado: nome"), ("V2", "acrescentado"), ("plano_analise.alfa", "alterado")]


def test_desvios_anteriores_ao_congelamento_nao_contam(tmp_path):
    log = tmp_path / "d.log"
    log.write_text("# cabeçalho\n2026-01-01 | x | H1 | a | b | c\n2027-05-01 | x | V2, V3 | a | b | c\n", encoding="utf-8")
    assert itens_registrados(log, dt.date(2026, 6, 1)) == {"V2", "V3"}


def test_exportar_osf_preenche_a_partir_da_matriz(projeto_exemplo, catalogo):
    md, avisos = exportar(projeto_exemplo, "osf", catalogo)
    assert "H1:" in md and "n = 1426" in md and "Regressão de Poisson" in md and "imputacao-multipla" in md
    assert any("[PREENCHER]" in a for a in avisos)


def test_exportar_modelo_inadequado_avisa(projeto_exemplo, catalogo):
    _, avisos = exportar(projeto_exemplo, "prospero", catalogo)
    assert any("é indicado para" in a for a in avisos)
