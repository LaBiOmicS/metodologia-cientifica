---
name: escolher-desenho
description: >-
  Use this skill to decide how the research question will be answered: classify the research (nature,
  approach, objectives, procedures), choose the study design from the catalogue comparing 2-3
  alternatives, operationalize the variables in the matriz de amarração, list threats to validity with
  mitigation, and pick the reporting guideline (CONSORT, STROBE, COREQ, SRQR, PRISMA, GRAMMS…): "qual tipo
  de pesquisa é a minha?", "qual desenho de estudo usar?", "como classificar minha pesquisa?", "quais são
  minhas variáveis?", "como operacionalizar", "validade interna e externa", "viés", or right after
  delimitar-problema. Writes desenho.yaml and closes only when validar_projeto.py --exigir-desenho and
  validar_matriz.py --fase desenho report no errors and the user approves.
---

# Escolher o desenho

Decide **como** a pergunta será respondida. Produz `desenho.yaml` e completa
a seção `variaveis` de `matriz.yaml`.

- `{plugin_dir}` é o diretório do plugin (Claude Code: `${CLAUDE_PLUGIN_ROOT}`; Antigravity: a pasta do plugin instalado).
- **Executar os scripts.** Use `uv run` (`$PY`): cada script declara suas dependências (PEP 723). Sem `uv`, use `python3` (requer PyYAML).

```bash
PY="$(command -v uv >/dev/null && echo 'uv run --quiet' || echo python3)"
```

**Anuncie no início:** "Vamos escolher o desenho do estudo. Vou propor duas
ou três alternativas do catálogo, com prós e contras."

<GATE>
A fase só termina quando:
1. `validar_projeto.py . --exigir-desenho` não aponta erros;
2. `validar_matriz.py matriz.yaml --fase desenho` não aponta erros;
3. os avisos foram discutidos (corrigidos ou aceitos com motivo no diário);
4. o usuário aprovou o desenho e a lista de ameaças à validade.

Pré-requisito: a fase `problema` deve estar aprovada. Se `validar_matriz.py
--fase problema` acusar erros, volte para `delimitar-problema`.
</GATE>

## Checklist

1. **Ler** `projeto.yaml`, `matriz.yaml` e o diário. Rode
   `validar_matriz.py matriz.yaml --fase problema` para confirmar o
   pré-requisito.
2. **Identificar o tipo de pergunta** (tabela "Da pergunta ao desenho").
3. **Levantar candidatos no catálogo:**
   ```bash
   $PY "{plugin_dir}/scripts/catalogo.py" listar [--abordagem X] [--objetivo X]
   $PY "{plugin_dir}/scripts/catalogo.py" mostrar <id>
   ```
   Leia a entrada completa de cada candidato antes de propor.
4. **Propor 2 ou 3 desenhos.** Para cada um: o que ele permite concluir, o que
   não permite, o que exige (tempo, amostra, acesso, ética) e as principais
   ameaças à validade. Recomende um e explique a recomendação em uma frase. A
   escolha é do usuário.
5. **Classificar a pesquisa** com o vocabulário do catálogo
   (`catalogo.py vocab`), justificando cada eixo em uma frase:
   - natureza: um valor;
   - abordagem: um valor;
   - objetivos: um ou mais;
   - procedimentos: um ou mais.

   Mostre ao usuário a frase pronta para o capítulo de metodologia ("Trata-se
   de pesquisa aplicada, de abordagem quantitativa, explicativa quanto aos
   objetivos e, quanto aos procedimentos, observacional do tipo coorte").
6. **Operacionalizar as variáveis** na matriz. Para cada objetivo específico e
   hipótese, defina com o usuário as variáveis (ou categorias analíticas, em
   pesquisa qualitativa):
   - `papel` e `tipo` (escala de medida);
   - `definicao_conceitual`, com base teórica;
   - `definicao_operacional`: como será medida, com unidade, pontos de corte
     ou categorias.

   Ligue as variáveis pelos campos `variaveis` do objetivo ou da hipótese.
   Em perguntas causais com desenho não randomizado, liste os confundidores.
   Se o usuário conhecer DAGs, use-os; se não, pergunte: "o que causa ao
   mesmo tempo a exposição e o desfecho?".
7. **Ameaças à validade.** Comece pelas ameaças típicas do desenho no
   catálogo (mesmo `id`) e adapte ao projeto. Cada ameaça precisa de uma
   mitigação concreta. O que não puder ser mitigado vai para
   `limitacoes_assumidas`, e o usuário precisa ver isso escrito.
8. **Diretriz de relato e ferramenta de risco de viés.** Use a sugerida pelo
   catálogo, salvo motivo. Explique que a diretriz será usada como checklist
   na redação e na auditoria.
9. **Gravar `desenho.yaml` e validar:**
   ```bash
   $PY "{plugin_dir}/scripts/validar_projeto.py" . --exigir-desenho
   $PY "{plugin_dir}/scripts/validar_matriz.py" matriz.yaml --fase desenho --tabela
   ```
10. **Apresentar para aprovação:** a classificação, o desenho com a
    justificativa, a tabela da matriz e a lista de ameaças com mitigação.
11. **Registrar no diário:** desenho escolhido, alternativas descartadas e
    motivo.
12. **Próximo passo:** `planejar-coleta` (chega na v0.2). Até lá, avise o
    usuário e ofereça preencher a seção `coleta` da matriz manualmente,
    validando com `--fase coleta`.

## Da pergunta ao desenho

| A pergunta quer saber… | Candidatos no catálogo |
|---|---|
| o efeito de uma intervenção atribuível | `ensaio-clinico-randomizado`, `quase-experimento` |
| o efeito de uma política ou programa já implantado | `quase-experimento` |
| o risco ou o prognóstico associado a uma exposição | `coorte-prospectiva`, `caso-controle` (desfecho raro) |
| uma frequência ou prevalência num momento | `transversal`, `survey` |
| atitudes, percepções, relações entre construtos autorrelatados | `survey` |
| experiências, significados, barreiras | `qualitativo-entrevistas` |
| como ou por que um processo ocorre num contexto | `estudo-de-caso`, `teoria-fundamentada` |
| mudar uma prática junto com o grupo | `pesquisa-acao` |
| construir e avaliar um artefato | `design-science` |
| se um algoritmo ou sistema supera outro | `experimento-computacional` |
| o que a literatura diz sobre uma pergunta focada | `revisao-sistematica` |
| explicar resultados quantitativos ou criar um instrumento | `metodos-mistos-sequencial` |

Se nenhum desenho do catálogo servir, use `desenho.id: personalizado` com
`descricao`, e as ameaças à validade devem ser levantadas do zero.

## Coerência a verificar

- **Pergunta causal com desenho descritivo:** a pergunta diz "efeito" ou
  "influência", mas o desenho é transversal. Ajuste a pergunta ("associação")
  ou o desenho.
- **Abordagem e hipóteses:** em pesquisa qualitativa, hipóteses
  `confirmatoria` geram aviso; converta-as em `pressuposto`.
- **Objetivos e desenho:** "explicativa" exige um desenho capaz de sustentar
  inferência causal, ou a limitação precisa ser assumida.
- **Viabilidade:** o desenho cabe no prazo de `projeto.yaml`? Uma coorte de 24
  meses não cabe num mestrado de 24 meses.

## Sinais de alerta

- Escolher o desenho pela familiaridade, não pela pergunta.
- "Estudo de caso" usado como rótulo para amostra pequena de conveniência.
- "Método misto" sem ponto de integração entre as fases.
- Variável sem definição operacional ("qualidade de vida", sem dizer o
  instrumento ou a escala).
- Ameaça listada com mitigação genérica ("será tomado cuidado").
