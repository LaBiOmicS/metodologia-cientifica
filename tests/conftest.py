import copy
import shutil
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

from _nucleo import Catalogo  # noqa: E402

EXEMPLO = RAIZ / "exemplos" / "coorte-tela-adolescentes"
TEMPLATE = RAIZ / "templates" / "projeto"


@pytest.fixture(scope="session")
def catalogo():
    return Catalogo()


@pytest.fixture
def matriz_exemplo():
    return copy.deepcopy(yaml.safe_load((EXEMPLO / "matriz.yaml").read_text(encoding="utf-8")))


@pytest.fixture
def desenho_exemplo():
    return copy.deepcopy(yaml.safe_load((EXEMPLO / "desenho.yaml").read_text(encoding="utf-8")))


@pytest.fixture
def projeto_exemplo(tmp_path):
    destino = tmp_path / "proj"
    shutil.copytree(EXEMPLO, destino)
    return destino


def gravar(caminho: Path, dados) -> None:
    caminho.write_text(yaml.safe_dump(dados, allow_unicode=True, sort_keys=False), encoding="utf-8")
