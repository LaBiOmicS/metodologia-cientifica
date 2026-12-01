import subprocess
import sys

import pytest

from conftest import EXEMPLO, RAIZ, TEMPLATE
from validar_matriz import FASES, ValidadorMatriz, tabela_markdown


def validar(matriz, catalogo, fase="analise", abordagem=None):
    return ValidadorMatriz(matriz, catalogo, abordagem).validar(fase)


@pytest.mark.parametrize("fase", FASES)
def test_exemplo_aprovado_em_todas_as_fases(matriz_exemplo, catalogo, fase):
    rel = validar(matriz_exemplo, catalogo, fase, "quantitativa")
    assert rel.aprovado, rel.para_dict()
    assert rel.contar("aviso") == 0, rel.para_dict()


def test_template_vazio_reprova_na_fase_problema(catalogo):
    import yaml
    m = yaml.safe_load((TEMPLATE / "matriz.yaml").read_text(encoding="utf-8"))
    rel = validar(m, catalogo, "problema")
    assert set(rel.codigos("erro")) == {"P-SEM-PROBLEMA", "P-SEM-PERGUNTA", "P-SEM-OBJETIVO-GERAL", "P-SEM-OE"}


def test_matriz_vazia(catalogo):
    assert validar({}, catalogo).codigos("erro") == ["M-VAZIA"]


# --- estrutura ---------------------------------------------------------------

def test_referencia_inexistente(matriz_exemplo, catalogo):
    matriz_exemplo["objetivos_especificos"][0]["variaveis"].append("V99")
    assert "M-REF-INVALIDA" in validar(matriz_exemplo, catalogo, "problema").codigos("erro")


def test_id_duplicado_e_formato(matriz_exemplo, catalogo):
    matriz_exemplo["variaveis"][1]["id"] = "V1"
    matriz_exemplo["coleta"][0]["id"] = "X1"
    erros = validar(matriz_exemplo, catalogo, "problema").codigos("erro")
    assert "M-ID-DUPLICADO" in erros and "M-ID-FORMATO" in erros


def test_responde_a_invalido(matriz_exemplo, catalogo):
    matriz_exemplo["analise"][0]["responde_a"] = ["V1"]
    assert "M-REF-INVALIDA" in validar(matriz_exemplo, catalogo, "problema").codigos("erro")


# --- fase problema -----------------------------------------------------------

def test_confirmatoria_sem_falsificacao(matriz_exemplo, catalogo):
    del matriz_exemplo["hipoteses"][0]["falsificacao"]
    assert "P-H-SEM-FALSIFICACAO" in validar(matriz_exemplo, catalogo, "problema").codigos("erro")


def test_verbo_vago_gera_aviso(matriz_exemplo, catalogo):
    matriz_exemplo["objetivos_especificos"][0]["texto"] = "Conhecer o tempo de tela."
    matriz_exemplo["objetivos_especificos"][0]["verbo"] = ""
    rel = validar(matriz_exemplo, catalogo, "problema")
    assert rel.aprovado
    assert "P-VERBO-VAGO" in rel.codigos("aviso")


def test_componente_peco_faltando(matriz_exemplo, catalogo):
    matriz_exemplo["pergunta"]["componentes"]["C"] = ""
    assert "P-COMPONENTES-FALTANDO" in validar(matriz_exemplo, catalogo, "problema").codigos("erro")


def test_estrutura_desconhecida(matriz_exemplo, catalogo):
    matriz_exemplo["pergunta"]["estrutura"] = "XYZ"
    assert "P-ESTRUTURA-DESCONHECIDA" in validar(matriz_exemplo, catalogo, "problema").codigos("erro")


def test_qualitativa_com_confirmatoria_avisa(matriz_exemplo, catalogo):
    rel = validar(matriz_exemplo, catalogo, "problema", "qualitativa")
    assert "P-QUALI-COM-CONFIRMATORIA" in rel.codigos("aviso")


def test_hipotese_orfa(matriz_exemplo, catalogo):
    matriz_exemplo["objetivos_especificos"][3]["hipoteses"] = []
    assert "P-H-ORFA" in validar(matriz_exemplo, catalogo, "problema").codigos("aviso")


# --- fase desenho ------------------------------------------------------------

def test_oe_sem_variavel(matriz_exemplo, catalogo):
    matriz_exemplo["objetivos_especificos"][1]["variaveis"] = []
    assert "D-OE-SEM-VARIAVEL" in validar(matriz_exemplo, catalogo, "desenho").codigos("erro")


def test_oe_herda_variaveis_da_hipotese(matriz_exemplo, catalogo):
    # OE3 não declara variáveis, mas H1 sim: não é lacuna.
    assert "variaveis" not in matriz_exemplo["objetivos_especificos"][2]
    assert "D-OE-SEM-VARIAVEL" not in validar(matriz_exemplo, catalogo, "desenho").codigos()


def test_confirmatoria_sem_dependente(matriz_exemplo, catalogo):
    matriz_exemplo["hipoteses"][0]["variaveis"] = ["V1", "V4"]
    assert "D-H-SEM-DEPENDENTE" in validar(matriz_exemplo, catalogo, "desenho").codigos("erro")


def test_variavel_sem_definicao_operacional(matriz_exemplo, catalogo):
    del matriz_exemplo["variaveis"][0]["definicao_operacional"]
    assert "D-V-SEM-DEF-OPERACIONAL" in validar(matriz_exemplo, catalogo, "desenho").codigos("erro")


def test_papel_invalido(matriz_exemplo, catalogo):
    matriz_exemplo["variaveis"][0]["papel"] = "causa"
    assert "D-V-PAPEL" in validar(matriz_exemplo, catalogo, "desenho").codigos("erro")


def test_fase_problema_ignora_variaveis(matriz_exemplo, catalogo):
    # Matriz ainda na fase de problema: sem variáveis e sem vínculos para elas.
    matriz_exemplo["variaveis"] = []
    for item in matriz_exemplo["objetivos_especificos"] + matriz_exemplo["hipoteses"] + matriz_exemplo["analise"]:
        item.pop("variaveis", None)
    assert validar(matriz_exemplo, catalogo, "problema").aprovado
    assert not validar(matriz_exemplo, catalogo, "desenho").aprovado


# --- fase coleta -------------------------------------------------------------

def test_variavel_sem_coleta(matriz_exemplo, catalogo):
    del matriz_exemplo["variaveis"][2]["coleta"]
    assert "C-V-SEM-COLETA" in validar(matriz_exemplo, catalogo, "coleta").codigos("erro")


def test_escala_sem_validade_avisa(matriz_exemplo, catalogo):
    del matriz_exemplo["coleta"][1]["evidencia_validade"]
    assert "C-SEM-VALIDADE" in validar(matriz_exemplo, catalogo, "coleta").codigos("aviso")


# --- fase analise ------------------------------------------------------------

def test_oe_sem_analise(matriz_exemplo, catalogo):
    matriz_exemplo["analise"][0]["responde_a"] = ["OE1"]
    assert "A-OE-SEM-ANALISE" in validar(matriz_exemplo, catalogo, "analise").codigos("erro")


def test_confirmatoria_sem_analise(matriz_exemplo, catalogo):
    matriz_exemplo["analise"] = [a for a in matriz_exemplo["analise"] if a["id"] != "A2"]
    erros = validar(matriz_exemplo, catalogo, "analise").codigos("erro")
    assert "A-H-SEM-ANALISE" in erros


def test_tabela_marca_lacunas(matriz_exemplo):
    matriz_exemplo["analise"] = []
    tab = tabela_markdown(matriz_exemplo)
    assert tab.count("**— lacuna**") == 4
    assert "| OE1:" in tab


# --- CLI ---------------------------------------------------------------------

def _cli(*args):
    return subprocess.run([sys.executable, str(RAIZ / "scripts" / "validar_matriz.py"), *args],
                          capture_output=True, text=True, encoding="utf-8")


def test_cli_codigos_de_saida(tmp_path):
    assert _cli(str(EXEMPLO / "matriz.yaml"), "--fase", "analise").returncode == 0
    assert _cli(str(TEMPLATE / "matriz.yaml")).returncode == 1
    assert _cli(str(tmp_path / "nao-existe.yaml")).returncode == 2
    ruim = tmp_path / "ruim.yaml"
    ruim.write_text("a: [", encoding="utf-8")
    assert _cli(str(ruim)).returncode == 2


def test_cli_json(tmp_path):
    import json
    r = _cli(str(EXEMPLO / "matriz.yaml"), "--formato", "json")
    assert json.loads(r.stdout)["aprovado"] is True


# --- fase coleta: amostra -----------------------------------------------------

def test_sem_amostra(matriz_exemplo, catalogo):
    del matriz_exemplo["amostra"]
    assert "C-SEM-AMOSTRA" in validar(matriz_exemplo, catalogo, "coleta").codigos("erro")


def test_n_menor_que_o_calculado(matriz_exemplo, catalogo):
    matriz_exemplo["amostra"]["tamanho"]["n"] = 900
    assert "C-N-INSUFICIENTE" in validar(matriz_exemplo, catalogo, "coleta").codigos("erro")


def test_n_maior_que_o_calculado_e_aceito(matriz_exemplo, catalogo):
    matriz_exemplo["amostra"]["tamanho"]["n"] = 1600
    assert validar(matriz_exemplo, catalogo, "coleta").aprovado


def test_calculo_com_parametro_invalido(matriz_exemplo, catalogo):
    matriz_exemplo["amostra"]["tamanho"]["calculo"]["p1"] = 1.4
    assert "C-CALCULO-INVALIDO" in validar(matriz_exemplo, catalogo, "coleta").codigos("erro")


def test_calculo_externo_exige_software(matriz_exemplo, catalogo):
    matriz_exemplo["amostra"]["tamanho"]["calculo"] = {"tipo": "externo"}
    assert "C-CALCULO-EXTERNO-INCOMPLETO" in validar(matriz_exemplo, catalogo, "coleta").codigos("erro")
    matriz_exemplo["amostra"]["tamanho"]["calculo"] = {"tipo": "externo", "software": "G*Power 3.1", "descricao": "Regressão logística, OR 1,8"}
    rel = validar(matriz_exemplo, catalogo, "coleta")
    assert rel.aprovado and "C-CALCULO-EXTERNO" in rel.codigos("info")


def test_conglomerados_sem_deff_e_sem_perdas(matriz_exemplo, catalogo):
    calc = matriz_exemplo["amostra"]["tamanho"]["calculo"]
    del calc["deff"], calc["perdas"]
    avisos = validar(matriz_exemplo, catalogo, "coleta").codigos("aviso")
    assert {"C-SEM-DEFF", "C-SEM-PERDAS"} <= set(avisos)


def test_amostragem_e_metodo_invalidos(matriz_exemplo, catalogo):
    matriz_exemplo["amostra"]["amostragem"]["tipo"] = "aleatoria"
    matriz_exemplo["amostra"]["tamanho"]["metodo"] = "chute"
    erros = validar(matriz_exemplo, catalogo, "coleta").codigos("erro")
    assert {"C-AMOSTRAGEM-TIPO", "C-TAMANHO-METODO"} <= set(erros)


def test_saturacao_exige_criterio_e_avisa_em_quanti(matriz_exemplo, catalogo):
    matriz_exemplo["amostra"]["tamanho"] = {"metodo": "saturacao"}
    rel = validar(matriz_exemplo, catalogo, "coleta", "quantitativa")
    assert "C-SATURACAO-SEM-CRITERIO" in rel.codigos("erro")
    assert "C-QUANTI-COM-SATURACAO" in rel.codigos("aviso")


def test_viabilidade_com_confirmatoria_avisa(matriz_exemplo, catalogo):
    matriz_exemplo["amostra"]["tamanho"] = {"metodo": "viabilidade", "n": 300, "justificativa": "Escolas disponíveis."}
    rel = validar(matriz_exemplo, catalogo, "analise", "quantitativa")
    assert rel.aprovado
    assert {"C-VIABILIDADE-CONFIRMATORIA", "A-CONFIRMATORIA-SEM-PODER"} <= set(rel.codigos("aviso"))


def test_sem_criterios_de_elegibilidade(matriz_exemplo, catalogo):
    matriz_exemplo["amostra"]["elegibilidade"] = {}
    rel = validar(matriz_exemplo, catalogo, "coleta")
    assert "C-SEM-INCLUSAO" in rel.codigos("erro") and "C-SEM-EXCLUSAO" in rel.codigos("aviso")


def test_coleta_sem_procedimento_avisa(matriz_exemplo, catalogo):
    del matriz_exemplo["coleta"][0]["procedimento"]
    assert "C-SEM-PROCEDIMENTO" in validar(matriz_exemplo, catalogo, "coleta").codigos("aviso")


# --- fase analise: planos -----------------------------------------------------

def test_sem_plano_estatistico(matriz_exemplo, catalogo):
    del matriz_exemplo["plano_analise"]
    assert "A-SEM-PLANO-ESTATISTICO" in validar(matriz_exemplo, catalogo, "analise", "quantitativa").codigos("erro")


def test_confirmatoria_sem_tamanho_de_efeito(matriz_exemplo, catalogo):
    del matriz_exemplo["analise"][1]["tamanho_efeito"]
    assert "A-SEM-TAMANHO-EFEITO" in validar(matriz_exemplo, catalogo, "analise", "quantitativa").codigos("erro")


def test_duas_confirmatorias_exigem_multiplicidade(matriz_exemplo, catalogo):
    matriz_exemplo["hipoteses"][1].update(tipo="confirmatoria", h0="Efeito indireto nulo.", falsificacao="IC 95% inclui 0.")
    matriz_exemplo["analise"][2].update(confirmatoria=True, tamanho_efeito="Efeito indireto natural")
    matriz_exemplo["plano_analise"]["multiplicidade"] = {"metodo": "nao-se-aplica"}
    assert "A-SEM-MULTIPLICIDADE" in validar(matriz_exemplo, catalogo, "analise", "quantitativa").codigos("erro")
    matriz_exemplo["plano_analise"]["multiplicidade"] = {"metodo": "holm"}
    assert validar(matriz_exemplo, catalogo, "analise", "quantitativa").aprovado


def test_dados_faltantes(matriz_exemplo, catalogo):
    matriz_exemplo["plano_analise"]["dados_faltantes"] = {}
    assert "A-SEM-DADOS-FALTANTES" in validar(matriz_exemplo, catalogo, "analise", "quantitativa").codigos("erro")
    matriz_exemplo["plano_analise"]["dados_faltantes"] = {"estrategia": "ultima-observacao"}
    assert "A-LOCF" in validar(matriz_exemplo, catalogo, "analise", "quantitativa").codigos("aviso")


def test_confirmatoria_nao_marcada(matriz_exemplo, catalogo):
    matriz_exemplo["analise"][1]["confirmatoria"] = False
    assert "A-H-CONFIRMATORIA-NAO-MARCADA" in validar(matriz_exemplo, catalogo, "analise", "quantitativa").codigos("aviso")


def _matriz_quali(m):
    for h in m["hipoteses"]:
        h["tipo"] = "pressuposto"
    m["amostra"]["amostragem"] = {"tipo": "intencional", "descricao": "Casos ricos em informação."}
    m["amostra"]["tamanho"] = {"metodo": "saturacao", "n": 15, "criterio_saturacao": "Duas entrevistas seguidas sem códigos novos."}
    for a in m["analise"]:
        a.pop("confirmatoria", None)
        a.pop("tamanho_efeito", None)
    del m["plano_analise"]
    return m


def test_quali_exige_plano_qualitativo(matriz_exemplo, catalogo):
    m = _matriz_quali(matriz_exemplo)
    assert "A-SEM-PLANO-QUALITATIVO" in validar(m, catalogo, "analise", "qualitativa").codigos("erro")
    m["plano_qualitativo"] = {"metodo": "analise-tematica-reflexiva"}
    rel = validar(m, catalogo, "analise", "qualitativa")
    assert rel.aprovado
    assert {"A-QUALI-SEM-CODIFICACAO", "A-QUALI-RIGOR", "A-QUALI-SEM-REFLEXIVIDADE"} <= set(rel.codigos("aviso"))
    assert "A-SEM-PLANO-ESTATISTICO" not in rel.codigos()


def test_quali_metodo_invalido(matriz_exemplo, catalogo):
    m = _matriz_quali(matriz_exemplo)
    m["plano_qualitativo"] = {"metodo": "leitura-livre"}
    assert "A-QUALI-METODO" in validar(m, catalogo, "analise", "qualitativa").codigos("erro")


def test_mista_exige_integracao(matriz_exemplo, catalogo):
    matriz_exemplo["plano_qualitativo"] = {"metodo": "framework"}
    assert "A-SEM-INTEGRACAO" in validar(matriz_exemplo, catalogo, "analise", "mista").codigos("erro")
    matriz_exemplo["integracao"] = "Joint display dos temas com os escores de risco."
    assert validar(matriz_exemplo, catalogo, "analise", "mista").aprovado
