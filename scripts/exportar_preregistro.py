#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Gera o rascunho de um pré-registro (OSF, AsPredicted, PROSPERO, ReBEC) a partir
dos arquivos do projeto. Os itens sem fonte nos arquivos ficam como [PREENCHER].

Os modelos ficam em catalogo/pre-registro/*.yaml (paráfrases dos formulários;
confira o formulário oficial antes de submeter). A exportação é um rascunho para
o pesquisador revisar e colar na plataforma: o plugin não submete nada.

Uso:
  exportar_preregistro.py [dir] --modelo osf|aspredicted|prospero|rebec [--saida arquivo.md]
  exportar_preregistro.py --listar

Código de saída: 0 gerado, 1 modelo inadequado ao desenho (gera mesmo assim), 2 erro.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from _nucleo import Catalogo, ErroArquivo, carregar_yaml, como_lista, texto

PREENCHER = "[PREENCHER]"


def _ler(d: Path, nome: str) -> dict:
    arq = d / nome
    if not arq.is_file():
        return {}
    try:
        return carregar_yaml(arq) or {}
    except ErroArquivo:
        return {}


class Fontes:
    """Geradores de texto a partir de projeto.yaml, matriz.yaml, desenho.yaml e etica.yaml."""

    def __init__(self, d: Path, cat: Catalogo):
        self.cat = cat
        self.pj = _ler(d, "projeto.yaml")
        self.m = _ler(d, "matriz.yaml")
        self.ds = _ler(d, "desenho.yaml")
        self.et = _ler(d, "planejamento/etica/etica.yaml")
        self.vs = {texto(v.get("id")): v for v in self.m.get("variaveis") or [] if isinstance(v, dict)}
        self.cs = {texto(c.get("id")): c for c in self.m.get("coleta") or [] if isinstance(c, dict)}

    # utilitários ------------------------------------------------------------
    def _var(self, v: dict) -> str:
        instrs = [texto(self.cs.get(c, {}).get("instrumento")) for c in como_lista(v.get("coleta"))]
        instr = f" Instrumento: {'; '.join(i for i in instrs if i)}." if any(instrs) else ""
        return f"- **{texto(v.get('nome'))}** ({v.get('id')}, {texto(v.get('tipo'))}): {texto(v.get('definicao_operacional'))}{instr}"

    def _vars_papel(self, *papeis: str) -> str:
        linhas = [self._var(v) for v in self.vs.values() if texto(v.get("papel")) in papeis]
        return "\n".join(linhas)

    def _analises(self, confirmatoria: bool) -> str:
        linhas = []
        for a in self.m.get("analise") or []:
            if not isinstance(a, dict) or bool(a.get("confirmatoria") is True) != confirmatoria:
                continue
            extra = []
            if texto(a.get("tamanho_efeito")):
                extra.append(f"Medida de efeito: {texto(a['tamanho_efeito'])}.")
            if texto(a.get("pressupostos")):
                extra.append(f"Pressupostos: {texto(a['pressupostos'])}")
            alvo = ", ".join(como_lista(a.get("responde_a")))
            linhas.append(f"- {a.get('id')} ({alvo}): {texto(a.get('tecnica'))}. {' '.join(extra)}".rstrip())
        return "\n".join(linhas)

    def _plano(self) -> dict:
        p = self.m.get("plano_analise")
        return p if isinstance(p, dict) else {}

    def _amostra(self) -> dict:
        a = self.m.get("amostra")
        return a if isinstance(a, dict) else {}

    # geradores (nomes usados no campo 'fonte' dos modelos) -------------------
    def titulo(self) -> str:
        return texto(self.pj.get("titulo"))

    def titulo_desenho(self) -> str:
        return f"{self.titulo()} — {self.desenho()}"

    def problema_pergunta(self) -> str:
        perg = (self.m.get("pergunta") or {}).get("texto")
        return "\n\n".join(x for x in (texto(self.m.get("problema")), f"Pergunta: {texto(perg)}" if texto(perg) else "") if x)

    def pergunta_estruturada(self) -> str:
        perg = self.m.get("pergunta") or {}
        comp = perg.get("componentes") or {}
        linhas = [texto(perg.get("texto"))] + [f"- {k}: {v}" for k, v in comp.items()]
        return "\n".join(x for x in linhas if x)

    def _componente(self, *chaves: str) -> str:
        comp = (self.m.get("pergunta") or {}).get("componentes") or {}
        return "; ".join(texto(str(comp[k])) for k in chaves if k in comp)

    def componente_P(self) -> str:
        return self._componente("P", "S")

    def componente_IE(self) -> str:
        return self._componente("I", "E", "PI")

    def componente_C(self) -> str:
        return self._componente("C")

    def hipoteses_confirmatorias(self) -> str:
        linhas = []
        for h in self.m.get("hipoteses") or []:
            if isinstance(h, dict) and texto(h.get("tipo")) == "confirmatoria":
                linhas.append(f"- {h.get('id')}: {texto(h.get('texto'))} H0: {texto(h.get('h0'))} Critério de falsificação: {texto(h.get('falsificacao'))}")
        return "\n".join(linhas)

    def desenho(self) -> str:
        ds = self.ds.get("desenho") or {}
        did = texto(ds.get("id"))
        nome = texto(self.cat.desenhos.get(did, {}).get("nome")) or texto(ds.get("descricao")) or did
        return f"{nome}. {texto(ds.get('justificativa'))}".strip()

    def classificacao(self) -> str:
        cl = self.ds.get("classificacao") or {}
        if not cl:
            return ""
        return (f"Natureza {cl.get('natureza')}; abordagem {cl.get('abordagem')}; objetivos "
                f"{', '.join(como_lista(cl.get('objetivos')))}; procedimentos {', '.join(como_lista(cl.get('procedimentos')))}.")

    def populacao_elegibilidade(self) -> str:
        a = self._amostra()
        el = a.get("elegibilidade") or {}
        partes = []
        if texto(a.get("populacao")):
            partes.append(f"População: {texto(a['populacao'])}")
        if el.get("inclusao"):
            partes.append("Inclusão:\n" + "\n".join(f"- {x}" for x in como_lista(el["inclusao"])))
        if el.get("exclusao"):
            partes.append("Exclusão:\n" + "\n".join(f"- {x}" for x in como_lista(el["exclusao"])))
        amg = a.get("amostragem") or {}
        if texto(amg.get("tipo")):
            partes.append(f"Amostragem: {amg['tipo']}. {texto(amg.get('descricao'))}".strip())
        if texto(a.get("recrutamento")):
            partes.append(f"Recrutamento: {texto(a['recrutamento'])}")
        return "\n\n".join(partes)

    def tamanho_amostra(self) -> str:
        t = self._amostra().get("tamanho") or {}
        return f"n = {t['n']}" if t.get("n") else ""

    def justificativa_tamanho(self) -> str:
        t = self._amostra().get("tamanho") or {}
        partes = [texto(t.get("justificativa")), texto(t.get("criterio_saturacao"))]
        if texto(t.get("comando")):
            partes.append(f"Reproduzível com: `{texto(t['comando'])}`")
        return "\n\n".join(p for p in partes if p)

    def tamanho_e_justificativa(self) -> str:
        return "\n\n".join(x for x in (self.tamanho_amostra(), self.justificativa_tamanho()) if x)

    def variaveis_independentes(self) -> str:
        return self._vars_papel("independente")

    def variaveis_dependentes(self) -> str:
        return self._vars_papel("dependente")

    def variaveis_medidas(self) -> str:
        return self._vars_papel("dependente", "confundidora", "mediadora", "moderadora", "controle", "descritiva")

    def analises_confirmatorias(self) -> str:
        return self._analises(True)

    def analises_exploratorias(self) -> str:
        linhas = self._analises(False)
        nota = texto(self._plano().get("exploratorias"))
        return "\n\n".join(x for x in (linhas, nota) if x)

    def inferencia(self) -> str:
        p = self._plano()
        if not p:
            return ""
        mult = p.get("multiplicidade") or {}
        return f"α = {p.get('alfa')}. Multiplicidade: {texto(mult.get('metodo'))}. {texto(mult.get('justificativa'))}".strip()

    def exclusoes(self) -> str:
        p = self._plano()
        partes = []
        if texto(p.get("outliers")):
            partes.append(f"Outliers: {texto(p['outliers'])}")
        exc = (self._amostra().get("elegibilidade") or {}).get("exclusao")
        if exc:
            partes.append("Critérios de exclusão:\n" + "\n".join(f"- {x}" for x in como_lista(exc)))
        return "\n\n".join(partes)

    def dados_faltantes(self) -> str:
        df = self._plano().get("dados_faltantes") or {}
        return f"{texto(df.get('estrategia'))}. {texto(df.get('justificativa'))}".strip(". ") if df else ""

    def sensibilidade_etica(self) -> str:
        sens = como_lista(self._plano().get("sensibilidade"))
        partes = []
        if sens:
            partes.append("Análises de sensibilidade:\n" + "\n".join(f"- {x}" for x in sens))
        if self.etica():
            partes.append(self.etica())
        return "\n\n".join(partes)

    def ferramenta_vies(self) -> str:
        return texto(self.ds.get("ferramenta_vies"))

    def etica(self) -> str:
        if not self.et:
            return ""
        comite = texto(self.et.get("comite"))
        if comite == "dispensa":
            return f"Dispensa de apreciação ética ({texto((self.et.get('dispensa') or {}).get('base'))})."
        return f"Apreciação pelo {comite.upper()}; submissão prevista em {self.et.get('submissao_prevista')}. CAAE: {PREENCHER}."

    def inicio_coleta(self) -> str:
        v = self.et.get("inicio_coleta_previsto")
        return str(v) if v else ""

    def compartilhamento(self) -> str:
        lg = self.et.get("lgpd") or {}
        g = self.et.get("gestao_dados") or {}
        return " ".join(x for x in (texto(lg.get("compartilhamento")), f"Repositório: {texto(g.get('repositorio'))}." if texto(g.get("repositorio")) else "") if x)


def exportar(d: Path, modelo_id: str, cat: Catalogo | None = None) -> tuple[str, list[str]]:
    cat = cat or Catalogo()
    modelo = cat.preregistro.get(modelo_id)
    if not modelo:
        raise ErroArquivo(f"modelo '{modelo_id}' não existe. Opções: {', '.join(cat.preregistro)}")
    f = Fontes(d, cat)
    avisos: list[str] = []
    did = texto((f.ds.get("desenho") or {}).get("id"))
    if modelo.get("desenhos") and did and did not in modelo["desenhos"]:
        avisos.append(f"O modelo {modelo['nome']} é indicado para {', '.join(modelo['desenhos'])}; o desenho do projeto é '{did}'.")
    linhas = [f"# Pré-registro — {modelo['nome']}", "",
              "> Rascunho gerado por metodologia-cientifica a partir de matriz.yaml, desenho.yaml e etica.yaml.",
              f"> As perguntas são paráfrases do formulário: confira o oficial em {modelo.get('url')}.",
              f"> Idioma do formulário: {modelo.get('idioma', '?')}. Itens {PREENCHER} precisam ser completados por você.", ""]
    secao_atual = None
    pendentes = 0
    for item in modelo.get("itens") or []:
        if item.get("secao") and item["secao"] != secao_atual:
            secao_atual = item["secao"]
            linhas += [f"## {secao_atual}", ""]
        fonte = item.get("fonte")
        conteudo = ""
        if fonte:
            gerador = getattr(f, fonte, None)
            if gerador is None:
                raise ErroArquivo(f"modelo '{modelo_id}': fonte desconhecida '{fonte}'")
            conteudo = gerador()
        if not conteudo:
            conteudo = PREENCHER
            pendentes += 1
        nivel = "###" if item.get("secao") else "##"
        linhas += [f"{nivel} {item['pergunta']}", "", conteudo, ""]
    if pendentes:
        avisos.append(f"{pendentes} item(ns) ficaram como {PREENCHER}.")
    return "\n".join(linhas).rstrip() + "\n", avisos


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gera o rascunho de um pré-registro a partir do projeto.")
    ap.add_argument("diretorio", nargs="?", default=".")
    ap.add_argument("--modelo")
    ap.add_argument("--saida", help="Arquivo de saída (padrão: pre-registro/<modelo>.md).")
    ap.add_argument("--listar", action="store_true")
    args = ap.parse_args(argv)
    cat = Catalogo()
    if args.listar or not args.modelo:
        for mid, m in cat.preregistro.items():
            print(f"- **{mid}** — {m['nome']}: {m.get('para', '')}")
        return 0
    d = Path(args.diretorio)
    try:
        texto_md, avisos = exportar(d, args.modelo, cat)
    except ErroArquivo as e:
        sys.stderr.write(f"Erro: {e}\n")
        return 2
    saida = Path(args.saida) if args.saida else d / "pre-registro" / f"{args.modelo}.md"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(texto_md, encoding="utf-8")
    print(f"Rascunho gravado em {saida}")
    for a in avisos:
        print(f"⚠ {a}")
    inadequado = any("é indicado para" in a for a in avisos)
    return 1 if inadequado else 0


if __name__ == "__main__":
    # No Windows o console pode estar em cp1252, e a saída tem acentos e símbolos (→ ℹ ⚠ ₁).
    for _fluxo in (sys.stdout, sys.stderr):
        if hasattr(_fluxo, "reconfigure"):
            _fluxo.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
