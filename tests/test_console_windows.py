"""Os scripts não podem quebrar num console Windows em cp1252 (UnicodeEncodeError)."""
import os
import subprocess
import sys

import pytest

from conftest import RAIZ

EX = RAIZ / "exemplos" / "coorte-tela-adolescentes"
COMANDOS = [
    ["estado.py", str(EX)],
    ["validar_matriz.py", str(EX / "matriz.yaml"), "--fase", "analise", "--tabela"],
    ["validar_projeto.py", str(EX), "--exigir-desenho"],
    ["validar_etica.py", str(EX)],
    ["congelar.py", str(EX), "--verificar"],
    ["calc_amostra.py", "duas-medias", "--d", "0.5", "--icc", "0.02", "--m", "20"],
    ["catalogo.py", "validar"],
    ["exportar_preregistro.py", str(EX), "--listar"],
]


@pytest.mark.parametrize("cmd", COMANDOS, ids=[c[0] for c in COMANDOS])
def test_script_roda_com_console_cp1252(cmd):
    env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
    p = subprocess.run([sys.executable, str(RAIZ / "scripts" / cmd[0]), *cmd[1:]],
                       capture_output=True, env=env)
    assert p.returncode == 0, p.stderr.decode("utf-8", "replace")[-400:]
    assert p.stdout.decode("utf-8").strip()  # saída em UTF-8, não vazia
