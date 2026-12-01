import shutil
import subprocess
import sys

from conftest import RAIZ, TEMPLATE, gravar
from estado import avaliar, formatar


def test_diretorio_vazio(tmp_path, catalogo):
    e = avaliar(tmp_path, catalogo)
    assert e["proxima_skill"] == "iniciar-projeto"


def test_template_recem_criado(tmp_path, catalogo):
    proj = tmp_path / "p"
    shutil.copytree(TEMPLATE, proj)
    (proj / "projeto.yaml").write_text((proj / "projeto.yaml").read_text().replace('titulo: ""', 'titulo: "Teste"'))
    e = avaliar(proj, catalogo)
    assert e["concluidas"] == ["iniciar-projeto"]
    assert e["proxima_skill"] == "delimitar-problema"
    assert e["pendencias"]


def test_template_sem_titulo_fica_em_iniciar(tmp_path, catalogo):
    proj = tmp_path / "p"
    shutil.copytree(TEMPLATE, proj)
    assert avaliar(proj, catalogo)["proxima_skill"] == "iniciar-projeto"


def test_exemplo_completo(projeto_exemplo, catalogo):
    e = avaliar(projeto_exemplo, catalogo)
    assert e["proxima_skill"] == "executar"
    assert e["disponivel"] is False
    assert e["concluidas"][-3:] == ["planejar-analise", "etica-e-dados", "pre-registrar"]
    assert "ainda não disponível" in formatar(e)


def test_exemplo_sem_etica(projeto_exemplo, catalogo):
    (projeto_exemplo / "planejamento" / "etica" / "etica.yaml").unlink()
    e = avaliar(projeto_exemplo, catalogo)
    assert e["proxima_skill"] == "etica-e-dados" and e["disponivel"] is True


def test_exemplo_sem_congelamento(projeto_exemplo, catalogo):
    (projeto_exemplo / "pre-registro" / "congelamento.yaml").unlink()
    assert avaliar(projeto_exemplo, catalogo)["proxima_skill"] == "pre-registrar"


def test_exemplo_sem_amostra_volta_para_coleta(projeto_exemplo, catalogo):
    import yaml
    arq = projeto_exemplo / "matriz.yaml"
    m = yaml.safe_load(arq.read_text(encoding="utf-8"))
    del m["amostra"]
    gravar(arq, m)
    assert avaliar(projeto_exemplo, catalogo)["proxima_skill"] == "planejar-coleta"


def test_exemplo_sem_desenho(projeto_exemplo, catalogo):
    (projeto_exemplo / "desenho.yaml").unlink()
    e = avaliar(projeto_exemplo, catalogo)
    assert e["proxima_skill"] == "escolher-desenho"
    assert e["concluidas"] == ["iniciar-projeto", "delimitar-problema"]


def test_hook_silencioso_fora_de_projeto(tmp_path):
    r = subprocess.run([sys.executable, str(RAIZ / "scripts" / "estado.py"), str(tmp_path), "--hook"],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0 and r.stdout == ""


def test_hook_em_projeto(projeto_exemplo):
    r = subprocess.run([sys.executable, str(RAIZ / "scripts" / "estado.py"), str(projeto_exemplo), "--hook"],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0 and "Próxima fase" in r.stdout
