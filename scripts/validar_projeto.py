#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Valida projeto.yaml e desenho.yaml de um projeto de pesquisa.

Uso:
  validar_projeto.py [diretorio] [--exigir-desenho] [--formato texto|json]

Código de saída: 0 aprovado, 1 reprovado, 2 arquivo inválido.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from _nucleo import Catalogo, ErroArquivo, Relatorio, carregar_yaml, como_lista, texto

AREAS = {"geral", "saude", "sociais-humanas", "exatas-computacao", "humanidades"}
NIVEIS = {"tcc", "especializacao", "mestrado", "doutorado", "artigo", "projeto-financiamento", "outro"}
NORMAS = {"abnt", "apa", "vancouver"}
IDIOMAS = {"pt-BR", "en", "es"}


def validar_projeto_yaml(p: dict, cat: Catalogo, rel: Relatorio) -> None:
    if not isinstance(p, dict) or not p:
        rel.erro("PJ-VAZIO", "projeto.yaml", "Arquivo vazio ou não é um mapeamento YAML.")
        return
    if not texto(p.get("titulo")):
        rel.erro("PJ-SEM-TITULO", "titulo", "Defina um título provisório.")
    area = texto(p.get("area"))
    if area not in AREAS:
        rel.erro("PJ-AREA", "area", f"'area' deve ser uma de: {', '.join(sorted(AREAS))}.")
    perfil = texto(p.get("perfil")) or "geral"
    if perfil not in cat.perfis:
        rel.erro("PJ-PERFIL", "perfil", f"Perfil '{perfil}' não existe no catálogo. Disponíveis: {', '.join(sorted(cat.perfis))}.")
    elif area and area != "geral" and perfil == "geral" and area not in cat.perfis:
        rel.info("PJ-PERFIL-GERAL", "perfil", f"Ainda não há perfil específico para '{area}'; usando o perfil geral.")
    if texto(p.get("nivel")) not in NIVEIS:
        rel.erro("PJ-NIVEL", "nivel", f"'nivel' deve ser um de: {', '.join(sorted(NIVEIS))}.")
    if texto(p.get("norma")) not in NORMAS:
        rel.erro("PJ-NORMA", "norma", f"'norma' deve ser uma de: {', '.join(sorted(NORMAS))}.")
    if texto(p.get("idioma_texto")) not in IDIOMAS:
        rel.erro("PJ-IDIOMA", "idioma_texto", f"'idioma_texto' deve ser um de: {', '.join(sorted(IDIOMAS))}.")


def validar_desenho_yaml(d: dict, cat: Catalogo, rel: Relatorio) -> None:
    if not isinstance(d, dict) or not d:
        rel.erro("DS-VAZIO", "desenho.yaml", "Arquivo vazio ou não é um mapeamento YAML.")
        return

    # Classificação
    cl = d.get("classificacao")
    if not isinstance(cl, dict):
        rel.erro("DS-SEM-CLASSIFICACAO", "classificacao", "Classifique a pesquisa (natureza, abordagem, objetivos, procedimentos).")
        cl = {}
    for campo, multiplo in (("natureza", False), ("abordagem", False), ("objetivos", True), ("procedimentos", True)):
        valores = [texto(v) for v in como_lista(cl.get(campo))]
        vocab = cat.vocab(campo)
        if not valores or not all(valores):
            rel.erro("DS-CLASSIFICACAO-FALTANDO", f"classificacao.{campo}", f"Informe '{campo}'. Opções: {', '.join(sorted(vocab))}.")
            continue
        if not multiplo and len(valores) > 1:
            rel.erro("DS-CLASSIFICACAO-MULTIPLA", f"classificacao.{campo}", f"'{campo}' aceita um único valor.")
        for v in valores:
            if v not in vocab:
                rel.erro("DS-CLASSIFICACAO-INVALIDA", f"classificacao.{campo}", f"'{v}' não é válido. Opções: {', '.join(sorted(vocab))}.")

    # Desenho escolhido
    ds = d.get("desenho")
    if not isinstance(ds, dict):
        rel.erro("DS-SEM-DESENHO", "desenho", "Informe o desenho escolhido (desenho.id e desenho.justificativa).")
        ds = {}
    did = texto(ds.get("id"))
    entrada = cat.desenhos.get(did)
    if not did:
        rel.erro("DS-SEM-ID", "desenho.id", "Informe o id do desenho (do catálogo, ou 'personalizado').")
    elif did == "personalizado":
        if not texto(ds.get("descricao")):
            rel.erro("DS-PERSONALIZADO-SEM-DESCRICAO", "desenho.descricao", "Desenho personalizado exige 'descricao'.")
    elif entrada is None:
        rel.erro("DS-ID-DESCONHECIDO", "desenho.id", f"Desenho '{did}' não existe no catálogo. Rode 'catalogo.py listar'.")
    if not texto(ds.get("justificativa")):
        rel.erro("DS-SEM-JUSTIFICATIVA", "desenho.justificativa", "Justifique por que este desenho responde à pergunta.")
    alternativas = como_lista(ds.get("alternativas"))
    if not alternativas:
        rel.aviso("DS-SEM-ALTERNATIVAS", "desenho.alternativas", "Registre ao menos uma alternativa considerada e o motivo do descarte.")
    for i, alt in enumerate(alternativas, 1):
        if not isinstance(alt, dict) or not texto(alt.get("id")) or not texto(alt.get("motivo_descarte")):
            rel.erro("DS-ALTERNATIVA-INCOMPLETA", f"desenho.alternativas[{i}]", "Cada alternativa precisa de 'id' e 'motivo_descarte'.")

    if entrada:
        ab_cat = texto((entrada.get("classificacao") or {}).get("abordagem"))
        ab = texto(cl.get("abordagem"))
        if ab and ab_cat and ab != ab_cat:
            rel.aviso("DS-ABORDAGEM-DIVERGENTE", "classificacao.abordagem", f"Abordagem '{ab}' difere da usual para '{did}' ('{ab_cat}'). Justifique ou revise.")

    # Ameaças à validade
    tipos = cat.vocab("tipos_validade")
    ameacas = como_lista(d.get("ameacas_validade"))
    if not ameacas:
        rel.erro("DS-SEM-AMEACAS", "ameacas_validade", "Liste as ameaças à validade e como cada uma será mitigada.")
    cobertas = set()
    for i, a in enumerate(ameacas, 1):
        local = f"ameacas_validade[{i}]"
        if not isinstance(a, dict):
            rel.erro("DS-AMEACA-TIPO", local, "Cada ameaça deve ser um mapeamento.")
            continue
        cobertas.add(texto(a.get("id")))
        if not texto(a.get("descricao")) and not texto(a.get("id")):
            rel.erro("DS-AMEACA-SEM-DESCRICAO", local, "Ameaça sem 'id' nem 'descricao'.")
        if texto(a.get("tipo")) not in tipos:
            rel.erro("DS-AMEACA-TIPO-VALIDADE", local, f"'tipo' deve ser um de: {', '.join(sorted(tipos))}.")
        if not texto(a.get("mitigacao")):
            rel.erro("DS-AMEACA-SEM-MITIGACAO", local, "Ameaça sem 'mitigacao'. Se não há mitigação possível, diga isso e registre como limitação.")
    if entrada:
        tipicas = {texto(a.get("id")) for a in entrada.get("ameacas_validade") or []}
        nao_tratadas = sorted(tipicas - cobertas)
        if nao_tratadas:
            rel.aviso("DS-AMEACAS-TIPICAS-AUSENTES", "ameacas_validade", f"Ameaças típicas de '{did}' não tratadas: {', '.join(nao_tratadas)}. Trate-as ou explique por que não se aplicam.")

    # Diretriz de relato
    if "diretriz_relato" not in d:
        rel.erro("DS-SEM-DIRETRIZ", "diretriz_relato", "Informe a diretriz de relato (ou null, justificando em 'diretriz_justificativa').")
    else:
        dr = d.get("diretriz_relato")
        if dr is None:
            if not texto(d.get("diretriz_justificativa")):
                rel.aviso("DS-DIRETRIZ-NULA", "diretriz_relato", "Sem diretriz de relato; registre o motivo em 'diretriz_justificativa'.")
        elif texto(dr) not in cat.diretrizes:
            rel.erro("DS-DIRETRIZ-DESCONHECIDA", "diretriz_relato", f"Diretriz '{dr}' não está no índice. Opções: {', '.join(sorted(cat.diretrizes))}.")
        elif entrada and entrada.get("diretriz_relato") and texto(dr) != entrada.get("diretriz_relato"):
            rel.info("DS-DIRETRIZ-DIVERGENTE", "diretriz_relato", f"O catálogo sugere {entrada.get('diretriz_relato')} para '{did}'.")


def validar_diretorio(dir_projeto: Path, exigir_desenho: bool = False, cat: Catalogo | None = None) -> Relatorio:
    cat = cat or Catalogo()
    rel = Relatorio(f"validar_projeto — {dir_projeto}")
    validar_projeto_yaml(carregar_yaml(dir_projeto / "projeto.yaml") or {}, cat, rel)
    arq_desenho = dir_projeto / "desenho.yaml"
    if arq_desenho.is_file():
        d = carregar_yaml(arq_desenho) or {}
        preenchido = isinstance(d, dict) and bool(texto((d.get("desenho") or {}).get("id")))
        if preenchido or exigir_desenho:
            validar_desenho_yaml(d, cat, rel)
        else:
            rel.info("DS-NAO-PREENCHIDO", "desenho.yaml", "desenho.yaml ainda é o modelo vazio; será preenchido na skill escolher-desenho.")
    elif exigir_desenho:
        rel.erro("DS-AUSENTE", "desenho.yaml", "desenho.yaml não existe. Use a skill escolher-desenho.")
    return rel


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Valida projeto.yaml e desenho.yaml.")
    ap.add_argument("diretorio", nargs="?", default=".")
    ap.add_argument("--exigir-desenho", action="store_true")
    ap.add_argument("--formato", choices=("texto", "json"), default="texto")
    args = ap.parse_args(argv)
    try:
        rel = validar_diretorio(Path(args.diretorio), args.exigir_desenho)
    except ErroArquivo as e:
        sys.stderr.write(f"Erro: {e}\n")
        return 2
    rel.imprimir(args.formato)
    return 0 if rel.aprovado else 1


if __name__ == "__main__":
    # No Windows o console pode estar em cp1252, e a saída tem acentos e símbolos (→ ℹ ⚠ ₁).
    for _fluxo in (sys.stdout, sys.stderr):
        if hasattr(_fluxo, "reconfigure"):
            _fluxo.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
