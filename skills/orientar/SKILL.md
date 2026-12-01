---
name: orientar
description: >-
  Entry point of the metodologia-cientifica plugin. Use this skill when the user asks where their
  research project stands or what comes next: "onde estou no projeto?", "qual o próximo passo?", "como
  funciona o plugin?", "o que é a matriz de amarração?", or asks for help with scientific methodology
  without naming a phase. Reads the project state with a deterministic script (estado.py), shows the
  completed phases and the pending items in plain Portuguese, and points to the skill of the next phase.
---

# Orientar

Mostra em que fase o projeto de pesquisa está e qual é a próxima ação. Também
explica como as skills do plugin se encadeiam.

- `{plugin_dir}` é o diretório do plugin (Claude Code: `${CLAUDE_PLUGIN_ROOT}`; Antigravity: a pasta do plugin instalado).
- **Executar os scripts.** Use `uv run` (`$PY`): cada script declara suas dependências (PEP 723). Sem `uv`, use `python3` (requer PyYAML).

```bash
PY="$(command -v uv >/dev/null && echo 'uv run --quiet' || echo python3)"
```

## Passo 1: ler o estado

Rode no diretório do projeto:

```bash
$PY "{plugin_dir}/scripts/estado.py" .
```

- Sem `projeto.yaml`: o diretório ainda não é um projeto. Ofereça a skill
  `iniciar-projeto`.
- Com projeto: mostre ao usuário a fase atual, as fases concluídas e as
  pendências (no máximo as 5 primeiras, em linguagem simples, sem os códigos).

## Passo 2: indicar a próxima ação

Diga qual skill vem a seguir e por quê, em uma ou duas frases. Se a fase
seguinte ainda não existe nesta versão (o script avisa), diga isso e ofereça
conduzir a etapa manualmente, preenchendo as seções correspondentes da
`matriz.yaml` e validando com `validar_matriz.py --fase <fase>`.

## Fluxo do plugin

| Fase | Skill | Produz | Gate (script) |
|---|---|---|---|
| 1 | `iniciar-projeto` | `projeto.yaml` e a estrutura de pastas | `validar_projeto.py` |
| 2 | `delimitar-problema` | problema, pergunta, objetivos, hipóteses em `matriz.yaml` | `validar_matriz.py --fase problema` |
| 3 | `escolher-desenho` | `desenho.yaml` + variáveis operacionalizadas na matriz | `validar_projeto.py --exigir-desenho` e `validar_matriz.py --fase desenho` |
| 4 | `planejar-coleta` | população, elegibilidade, amostragem, cálculo amostral, instrumentos | `validar_matriz.py --fase coleta` |
| 5 | `planejar-analise` | plano de análise estatística ou qualitativa | `validar_matriz.py --fase analise` |
| 6 | `etica-e-dados` | CEP/CEUA ou dispensa, TCLE/TALE, LGPD, plano de gestão de dados | `validar_etica.py` |
| 7 | `pre-registrar` | plano congelado com hash; rascunho OSF/AsPredicted/PROSPERO/ReBEC | `congelar.py --verificar` |

As fases seguintes (revisão de literatura, execução, redação ABNT, auditoria e
banca) estão no roteiro em `docs/arquitetura.md`. Depois do pré-registro, o
`estado.py` indica `executar`, que ainda não existe: ofereça conferir desvios
com `congelar.py --verificar` sempre que o plano mudar.

## Conceitos que o usuário pode perguntar

- **Matriz de amarração:** a tabela que liga cada objetivo específico às
  hipóteses, variáveis, técnicas de coleta e análises. Se um objetivo não tem
  análise, ele não será respondido; se uma variável não tem instrumento, não
  será medida. Mostre a tabela com
  `$PY "{plugin_dir}/scripts/validar_matriz.py" matriz.yaml --fase <fase> --tabela`.
- **Gate:** a fase só termina quando o script correspondente não aponta erros.
  Avisos são discutidos com o usuário, mas não bloqueiam.
- **Cálculo amostral:** `$PY "{plugin_dir}/scripts/calc_amostra.py" --help`.
- **Desvio:** mudança no plano depois do congelamento; vai para
  `registro/desvios.log` citando o item (H1, V3, amostra.tamanho).
- **Catálogo:** desenhos de pesquisa, vocabulário de classificação e
  diretrizes de relato. Consulte com
  `$PY "{plugin_dir}/scripts/catalogo.py" listar` ou `mostrar <id>`.

## Regras

- Não pule fases sem o usuário pedir. Se ele pedir, registre o motivo em
  `registro/diario.md` e siga.
- Não invente o estado: sempre rode `estado.py` antes de afirmar em que fase o
  projeto está.
