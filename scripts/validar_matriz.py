#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Valida a matriz de amarração (matriz.yaml) de um projeto de pesquisa.

A validação é cumulativa por fase:

  problema  problema, pergunta estruturada, objetivos e hipóteses
  desenho   + variáveis operacionalizadas ligadas a objetivos e hipóteses
  coleta    + amostra (população, elegibilidade, amostragem, tamanho justificado
              e, se calculado, reconferido com calc_amostra.py) e cada variável
              ligada a uma técnica/instrumento de coleta
  analise   + cada objetivo e hipótese confirmatória coberto por uma análise;
              plano estatístico (alfa, multiplicidade, dados faltantes,
              sensibilidade, tamanho de efeito) e/ou plano qualitativo
              (método, codificação, critérios de rigor); integração nos mistos

Direção canônica dos vínculos (cada vínculo é declarado em um só lugar):

  OE.hipoteses -> H     OE.variaveis -> V     H.variaveis -> V
  V.coleta -> C         A.responde_a -> OE|H  A.variaveis -> V

Uso:
  validar_matriz.py [matriz.yaml] [--fase problema|desenho|coleta|analise]
                    [--formato texto|json] [--tabela]

Código de saída: 0 aprovado, 1 reprovado (há erros), 2 arquivo inválido.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import calc_amostra
from _nucleo import Catalogo, ErroArquivo, Relatorio, carregar_yaml, como_lista, texto

FASES = ("problema", "desenho", "coleta", "analise")

PREFIXOS = {
    "objetivos_especificos": "OE",
    "hipoteses": "H",
    "variaveis": "V",
    "coleta": "C",
    "analise": "A",
}

TECNICAS_COM_INSTRUMENTO_PSICOMETRICO = {"questionario", "escala", "teste", "inventario"}


def _primeira_palavra(frase: str) -> str:
    m = re.match(r"\s*([A-Za-zÀ-ÿ]+)", frase)
    return m.group(1).lower() if m else ""


class ValidadorMatriz:
    def __init__(self, matriz: dict, catalogo: Catalogo, abordagem: str | None = None):
        self.m = matriz if isinstance(matriz, dict) else {}
        self.cat = catalogo
        self.abordagem = abordagem
        self.rel = Relatorio("validar_matriz")
        self.itens: dict[str, dict[str, dict]] = {}

    # ------------------------------------------------------------------ #
    def validar(self, fase: str) -> Relatorio:
        self.rel.titulo = f"validar_matriz — fase: {fase}"
        if not isinstance(self.m, dict) or not self.m:
            self.rel.erro("M-VAZIA", "matriz", "A matriz está vazia ou não é um mapeamento YAML.")
            return self.rel
        self._estrutura()
        idx = FASES.index(fase)
        self._fase_problema()
        if idx >= 1:
            self._fase_desenho()
        if idx >= 2:
            self._fase_coleta()
        if idx >= 3:
            self._fase_analise()
        return self.rel

    # ------------------------------------------------------------------ #
    def _estrutura(self) -> None:
        if self.m.get("versao") != 1:
            self.rel.aviso("M-VERSAO", "versao", "Campo 'versao: 1' ausente ou diferente; o esquema assumido é o da versão 1.")
        for secao, prefixo in PREFIXOS.items():
            lista = self.m.get(secao)
            self.itens[secao] = {}
            if lista is None:
                continue
            if not isinstance(lista, list):
                self.rel.erro("M-SECAO-TIPO", secao, "Deve ser uma lista de itens.")
                continue
            for pos, item in enumerate(lista, 1):
                if not isinstance(item, dict):
                    self.rel.erro("M-ITEM-TIPO", f"{secao}[{pos}]", "Cada item deve ser um mapeamento com 'id'.")
                    continue
                iid = texto(item.get("id"))
                if not iid:
                    self.rel.erro("M-SEM-ID", f"{secao}[{pos}]", f"Item sem 'id' (use {prefixo}{pos}).")
                    continue
                if not re.fullmatch(rf"{prefixo}\d+", iid):
                    self.rel.erro("M-ID-FORMATO", iid, f"Em '{secao}', o id deve seguir o padrão {prefixo}<número>.")
                if iid in self.itens[secao]:
                    self.rel.erro("M-ID-DUPLICADO", iid, f"Id repetido em '{secao}'.")
                self.itens[secao][iid] = item
        # referências
        refs = [
            ("objetivos_especificos", "hipoteses", "hipoteses"),
            ("objetivos_especificos", "variaveis", "variaveis"),
            ("hipoteses", "variaveis", "variaveis"),
            ("variaveis", "coleta", "coleta"),
            ("analise", "variaveis", "variaveis"),
        ]
        for origem, campo, destino in refs:
            for iid, item in self.itens[origem].items():
                for alvo in como_lista(item.get(campo)):
                    if alvo not in self.itens[destino]:
                        self.rel.erro("M-REF-INVALIDA", iid, f"'{campo}' aponta para '{alvo}', que não existe em '{destino}'.")
        alvos_analise = set(self.itens["objetivos_especificos"]) | set(self.itens["hipoteses"])
        for iid, item in self.itens["analise"].items():
            for alvo in como_lista(item.get("responde_a")):
                if alvo not in alvos_analise:
                    self.rel.erro("M-REF-INVALIDA", iid, f"'responde_a' aponta para '{alvo}', que não é objetivo específico nem hipótese.")

    # ------------------------------------------------------------------ #
    def _fase_problema(self) -> None:
        r = self.rel
        if not texto(self.m.get("problema")):
            r.erro("P-SEM-PROBLEMA", "problema", "Descreva o problema de pesquisa (a lacuna ou situação que motiva o estudo).")

        perg = self.m.get("pergunta")
        if not isinstance(perg, dict) or not texto(perg.get("texto")):
            r.erro("P-SEM-PERGUNTA", "pergunta", "Formule a pergunta de pesquisa em 'pergunta.texto'.")
        else:
            if not texto(perg["texto"]).endswith("?"):
                r.aviso("P-PERGUNTA-SEM-INTERROGACAO", "pergunta", "A pergunta de pesquisa deve ser uma frase interrogativa.")
            estrutura = texto(perg.get("estrutura")) or "livre"
            estruturas = self.cat.classificacao.get("estruturas_pergunta") or {}
            if estrutura not in estruturas:
                r.erro("P-ESTRUTURA-DESCONHECIDA", "pergunta.estrutura", f"Estrutura '{estrutura}' desconhecida. Use uma de: {', '.join(estruturas)}.")
            else:
                exigidos = estruturas[estrutura].get("componentes") or []
                comp = perg.get("componentes") or {}
                faltando = [c for c in exigidos if not texto(str(comp.get(c, "") or ""))]
                if faltando:
                    r.erro("P-COMPONENTES-FALTANDO", "pergunta.componentes", f"Estrutura {estrutura} exige os componentes: {', '.join(faltando)}.")
                if estrutura == "livre" and not texto(perg.get("justificativa_estrutura")):
                    r.info("P-ESTRUTURA-LIVRE", "pergunta.estrutura", "Pergunta sem estrutura (PICO, PEO, PCC…). Se nenhuma se aplica, registre o motivo em 'justificativa_estrutura'.")

        og = texto(self.m.get("objetivo_geral"))
        if not og:
            r.erro("P-SEM-OBJETIVO-GERAL", "objetivo_geral", "Defina o objetivo geral (uma frase iniciada por verbo no infinitivo).")
        else:
            self._checar_verbo(_primeira_palavra(og), "objetivo_geral")

        oes = self.itens["objetivos_especificos"]
        if not oes:
            r.erro("P-SEM-OE", "objetivos_especificos", "Defina pelo menos um objetivo específico.")
        elif len(oes) > 7:
            r.aviso("P-MUITOS-OE", "objetivos_especificos", f"{len(oes)} objetivos específicos. Mais de 7 costuma indicar escopo grande demais ou etapas descritas como objetivos.")
        for iid, oe in oes.items():
            t = texto(oe.get("texto"))
            if not t:
                r.erro("P-OE-SEM-TEXTO", iid, "Objetivo específico sem 'texto'.")
                continue
            verbo = texto(oe.get("verbo")).lower() or _primeira_palavra(t)
            self._checar_verbo(verbo, iid)
            if og and t.lower() == og.lower():
                r.erro("P-OE-IGUAL-OG", iid, "Objetivo específico idêntico ao objetivo geral.")

        tipos_h = self.cat.vocab("tipos_hipotese")
        for iid, h in self.itens["hipoteses"].items():
            if not texto(h.get("texto")):
                r.erro("P-H-SEM-TEXTO", iid, "Hipótese sem 'texto'.")
            tipo = texto(h.get("tipo"))
            if tipo not in tipos_h:
                r.erro("P-H-TIPO", iid, f"'tipo' deve ser um de: {', '.join(sorted(tipos_h))}.")
                continue
            if tipo == "confirmatoria":
                if not texto(h.get("falsificacao")):
                    r.erro("P-H-SEM-FALSIFICACAO", iid, "Hipótese confirmatória sem critério de falsificação ('falsificacao'): que resultado levaria a rejeitá-la?")
                if not texto(h.get("h0")):
                    r.aviso("P-H-SEM-H0", iid, "Hipótese confirmatória sem hipótese nula ('h0').")

        # coerência com a abordagem
        confirmatorias = [i for i, h in self.itens["hipoteses"].items() if texto(h.get("tipo")) == "confirmatoria"]
        if self.abordagem == "qualitativa" and confirmatorias:
            r.aviso("P-QUALI-COM-CONFIRMATORIA", ",".join(confirmatorias), "Abordagem qualitativa com hipótese confirmatória. Em pesquisa qualitativa use 'pressuposto' ou justifique.")
        if self.abordagem == "quantitativa" and not self.itens["hipoteses"]:
            r.aviso("P-QUANTI-SEM-HIPOTESE", "hipoteses", "Abordagem quantitativa sem hipóteses. Aceitável só em estudo puramente descritivo; nesse caso, declare isso no desenho.")

        hip_ligadas = {h for oe in oes.values() for h in como_lista(oe.get("hipoteses"))}
        for iid in self.itens["hipoteses"]:
            if iid not in hip_ligadas:
                r.aviso("P-H-ORFA", iid, "Hipótese não está ligada a nenhum objetivo específico (campo 'hipoteses' do OE).")

    def _checar_verbo(self, verbo: str, local: str) -> None:
        if not verbo:
            return
        vagos = self.cat.verbos_vagos
        if verbo in vagos:
            self.rel.aviso("P-VERBO-VAGO", local, f"Verbo '{verbo}': {vagos[verbo]}")
        elif verbo not in self.cat.verbos_conhecidos:
            self.rel.info("P-VERBO-NAO-CATALOGADO", local, f"Verbo '{verbo}' não está no catálogo. Confira se está no infinitivo e indica um resultado verificável.")

    # ------------------------------------------------------------------ #
    def _fase_desenho(self) -> None:
        r = self.rel
        variaveis = self.itens["variaveis"]
        if not variaveis:
            r.erro("D-SEM-VARIAVEIS", "variaveis", "Defina as variáveis (ou categorias analíticas, em pesquisa qualitativa).")
        papeis = self.cat.vocab("papeis_variavel")
        tipos = self.cat.vocab("tipos_variavel")
        for iid, v in variaveis.items():
            if not texto(v.get("nome")):
                r.erro("D-V-SEM-NOME", iid, "Variável sem 'nome'.")
            papel, tipo = texto(v.get("papel")), texto(v.get("tipo"))
            if papel not in papeis:
                r.erro("D-V-PAPEL", iid, f"'papel' deve ser um de: {', '.join(sorted(papeis))}.")
            if tipo not in tipos:
                r.erro("D-V-TIPO", iid, f"'tipo' deve ser um de: {', '.join(sorted(tipos))}.")
            if papel == "categoria-analitica" and tipo and tipo != "qualitativa":
                r.aviso("D-V-CATEGORIA-NAO-QUALI", iid, "Categoria analítica com tipo diferente de 'qualitativa'.")
            if not texto(v.get("definicao_conceitual")):
                r.aviso("D-V-SEM-DEF-CONCEITUAL", iid, "Falta 'definicao_conceitual' (o que o construto significa, com base teórica).")
            if not texto(v.get("definicao_operacional")):
                r.erro("D-V-SEM-DEF-OPERACIONAL", iid, "Falta 'definicao_operacional' (como será medida ou identificada, com unidade ou categorias).")

        for iid, oe in self.itens["objetivos_especificos"].items():
            ligadas = como_lista(oe.get("variaveis"))
            via_h = [v for h in como_lista(oe.get("hipoteses")) for v in como_lista(self.itens["hipoteses"].get(h, {}).get("variaveis"))]
            if not ligadas and not via_h:
                r.erro("D-OE-SEM-VARIAVEL", iid, "Objetivo específico sem variável ou categoria analítica associada.")

        for iid, h in self.itens["hipoteses"].items():
            vs = [v for v in como_lista(h.get("variaveis")) if v in variaveis]
            if not vs:
                r.erro("D-H-SEM-VARIAVEL", iid, "Hipótese sem variáveis associadas.")
                continue
            if texto(h.get("tipo")) == "confirmatoria":
                p = {texto(variaveis[v].get("papel")) for v in vs}
                if "dependente" not in p:
                    r.erro("D-H-SEM-DEPENDENTE", iid, "Hipótese confirmatória sem variável 'dependente' (desfecho).")
                if "independente" not in p:
                    r.erro("D-H-SEM-INDEPENDENTE", iid, "Hipótese confirmatória sem variável 'independente' (exposição/intervenção).")

        usadas = {v for oe in self.itens["objetivos_especificos"].values() for v in como_lista(oe.get("variaveis"))}
        usadas |= {v for h in self.itens["hipoteses"].values() for v in como_lista(h.get("variaveis"))}
        for iid, v in variaveis.items():
            if iid not in usadas and texto(v.get("papel")) not in {"confundidora", "controle", "descritiva"}:
                r.aviso("D-V-ORFA", iid, "Variável não usada por nenhum objetivo ou hipótese.")

        if self.abordagem == "quantitativa":
            papeis_usados = {texto(v.get("papel")) for v in variaveis.values()}
            if any(texto(h.get("tipo")) == "confirmatoria" for h in self.itens["hipoteses"].values()) and "confundidora" not in papeis_usados:
                r.info("D-SEM-CONFUNDIDORAS", "variaveis", "Nenhuma variável confundidora declarada. Em desenhos não randomizados, liste os confundidores a ajustar.")

    # ------------------------------------------------------------------ #
    def _fase_coleta(self) -> None:
        r = self.rel
        self._amostra()
        coleta = self.itens["coleta"]
        if not coleta:
            r.erro("C-SEM-COLETA", "coleta", "Defina as técnicas e instrumentos de coleta.")
        for iid, c in coleta.items():
            tecnica = texto(c.get("tecnica")).lower()
            if not tecnica:
                r.erro("C-SEM-TECNICA", iid, "Falta 'tecnica' (questionário, entrevista, observação, prontuário, base secundária, experimento…).")
            if not texto(c.get("instrumento")):
                r.erro("C-SEM-INSTRUMENTO", iid, "Falta 'instrumento' (nome do questionário, roteiro, protocolo, fonte de dados).")
            if tecnica in TECNICAS_COM_INSTRUMENTO_PSICOMETRICO and not texto(c.get("evidencia_validade")):
                r.aviso("C-SEM-VALIDADE", iid, "Instrumento de medida sem 'evidencia_validade' (validação, adaptação transcultural, confiabilidade).")
            if not texto(c.get("procedimento")):
                r.aviso("C-SEM-PROCEDIMENTO", iid, "Descreva o 'procedimento' de aplicação: quem aplica, quando, onde e como (treinamento, pré-teste, registro).")
        usadas = set()
        for iid, v in self.itens["variaveis"].items():
            cs = como_lista(v.get("coleta"))
            usadas.update(cs)
            if not cs:
                r.erro("C-V-SEM-COLETA", iid, "Variável sem técnica de coleta associada (campo 'coleta').")
        for iid in coleta:
            if iid not in usadas:
                r.aviso("C-ORFA", iid, "Técnica de coleta não usada por nenhuma variável.")


    # ------------------------------------------------------------------ #
    def _hipoteses_confirmatorias(self) -> list[str]:
        return [i for i, h in self.itens["hipoteses"].items() if texto(h.get("tipo")) == "confirmatoria"]

    def _amostra(self) -> None:
        r = self.rel
        am = self.m.get("amostra")
        if not isinstance(am, dict) or not am:
            r.erro("C-SEM-AMOSTRA", "amostra", "Defina a amostra: população, critérios de elegibilidade, técnica de amostragem e tamanho justificado.")
            return
        if not texto(am.get("populacao")):
            r.erro("C-SEM-POPULACAO", "amostra.populacao", "Descreva a população-alvo e a população acessível (onde, quando, quem).")
        eleg = am.get("elegibilidade") if isinstance(am.get("elegibilidade"), dict) else {}
        if not [x for x in como_lista(eleg.get("inclusao")) if texto(str(x))]:
            r.erro("C-SEM-INCLUSAO", "amostra.elegibilidade.inclusao", "Liste os critérios de inclusão.")
        if not [x for x in como_lista(eleg.get("exclusao")) if texto(str(x))]:
            r.aviso("C-SEM-EXCLUSAO", "amostra.elegibilidade.exclusao", "Nenhum critério de exclusão. Se não há, escreva por quê (exclusão não é o contrário da inclusão).")

        tipos_am = self.cat.classificacao.get("tipos_amostragem") or {}
        amg = am.get("amostragem") if isinstance(am.get("amostragem"), dict) else {}
        tipo_am = texto(amg.get("tipo"))
        if tipo_am not in tipos_am:
            r.erro("C-AMOSTRAGEM-TIPO", "amostra.amostragem.tipo", f"Técnica de amostragem '{tipo_am}' inválida. Use uma de: {', '.join(tipos_am)}.")
        elif not texto(amg.get("descricao")):
            r.aviso("C-AMOSTRAGEM-SEM-DESCRICAO", "amostra.amostragem.descricao", "Descreva como a amostragem será feita na prática (lista usada, sorteio, estratos, recrutamento).")
        probabilistica = bool((tipos_am.get(tipo_am) or {}).get("probabilistica"))

        tam = am.get("tamanho") if isinstance(am.get("tamanho"), dict) else {}
        metodos = self.cat.vocab("metodos_tamanho_amostra")
        metodo = texto(tam.get("metodo"))
        if metodo not in metodos:
            r.erro("C-TAMANHO-METODO", "amostra.tamanho.metodo", f"Informe como o tamanho foi definido: {', '.join(sorted(metodos))}.")
            return
        n = tam.get("n")
        n_ok = isinstance(n, int) and not isinstance(n, bool) and n > 0
        local = "amostra.tamanho"
        if metodo in ("calculo", "censo", "viabilidade") and not n_ok:
            r.erro("C-SEM-N", f"{local}.n", "Informe o tamanho da amostra 'n' (inteiro positivo).")
        confirmatorias = self._hipoteses_confirmatorias()

        if metodo == "calculo":
            self._conferir_calculo(tam, n if n_ok else None, tipo_am)
        elif metodo == "saturacao":
            if not texto(tam.get("criterio_saturacao")):
                r.erro("C-SATURACAO-SEM-CRITERIO", f"{local}.criterio_saturacao", "Defina a priori o critério de saturação ou de poder de informação (ex.: 2 entrevistas seguidas sem códigos novos após a 10ª).")
            if not n_ok:
                r.aviso("C-SATURACAO-SEM-ESTIMATIVA", f"{local}.n", "Informe um número estimado de participantes, para cronograma e orçamento, mesmo com critério de saturação.")
        elif metodo == "viabilidade":
            if not texto(tam.get("justificativa")):
                r.erro("C-VIABILIDADE-SEM-JUSTIFICATIVA", f"{local}.justificativa", "Justifique o tamanho por viabilidade (acesso, prazo, população disponível).")
            if confirmatorias:
                r.aviso("C-VIABILIDADE-CONFIRMATORIA", local, "Hipótese confirmatória com amostra definida por viabilidade: calcule e informe o efeito mínimo detectável com esse n (calc_amostra.py), ou o estudo pode ficar sem poder.")
        elif metodo == "censo" and not texto(tam.get("justificativa")):
            r.aviso("C-CENSO-SEM-POPULACAO", f"{local}.justificativa", "Informe o tamanho da população acessível e como ela foi enumerada.")
        elif metodo == "corpus" and not texto(tam.get("justificativa")):
            r.erro("C-CORPUS-SEM-CRITERIO", f"{local}.justificativa", "Descreva os critérios que delimitam o corpus (fontes, período, filtros).")

        # coerência com a abordagem
        if self.abordagem == "quantitativa" and metodo == "saturacao":
            r.aviso("C-QUANTI-COM-SATURACAO", local, "Saturação é critério qualitativo; em pesquisa quantitativa use cálculo amostral, censo ou viabilidade justificada.")
        if self.abordagem == "qualitativa" and metodo == "calculo":
            r.aviso("C-QUALI-COM-CALCULO", local, "Cálculo amostral em pesquisa qualitativa: o critério usual é saturação ou poder de informação.")
        if confirmatorias and tipo_am in tipos_am and not probabilistica:
            r.info("C-AMOSTRA-NAO-PROBABILISTICA", "amostra.amostragem.tipo", "Amostragem não probabilística com hipótese confirmatória: a generalização para a população é uma limitação a declarar.")

    def _conferir_calculo(self, tam: dict, n: int | None, tipo_am: str) -> None:
        r = self.rel
        local = "amostra.tamanho.calculo"
        calc = tam.get("calculo") if isinstance(tam.get("calculo"), dict) else {}
        tipo = texto(calc.get("tipo"))
        if not tipo:
            r.erro("C-CALCULO-SEM-PARAMETROS", local, "Registre os parâmetros do cálculo (tipo, efeito esperado, alfa, poder, perdas). Gere com: calc_amostra.py <tipo> ... --formato yaml.")
            return
        if tipo == "externo":
            if not texto(calc.get("software")) or not texto(calc.get("descricao")):
                r.erro("C-CALCULO-EXTERNO-INCOMPLETO", local, "Cálculo feito fora do plugin: informe 'software' (ex.: G*Power 3.1) e 'descricao' (teste, efeito, alfa, poder, perdas).")
            else:
                r.info("C-CALCULO-EXTERNO", local, f"Cálculo feito em {texto(calc.get('software'))}; não foi reconferido pelo plugin.")
            return
        params = {k: v for k, v in calc.items() if k != "tipo"}
        try:
            res = calc_amostra.calcular(tipo, **params)
        except (calc_amostra.ErroParametro, TypeError, ValueError) as e:
            r.erro("C-CALCULO-INVALIDO", local, f"Não foi possível reconferir o cálculo: {e}.")
            return
        if n is not None and n < res["n_total"]:
            r.erro("C-N-INSUFICIENTE", "amostra.tamanho.n", f"n = {n} é menor que o calculado com os parâmetros declarados ({res['n_total']}). Reveja os parâmetros ou o n.")
        if not params.get("perdas"):
            r.aviso("C-SEM-PERDAS", local, "Cálculo sem previsão de perdas ('perdas'). Estime recusas e perdas de seguimento (ex.: 0.1 a 0.2).")
        if tipo_am in ("conglomerados", "multiestagio") and float(params.get("deff", 1) or 1) <= 1:
            r.aviso("C-SEM-DEFF", local, "Amostragem por conglomerados sem efeito de desenho ('deff'). Use um valor da literatura (ex.: 1.5 a 2).")

    # ------------------------------------------------------------------ #
    def _fase_analise(self) -> None:
        r = self.rel
        analises = self.itens["analise"]
        if not analises:
            r.erro("A-SEM-ANALISE", "analise", "Defina o plano de análise.")
        cobertos: set[str] = set()
        for iid, a in analises.items():
            if not texto(a.get("tecnica")):
                r.erro("A-SEM-TECNICA", iid, "Falta 'tecnica' de análise.")
            alvos = como_lista(a.get("responde_a"))
            if not alvos:
                r.erro("A-SEM-ALVO", iid, "Análise não responde a nenhum objetivo ou hipótese ('responde_a').")
            cobertos.update(alvos)
        for iid, oe in self.itens["objetivos_especificos"].items():
            if iid in cobertos or any(h in cobertos for h in como_lista(oe.get("hipoteses"))):
                continue
            r.erro("A-OE-SEM-ANALISE", iid, "Objetivo específico sem análise que o responda.")
        for iid, h in self.itens["hipoteses"].items():
            if iid in cobertos:
                continue
            if texto(h.get("tipo")) == "confirmatoria":
                r.erro("A-H-SEM-ANALISE", iid, "Hipótese confirmatória sem análise pré-especificada.")
            elif texto(h.get("tipo")) == "exploratoria":
                r.aviso("A-H-SEM-ANALISE", iid, "Hipótese exploratória sem análise associada.")
        precisa_quanti = self.abordagem in ("quantitativa", "mista") or (self.abordagem is None and bool(self._hipoteses_confirmatorias()))
        precisa_quali = self.abordagem in ("qualitativa", "mista")
        if precisa_quanti:
            self._plano_estatistico()
        if precisa_quali:
            self._plano_qualitativo()
        if self.abordagem == "mista" and not texto(self.m.get("integracao")):
            r.erro("A-SEM-INTEGRACAO", "integracao", "Métodos mistos sem ponto de integração: diga como e quando os dados quantitativos e qualitativos se combinam (construção, explicação, comparação, joint display).")

    def _plano_estatistico(self) -> None:
        r = self.rel
        plano = self.m.get("plano_analise")
        if not isinstance(plano, dict) or not plano:
            r.erro("A-SEM-PLANO-ESTATISTICO", "plano_analise", "Defina o plano de análise estatística: alfa, multiplicidade, dados faltantes, sensibilidade e software.")
            plano = {}
        confirmatorias_h = self._hipoteses_confirmatorias()
        analises = self.itens["analise"]
        conf_a = {i: a for i, a in analises.items() if a.get("confirmatoria") is True}

        if plano:
            alfa = plano.get("alfa")
            if not isinstance(alfa, (int, float)) or isinstance(alfa, bool) or not 0 < alfa < 0.5:
                r.aviso("A-SEM-ALFA", "plano_analise.alfa", "Declare o nível de significância 'alfa' (ex.: 0.05) ou o critério de inferência usado.")
            if not texto(plano.get("software")):
                r.info("A-SEM-SOFTWARE", "plano_analise.software", "Informe o software e a versão (R 4.4, Python 3.12, Stata 18…).")

            mult = plano.get("multiplicidade") if isinstance(plano.get("multiplicidade"), dict) else {}
            met_mult = texto(mult.get("metodo"))
            vocab_mult = self.cat.vocab("metodos_multiplicidade")
            n_testes = max(len(confirmatorias_h), len(conf_a))
            if met_mult and met_mult not in vocab_mult:
                r.erro("A-MULTIPLICIDADE-INVALIDA", "plano_analise.multiplicidade.metodo", f"Método '{met_mult}' inválido. Use um de: {', '.join(sorted(vocab_mult))}.")
            elif n_testes > 1 and met_mult in ("", "nao-se-aplica"):
                r.erro("A-SEM-MULTIPLICIDADE", "plano_analise.multiplicidade", f"{n_testes} testes confirmatórios sem controle da multiplicidade (Holm, hierárquica, desfecho primário único…).")

            df = plano.get("dados_faltantes") if isinstance(plano.get("dados_faltantes"), dict) else {}
            estr = texto(df.get("estrategia"))
            vocab_df = self.cat.vocab("estrategias_dados_faltantes")
            if not estr:
                r.erro("A-SEM-DADOS-FALTANTES", "plano_analise.dados_faltantes", f"Diga como os dados faltantes serão tratados: {', '.join(sorted(vocab_df))}.")
            elif estr not in vocab_df:
                r.erro("A-DADOS-FALTANTES-INVALIDO", "plano_analise.dados_faltantes.estrategia", f"Estratégia '{estr}' inválida. Use uma de: {', '.join(sorted(vocab_df))}.")
            elif estr == "casos-completos" and not texto(df.get("justificativa")):
                r.aviso("A-CASOS-COMPLETOS", "plano_analise.dados_faltantes", "Casos completos só é válido se os dados faltarem completamente ao acaso; justifique ou planeje imputação múltipla como sensibilidade.")
            elif estr == "ultima-observacao":
                r.aviso("A-LOCF", "plano_analise.dados_faltantes", "Última observação levada adiante gera viés; use imputação múltipla ou modelos mistos e deixe LOCF como sensibilidade.")

            if (confirmatorias_h or conf_a) and not [x for x in como_lista(plano.get("sensibilidade")) if texto(str(x))]:
                r.aviso("A-SEM-SENSIBILIDADE", "plano_analise.sensibilidade", "Nenhuma análise de sensibilidade. Liste ao menos uma (outra estratégia para faltantes, exclusão de casos, outro ajuste).")

        for iid, a in conf_a.items():
            if not texto(a.get("tamanho_efeito")):
                r.erro("A-SEM-TAMANHO-EFEITO", iid, "Análise confirmatória sem medida de 'tamanho_efeito' (RR, OR, HR, diferença de médias, d…) com IC 95%.")
            if not texto(a.get("pressupostos")):
                r.info("A-SEM-PRESSUPOSTOS", iid, "Informe os pressupostos da técnica e como serão verificados.")
            alvos_h = [x for x in como_lista(a.get("responde_a")) if x in self.itens["hipoteses"]]
            if not any(x in confirmatorias_h for x in alvos_h):
                r.aviso("A-CONFIRMATORIA-SEM-H", iid, "Análise marcada como confirmatória sem hipótese confirmatória em 'responde_a'.")
        for h in confirmatorias_h:
            cobrem = [a for a in analises.values() if h in como_lista(a.get("responde_a"))]
            if cobrem and not any(a.get("confirmatoria") is True for a in cobrem):
                r.aviso("A-H-CONFIRMATORIA-NAO-MARCADA", h, "A análise da hipótese confirmatória não está marcada com 'confirmatoria: true'.")

        tam = (self.m.get("amostra") or {}).get("tamanho") if isinstance(self.m.get("amostra"), dict) else None
        metodo = texto((tam or {}).get("metodo")) if isinstance(tam, dict) else ""
        if confirmatorias_h and metodo and metodo not in ("calculo", "censo"):
            r.aviso("A-CONFIRMATORIA-SEM-PODER", "amostra.tamanho", "Há hipótese confirmatória, mas o tamanho da amostra não foi calculado: o poder do teste é desconhecido.")

    def _plano_qualitativo(self) -> None:
        r = self.rel
        pq = self.m.get("plano_qualitativo")
        if not isinstance(pq, dict) or not pq:
            r.erro("A-SEM-PLANO-QUALITATIVO", "plano_qualitativo", "Defina o plano de análise qualitativa: método, codificação e critérios de rigor.")
            return
        vocab = self.cat.vocab("analises_qualitativas")
        metodo = texto(pq.get("metodo"))
        if metodo not in vocab:
            r.erro("A-QUALI-METODO", "plano_qualitativo.metodo", f"Nomeie o método de análise: {', '.join(sorted(vocab))}.")
        if not texto(pq.get("codificacao")):
            r.aviso("A-QUALI-SEM-CODIFICACAO", "plano_qualitativo.codificacao", "Descreva a codificação: quem codifica, indutiva ou dedutiva, livro de códigos, como as divergências são resolvidas.")
        crit = pq.get("criterios_rigor") if isinstance(pq.get("criterios_rigor"), dict) else {}
        faltando = [c for c in self.cat.vocab("criterios_rigor") if not texto(crit.get(c))]
        if faltando:
            r.aviso("A-QUALI-RIGOR", "plano_qualitativo.criterios_rigor", f"Estratégias de rigor não definidas para: {', '.join(sorted(faltando))}.")
        if not texto(pq.get("reflexividade")):
            r.aviso("A-QUALI-SEM-REFLEXIVIDADE", "plano_qualitativo.reflexividade", "Declare a posição do pesquisador e como a reflexividade será registrada (diário reflexivo).")


# --------------------------------------------------------------------------- #
# Tabela da matriz de amarração (markdown)
# --------------------------------------------------------------------------- #


def tabela_markdown(matriz: dict) -> str:
    def ids(lista):
        return {texto(i.get("id")): i for i in (lista or []) if isinstance(i, dict)}

    hs, vs = ids(matriz.get("hipoteses")), ids(matriz.get("variaveis"))
    analises = [a for a in (matriz.get("analise") or []) if isinstance(a, dict)]
    linhas = [
        "| Objetivo específico | Hipóteses | Variáveis | Coleta | Análise |",
        "|---|---|---|---|---|",
    ]
    for oe in matriz.get("objetivos_especificos") or []:
        if not isinstance(oe, dict):
            continue
        oid = texto(oe.get("id"))
        h_ids = como_lista(oe.get("hipoteses"))
        v_ids = list(dict.fromkeys(como_lista(oe.get("variaveis")) + [v for h in h_ids for v in como_lista(hs.get(h, {}).get("variaveis"))]))
        c_ids = list(dict.fromkeys(c for v in v_ids for c in como_lista(vs.get(v, {}).get("coleta"))))
        a_ids = [texto(a.get("id")) for a in analises if set(como_lista(a.get("responde_a"))) & ({oid} | set(h_ids))]
        def fmt(xs, lacuna=True):
            return ", ".join(xs) if xs else ("**— lacuna**" if lacuna else "—")
        linhas.append(f"| {oid}: {texto(oe.get('texto'))} | {fmt(h_ids, lacuna=False)} | {fmt(v_ids)} | {fmt(c_ids)} | {fmt(a_ids)} |")
    return "\n".join(linhas)


# --------------------------------------------------------------------------- #


def abordagem_do_projeto(dir_projeto: Path) -> str | None:
    arq = dir_projeto / "desenho.yaml"
    if not arq.is_file():
        return None
    try:
        d = carregar_yaml(arq) or {}
    except ErroArquivo:
        return None
    return texto((d.get("classificacao") or {}).get("abordagem")) or None


def validar_arquivo(caminho: Path, fase: str, catalogo: Catalogo | None = None) -> Relatorio:
    catalogo = catalogo or Catalogo()
    matriz = carregar_yaml(caminho) or {}
    abordagem = abordagem_do_projeto(Path(caminho).parent)
    rel = ValidadorMatriz(matriz, catalogo, abordagem).validar(fase)
    rel.titulo += f" — {caminho}"
    return rel


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Valida a matriz de amarração (matriz.yaml).")
    ap.add_argument("matriz", nargs="?", default="matriz.yaml")
    ap.add_argument("--fase", choices=FASES, default="problema")
    ap.add_argument("--formato", choices=("texto", "json"), default="texto")
    ap.add_argument("--tabela", action="store_true", help="Imprime a matriz como tabela markdown.")
    args = ap.parse_args(argv)
    try:
        rel = validar_arquivo(Path(args.matriz), args.fase)
    except ErroArquivo as e:
        sys.stderr.write(f"Erro: {e}\n")
        return 2
    if args.tabela:
        print(tabela_markdown(carregar_yaml(Path(args.matriz)) or {}))
        print()
    rel.imprimir(args.formato)
    return 0 if rel.aprovado else 1


if __name__ == "__main__":
    # No Windows o console pode estar em cp1252, e a saída tem acentos e símbolos (→ ℹ ⚠ ₁).
    for _fluxo in (sys.stdout, sys.stderr):
        if hasattr(_fluxo, "reconfigure"):
            _fluxo.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
