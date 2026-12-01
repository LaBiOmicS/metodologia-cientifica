---
titulo: Arquitetura — plugin metodologia-cientifica
status: v0.2 implementada
criado: 2026-11-25
---

# Arquitetura do plugin `metodologia-cientifica`

Plugin para Claude Code e Cowork que conduz um projeto de pesquisa do tema
até o texto final, com o rigor metodológico no centro do processo.

O plugin é escrito do zero. A inspiração é o
[research-superpowers](https://github.com/leiverkus/research-superpowers) (MIT,
Patrick Leiverkus), mas nenhum código é copiado dele.

## Decisões de base

| Decisão | Escolha |
|---|---|
| Estratégia | Projeto do zero, inspirado no research-superpowers, sem fork |
| Escopo | Geral: um núcleo metodológico comum e perfis por área |
| Idioma e normas | Skills e saídas em PT-BR, com ABNT como padrão; APA e Vancouver como opção; suporte a manuscritos em inglês |

## Princípios

1. **A coerência vem primeiro.** O artefato central é a *matriz de amarração*
   (`matriz.yaml`): problema → pergunta → objetivos → hipóteses → variáveis →
   coleta → análise. Todas as fases leem e atualizam essa matriz, e um script
   aponta quando um elo falta.
2. **Os desenhos de pesquisa são dados, não skills.** Cada desenho
   (ensaio clínico randomizado, coorte, estudo de caso, survey, design
   science…) é um arquivo YAML do catálogo. Ele informa a classificação, o que
   o desenho exige, as ameaças à validade típicas, a diretriz de relato, a
   família de análise e as exigências éticas. Os perfis por área também são
   dados. Assim, acrescentar uma área não exige escrever uma skill nova.
3. **Gates verificáveis.** Sempre que possível, quem decide se uma fase está
   completa é um script determinístico (validar a matriz, o protocolo, a
   checklist). O modelo de linguagem fica com o julgamento.
   No research-superpowers, os gates dependiam quase sempre de autoavaliação.
4. **Poucas skills, com gatilhos nítidos.** O alvo é cerca de 10 skills
   (o original tem 17), para que não disputem os mesmos pedidos.
5. **Confirmatório separado de exploratório.** Tudo o que não foi
   pré-registrado sai marcado como exploratório, e todo desvio do plano vai
   para um registro.
6. **Busca delegada.** A busca bibliográfica usa MCPs e APIs abertas (OpenAlex,
   Crossref, PubMed, SciELO, LILACS, BDTD, arXiv); o plugin não reimplementa
   buscadores.

## Fluxo de fases

```
iniciar-projeto
   └─► delimitar-problema ──► escolher-desenho ──► planejar-coleta ──► planejar-analise
                                     │                                        │
                                     ▼                                        ▼
                          revisao-de-literatura                     etica-e-dados ──► pre-registrar
                                     │                                        │
                                     └──────────────► executar ◄──────────────┘
                                                         │
                                                         ▼
                                                      redigir ──► auditar (revisão + banca)
```

`orientar` é a skill transversal: mostra o estado atual do projeto e indica a
próxima fase.

## Skills

| # | Skill | Entrada → saída | Gate de saída |
|---|---|---|---|
| 0 | `orientar` | estado do projeto → próxima ação | — |
| 1 | `iniciar-projeto` | perguntas (área, nível: TCC, mestrado, doutorado ou artigo, norma, idioma) → estrutura de pastas e `projeto.yaml` | `projeto.yaml` válido |
| 2 | `delimitar-problema` | tema → problema, pergunta estruturada (PICO, PEO, PCC ou SPIDER), justificativa, objetivo geral e específicos (verbos da taxonomia de Bloom), hipóteses → `matriz.yaml` (rascunho) | cada objetivo específico tem verbo operacional; hipóteses falseáveis ou pressupostos declarados |
| 3 | `escolher-desenho` | matriz → classificação (natureza, abordagem, objetivos, procedimentos), desenho escolhido no catálogo entre 2 ou 3 alternativas com prós e contras, variáveis operacionalizadas, ameaças à validade com mitigação, diretriz de relato → `desenho.yaml` | `validar_matriz.py` sem lacunas até a coluna "variáveis" |
| 4 | `planejar-coleta` | população, critérios de elegibilidade, amostragem, **cálculo amostral** (script) ou critério de saturação, instrumentos (validade e confiabilidade), procedimentos → `coleta.md` | tamanho da amostra justificado; cada variável ligada a um instrumento |
| 5 | `planejar-analise` | plano de análise estatística (hipóteses estatísticas, testes, tamanho de efeito, multiplicidade, dados faltantes, sensibilidade) **ou** plano qualitativo (codificação, triangulação, critérios de Lincoln e Guba) → `analise.md` | cada hipótese ou objetivo ligado a uma análise |
| 6 | `etica-e-dados` | CEP/CONEP (Res. 466/2012 e 510/2016), CEUA, TCLE/TALE, LGPD, plano de gestão de dados → `etica/` | parecer previsto ou dispensa justificada |
| 7 | `pre-registrar` | congela hipóteses e plano de análise; exporta para OSF, AsPredicted, PROSPERO, ReBEC ou ClinicalTrials.gov → `pre-registro/` | aprovação explícita do usuário |
| 8 | `revisao-de-literatura` | modos narrativa, integrativa, de escopo (PRISMA-ScR/JBI) e sistemática (PRISMA 2020): protocolo, strings de busca por base, triagem dupla, risco de viés, fluxograma PRISMA → `revisao/` | protocolo completo; fluxograma gerado a partir das contagens |
| 9 | `executar` | executa as tarefas do plano com subagentes (analista, leitor de fontes); separa análise confirmatória de exploratória; registra desvios em `desvios.log` | resultados reproduzíveis (script + semente + dados) |
| 10 | `redigir` | projeto (NBR 15287), TCC, dissertação ou tese (NBR 14724), artigo (IMRaD + diretriz de relato); Quarto + CSL (ABNT, APA, Vancouver) | checklist da diretriz de relato preenchida |
| 11 | `auditar` | auditoria de coerência, revisão por pares (construtiva e adversarial) e **banca simulada** com perguntas de defesa | relatório com achados ordenados por gravidade |

## Subagentes

| Agente | Função |
|---|---|
| `buscador` | Roda as strings de busca em cada base e devolve candidatos com metadados completos, sem inventar referências. |
| `triador-a` e `triador-b` | Fazem a triagem **independente** (título e resumo, depois texto completo). O `conciliador` resolve as divergências e calcula o kappa entre eles. |
| `avaliador-vies` | Avalia risco de viés por estudo (RoB 2, ROBINS-I, JBI, CASP), escolhendo a ferramenta conforme o desenho. |
| `analista` | Escreve e roda scripts de análise conforme o plano de análise; checa pressupostos; reporta tamanho de efeito e intervalo de confiança; marca o que é exploratório. |
| `redator` | Redige uma seção por vez a partir da matriz, das fontes e dos resultados. |
| `revisor-metodologico` | Revisa o texto em dois papéis, construtivo e adversarial. |
| `banca` | Simula a defesa: perguntas da banca, réplicas e pontos fracos. |

## Artefatos do projeto (estrutura gerada)

```
<projeto>/
├── projeto.yaml            # área, nível, norma, idioma, perfil
├── matriz.yaml             # matriz de amarração (artefato central)
├── desenho.yaml            # classificação, desenho, variáveis, ameaças à validade
├── planejamento/
│   ├── coleta.md           # texto opcional; os dados ficam em matriz.yaml → amostra, coleta
│   ├── analise.md          # texto opcional; os dados ficam em matriz.yaml → analise, plano_*
│   └── etica/              # etica.yaml, tcle.md, tale.md, pgd.md
├── pre-registro/           # matriz-congelada.yaml, congelamento.yaml, <modelo>.md
├── revisao/
│   ├── protocolo.yaml
│   ├── buscas/             # strings + data + contagens por base
│   ├── triagem.csv
│   ├── vies.csv
│   └── prisma.svg
├── fontes/                 # biblioteca: referencias.bib + pdf/ + fichamentos/
├── dados/                  # brutos (somente leitura) e processados
├── analise/                # scripts + resultados
├── texto/                  # .qmd + csl/
└── registro/
    ├── diario.md
    └── desvios.log
```

## Catálogo (dados do plugin)

```
catalogo/
├── desenhos/       # um YAML por desenho: ensaio-clinico-randomizado, quase-experimento,
│                   # coorte, caso-controle, transversal, ecologico, survey,
│                   # estudo-de-caso, etnografia, teoria-fundamentada, fenomenologia,
│                   # pesquisa-acao, analise-documental, design-science, experimento-computacional,
│                   # revisao-sistematica, revisao-de-escopo, meta-analise, metodos-mistos…
├── diretrizes/     # checklists parafraseadas de CONSORT, STROBE, PRISMA 2020, PRISMA-ScR,
│                   # COREQ, SRQR, STARD, TRIPOD, ARRIVE, CHEERS, SQUIRE, GRAMMS, ACM SIGSOFT
├── perfis/         # saude, sociais-humanas, exatas-computacao, humanidades
│                   #   → bases, desenhos típicos, diretrizes, exigências éticas
├── etica/          # brasil.yaml: comitês, dispensas, consentimento, LGPD (paráfrases)
├── pre-registro/   # osf, aspredicted, prospero, rebec: perguntas e fontes nos arquivos do projeto
└── normas/         # resumos de ABNT (NBR 6023, 10520, 14724, 15287, 6028) + CSL
```

Exemplo de entrada do catálogo:

```yaml
id: coorte-prospectiva
nome: Estudo de coorte prospectivo
classificacao:
  natureza: aplicada
  abordagem: quantitativa
  objetivos: explicativa
  procedimentos: observacional-longitudinal
responde_a: [incidencia, fatores-de-risco, prognostico]
exige: [exposicao-definida, desfecho-definido, seguimento, controle-de-confundidores]
ameacas_validade:
  - perda-de-seguimento
  - confusao
  - vies-de-informacao
diretriz_relato: STROBE
ferramenta_vies: ROBINS-E
analise_tipica: [risco-relativo, regressao-de-cox, kaplan-meier]
etica: [cep, tcle]
```

## Ferramentas determinísticas (`scripts/`)

Dependem apenas da biblioteca padrão do Python e do PyYAML. Os pacotes de
estatística (`scipy`, `statsmodels`) são opcionais e ficam no extra `[estat]`.

| Script | O que faz |
|---|---|
| `validar_matriz.py` | Aponta elos faltantes: objetivo sem análise, hipótese sem variável, variável sem instrumento. |
| `validar_projeto.py` | Valida os esquemas de `projeto.yaml`, `desenho.yaml` e `protocolo.yaml`. |
| `calc_amostra.py` | Calcula o tamanho de amostra para proporção, média, comparação de grupos e correlação, com poder, alfa, perdas e efeito de desenho; o validador refaz o cálculo a partir dos parâmetros gravados. |
| `validar_etica.py` | Confere o plano de ética e de gestão de dados contra `catalogo/etica/brasil.yaml`. |
| `congelar.py` | Congela a matriz com hash por seção; depois, aponta mudanças sem registro em `desvios.log`. |
| `exportar_preregistro.py` | Gera o rascunho de pré-registro (OSF, AsPredicted, PROSPERO, ReBEC) a partir dos arquivos do projeto. |
| `prisma_fluxo.py` | Gera o fluxograma PRISMA 2020 em SVG a partir de `triagem.csv`. |
| `kappa.py` | Mede a concordância entre os dois triadores. |
| `checklist_relato.py` | Mostra o estado de cada item da diretriz de relato e onde ele aparece no texto. |
| `estado.py` | Lê os artefatos e informa em que fase o projeto está (usado por `orientar` e pelo hook de início de sessão). |

## Diferenças em relação ao research-superpowers

| research-superpowers | metodologia-cientifica |
|---|---|
| 3 metodologias (hermenêutica, quantitativa, mista) | catálogo com cerca de 20 desenhos e classificação completa |
| foco em teologia, arqueologia e humanidades digitais | núcleo geral + perfis por área |
| hipótese "congelada" em markdown | plano de análise + exportação para OSF, PROSPERO e ReBEC |
| revisão de literatura com corte fixo em 15 fontes | protocolo PRISMA, triagem dupla com kappa, risco de viés, fluxograma |
| diretriz de relato só na revisão final | diretriz escolhida no desenho e checada até a redação |
| ética como menção genérica | CEP/CONEP, TCLE, LGPD, plano de gestão de dados |
| gates por autoavaliação | gates por script (matriz, esquemas, checklist) |
| Chicago, alemão e inglês | ABNT/APA/Vancouver, PT-BR e EN |
| sem banca | banca simulada |

**Ideias aproveitadas do original:** a separação em fases com gates, o
registro de desvios, os subagentes com contexto limpo, os testes de pressão
para as skills e o hook de início de sessão que informa o estado do projeto.

## Roteiro

| Versão | Entrega |
|---|---|
| v0.1 ✓ | `iniciar-projeto`, `delimitar-problema`, `escolher-desenho`, `orientar`; `matriz.yaml` + `validar_matriz.py`; catálogo com ~10 desenhos; perfil geral |
| v0.2 ✓ | `planejar-coleta` (+ `calc_amostra.py`), `planejar-analise`, `etica-e-dados`, `pre-registrar` |
| v0.3 | `revisao-de-literatura` com triagem dupla, risco de viés e fluxograma PRISMA |
| v0.4 | `executar`, `redigir` (ABNT/Quarto), `auditar` + banca |
| v0.5 | perfis completos por área, catálogo de diretrizes completo, testes de pressão e evals (`claude plugin eval`) |

## Decisões da v0.2

- **Amostra e planos ficam na matriz.** `amostra`, `plano_analise`, `plano_qualitativo` e `integracao` são seções de
  `matriz.yaml`, para que o gate seja um script; `coleta.md` e `analise.md` são texto opcional para o capítulo.
- **O cálculo amostral é reconferido.** Os parâmetros ficam gravados e `validar_matriz.py` refaz o cálculo; um `n`
  menor que o calculado é erro. Cálculos de outros programas entram como `tipo: externo`, sem reconferência.
- **Ética em arquivo próprio.** `planejamento/etica/etica.yaml`, validado por `validar_etica.py` com regras
  parafraseadas em `catalogo/etica/brasil.yaml`; o gate confere coerência e não substitui o parecer.
- **Congelamento por hash, desvios por item.** O pré-registro interno guarda uma cópia da matriz e o SHA-256 de cada
  seção; depois, cada item alterado precisa aparecer em `registro/desvios.log`. A cópia não pode ser editada.

## Como o plugin é testado

Quatro camadas, da mais barata à mais cara:

1. **Testes unitários** (`pytest`, roda no CI em Python 3.10 e 3.12): validadores, cálculo amostral contra valores
   de referência publicados, ética, congelamento e desvios, estado do projeto, manifestos e coerência entre skills e
   scripts.
2. **Projeto de exemplo**: `exemplos/coorte-tela-adolescentes` tem de passar por todos os validadores, do desenho ao
   congelamento, também no CI.
3. **Ponta a ponta com sessões reais**: `claude -p --plugin-dir` numa pasta vazia, com um roteiro de mensagens de um
   aluno fictício. Confere-se qual skill foi acionada, quais comandos rodaram e, no fim, os arquivos gerados são
   reconferidos pelos validadores de forma independente. Cada problema achado vira correção e, quando possível, teste.
4. **Manifesto do Antigravity**: `agy plugin validate --strict`, instalação e uma pergunta em `--mode plan`.

O site é conferido com Playwright (Chromium sem janela): três idiomas, tema claro e escuro, largura de celular,
âncoras, rolagem horizontal e a animação do fluxo.

O que ainda não é testado: `agy` executando os scripts sem janela (o modo `-p` exige uma regra de permissão de
comando em `settings.json`), Windows e macOS, e a qualidade do texto produzido pelo modelo, que fica para os testes de
pressão e evals da v0.5.

## Questões em aberto

- Nome público do plugin (por ora, `metodologia-cientifica`).
- Integrar ao Zotero (Better BibTeX) já na v0.1 ou depois.
- Licença das checklists: parafrasear os itens e citar a fonte original, sem
  reproduzir o texto oficial das diretrizes.
