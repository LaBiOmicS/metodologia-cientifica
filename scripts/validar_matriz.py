#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Valida a matriz de amarração (matriz.yaml) de um projeto de pesquisa.

A validação é cumulativa por fase:

  problema  problema, pergunta estruturada, objetivos e hipóteses
  desenho   + variáveis operacionalizadas ligadas a objetivos e hipóteses
  coleta    + cada variável ligada a uma técnica/instrumento de coleta
  analise   + cada objetivo e hipótese confirmatória coberto por uma análise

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
    sys.exit(main())
