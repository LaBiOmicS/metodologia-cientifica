#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Calcula o tamanho de amostra para os casos mais comuns de um projeto.

Só usa a biblioteca padrão (statistics.NormalDist). As fórmulas usam a
aproximação normal; em `duas-medias` aplica-se a correção de Guenther
(+ z_{α}²/4 por grupo), que aproxima o resultado do teste t.

Tipos:
  proporcao        estimar uma proporção com margem de erro (precisão)
  media            estimar uma média com margem de erro
  duas-proporcoes  comparar duas proporções (p1, p2) ou p0 com RR ou OR
  duas-medias      comparar duas médias (diferença e DP, ou d de Cohen)
  correlacao       testar um coeficiente de correlação r ≠ 0 (z de Fisher)

Ajustes (todos os tipos):
  --perdas 0.2     inflaciona n por n / (1 − perdas)
  --deff 1.5       efeito de desenho (amostragem por conglomerados), ou
  --icc 0.15 --m 90   correlação intraclasse e tamanho médio do conglomerado:
                   deff = 1 + (m − 1)·ICC
  --r2 0.5         só duas-medias: R² da covariável de linha de base (ANCOVA);
                   multiplica n por (1 − R²)
  --populacao N    correção para população finita (só proporcao e media)

Exemplos:
  calc_amostra.py proporcao --p 0.3 --margem 0.05 --perdas 0.1
  calc_amostra.py duas-proporcoes --p1 0.10 --rr 1.5 --poder 0.8
  calc_amostra.py duas-medias --d 0.5 --poder 0.9
  calc_amostra.py correlacao --r 0.3

Código de saída: 0 calculado, 2 parâmetros inválidos.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from statistics import NormalDist

Z = NormalDist()

TIPOS = ("proporcao", "media", "duas-proporcoes", "duas-medias", "correlacao")

REFERENCIAS = {
    "proporcao": "Cochran W. G. Sampling Techniques. 3. ed. Wiley, 1977.",
    "media": "Cochran W. G. Sampling Techniques. 3. ed. Wiley, 1977.",
    "duas-proporcoes": "Fleiss J. L.; Levin B.; Paik M. C. Statistical Methods for Rates and Proportions. 3. ed. Wiley, 2003.",
    "duas-medias": "Chow S.-C.; Shao J.; Wang H. Sample Size Calculations in Clinical Research. 3. ed. CRC, 2017; Guenther W. C. Am Stat, 1981.",
    "correlacao": "Hulley S. B. et al. Designing Clinical Research. 4. ed. LWW, 2013 (z de Fisher).",
}


class ErroParametro(ValueError):
    """Parâmetro ausente ou fora do intervalo."""


def _z_alfa(alfa: float, bilateral: bool) -> float:
    return Z.inv_cdf(1 - alfa / 2) if bilateral else Z.inv_cdf(1 - alfa)


def _exigir(p: dict, *nomes: str) -> None:
    faltando = [n for n in nomes if p.get(n) is None]
    if faltando:
        raise ErroParametro(f"parâmetro(s) obrigatório(s): {', '.join('--' + n.replace('_', '-') for n in faltando)}")


def _entre(nome: str, v: float, lo: float, hi: float, inclusivo: bool = False) -> None:
    ok = lo <= v <= hi if inclusivo else lo < v < hi
    if not ok:
        raise ErroParametro(f"--{nome} deve estar entre {lo} e {hi} (recebido {v})")


def _p2_de_rr_ou_or(p: dict) -> float:
    """Obtém p2 a partir de p2, RR (p2 = p1·RR) ou OR."""
    if p.get("p2") is not None:
        return p["p2"]
    p1 = p["p1"]
    if p.get("rr") is not None:
        return p1 * p["rr"]
    if p.get("or_") is not None:
        o = p["or_"]
        return o * p1 / (1 - p1 + o * p1)
    raise ErroParametro("informe --p2, --rr ou --or")


def calcular(tipo: str, **params) -> dict:
    """Calcula o tamanho de amostra. Devolve um dicionário com n por grupo e total.

    Parâmetros comuns: alfa (0.05), poder (0.8), bilateral (True), perdas (0),
    deff (1), populacao (None), razao (1: n2/n1).
    """
    if tipo not in TIPOS:
        raise ErroParametro(f"tipo desconhecido: {tipo}. Use um de: {', '.join(TIPOS)}")
    p = {k: v for k, v in params.items() if v is not None}
    if "or" in p:  # na matriz o parâmetro é gravado como 'or'
        p["or_"] = p.pop("or")
    alfa = float(p.get("alfa", 0.05))
    poder = float(p.get("poder", 0.8))
    bilateral = bool(p.get("bilateral", True))
    perdas = float(p.get("perdas", 0.0))
    if p.get("icc") is not None or p.get("m") is not None:
        if p.get("icc") is None or p.get("m") is None:
            raise ErroParametro("--icc e --m devem ser informados juntos")
        if p.get("deff") is not None:
            raise ErroParametro("informe --deff ou --icc/--m, não os dois")
        _entre("icc", float(p["icc"]), 0, 1, inclusivo=True)
        if float(p["m"]) < 1:
            raise ErroParametro("--m deve ser ≥ 1")
        m = float(p["m"])
        p["m"] = int(m) if m.is_integer() else m  # 25, não 25.0, na frase e no comando
        p["deff"] = 1 + (m - 1) * float(p["icc"])
    deff = float(p.get("deff", 1.0))
    r2 = float(p.get("r2", 0.0))
    if r2:
        if tipo != "duas-medias":
            raise ErroParametro("--r2 só se aplica a 'duas-medias' (ANCOVA)")
        _entre("r2", r2, 0, 1, inclusivo=False)
    razao = float(p.get("razao", 1.0))
    populacao = p.get("populacao")
    _entre("alfa", alfa, 0, 0.5)
    _entre("perdas", perdas, 0, 0.9, inclusivo=True)
    if deff < 1:
        raise ErroParametro("--deff deve ser ≥ 1")
    if razao <= 0:
        raise ErroParametro("--razao deve ser > 0")
    za = _z_alfa(alfa, bilateral)
    zb = None
    grupos = 1
    detalhes: dict = {}

    if tipo in ("proporcao", "media"):
        if tipo == "proporcao":
            _exigir(p, "margem")
            prop = float(p.get("p", 0.5))
            _entre("p", prop, 0, 1)
            _entre("margem", p["margem"], 0, 1)
            n0 = za**2 * prop * (1 - prop) / p["margem"] ** 2
            detalhes = {"p": prop, "margem": p["margem"]}
            formula = "n₀ = z²·p(1−p)/e²"
        else:
            _exigir(p, "dp", "margem")
            if p["dp"] <= 0 or p["margem"] <= 0:
                raise ErroParametro("--dp e --margem devem ser > 0")
            n0 = (za * p["dp"] / p["margem"]) ** 2
            detalhes = {"dp": p["dp"], "margem": p["margem"]}
            formula = "n₀ = (z·σ/e)²"
        n0 *= deff
        if populacao:
            if populacao < 2:
                raise ErroParametro("--populacao deve ser ≥ 2")
            n0 = n0 / (1 + (n0 - 1) / populacao)
            formula += "; correção para população finita n = n₀/(1 + (n₀−1)/N)"
        n_grupo = [math.ceil(n0 - 1e-9)]
    else:
        _entre("poder", poder, 0.5, 1)
        zb = Z.inv_cdf(poder)
        if populacao:
            raise ErroParametro("--populacao só se aplica a 'proporcao' e 'media'")
        if tipo == "duas-proporcoes":
            _exigir(p, "p1")
            p1 = float(p["p1"])
            p2 = float(_p2_de_rr_ou_or(p))
            _entre("p1", p1, 0, 1)
            _entre("p2", p2, 0, 1)
            if math.isclose(p1, p2):
                raise ErroParametro("p1 e p2 são iguais: não há diferença a detectar")
            pbar = (p1 + razao * p2) / (1 + razao)
            num = za * math.sqrt((1 + 1 / razao) * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2) / razao)
            n1 = num**2 / (p1 - p2) ** 2
            detalhes = {"p1": p1, "p2": round(p2, 6)}
            if p.get("rr") is not None:
                detalhes["rr"] = p["rr"]
            if p.get("or_") is not None:
                detalhes["or"] = p["or_"]
            formula = "Fleiss sem correção de continuidade"
        elif tipo == "duas-medias":
            if p.get("d") is not None:
                d = float(p["d"])
            else:
                _exigir(p, "diferenca", "dp")
                if p["dp"] <= 0:
                    raise ErroParametro("--dp deve ser > 0")
                d = float(p["diferenca"]) / float(p["dp"])
                detalhes = {"diferenca": p["diferenca"], "dp": p["dp"]}
            if d == 0:
                raise ErroParametro("o tamanho de efeito não pode ser zero")
            d = abs(d)
            n1 = (1 + 1 / razao) * (za + zb) ** 2 * (1 - r2) / d**2 + za**2 / 4
            detalhes["d"] = round(d, 4)
            formula = "n₁ = (1 + 1/k)(z_α + z_β)²/d² + z_α²/4 (Guenther)"
            if r2:
                detalhes["r2"] = r2
                formula += "; ANCOVA: termo principal × (1 − R²)"
        else:  # correlacao
            _exigir(p, "r")
            r = float(p["r"])
            _entre("r", abs(r), 0, 1)
            c = 0.5 * math.log((1 + abs(r)) / (1 - abs(r)))
            n1 = ((za + zb) / c) ** 2 + 3
            detalhes = {"r": r}
            formula = "n = ((z_α + z_β)/C)² + 3, C = ½·ln((1+r)/(1−r))"
            razao = None
        n1 *= deff
        if razao is None:
            n_grupo = [math.ceil(n1 - 1e-9)]
        else:
            grupos = 2
            n_grupo = [math.ceil(n1 - 1e-9), math.ceil(n1 * razao - 1e-9)]

    n_calc = sum(n_grupo)
    n_grupo_final = [math.ceil(n / (1 - perdas) - 1e-9) for n in n_grupo]
    resultado = {
        "tipo": tipo,
        "parametros": {
            **detalhes,
            "alfa": alfa,
            **({"poder": poder} if zb is not None else {}),
            "bilateral": bilateral,
            "perdas": perdas,
            "deff": round(deff, 4),
            **({"icc": p["icc"], "m": p["m"]} if p.get("icc") is not None else {}),
            **({"razao": razao} if grupos == 2 else {}),
            **({"populacao": populacao} if populacao else {}),
        },
        "formula": formula,
        "n_por_grupo": n_grupo_final,
        "n_sem_perdas": n_calc,
        "n_total": sum(n_grupo_final),
        "referencia": REFERENCIAS[tipo],
    }
    resultado["frase"] = frase(resultado)
    return resultado


def frase(r: dict) -> str:
    """Frase pronta para o capítulo de método."""
    pr = r["parametros"]
    lado = "bilateral" if pr["bilateral"] else "unilateral"
    partes: list[str] = []
    t = r["tipo"]
    if t == "proporcao":
        partes.append(f"Para estimar uma proporção esperada de {pr['p']:.0%} com margem de erro de {pr['margem'] * 100:.1f} pontos percentuais e nível de confiança de {1 - pr['alfa']:.0%}")
    elif t == "media":
        partes.append(f"Para estimar a média com margem de erro de {pr['margem']} (desvio-padrão esperado de {pr['dp']}) e nível de confiança de {1 - pr['alfa']:.0%}")
    elif t == "duas-proporcoes":
        efeito = f"risco relativo de {pr['rr']}" if "rr" in pr else (f"razão de chances de {pr['or']}" if "or" in pr else "diferença")
        partes.append(f"Para detectar {efeito} entre proporções de {pr['p1']:.1%} e {pr['p2']:.1%}, com poder de {pr['poder']:.0%} e α = {pr['alfa']} ({lado})")
    elif t == "duas-medias":
        partes.append(f"Para detectar tamanho de efeito d = {pr['d']} entre dois grupos, com poder de {pr['poder']:.0%} e α = {pr['alfa']} ({lado})")
    else:
        partes.append(f"Para detectar correlação de r = {pr['r']}, com poder de {pr['poder']:.0%} e α = {pr['alfa']} ({lado})")
    if pr.get("r2"):
        partes.append(f"ajuste pela linha de base com R² = {pr['r2']}")
    if pr.get("icc") is not None:
        partes.append(f"correlação intraclasse de {pr['icc']} e {pr['m']} participantes por conglomerado (efeito de desenho de {pr['deff']})")
    elif pr.get("deff", 1) > 1:
        partes.append(f"efeito de desenho de {pr['deff']}")
    if pr.get("populacao"):
        partes.append(f"população finita de {pr['populacao']}")
    texto = ", ".join(partes)
    if len(r["n_por_grupo"]) == 2:
        g1, g2 = r["n_por_grupo"]
        tamanho = f"{g1} participantes por grupo ({r['n_total']} no total)" if g1 == g2 else f"{g1} e {g2} participantes nos grupos ({r['n_total']} no total)"
    else:
        tamanho = f"{r['n_total']} participantes"
    if pr["perdas"]:
        texto += f", são necessários {r['n_sem_perdas']} participantes; acrescidos {pr['perdas']:.0%} para perdas, a amostra será de {tamanho}."
    else:
        texto += f", são necessários {tamanho}."
    return re.sub(r"(\d)\.(\d)", r"\1,\2", texto)  # vírgula decimal (pt-BR)


def comando(r: dict) -> str:
    """Linha de comando que reproduz o cálculo (para gravar na matriz)."""
    pr = dict(r["parametros"])
    partes = ["calc_amostra.py", r["tipo"]]
    mapa = {"or": "or"}
    for k, v in pr.items():
        if k == "bilateral":
            if not v:
                partes.append("--unilateral")
            continue
        if (k == "perdas" and v == 0) or (k == "deff" and v == 1) or (k == "razao" and v == 1):
            continue
        if k == "deff" and "icc" in pr:
            continue  # derivado de --icc e --m
        if r["tipo"] == "duas-proporcoes" and k == "p2" and ("rr" in pr or "or" in pr):
            continue
        if r["tipo"] == "duas-medias" and k == "d" and "diferenca" in pr:
            continue
        partes.append(f"--{mapa.get(k, k)} {v}")
    return " ".join(partes)


PARAMS_CLI = {
    "p": float, "margem": float, "dp": float, "p1": float, "p2": float, "rr": float, "or_": float,
    "d": float, "diferenca": float, "r": float, "alfa": float, "poder": float, "perdas": float,
    "deff": float, "razao": float, "populacao": int, "icc": float, "m": float, "r2": float,
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Cálculo de tamanho de amostra (aproximação normal).",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("Exemplos:")[1])
    ap.add_argument("tipo", choices=TIPOS)
    for nome, conv in PARAMS_CLI.items():
        flag = "--or" if nome == "or_" else f"--{nome}"
        ap.add_argument(flag, dest=nome, type=conv)
    ap.add_argument("--unilateral", action="store_true", help="Teste ou intervalo unilateral (padrão: bilateral).")
    ap.add_argument("--formato", choices=("texto", "json", "yaml"), default="texto")
    args = ap.parse_args(argv)
    params = {k: getattr(args, k) for k in PARAMS_CLI}
    params["bilateral"] = not args.unilateral
    try:
        r = calcular(args.tipo, **params)
    except ErroParametro as e:
        sys.stderr.write(f"Erro: {e}\n")
        return 2
    r["comando"] = comando(r)
    if args.formato == "json":
        print(json.dumps(r, ensure_ascii=False, indent=2))
    elif args.formato == "yaml":
        # bloco pronto para colar em matriz.yaml → amostra.tamanho
        print("tamanho:")
        print("  metodo: calculo")
        print(f"  n: {r['n_total']}")
        print("  calculo:")
        print(f"    tipo: {r['tipo']}")
        for k, v in r["parametros"].items():
            if k == "deff" and "icc" in r["parametros"]:
                continue  # derivado de icc e m
            if k == "d" and "diferenca" in r["parametros"]:
                continue  # derivado de diferenca/dp
            if k == "p2" and ("rr" in r["parametros"] or "or" in r["parametros"]):
                continue  # p2 é derivado do RR/OR; gravá-lo junto deixaria dois valores para conferir
            print(f"    {k}: {str(v).lower() if isinstance(v, bool) else v}")
        print(f"  comando: \"{r['comando']}\"")
        print(f"  justificativa: \"{r['frase']}\"")
    else:
        print(f"Tipo: {r['tipo']}  ({r['formula']})")
        print("Parâmetros: " + ", ".join(f"{k}={v}" for k, v in r["parametros"].items()))
        if len(r["n_por_grupo"]) == 2:
            print(f"n por grupo: {r['n_por_grupo'][0]} e {r['n_por_grupo'][1]}")
        print(f"n total: {r['n_total']}  (sem perdas: {r['n_sem_perdas']})")
        print(f"Frase: {r['frase']}")
        print(f"Referência: {r['referencia']}")
        print(f"Reproduzir: {r['comando']}")
    return 0


if __name__ == "__main__":
    # No Windows o console pode estar em cp1252, e a saída tem acentos e símbolos (→ ℹ ⚠ ₁).
    for _fluxo in (sys.stdout, sys.stderr):
        if hasattr(_fluxo, "reconfigure"):
            _fluxo.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
