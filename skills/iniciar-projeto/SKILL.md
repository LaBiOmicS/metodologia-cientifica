---
name: iniciar-projeto
description: >-
  Use this skill to create a new research project (TCC, specialization, master's dissertation, PhD
  thesis, article or funding proposal) with the metodologia-cientifica structure: "começar um projeto de
  pesquisa", "criar projeto", "novo TCC", "nova dissertação", "nova tese", "iniciar pesquisa", or when the
  folder has no projeto.yaml and the user wants to work on methodology. Asks six short questions (title,
  area, level, citation standard ABNT/APA/Vancouver, language, institution), copies the project template,
  fills projeto.yaml and validates it with a script. It does not discuss the research problem yet.
---

# Iniciar projeto

Cria a estrutura do projeto e preenche `projeto.yaml`. Não discute ainda o
problema de pesquisa: isso é a próxima fase (`delimitar-problema`).

- `{plugin_dir}` é o diretório do plugin (Claude Code: `${CLAUDE_PLUGIN_ROOT}`; Antigravity: a pasta do plugin instalado).
- **Executar os scripts.** Use `uv run` (`$PY`): cada script declara suas dependências (PEP 723). Sem `uv`, use `python3` (requer PyYAML).

```bash
PY="$(command -v uv >/dev/null && echo 'uv run --quiet' || echo python3)"
```

**Anuncie no início:** "Vou criar a estrutura do projeto. São seis perguntas
rápidas."

## Checklist

1. **Verificar o diretório.** Se já existe `projeto.yaml` no destino, não
   sobrescreva: rode `estado.py` e use a skill `orientar`.
2. **Perguntar, uma pergunta por mensagem** (prefira múltipla escolha):
   1. Título provisório (pode mudar depois).
   2. Área: `saude`, `sociais-humanas`, `exatas-computacao`, `humanidades` ou
      `geral`.
   3. Nível: `tcc`, `especializacao`, `mestrado`, `doutorado`, `artigo`,
      `projeto-financiamento` ou `outro`.
   4. Norma de citação: `abnt` (padrão), `apa` ou `vancouver`. Sugira
      Vancouver para artigo em periódico de saúde e APA para psicologia e
      educação internacionais.
   5. Idioma do texto final: `pt-BR` (padrão), `en` ou `es`.
   6. Opcionais, numa só pergunta: instituição, programa, orientador e prazo.
3. **Escolher o local.** Pergunte o diretório. Padrão: o diretório atual, se
   estiver vazio; senão, um subdiretório com o título em kebab-case.
4. **Copiar o modelo.** Copie `{plugin_dir}/templates/projeto/`
   para o destino:
   ```bash
   cp -rn "{plugin_dir}/templates/projeto/." "<destino>/"
   ```
   Sem acesso a shell (Cowork): recrie os arquivos com a ferramenta Write,
   lendo cada um do diretório do modelo.
5. **Preencher `projeto.yaml`** com as respostas. `perfil: geral` nesta versão.
   `criado:` recebe a data de hoje (AAAA-MM-DD).
6. **Validar:**
   ```bash
   $PY "{plugin_dir}/scripts/validar_projeto.py" "<destino>"
   ```
   Corrija até não haver erros. Uma mensagem `PJ-PERFIL-GERAL` é só
   informativa.
7. **Registrar** em `registro/diario.md`: data, "Projeto criado", nível, área
   e norma.
8. **Git (opcional).** Pergunte se o usuário quer versionar com git. Se sim,
   `git init` e um primeiro commit só com a estrutura.
9. **Passar a vez.** Diga em uma frase o que foi criado e invoque
   `delimitar-problema`.

## O que não fazer

- Não peça o problema, a pergunta ou os objetivos aqui.
- Não crie arquivos fora da estrutura do modelo.
- Não inclua dados pessoais do usuário (e-mail, CPF) em `projeto.yaml`.
