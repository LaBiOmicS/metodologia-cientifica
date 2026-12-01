#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Congela o plano do estudo (pré-registro interno) e confere desvios depois.

Congelar grava em pre-registro/:
  matriz-congelada.yaml  cópia da matriz no momento da aprovação
  congelamento.yaml      data, quem aprovou, hash SHA-256 de cada seção
                         (pergunta, objetivos, hipóteses, variáveis, amostra,
                         coleta, análise, planos) e o registro público, se houver

Verificar compara a matriz atual com a congelada, item por item (H1, V3,
amostra.tamanho, plano_analise.multiplicidade…). Toda mudança precisa de uma
linha em registro/desvios.log que cite o item; mudança sem registro é erro.

Uso:
  congelar.py [dir] --aprovado-por NOME        congela (exige fase 'analise' aprovada)
  congelar.py [dir] --verificar                confere desvios desde o congelamento
  congelar.py [dir] --registrar osf --identificador X [--data AAAA-MM-DD]
  congelar.py [dir] --emenda "motivo" --aprovado-por NOME   novo congelamento (guarda o anterior)

Código de saída: 0 ok, 1 pendências, 2 arquivo inválido ou uso incorreto.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import shutil
import sys
from pathlib import Path

import yaml

from _nucleo import RAIZ_PLUGIN, Catalogo, ErroArquivo, Relatorio, carregar_yaml, texto

SECOES = ("pergunta", "objetivos_especificos", "hipoteses", "variaveis", "amostra", "coleta",
          "analise", "plano_analise", "plano_qualitativo", "integracao")
DIR_PR = Path("pre-registro")
ARQ_CONG = DIR_PR / "congelamento.yaml"
ARQ_MATRIZ = DIR_PR / "matriz-congelada.yaml"
ARQ_DESVIOS = Path("registro") / "desvios.log"
PLATAFORMAS = ("osf", "aspredicted", "prospero", "rebec", "clinicaltrials", "outro")


def _canon(valor) -> str:
    return json.dumps(valor, sort_keys=True, ensure_ascii=False, default=str, separators=(",", ":"))


def hash_secao(valor) -> str:
    return hashlib.sha256(_canon(valor).encode("utf-8")).hexdigest()


def hashes(matriz: dict) -> dict[str, str]:
    return {s: hash_secao(matriz.get(s)) for s in SECOES}


def versao_plugin() -> str:
    try:
        return json.loads((RAIZ_PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("version", "?")
    except (OSError, ValueError):
        return "?"


# --------------------------------------------------------------------------- #
# Diferenças item a item
# --------------------------------------------------------------------------- #


def diferencas(antiga: dict, atual: dict) -> list[tuple[str, str]]:
    """Lista (item, descrição) do que mudou entre a matriz congelada e a atual."""
    difs: list[tuple[str, str]] = []
    for s in SECOES:
        a, b = antiga.get(s), atual.get(s)
        if _canon(a) == _canon(b):
            continue
        if isinstance(a, list) or isinstance(b, list):
            ia = {texto(x.get("id")): x for x in a or [] if isinstance(x, dict)}
            ib = {texto(x.get("id")): x for x in b or [] if isinstance(x, dict)}
            locais = [(k, "removido") for k in ia.keys() - ib.keys()]
            locais += [(k, "acrescentado") for k in ib.keys() - ia.keys()]
            for k in ia.keys() & ib.keys():
                if _canon(ia[k]) != _canon(ib[k]):
                    campos = sorted(c for c in set(ia[k]) | set(ib[k]) if _canon(ia[k].get(c)) != _canon(ib[k].get(c)))
                    locais.append((k, "alterado: " + ", ".join(campos)))
            difs += locais or [(s, "alterado (ordem ou itens sem id)")]
        elif isinstance(a, dict) and isinstance(b, dict):
            for c in sorted(set(a) | set(b)):
                if _canon(a.get(c)) != _canon(b.get(c)):
                    difs.append((f"{s}.{c}", "alterado"))
        else:
            difs.append((s, "alterado"))
    return sorted(difs)


def itens_registrados(caminho: Path, desde: dt.date | None) -> set[str]:
    """Itens citados em registro/desvios.log (3º campo, separado por '|')."""
    if not caminho.is_file():
        return set()
    itens: set[str] = set()
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        campos = [c.strip() for c in linha.split("|")]
        if len(campos) < 3:
            continue
        try:
            data = dt.date.fromisoformat(campos[0])
        except ValueError:
            data = None
        if desde and data and data < desde:
            continue
        for item in campos[2].replace(";", ",").split(","):
            if item.strip():
                itens.add(item.strip())
    return itens


def _registrado(item: str, registrados: set[str]) -> bool:
    # 'amostra' cobre 'amostra.tamanho'; 'amostra.tamanho' cobre só ele mesmo
    partes = item.split(".")
    return any(".".join(partes[:i]) in registrados for i in range(1, len(partes) + 1))


# --------------------------------------------------------------------------- #


def _data_cong(cong: dict) -> dt.date | None:
    v = cong.get("congelado_em")
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def verificar(dir_projeto: Path) -> Relatorio:
    rel = Relatorio(f"congelar --verificar — {dir_projeto}")
    arq_cong = dir_projeto / ARQ_CONG
    if not arq_cong.is_file():
        rel.erro("PR-SEM-CONGELAMENTO", str(ARQ_CONG), "O plano ainda não foi congelado. Use a skill pre-registrar.")
        return rel
    cong = carregar_yaml(arq_cong) or {}
    snap = carregar_yaml(dir_projeto / ARQ_MATRIZ) or {}
    guardados = cong.get("hashes") or {}
    adulteradas = [s for s, h in hashes(snap).items() if guardados.get(s) != h]
    if adulteradas:
        rel.erro("PR-COPIA-ALTERADA", str(ARQ_MATRIZ), f"A cópia congelada não confere com os hashes ({', '.join(adulteradas)}). Ela não pode ser editada; restaure-a pelo git.")
        return rel
    atual = carregar_yaml(dir_projeto / "matriz.yaml") or {}
    difs = diferencas(snap, atual)
    registrados = itens_registrados(dir_projeto / ARQ_DESVIOS, _data_cong(cong))
    for item, desc in difs:
        if _registrado(item, registrados):
            rel.info("PR-DESVIO-REGISTRADO", item, f"{desc} (registrado em desvios.log).")
        else:
            rel.erro("PR-DESVIO-NAO-REGISTRADO", item, f"{desc} após o congelamento, sem registro em registro/desvios.log. Registre: data | fase | {item} | o que mudou | por quê | impacto.")
    hip_conf = {texto(h.get("id")) for h in snap.get("hipoteses") or [] if isinstance(h, dict) and texto(h.get("tipo")) == "confirmatoria"}
    tocadas = sorted(hip_conf & {i for i, _ in difs})
    if tocadas:
        rel.aviso("PR-CONFIRMATORIA-ALTERADA", ",".join(tocadas), "Hipótese confirmatória mudou depois do congelamento: no relato, o resultado da versão nova é exploratório.")
    reg = cong.get("registro") or {}
    if texto(reg.get("plataforma")) and not texto(reg.get("identificador")):
        rel.aviso("PR-REGISTRO-SEM-ID", "registro", f"Registro em '{reg['plataforma']}' sem identificador. Depois de submeter, rode --registrar.")
    if not difs:
        rel.info("PR-SEM-DESVIOS", "matriz.yaml", f"A matriz confere com o plano congelado em {cong.get('congelado_em')}.")
    return rel


def _pre_requisitos(dir_projeto: Path, cat: Catalogo) -> Relatorio:
    from validar_etica import validar_diretorio as validar_etica_dir
    from validar_matriz import validar_arquivo
    from validar_projeto import validar_diretorio

    rel = Relatorio("congelar — pré-requisitos")
    rm = validar_arquivo(dir_projeto / "matriz.yaml", "analise", cat)
    rp = validar_diretorio(dir_projeto, exigir_desenho=True, cat=cat)
    for r in (rm, rp):
        for a in r.achados:
            if a.nivel == "erro":
                rel.erro(a.codigo, a.local, a.mensagem)
    re_ = validar_etica_dir(dir_projeto, cat)
    if not re_.aprovado:
        rel.aviso("PR-ETICA-PENDENTE", "planejamento/etica/etica.yaml", "O plano de ética ainda tem pendências (validar_etica.py). Congelar antes é possível, mas registre isso no diário.")
    return rel


def congelar(dir_projeto: Path, aprovado_por: str, emenda: str | None = None, hoje: dt.date | None = None) -> Relatorio:
    cat = Catalogo()
    hoje = hoje or dt.date.today()
    rel = _pre_requisitos(dir_projeto, cat)
    if not rel.aprovado:
        rel.titulo = "congelar — REPROVADO: corrija a matriz antes de congelar"
        return rel
    arq_cong = dir_projeto / ARQ_CONG
    anterior: dict = {}
    if arq_cong.is_file():
        if not emenda:
            rel.erro("PR-JA-CONGELADO", str(ARQ_CONG), "O plano já foi congelado. Mudanças vão para registro/desvios.log; para um novo congelamento, use --emenda \"motivo\".")
            return rel
        anterior = carregar_yaml(arq_cong) or {}
        n = len(anterior.get("emendas") or []) + 1
        shutil.copy2(arq_cong, dir_projeto / DIR_PR / f"congelamento-v{n}.yaml")
        shutil.copy2(dir_projeto / ARQ_MATRIZ, dir_projeto / DIR_PR / f"matriz-congelada-v{n}.yaml")
    elif emenda:
        rel.erro("PR-EMENDA-SEM-CONGELAMENTO", str(ARQ_CONG), "Não há congelamento anterior para emendar.")
        return rel
    (dir_projeto / DIR_PR).mkdir(parents=True, exist_ok=True)
    matriz = carregar_yaml(dir_projeto / "matriz.yaml") or {}
    shutil.copy2(dir_projeto / "matriz.yaml", dir_projeto / ARQ_MATRIZ)
    emendas = list(anterior.get("emendas") or [])
    if emenda:
        emendas.append({"data": hoje.isoformat(), "motivo": emenda, "aprovado_por": aprovado_por})
        log = dir_projeto / ARQ_DESVIOS
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as f:
            f.write(f"{hoje.isoformat()} | pre-registro | emenda | novo congelamento | {emenda} | plano anterior guardado em pre-registro/congelamento-v{len(emendas)}.yaml\n")
    dados = {
        "versao": 1,
        "congelado_em": hoje.isoformat(),
        "aprovado_por": aprovado_por,
        "plugin": f"metodologia-cientifica {versao_plugin()}",
        "matriz": ARQ_MATRIZ.as_posix(),
        "hashes": hashes(matriz),
        "registro": anterior.get("registro") or {"plataforma": "", "identificador": "", "data": None},
        "emendas": emendas,
    }
    arq_cong.write_text("# Gerado por congelar.py. Não edite à mão: use --registrar ou --emenda.\n"
                        + yaml.safe_dump(dados, allow_unicode=True, sort_keys=False), encoding="utf-8")
    rel.titulo = "congelar — plano congelado"
    rel.info("PR-CONGELADO", str(ARQ_CONG), f"Plano congelado em {hoje.isoformat()} ({len(SECOES)} seções com hash).")
    return rel


def registrar(dir_projeto: Path, plataforma: str, identificador: str, data: str | None) -> Relatorio:
    rel = Relatorio("congelar --registrar")
    arq = dir_projeto / ARQ_CONG
    if not arq.is_file():
        rel.erro("PR-SEM-CONGELAMENTO", str(ARQ_CONG), "Congele o plano antes de informar o registro público.")
        return rel
    cong = carregar_yaml(arq) or {}
    cong["registro"] = {"plataforma": plataforma, "identificador": identificador, "data": data or dt.date.today().isoformat()}
    arq.write_text("# Gerado por congelar.py. Não edite à mão: use --registrar ou --emenda.\n"
                   + yaml.safe_dump(cong, allow_unicode=True, sort_keys=False), encoding="utf-8")
    rel.info("PR-REGISTRADO", "registro", f"{plataforma}: {identificador}")
    return rel


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Congela o plano do estudo e confere desvios.")
    ap.add_argument("diretorio", nargs="?", default=".")
    ap.add_argument("--aprovado-por", help="Quem aprovou explicitamente o plano (pesquisador e/ou orientador).")
    ap.add_argument("--verificar", action="store_true")
    ap.add_argument("--registrar", choices=PLATAFORMAS)
    ap.add_argument("--identificador")
    ap.add_argument("--data")
    ap.add_argument("--emenda")
    ap.add_argument("--formato", choices=("texto", "json"), default="texto")
    args = ap.parse_args(argv)
    d = Path(args.diretorio)
    try:
        if args.verificar:
            rel = verificar(d)
        elif args.registrar:
            if not args.identificador:
                ap.error("--registrar exige --identificador")
            rel = registrar(d, args.registrar, args.identificador, args.data)
        else:
            if not texto(args.aprovado_por):
                ap.error("congelar exige --aprovado-por (só congele depois da aprovação explícita do plano)")
            rel = congelar(d, args.aprovado_por.strip(), args.emenda)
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
