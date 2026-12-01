import json
import re

from conftest import RAIZ


def _json(nome):
    return json.loads((RAIZ / nome).read_text(encoding="utf-8"))


def test_versoes_iguais_em_todos_os_manifestos():
    versoes = {
        "plugin.json": _json("plugin.json")["version"],
        ".claude-plugin/plugin.json": _json(".claude-plugin/plugin.json")["version"],
        "pyproject.toml": re.search(r'^version = "(.+)"', (RAIZ / "pyproject.toml").read_text(), re.M).group(1),
        "CITATION.cff": re.search(r'^version: "(.+)"', (RAIZ / "CITATION.cff").read_text(), re.M).group(1),
    }
    assert len(set(versoes.values())) == 1, versoes


def test_antigravity_mostra_no_maximo_3_sugestoes():
    # 'agy plugin validate --strict' reprova com mais de 3 (achado no teste de ponta a ponta da v0.2.1)
    assert len(_json("plugin.json").get("suggestedPrompts", [])) <= 3


def test_marketplace_lista_o_proprio_plugin_por_caminho_local():
    plugins = {p["name"]: p for p in _json(".claude-plugin/marketplace.json")["plugins"]}
    assert plugins["metodologia-cientifica"]["source"] == "./"


def test_todas_as_skills_tem_nome_igual_a_pasta_e_descricao():
    for skill in (RAIZ / "skills").iterdir():
        texto = (skill / "SKILL.md").read_text(encoding="utf-8")
        assert re.search(rf"^name: {skill.name}$", texto, re.M), skill.name
        assert re.search(r"^description: ", texto, re.M), skill.name


def test_numero_de_testes_divulgado_bate_com_a_coleta():
    # O site e os READMEs citam quantos testes existem; o número não pode envelhecer.
    import subprocess
    import sys
    saida = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", str(RAIZ / "tests")],
                           capture_output=True, text=True, cwd=RAIZ).stdout
    total = int(re.search(r"(\d+) tests? collected", saida).group(1))
    site = (RAIZ / "site" / "index.html").read_text(encoding="utf-8")
    secao = site[site.index('id="testes"'):]
    assert int(re.search(r'class="big">(\d+)<', secao).group(1)) == total
    for nome, frase in (("README.md", "testes"), ("README.en.md", "tests"), ("README.es.md", "pruebas")):
        texto = (RAIZ / nome).read_text(encoding="utf-8")
        assert f"`pytest`, {total} {frase}" in texto, nome
