import math
import subprocess
import sys

import pytest

from calc_amostra import ErroParametro, calcular, comando
from conftest import RAIZ

# Valores de referência: Cochran (proporção), G*Power/Guenther (duas médias),
# Fleiss sem correção de continuidade (duas proporções), z de Fisher (correlação).


def test_proporcao_classica():
    assert calcular("proporcao", p=0.5, margem=0.05)["n_total"] == 385


def test_proporcao_populacao_finita_reduz_n():
    r = calcular("proporcao", p=0.5, margem=0.05, populacao=1000)
    assert r["n_total"] == 278


def test_media():
    assert calcular("media", dp=10, margem=2)["n_total"] == 97


def test_duas_medias_d_medio():
    r = calcular("duas-medias", d=0.5)
    assert r["n_por_grupo"] == [64, 64]


def test_duas_medias_por_diferenca_e_dp_equivale_a_d():
    assert calcular("duas-medias", diferenca=5, dp=10)["n_total"] == calcular("duas-medias", d=0.5)["n_total"]


def test_duas_proporcoes_fleiss():
    assert calcular("duas-proporcoes", p1=0.10, p2=0.15)["n_por_grupo"] == [686, 686]


def test_rr_e_or_equivalentes_a_p2():
    a = calcular("duas-proporcoes", p1=0.2, rr=1.5)["n_total"]
    b = calcular("duas-proporcoes", p1=0.2, p2=0.3)["n_total"]
    c = calcular("duas-proporcoes", p1=0.2, **{"or": 0.3 * 0.8 / (0.2 * 0.7)})["n_total"]
    assert a == b == c


def test_correlacao():
    assert calcular("correlacao", r=0.3)["n_total"] == 85


def test_perdas_e_deff():
    sem = calcular("duas-medias", d=0.5, deff=2)
    com = calcular("duas-medias", d=0.5, deff=2, perdas=0.2)
    assert sem["n_por_grupo"][0] > 2 * 63  # o deff dobra o n de 63,75 por grupo
    assert com["n_sem_perdas"] == sem["n_total"]
    assert com["n_por_grupo"][0] == math.ceil(sem["n_por_grupo"][0] / 0.8)


def test_razao_desigual():
    r = calcular("duas-medias", d=0.5, razao=2)
    assert r["n_por_grupo"][1] == pytest.approx(2 * r["n_por_grupo"][0], abs=1)


@pytest.mark.parametrize("tipo,params", [
    ("proporcao", {}),
    ("proporcao", {"p": 1.2, "margem": 0.05}),
    ("duas-proporcoes", {"p1": 0.2, "p2": 0.2}),
    ("duas-medias", {"d": 0}),
    ("correlacao", {"r": 1}),
    ("duas-medias", {"d": 0.5, "populacao": 100}),
    ("inexistente", {}),
])
def test_parametros_invalidos(tipo, params):
    with pytest.raises(ErroParametro):
        calcular(tipo, **params)


def test_frase_em_ptbr():
    r = calcular("duas-proporcoes", p1=0.08, rr=1.8, perdas=0.2)
    assert "1,8" in r["frase"] and "α = 0,05" in r["frase"] and "perdas" in r["frase"]


def test_comando_reproduz_o_calculo():
    r = calcular("duas-proporcoes", p1=0.08, rr=1.8, perdas=0.2, deff=1.5)
    cmd = comando(r).split()[1:]
    saida = subprocess.run([sys.executable, str(RAIZ / "scripts" / "calc_amostra.py"), *cmd, "--formato", "json"],
                           capture_output=True, text=True, check=True).stdout
    assert f'"n_total": {r["n_total"]}' in saida


def test_cli_parametro_invalido_sai_com_2():
    r = subprocess.run([sys.executable, str(RAIZ / "scripts" / "calc_amostra.py"), "proporcao"], capture_output=True, text=True)
    assert r.returncode == 2 and "--margem" in r.stderr
