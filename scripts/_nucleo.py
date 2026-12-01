"""Funções comuns aos scripts do plugin metodologia-cientifica.

Dependências: biblioteca padrão + PyYAML.
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:  # pragma: no cover - depende do ambiente
    sys.stderr.write("Erro: PyYAML não está instalado. Rode: python3 -m pip install pyyaml\n")
    sys.exit(2)

RAIZ_PLUGIN = Path(__file__).resolve().parent.parent
DIR_CATALOGO = RAIZ_PLUGIN / "catalogo"

NIVEIS = ("erro", "aviso", "info")
SIMBOLO = {"erro": "✗ ERRO ", "aviso": "⚠ AVISO", "info": "ℹ INFO "}


class ErroArquivo(Exception):
    """Arquivo ausente ou YAML inválido."""


def carregar_yaml(caminho: Path) -> Any:
    caminho = Path(caminho)
    if not caminho.is_file():
        raise ErroArquivo(f"arquivo não encontrado: {caminho}")
    try:
        with caminho.open(encoding="utf-8") as f:
            return yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ErroArquivo(f"YAML inválido em {caminho}: {e}") from e


def texto(valor: Any) -> str:
    """Normaliza um campo de texto: None e não-strings viram ''."""
    return valor.strip() if isinstance(valor, str) else ""


def como_lista(valor: Any) -> list:
    if valor is None:
        return []
    if isinstance(valor, list):
        return valor
    return [valor]


# --------------------------------------------------------------------------- #
# Catálogo
# --------------------------------------------------------------------------- #


class Catalogo:
    def __init__(self, raiz: Path = DIR_CATALOGO):
        self.raiz = Path(raiz)
        self.classificacao: dict = carregar_yaml(self.raiz / "classificacao.yaml")
        self.verbos: dict = carregar_yaml(self.raiz / "verbos-objetivos.yaml")
        self.diretrizes: dict = carregar_yaml(self.raiz / "diretrizes" / "indice.yaml")
        self.desenhos: dict[str, dict] = {}
        for arq in sorted((self.raiz / "desenhos").glob("*.yaml")):
            d = carregar_yaml(arq)
            d["_arquivo"] = arq.name
            self.desenhos[d.get("id", arq.stem)] = d
        arq_etica = self.raiz / "etica" / "brasil.yaml"
        self.etica: dict = carregar_yaml(arq_etica) if arq_etica.is_file() else {}
        self.preregistro: dict[str, dict] = {}
        for arq in sorted((self.raiz / "pre-registro").glob("*.yaml")):
            m = carregar_yaml(arq)
            m["_arquivo"] = arq.name
            self.preregistro[m.get("id", arq.stem)] = m
        self.perfis: dict[str, dict] = {}
        for arq in sorted((self.raiz / "perfis").glob("*.yaml")):
            p = carregar_yaml(arq)
            self.perfis[p.get("id", arq.stem)] = p

    def vocab(self, secao: str) -> set[str]:
        return set((self.classificacao.get(secao) or {}).keys())

    @property
    def verbos_conhecidos(self) -> set[str]:
        todos: set[str] = set()
        for lista in (self.verbos.get("niveis") or {}).values():
            todos.update(lista)
        return todos

    @property
    def verbos_vagos(self) -> dict[str, str]:
        return self.verbos.get("vagos") or {}

    def nivel_bloom(self, verbo: str) -> list[str]:
        return [n for n, lista in (self.verbos.get("niveis") or {}).items() if verbo in lista]


# --------------------------------------------------------------------------- #
# Relatório de achados
# --------------------------------------------------------------------------- #


@dataclass
class Achado:
    nivel: str
    codigo: str
    local: str
    mensagem: str


@dataclass
class Relatorio:
    titulo: str
    achados: list[Achado] = field(default_factory=list)

    def add(self, nivel: str, codigo: str, local: str, mensagem: str) -> None:
        assert nivel in NIVEIS, nivel
        self.achados.append(Achado(nivel, codigo, local, mensagem))

    def erro(self, codigo: str, local: str, mensagem: str) -> None:
        self.add("erro", codigo, local, mensagem)

    def aviso(self, codigo: str, local: str, mensagem: str) -> None:
        self.add("aviso", codigo, local, mensagem)

    def info(self, codigo: str, local: str, mensagem: str) -> None:
        self.add("info", codigo, local, mensagem)

    def contar(self, nivel: str) -> int:
        return sum(1 for a in self.achados if a.nivel == nivel)

    @property
    def aprovado(self) -> bool:
        return self.contar("erro") == 0

    def codigos(self, nivel: str | None = None) -> list[str]:
        return [a.codigo for a in self.achados if nivel is None or a.nivel == nivel]

    def para_dict(self) -> dict:
        return {
            "titulo": self.titulo,
            "aprovado": self.aprovado,
            "erros": self.contar("erro"),
            "avisos": self.contar("aviso"),
            "achados": [asdict(a) for a in self.achados],
        }

    def imprimir(self, formato: str = "texto", saida=sys.stdout) -> None:
        if formato == "json":
            json.dump(self.para_dict(), saida, ensure_ascii=False, indent=2)
            saida.write("\n")
            return
        saida.write(f"{self.titulo}\n")
        ordem = {n: i for i, n in enumerate(NIVEIS)}
        for a in sorted(self.achados, key=lambda a: ordem[a.nivel]):
            saida.write(f"{SIMBOLO[a.nivel]} [{a.local}] {a.mensagem} ({a.codigo})\n")
        e, v = self.contar("erro"), self.contar("aviso")
        veredito = "APROVADO" if self.aprovado else "REPROVADO"
        saida.write(f"Resultado: {e} erro(s), {v} aviso(s) → {veredito}\n")
