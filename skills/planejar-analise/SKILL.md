---
name: planejar-analise
description: >-
  Use this skill to write the analysis plan before any data exist: statistical analysis plan (statistical
  hypotheses, test or model per objective and hypothesis, effect size with confidence interval,
  assumptions, alpha, multiplicity correction, missing data strategy, sensitivity analyses, confirmatory vs
  exploratory labels, software) or qualitative analysis plan (named method such as reflexive thematic
  analysis, Bardin content analysis, grounded theory coding; coding procedure; Lincoln & Guba
  trustworthiness criteria; reflexivity), and the integration point in mixed methods: "qual teste
  estatístico usar?", "plano de análise", "análise estatística", "correção de Bonferroni", "dados
  faltantes", "tamanho de efeito", "como analisar as entrevistas?", "análise temática", "análise de
  conteúdo", or right after planejar-coleta. Writes the analise, plano_analise, plano_qualitativo and
  integracao sections of matriz.yaml and closes only when validar_matriz.py --fase analise reports no
  errors and the user approves.
---

# Planejar a análise

Define **como cada objetivo e cada hipótese serão respondidos**, antes de
existir qualquer dado. Produz as seções `analise`, `plano_analise` (estatístico),
`plano_qualitativo` e, nos mistos, `integracao` de `matriz.yaml`; se o usuário
quiser, o texto `planejamento/analise.md`.

- `{plugin_dir}` é o diretório do plugin (Claude Code: `${CLAUDE_PLUGIN_ROOT}`; Antigravity: a pasta do plugin instalado).
- **Executar os scripts.** Use `uv run` (`$PY`): cada script declara suas dependências (PEP 723). Sem `uv`, use `python3` (requer PyYAML).

```bash
PY="$(command -v uv >/dev/null && echo 'uv run --quiet' || echo python3)"
```

**Anuncie no início:** "Vamos planejar a análise. Cada objetivo e cada
hipótese vão ter uma análise definida agora, antes dos dados."

<GATE>
A fase só termina quando:
1. `validar_matriz.py matriz.yaml --fase analise` não aponta erros;
2. os avisos foram discutidos (corrigidos ou aceitos com motivo no diário);
3. o usuário aprovou o plano.

Pré-requisito: `validar_matriz.py --fase coleta` sem erros. Se não, volte
para `planejar-coleta`.
</GATE>

## Checklist

1. **Ler** `desenho.yaml` (abordagem, desenho, `analise_tipica` no catálogo)
   e a matriz. Confirme o pré-requisito com `--fase coleta`.
2. **Uma análise por pergunta.** Para cada objetivo específico e hipótese,
   proponha a técnica a partir do papel e da escala das variáveis
   (tabela abaixo) e do desenho. Recomende uma e explique em uma frase.
   - `responde_a`: os OE e H que ela responde;
   - `variaveis`: as variáveis que entram;
   - `confirmatoria: true` só para hipóteses confirmatórias;
   - `tamanho_efeito`: a medida que será relatada com IC 95% (RR, OR, HR,
     diferença de médias, d, r);
   - `pressupostos`: quais e como serão verificados.
3. **Plano estatístico** (quantitativa e mista), em `plano_analise`:
   - `alfa` e se os testes são bilaterais;
   - `multiplicidade`: com mais de um teste confirmatório, escolha o método
     (`catalogo.py vocab metodos_multiplicidade`); com um só,
     `desfecho-primario-unico` ou `nao-se-aplica`;
   - `dados_faltantes`: estratégia (`catalogo.py vocab
     estrategias_dados_faltantes`) e o pressuposto sobre o mecanismo;
   - `sensibilidade`: ao menos uma análise que teste a robustez da principal;
   - `outliers` (opcional): definição e tratamento;
   - `exploratorias`: como as análises não planejadas serão rotuladas;
   - `software` e versão.
4. **Plano qualitativo** (qualitativa e mista), em `plano_qualitativo`:
   - `metodo` nomeado (`catalogo.py vocab analises_qualitativas`), com a
     referência que o descreve;
   - `codificacao`: quem codifica, indutiva ou dedutiva, livro de códigos,
     resolução de divergências, software;
   - `criterios_rigor`: uma estratégia concreta para credibilidade,
     transferibilidade, dependabilidade e confirmabilidade;
   - `reflexividade`: posição do pesquisador e diário reflexivo.
5. **Métodos mistos:** `integracao` diz em que momento e como os dados se
   combinam (construção de instrumento, explicação de resultados, comparação,
   joint display).
6. **Coerência com a amostra:** hipótese confirmatória com amostra sem
   cálculo gera aviso. Volte a `planejar-coleta` ou assuma a limitação.
7. **Gravar e validar:**
   ```bash
   $PY "{plugin_dir}/scripts/validar_matriz.py" matriz.yaml --fase analise --tabela
   ```
8. **Apresentar para aprovação:** a tabela completa da matriz (nenhuma
   "lacuna") e o resumo do plano.
9. **Texto (opcional).** `planejamento/analise.md` com "Análise descritiva",
   "Análise confirmatória", "Dados faltantes e sensibilidade", "Análises
   exploratórias" (ou, no qualitativo, "Procedimento analítico" e "Rigor").
10. **Registrar no diário** as escolhas e as alternativas descartadas.
11. **Próximo passo:** `etica-e-dados`.

## Da pergunta à técnica (ponto de partida, não receita)

| Desfecho | Comparação ou relação | Candidatas |
|---|---|---|
| proporção (nominal) | descrever | proporção com IC 95% (Wilson) |
| proporção | 2 grupos | qui-quadrado ou exato de Fisher; RR/OR com IC |
| proporção | com ajuste | regressão logística (OR) ou Poisson robusta (RR) |
| numérica | 2 grupos | t de Student/Welch; Mann-Whitney se não normal |
| numérica | 3+ grupos | ANOVA/Welch; Kruskal-Wallis |
| numérica | antes e depois | t pareado; Wilcoxon; modelos mistos se houver mais ondas |
| numérica | com ajuste | regressão linear; ANCOVA |
| tempo até o evento | grupos ou ajuste | Kaplan-Meier, log-rank, regressão de Cox (HR) |
| duas numéricas | associação | Pearson ou Spearman com IC |
| mediação | via causal | análise de mediação contrafactual com bootstrap |
| conglomerados | qualquer | modelos multinível ou erros-padrão robustos por conglomerado |

## Sinais de alerta

- Teste escolhido depois de ver os dados, ou "será usado o teste adequado".
- Valor de p sem tamanho de efeito e intervalo de confiança.
- Muitos desfechos ou subgrupos "confirmatórios" sem correção.
- Casos completos sem discutir o mecanismo de falta.
- "Análise de conteúdo" sem dizer qual nem como.
- Método misto em que as partes nunca se encontram.
