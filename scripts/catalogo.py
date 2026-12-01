#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Consulta e valida o catálogo de desenhos, perfis e vocabulário.

Uso:
  catalogo.py listar [--abordagem X] [--procedimento X] [--objetivo X] [--responde-a X] [--perfil X]
  catalogo.py mostrar <id-do-desenho>
  catalogo.py vocab [secao]
  catalogo.py validar          # integridade do catálogo (usado nos testes)
"""

from __future__ import annotations

import argparse
import sys

import yaml

from _nucleo import Catalogo, Relatorio, como_lista, texto

CAMPOS_OBRIGATORIOS = (
    "id", "nome", "descricao", "classificacao", "responde_a", "quando_usar",
    "quando_evitar", "exige", "ameacas_validade", "diretriz_relato",
    "analise_tipica", "etica", "referencias", "estrutura_pergunta",
)


def listar(cat: Catalogo, args) -> int:
    ids = cat.desenhos.keys()
    if args.perfil:
        perfil = cat.perfis.get(args.perfil)
        if not perfil:
            sys.stderr.write(f"Perfil '{args.perfil}' não existe.\n")
            return 1
        ids = [i for i in perfil.get("desenhos_tipicos", []) if i in cat.desenhos]
    print("| id | desenho | abordagem | objetivos | procedimentos | diretriz |")
    print("|---|---|---|---|---|---|")
    for i in ids:
        d = cat.desenhos[i]
        cl = d.get("classificacao") or {}
        if args.abordagem and cl.get("abordagem") != args.abordagem:
            continue
        if args.procedimento and args.procedimento not in como_lista(cl.get("procedimentos")):
            continue
        if args.objetivo and args.objetivo not in como_lista(cl.get("objetivos")):
            continue
        if args.responde_a and args.responde_a not in como_lista(d.get("responde_a")):
            continue
        print(f"| {i} | {d.get('nome')} | {cl.get('abordagem')} | {', '.join(como_lista(cl.get('objetivos')))} "
              f"| {', '.join(como_lista(cl.get('procedimentos')))} | {d.get('diretriz_relato') or '—'} |")
    return 0


def mostrar(cat: Catalogo, did: str) -> int:
    d = cat.desenhos.get(did)
    if not d:
        sys.stderr.write(f"Desenho '{did}' não existe. Disponíveis: {', '.join(sorted(cat.desenhos))}\n")
        return 1
    saida = {k: v for k, v in d.items() if not k.startswith("_")}
    print(yaml.safe_dump(saida, allow_unicode=True, sort_keys=False, width=100))
    return 0


def vocab(cat: Catalogo, secao: str | None) -> int:
    secoes = [secao] if secao else list(cat.classificacao)
    for s in secoes:
        if s not in cat.classificacao:
            sys.stderr.write(f"Seção '{s}' não existe. Opções: {', '.join(cat.classificacao)}\n")
            return 1
        print(f"## {s}")
        for k, v in cat.classificacao[s].items():
            desc = v.get("uso") if isinstance(v, dict) else v
            print(f"- **{k}**: {desc}")
        print()
    return 0


def validar_catalogo(cat: Catalogo) -> Relatorio:
    rel = Relatorio("catalogo — integridade")
    tipos_validade = cat.vocab("tipos_validade")
    estruturas = cat.vocab("estruturas_pergunta")
    for did, d in cat.desenhos.items():
        if d.get("_arquivo") != f"{did}.yaml":
            rel.erro("CAT-ARQUIVO", did, f"Nome do arquivo ({d.get('_arquivo')}) difere do id.")
        for campo in CAMPOS_OBRIGATORIOS:
            if campo not in d:
                rel.erro("CAT-CAMPO", did, f"Campo obrigatório ausente: {campo}.")
        cl = d.get("classificacao") or {}
        for campo in ("natureza", "abordagem", "objetivos", "procedimentos"):
            for v in como_lista(cl.get(campo)):
                if v not in cat.vocab(campo):
                    rel.erro("CAT-VOCAB", did, f"classificacao.{campo}: '{v}' fora do vocabulário.")
        if texto(d.get("estrutura_pergunta")) not in estruturas:
            rel.erro("CAT-ESTRUTURA", did, f"estrutura_pergunta '{d.get('estrutura_pergunta')}' fora do vocabulário.")
        dr = d.get("diretriz_relato")
        if dr is not None and dr not in cat.diretrizes:
            rel.erro("CAT-DIRETRIZ", did, f"Diretriz '{dr}' ausente do índice.")
        ids_ameaca = set()
        for a in d.get("ameacas_validade") or []:
            if not isinstance(a, dict) or not all(texto(a.get(k)) for k in ("id", "tipo", "descricao", "mitigacao")):
                rel.erro("CAT-AMEACA", did, f"Ameaça incompleta: {a}")
                continue
            if a["tipo"] not in tipos_validade:
                rel.erro("CAT-AMEACA-TIPO", did, f"Tipo de validade '{a['tipo']}' fora do vocabulário.")
            if a["id"] in ids_ameaca:
                rel.erro("CAT-AMEACA-DUP", did, f"Ameaça repetida: {a['id']}.")
            ids_ameaca.add(a["id"])
    for pid, p in cat.perfis.items():
        for did in p.get("desenhos_tipicos") or []:
            if did not in cat.desenhos:
                rel.erro("CAT-PERFIL-DESENHO", pid, f"Desenho '{did}' listado no perfil não existe.")
    for secao in ("tipos_amostragem", "metodos_tamanho_amostra", "metodos_multiplicidade",
                  "estrategias_dados_faltantes", "analises_qualitativas", "criterios_rigor"):
        if not cat.vocab(secao):
            rel.erro("CAT-VOCAB-AUSENTE", "classificacao", f"Seção '{secao}' ausente ou vazia.")
    for secao in ("envolve", "comites", "dispensa_cep", "niveis_risco", "consentimento", "vulneraveis",
                  "elementos_tcle", "lgpd_bases", "registro_ensaio"):
        if not cat.etica.get(secao):
            rel.erro("CAT-ETICA", "etica/brasil.yaml", f"Seção '{secao}' ausente ou vazia.")
    for vid, v in (cat.etica.get("vulneraveis") or {}).items():
        for t in v.get("exige") or []:
            if t not in (cat.etica.get("consentimento") or {}):
                rel.erro("CAT-ETICA-TERMO", vid, f"Termo '{t}' fora do vocabulário de consentimento.")
    from exportar_preregistro import Fontes
    for mid, m in cat.preregistro.items():
        if m.get("_arquivo", f"{mid}.yaml") != f"{mid}.yaml":
            rel.erro("CAT-ARQUIVO", mid, "Nome do arquivo difere do id.")
        for item in m.get("itens") or []:
            if not texto(item.get("id")) or not texto(item.get("pergunta")):
                rel.erro("CAT-PR-ITEM", mid, f"Item sem id ou pergunta: {item}")
            fonte = item.get("fonte")
            if fonte and not callable(getattr(Fontes, fonte, None)):
                rel.erro("CAT-PR-FONTE", mid, f"Fonte '{fonte}' não existe em exportar_preregistro.Fontes.")
        for did in m.get("desenhos") or []:
            if did not in cat.desenhos:
                rel.erro("CAT-PR-DESENHO", mid, f"Desenho '{did}' não existe.")
    vagos = set(cat.verbos_vagos)
    conflito = vagos & cat.verbos_conhecidos
    for v in sorted(conflito - {"explorar"}):
        rel.aviso("CAT-VERBO-CONFLITO", "verbos-objetivos", f"'{v}' aparece como vago e como verbo de nível de Bloom.")
    return rel


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Consulta o catálogo metodológico.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("listar")
    pl.add_argument("--abordagem")
    pl.add_argument("--procedimento")
    pl.add_argument("--objetivo")
    pl.add_argument("--responde-a", dest="responde_a")
    pl.add_argument("--perfil")
    pm = sub.add_parser("mostrar")
    pm.add_argument("id")
    pv = sub.add_parser("vocab")
    pv.add_argument("secao", nargs="?")
    sub.add_parser("validar")
    args = ap.parse_args(argv)
    cat = Catalogo()
    if args.cmd == "listar":
        return listar(cat, args)
    if args.cmd == "mostrar":
        return mostrar(cat, args.id)
    if args.cmd == "vocab":
        return vocab(cat, args.secao)
    rel = validar_catalogo(cat)
    rel.imprimir()
    return 0 if rel.aprovado else 1


if __name__ == "__main__":
    # No Windows o console pode estar em cp1252, e a saída tem acentos e símbolos (→ ℹ ⚠ ₁).
    for _fluxo in (sys.stdout, sys.stderr):
        if hasattr(_fluxo, "reconfigure"):
            _fluxo.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
