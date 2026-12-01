#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Informa em que fase metodológica o projeto está e qual é a próxima ação.

Uso:
  estado.py [diretorio] [--formato texto|json] [--hook]

--hook: modo para o hook de início de sessão. Não imprime nada se o
diretório não for um projeto (sem projeto.yaml).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _nucleo import Catalogo, ErroArquivo, carregar_yaml, texto
from congelar import verificar as verificar_congelamento
from validar_etica import validar_diretorio as validar_etica
from validar_matriz import validar_arquivo
from validar_projeto import validar_diretorio

# Fases na ordem; 'disponivel' indica se a skill já existe nesta versão.
FASES = [
    ("iniciar-projeto", True),
    ("delimitar-problema", True),
    ("escolher-desenho", True),
    ("planejar-coleta", True),
    ("planejar-analise", True),
    ("etica-e-dados", True),
    ("pre-registrar", True),
    ("executar", False),
]


def avaliar(dir_projeto: Path, cat: Catalogo | None = None) -> dict:
    cat = cat or Catalogo()
    estado = {"diretorio": str(dir_projeto), "projeto": None, "fase_atual": None,
              "proxima_skill": None, "disponivel": True, "pendencias": [], "concluidas": []}

    def parar(fase: str, pendencias: list[str]) -> dict:
        estado["fase_atual"] = fase
        estado["proxima_skill"] = fase
        estado["disponivel"] = dict(FASES)[fase]
        estado["pendencias"] = pendencias
        return estado

    def pend(rel) -> list[str]:
        return [f"[{a.local}] {a.mensagem}" for a in rel.achados if a.nivel == "erro"]

    if not (dir_projeto / "projeto.yaml").is_file():
        return parar("iniciar-projeto", ["projeto.yaml não existe"])
    try:
        projeto = carregar_yaml(dir_projeto / "projeto.yaml") or {}
        estado["projeto"] = {k: projeto.get(k) for k in ("titulo", "area", "nivel", "norma", "idioma_texto")}
        rel = validar_diretorio(dir_projeto, cat=cat)
        rel_pj = [a for a in rel.achados if a.nivel == "erro" and a.codigo.startswith("PJ-")]
        if rel_pj:
            return parar("iniciar-projeto", [f"[{a.local}] {a.mensagem}" for a in rel_pj])
        estado["concluidas"].append("iniciar-projeto")

        if not (dir_projeto / "matriz.yaml").is_file():
            return parar("delimitar-problema", ["matriz.yaml não existe"])
        rel_m = validar_arquivo(dir_projeto / "matriz.yaml", "problema", cat)
        if not rel_m.aprovado:
            return parar("delimitar-problema", pend(rel_m))
        estado["concluidas"].append("delimitar-problema")

        rel_d = validar_diretorio(dir_projeto, exigir_desenho=True, cat=cat)
        rel_m = validar_arquivo(dir_projeto / "matriz.yaml", "desenho", cat)
        pendencias = [f"[{a.local}] {a.mensagem}" for a in rel_d.achados if a.nivel == "erro" and a.codigo.startswith("DS-")]
        pendencias += pend(rel_m)
        if pendencias:
            return parar("escolher-desenho", pendencias)
        estado["concluidas"].append("escolher-desenho")

        rel_m = validar_arquivo(dir_projeto / "matriz.yaml", "coleta", cat)
        if not rel_m.aprovado:
            return parar("planejar-coleta", pend(rel_m))
        estado["concluidas"].append("planejar-coleta")
        rel_m = validar_arquivo(dir_projeto / "matriz.yaml", "analise", cat)
        if not rel_m.aprovado:
            return parar("planejar-analise", pend(rel_m))
        estado["concluidas"].append("planejar-analise")

        rel_e = validar_etica(dir_projeto, cat)
        if not rel_e.aprovado:
            return parar("etica-e-dados", pend(rel_e))
        estado["concluidas"].append("etica-e-dados")

        rel_c = verificar_congelamento(dir_projeto)
        if not rel_c.aprovado:
            return parar("pre-registrar", pend(rel_c))
        estado["concluidas"].append("pre-registrar")
        return parar("executar", [])
    except ErroArquivo as e:
        estado["erro"] = str(e)
        return estado


def formatar(estado: dict, max_pendencias: int = 8) -> str:
    linhas = ["## Estado do projeto (metodologia-cientifica)"]
    if estado.get("erro"):
        linhas.append(f"- **Erro ao ler o projeto:** {estado['erro']}")
        return "\n".join(linhas)
    p = estado.get("projeto") or {}
    if p:
        linhas.append(f"- **Projeto:** {texto(p.get('titulo')) or '(sem título)'} — {p.get('nivel')}, área {p.get('area')}, norma {p.get('norma')}")
    if estado["concluidas"]:
        linhas.append(f"- **Fases concluídas:** {', '.join(estado['concluidas'])}")
    prox = estado["proxima_skill"]
    sufixo = "" if estado["disponivel"] else " (ainda não disponível nesta versão do plugin)"
    linhas.append(f"- **Próxima fase:** `{prox}`{sufixo}")
    pend = estado["pendencias"]
    if pend:
        linhas.append(f"- **Pendências ({len(pend)}):**")
        linhas += [f"  - {x}" for x in pend[:max_pendencias]]
        if len(pend) > max_pendencias:
            linhas.append(f"  - … e mais {len(pend) - max_pendencias}")
    return "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mostra a fase atual do projeto de pesquisa.")
    ap.add_argument("diretorio", nargs="?", default=".")
    ap.add_argument("--formato", choices=("texto", "json"), default="texto")
    ap.add_argument("--hook", action="store_true")
    args = ap.parse_args(argv)
    d = Path(args.diretorio)
    if args.hook and not (d / "projeto.yaml").is_file():
        return 0
    try:
        estado = avaliar(d)
    except Exception:  # o hook nunca deve quebrar a sessão
        if args.hook:
            return 0
        raise
    if args.formato == "json":
        print(json.dumps(estado, ensure_ascii=False, indent=2))
    else:
        print(formatar(estado))
    return 0


if __name__ == "__main__":
    # No Windows o console pode estar em cp1252, e a saída tem acentos e símbolos (→ ℹ ⚠ ₁).
    for _fluxo in (sys.stdout, sys.stderr):
        if hasattr(_fluxo, "reconfigure"):
            _fluxo.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
