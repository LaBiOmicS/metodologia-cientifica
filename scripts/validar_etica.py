#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Valida o plano de ética e de gestão de dados (planejamento/etica/etica.yaml).

Confere, contra catalogo/etica/brasil.yaml:
  - comitê compatível com o que o projeto envolve (CEP para seres humanos,
    CEUA para animais) ou dispensa com base legal da Res. CNS 510/2016;
  - parecer previsto (data de submissão) antes do início da coleta;
  - risco declarado (nunca "sem risco") e medidas de minimização;
  - forma de consentimento, incluindo TALE para crianças e adolescentes, e
    os elementos obrigatórios no texto do TCLE, quando o arquivo existe;
  - LGPD (base legal, anonimização ou pseudonimização) e plano de gestão de
    dados (repositório, licença, guarda mínima);
  - registro do ensaio clínico, quando o desenho exige.

Uso:
  validar_etica.py [diretorio] [--formato texto|json]

Código de saída: 0 aprovado, 1 reprovado, 2 arquivo inválido.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

from _nucleo import Catalogo, ErroArquivo, Relatorio, carregar_yaml, como_lista, texto

ARQUIVO_ETICA = Path("planejamento") / "etica" / "etica.yaml"


def _data(v) -> dt.date | None:
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if isinstance(v, str):
        try:
            return dt.date.fromisoformat(v.strip())
        except ValueError:
            return None
    return None


def _desenho(dir_projeto: Path, cat: Catalogo) -> tuple[str, dict]:
    arq = dir_projeto / "desenho.yaml"
    if not arq.is_file():
        return "", {}
    try:
        d = carregar_yaml(arq) or {}
    except ErroArquivo:
        return "", {}
    did = texto((d.get("desenho") or {}).get("id"))
    return did, cat.desenhos.get(did, {})


def checar_tcle(caminho: Path, cat: Catalogo, rel: Relatorio) -> None:
    """Procura no texto do TCLE os elementos exigidos (por palavras-chave)."""
    conteudo = caminho.read_text(encoding="utf-8").lower()
    faltando = [e["nome"] for e in cat.etica.get("elementos_tcle") or []
                if not any(re.search(r"\b" + re.escape(t.lower()), conteudo) for t in e.get("termos") or [])]
    if faltando:
        rel.aviso("E-TCLE-INCOMPLETO", str(caminho.name), "O TCLE parece não tratar de: " + "; ".join(faltando) + ".")
    if "[preencher" in conteudo:
        rel.aviso("E-TCLE-RASCUNHO", str(caminho.name), "O TCLE ainda tem campos '[PREENCHER…]'.")


def validar_etica(e: dict, cat: Catalogo, rel: Relatorio, dir_projeto: Path | None = None) -> None:
    ref = cat.etica
    if not isinstance(e, dict) or not e:
        rel.erro("E-VAZIO", "etica.yaml", "Arquivo vazio ou não é um mapeamento YAML.")
        return
    envolve = [texto(x) for x in como_lista(e.get("envolve"))]
    vocab_env = set(ref.get("envolve") or {})
    if not envolve or any(x not in vocab_env for x in envolve):
        rel.erro("E-ENVOLVE", "envolve", f"Diga o que o projeto envolve: {', '.join(sorted(vocab_env))}.")
        return
    humanos = "seres-humanos" in envolve or "dados-secundarios" in envolve
    animais = "animais" in envolve

    comite = texto(e.get("comite"))
    if comite not in (ref.get("comites") or {}):
        rel.erro("E-COMITE", "comite", f"'comite' deve ser um de: {', '.join(ref.get('comites') or {})}.")
        return
    dispensa = comite == "dispensa"

    # comitê compatível
    if animais and comite not in ("ceua", "cep-e-ceua"):
        rel.erro("E-ANIMAIS-SEM-CEUA", "comite", "Pesquisa com animais exige aprovação da CEUA (Lei 11.794/2008); não há dispensa.")
    if "seres-humanos" in envolve and comite not in ("cep", "cep-e-ceua", "dispensa"):
        rel.erro("E-HUMANOS-SEM-CEP", "comite", "Pesquisa com seres humanos exige apreciação pelo CEP (ou dispensa com base legal).")
    if dispensa:
        disp = e.get("dispensa") if isinstance(e.get("dispensa"), dict) else {}
        base = texto(disp.get("base"))
        bases = ref.get("dispensa_cep") or {}
        if base not in bases:
            rel.erro("E-DISPENSA-SEM-BASE", "dispensa.base", f"Dispensa sem base legal reconhecida. Use uma de: {', '.join(bases)}.")
        if not texto(disp.get("justificativa")):
            rel.erro("E-DISPENSA-SEM-JUSTIFICATIVA", "dispensa.justificativa", "Explique por que o projeto se enquadra na dispensa (e guarde a confirmação do CEP, se a instituição exigir).")
        if "seres-humanos" in envolve and base == "sem-participantes":
            rel.erro("E-DISPENSA-CONTRADITORIA", "dispensa.base", "'sem-participantes' não se aplica: o projeto declara envolver seres humanos.")
    else:
        prev = _data(e.get("submissao_prevista"))
        if prev is None:
            rel.erro("E-SEM-PREVISAO", "submissao_prevista", "Informe a data prevista de submissão ao comitê (AAAA-MM-DD).")
        inicio = _data(e.get("inicio_coleta_previsto"))
        if inicio is None:
            rel.aviso("E-SEM-INICIO-COLETA", "inicio_coleta_previsto", "Informe a data prevista para iniciar a coleta (só depois do parecer aprovado).")
        elif prev and (inicio - prev).days < 45:
            rel.aviso("E-PRAZO-CURTO", "inicio_coleta_previsto", f"Só {(inicio - prev).days} dia(s) entre a submissão e o início da coleta. Pareceres com pendência costumam levar mais de 45 dias.")

    did, entrada = _desenho(dir_projeto, cat) if dir_projeto else ("", {})
    etica_desenho = set(entrada.get("etica") or [])
    if dispensa and "cep" in etica_desenho:
        rel.aviso("E-DISPENSA-DIVERGE", "comite", f"O desenho '{did}' costuma exigir CEP. Confirme que a dispensa se aplica.")
    if "registro-de-ensaio" in etica_desenho:
        reg = e.get("registro_ensaio") if isinstance(e.get("registro_ensaio"), dict) else {}
        plats = ref.get("registro_ensaio") or {}
        if texto(reg.get("plataforma")) not in plats:
            rel.erro("E-SEM-REGISTRO-ENSAIO", "registro_ensaio.plataforma", f"O desenho '{did}' exige registro do ensaio antes do primeiro participante: {', '.join(plats)}.")

    if not humanos or dispensa:
        if humanos:
            _lgpd(e, ref, rel, obrigatorio=False)
        _gestao(e, ref, rel, humanos=False)
        return

    # risco e benefício (Res. 466: toda pesquisa com seres humanos envolve risco)
    risco = e.get("risco") if isinstance(e.get("risco"), dict) else {}
    nivel = texto(risco.get("nivel"))
    if nivel in ("nenhum", "sem-risco", "inexistente"):
        rel.erro("E-SEM-RISCO", "risco.nivel", "Toda pesquisa com seres humanos envolve risco (Res. 466/2012); declare o nível (mínimo, no mínimo) e o tipo.")
    elif nivel not in (ref.get("niveis_risco") or {}):
        rel.erro("E-RISCO-NIVEL", "risco.nivel", f"Informe o nível de risco: {', '.join(ref.get('niveis_risco') or {})}.")
    if not texto(risco.get("descricao")):
        rel.erro("E-RISCO-SEM-DESCRICAO", "risco.descricao", "Descreva os riscos concretos (constrangimento, cansaço, quebra de sigilo, dano físico).")
    if not texto(risco.get("minimizacao")):
        rel.erro("E-RISCO-SEM-MINIMIZACAO", "risco.minimizacao", "Descreva como cada risco será minimizado e o que será feito se ocorrer.")
    if not texto(e.get("beneficios")):
        rel.aviso("E-SEM-BENEFICIOS", "beneficios", "Descreva os benefícios diretos ou indiretos (para o participante, o grupo ou a sociedade).")

    # consentimento
    cons = e.get("consentimento") if isinstance(e.get("consentimento"), dict) else {}
    termos = [texto(t) for t in como_lista(cons.get("termos"))]
    vocab_cons = ref.get("consentimento") or {}
    if not termos or any(t not in vocab_cons for t in termos):
        rel.erro("E-CONSENTIMENTO", "consentimento.termos", f"Informe a forma de consentimento: {', '.join(vocab_cons)}.")
    if ("dispensa" in termos or "registro-oral" in termos) and not texto(cons.get("justificativa")):
        rel.erro("E-CONSENTIMENTO-SEM-JUSTIFICATIVA", "consentimento.justificativa", "Dispensa do TCLE ou registro oral exige justificativa ao CEP.")
    vuln_ref = ref.get("vulneraveis") or {}
    for v in como_lista(e.get("vulneraveis")):
        v = texto(v)
        if v not in vuln_ref:
            rel.erro("E-VULNERAVEL-DESCONHECIDO", "vulneraveis", f"'{v}' não está no catálogo. Use: {', '.join(vuln_ref)}.")
            continue
        faltam = [t for t in vuln_ref[v].get("exige") or [] if t not in termos]
        if faltam and "dispensa" not in termos:
            rel.erro("E-VULNERAVEL-SEM-TERMO", "consentimento.termos", f"Participantes '{v}' exigem: {', '.join(faltam)}. {vuln_ref[v].get('nota', '')}")
        if v == "populacao-indigena" and not e.get("conep"):
            rel.aviso("E-CONEP", "conep", "População indígena é área temática especial: o protocolo também é apreciado pela CONEP. Marque 'conep: true' e preveja o prazo.")
    for arq in como_lista(cons.get("arquivos")):
        caminho = (dir_projeto / texto(arq)) if dir_projeto else Path(texto(arq))
        if not caminho.is_file():
            rel.aviso("E-TERMO-AUSENTE", texto(arq), "Arquivo do termo não encontrado.")
        elif "tcle" in caminho.name.lower():
            checar_tcle(caminho, cat, rel)
    if "tcle" in termos and not como_lista(cons.get("arquivos")):
        rel.aviso("E-TCLE-SEM-ARQUIVO", "consentimento.arquivos", "Redija o TCLE (modelo em templates/documentos/tcle.md) e informe o caminho em 'arquivos'.")

    _lgpd(e, ref, rel, obrigatorio=True)
    _gestao(e, ref, rel, humanos=True)


def _lgpd(e: dict, ref: dict, rel: Relatorio, obrigatorio: bool) -> None:
    lg = e.get("lgpd")
    if not isinstance(lg, dict):
        if obrigatorio:
            rel.erro("E-SEM-LGPD", "lgpd", "Descreva o tratamento de dados pessoais (LGPD): se há dados pessoais ou sensíveis, base legal e medidas de proteção.")
        return
    if not isinstance(lg.get("dados_pessoais"), bool):
        rel.erro("E-LGPD-DADOS-PESSOAIS", "lgpd.dados_pessoais", "Informe 'dados_pessoais: true' ou 'false'.")
        return
    if not lg["dados_pessoais"]:
        return
    base = texto(lg.get("base_legal"))
    bases = ref.get("lgpd_bases") or {}
    if base not in bases:
        rel.erro("E-LGPD-BASE", "lgpd.base_legal", f"Informe a base legal: {', '.join(bases)}.")
    elif lg.get("dados_sensiveis") is True and not base.startswith("art. 11"):
        rel.aviso("E-LGPD-SENSIVEIS", "lgpd.base_legal", "Dados sensíveis (saúde, origem racial, religião, vida sexual…) seguem o art. 11 da LGPD.")
    if not texto(lg.get("protecao")):
        rel.erro("E-LGPD-SEM-PROTECAO", "lgpd.protecao", "Descreva a anonimização ou pseudonimização (ex.: código no lugar do nome; chave guardada separada dos dados).")
    if not texto(lg.get("armazenamento")):
        rel.aviso("E-LGPD-SEM-ARMAZENAMENTO", "lgpd.armazenamento", "Diga onde os dados ficam, quem acessa e como são protegidos (criptografia, acesso restrito).")


def _gestao(e: dict, ref: dict, rel: Relatorio, humanos: bool) -> None:
    g = e.get("gestao_dados")
    if not isinstance(g, dict):
        rel.aviso("E-SEM-PGD", "gestao_dados", "Faça o plano de gestão de dados: repositório, formatos, licença e prazo de guarda.")
        return
    if not texto(g.get("repositorio")):
        rel.aviso("E-PGD-SEM-REPOSITORIO", "gestao_dados.repositorio", "Diga onde os dados (ou metadados) serão depositados (repositório institucional, Zenodo, OSF, SciELO Data).")
    if not texto(g.get("licenca")):
        rel.aviso("E-PGD-SEM-LICENCA", "gestao_dados.licenca", "Informe a licença ou a restrição de acesso dos dados (ex.: CC BY 4.0, acesso sob solicitação).")
    anos = g.get("guarda_anos")
    minimo = int(ref.get("guarda_minima_anos") or 5)
    if humanos and (not isinstance(anos, int) or anos < minimo):
        rel.aviso("E-PGD-GUARDA", "gestao_dados.guarda_anos", f"Os dados da pesquisa devem ficar guardados por pelo menos {minimo} anos após o término (Res. 466/2012).")


def validar_diretorio(dir_projeto: Path, cat: Catalogo | None = None) -> Relatorio:
    cat = cat or Catalogo()
    rel = Relatorio(f"validar_etica — {dir_projeto}")
    arq = dir_projeto / ARQUIVO_ETICA
    if not arq.is_file():
        rel.erro("E-AUSENTE", str(ARQUIVO_ETICA), "Plano de ética não existe. Use a skill etica-e-dados.")
        return rel
    validar_etica(carregar_yaml(arq) or {}, cat, rel, dir_projeto)
    return rel


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Valida o plano de ética e de gestão de dados.")
    ap.add_argument("diretorio", nargs="?", default=".")
    ap.add_argument("--formato", choices=("texto", "json"), default="texto")
    args = ap.parse_args(argv)
    try:
        rel = validar_diretorio(Path(args.diretorio))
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
