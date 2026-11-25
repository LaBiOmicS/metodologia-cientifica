# metodologia-cientifica

[![Status: beta](https://img.shields.io/badge/status-beta-orange.svg)](https://github.com/LaBiOmicS/metodologia-cientifica/issues)
[![CI](https://github.com/LaBiOmicS/metodologia-cientifica/actions/workflows/ci.yml/badge.svg)](https://github.com/LaBiOmicS/metodologia-cientifica/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/LaBiOmicS/metodologia-cientifica)](https://github.com/LaBiOmicS/metodologia-cientifica/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org)
[![Página do projeto](https://img.shields.io/badge/docs-GitHub%20Pages-0b6e4f.svg)](https://labiomics.github.io/metodologia-cientifica/)

**Português** · [English](README.en.md) · [Español](README.es.md)

> [!WARNING]
> **Beta.** O assistente pode errar ao sugerir um desenho, uma classificação ou uma ameaça à validade. Discuta cada
> decisão com o orientador. Ele **não substitui** o orientador nem a banca.

Plugin para **Claude Code** e **Antigravity (`agy`)** que atua como **especialista em metodologia científica**. Conduz
o projeto de pesquisa do tema até o desenho do estudo e confere, **por script**, se o projeto está amarrado: cada
objetivo com suas variáveis, cada variável com seu instrumento, cada hipótese com sua análise.

O centro do plugin é a **matriz de amarração** (`matriz.yaml`):

| Problema | Pergunta | Objetivos | Hipóteses | Variáveis | Coleta | Análise |
|---|---|---|---|---|---|---|
| a lacuna | PICO, PECO, PEO, PCC, SPIDER | geral + específicos (Bloom) | confirmatória, exploratória ou pressuposto | papel, escala, definição operacional | técnica e instrumento | técnica e o que ela responde |

Uma fase só termina quando o validador não aponta lacunas. Um objetivo sem análise não será respondido; uma variável
sem instrumento não será medida; uma hipótese sem critério de falsificação não pode ser testada.

**Guia passo a passo para quem não programa:** <https://labiomics.github.io/metodologia-cientifica/>

Faz parte da linha de plugins do LaBiOmicS/UMC, com o
[academic-peer-review](https://github.com/LaBiOmicS/academic-peer-review), o
[congress-abstract-review](https://github.com/LaBiOmicS/congress-abstract-review), o
[whoqol-toolkit](https://github.com/LaBiOmicS/whoqol-toolkit) e o
[cep-umc-tutor](https://github.com/LaBiOmicS/cep-umc-tutor).

---

## Sumário

- [O que o plugin faz](#o-que-o-plugin-faz)
- [Fluxo](#fluxo)
- [Instalação](#instalação)
- [Uso](#uso)
- [Arquivos do projeto](#arquivos-do-projeto)
- [Catálogo metodológico](#catálogo-metodológico)
- [Segurança e confidencialidade](#segurança-e-confidencialidade)
- [Limitações](#limitações)
- [Roteiro](#roteiro)
- [Desenvolvimento](#desenvolvimento)
- [Como citar](#como-citar)
- [Licença e autoria](#licença-e-autoria)

## O que o plugin faz

| Skill | Para quê | Termina quando |
|---|---|---|
| `orientar` | Mostra a fase atual do projeto, as pendências e a próxima skill. | — |
| `iniciar-projeto` | Cria a estrutura do projeto e o `projeto.yaml` (área, nível, norma, idioma) em seis perguntas. | `validar_projeto.py` sem erros |
| `delimitar-problema` | Tema → recorte → problema → pergunta estruturada → justificativa → objetivo geral e específicos → hipóteses. | `validar_matriz.py --fase problema` sem erros e aprovação do usuário |
| `escolher-desenho` | Classificação da pesquisa, comparação de 2 ou 3 desenhos do catálogo, variáveis operacionalizadas, ameaças à validade com mitigação, diretriz de relato. | `validar_projeto.py --exigir-desenho` e `validar_matriz.py --fase desenho` sem erros e aprovação do usuário |

O assistente age como **coorientador**: pergunta uma coisa por vez, propõe alternativas com prós e contras, aponta
incoerências (pergunta causal com desenho transversal, objetivo que é etapa, hipótese que não pode ser refutada) e
deixa a decisão com o pesquisador. Decisões, alternativas descartadas e avisos aceitos vão para o diário do projeto.

### O que o validador aponta

- **Estrutura:** ids repetidos ou fora do padrão (`OE1`, `H1`, `V1`, `C1`, `A1`), referência para item que não existe.
- **Problema:** pergunta sem os componentes da estrutura escolhida, verbo vago no objetivo ("conhecer", "contribuir",
  "melhorar"), objetivo específico igual ao geral, mais de 7 objetivos, hipótese confirmatória sem hipótese nula ou sem
  critério de falsificação, hipótese solta (sem objetivo).
- **Desenho:** objetivo sem variável, variável sem definição operacional ou com papel/escala inválidos, hipótese
  confirmatória sem variável dependente ou independente, variável que ninguém usa.
- **Coleta:** variável sem instrumento, escala ou questionário sem evidência de validade.
- **Análise:** objetivo ou hipótese confirmatória sem análise que os responda.
- **Coerência com a abordagem:** hipótese confirmatória em pesquisa qualitativa, pesquisa quantitativa sem hipótese,
  desenho cuja abordagem difere da declarada, ameaças típicas do desenho que não foram tratadas.

Erros bloqueiam a fase; avisos são discutidos e, se aceitos, registrados com o motivo.

## Fluxo

```mermaid
flowchart LR
    T["Tema"] --> I["1 · iniciar-projeto<br/>área, nível, norma,<br/>projeto.yaml"]
    I --> P["2 · delimitar-problema<br/>problema, pergunta,<br/>objetivos, hipóteses"]
    P --> VP{"validar_matriz<br/>--fase problema"}
    VP -->|lacunas| P
    VP -->|ok| D["3 · escolher-desenho<br/>classificação, desenho,<br/>variáveis, ameaças,<br/>diretriz de relato"]
    D --> VD{"validar_projeto +<br/>validar_matriz<br/>--fase desenho"}
    VD -->|lacunas| D
    VD -->|ok| N["Próximas fases<br/>(v0.2: coleta, análise,<br/>ética, pré-registro)"]
```

Os validadores, o catálogo e o estado do projeto são programas determinísticos e cobertos pelos testes: a mesma matriz
dá sempre o mesmo resultado. O modelo de linguagem conduz a conversa, propõe alternativas e escreve; quem decide se a
fase terminou é o script, e quem decide o método é o pesquisador.

## Instalação

```bash
git clone https://github.com/LaBiOmicS/metodologia-cientifica.git
cd metodologia-cientifica
./install.sh
```

O `install.sh`:
- sincroniza as dependências com o `uv`;
- registra o plugin no Claude Code pelo marketplace `labiomics` (o mesmo dos outros plugins LaBiOmicS);
- registra o plugin no Antigravity, quando o `agy` estiver instalado.

Reinicie a sessão depois de instalar.

Sem clonar, direto do GitHub, no Claude Code:

```bash
claude plugin marketplace add LaBiOmicS/metodologia-cientifica
claude plugin install metodologia-cientifica@labiomics
```

Quem já usa outro plugin LaBiOmicS recebe `Cannot add marketplace "labiomics"` na primeira linha: no lugar dela, rode
`claude plugin marketplace update labiomics` e depois a segunda.

No Antigravity, a partir da pasta clonada ou do zip do release extraído:

```bash
agy plugin validate ./metodologia-cientifica --strict
agy plugin install ./metodologia-cientifica
agy plugin enable metodologia-cientifica
```

Requisitos: Python ≥ 3.10 e [`uv`](https://docs.astral.sh/uv/) (recomendado). Sem `uv`, os scripts rodam com
`python3` se o PyYAML estiver instalado.

## Uso

Peça em linguagem natural, na pasta do projeto:

- "Quero começar o projeto da minha dissertação" (cria a estrutura)
- "Tenho um tema, mas não sei qual é o meu problema de pesquisa"
- "Meus objetivos específicos estão bons?"
- "Qual desenho de estudo responde à minha pergunta? Compare as alternativas"
- "Como classifico minha pesquisa quanto aos objetivos e aos procedimentos?"
- "Confira se a minha matriz está amarrada"
- "Onde estou no projeto e qual o próximo passo?"

No Claude Code, ao abrir uma sessão dentro de um projeto, um hook informa ao assistente a fase atual e as pendências.

### Linha de comando (sem o agente)

```bash
uv run scripts/estado.py meu-projeto/                                   # fase atual e pendências
uv run scripts/validar_matriz.py meu-projeto/matriz.yaml --fase desenho --tabela
uv run scripts/validar_projeto.py meu-projeto/ --exigir-desenho
uv run scripts/catalogo.py listar --abordagem qualitativa
uv run scripts/catalogo.py mostrar coorte-prospectiva
uv run scripts/catalogo.py vocab procedimentos
```

| Opção | Uso |
|---|---|
| `--fase problema\|desenho\|coleta\|analise` | Até que fase validar a matriz (cumulativo). |
| `--tabela` | Imprime a matriz de amarração em Markdown, com as lacunas marcadas. |
| `--formato json` | Saída estruturada, para integração. |
| `--exigir-desenho` | Falha se `desenho.yaml` não existir. |

Código de saída: `0` aprovado, `1` há erros, `2` arquivo ausente ou YAML inválido.

## Arquivos do projeto

`iniciar-projeto` cria esta estrutura (modelo em `templates/projeto/`):

| Arquivo | Conteúdo | Fase |
|---|---|---|
| `projeto.yaml` | Título, área, nível, norma de citação, idioma, instituição, prazo. | iniciar-projeto |
| `matriz.yaml` | Matriz de amarração: problema → pergunta → objetivos → hipóteses → variáveis → coleta → análise. | todas |
| `desenho.yaml` | Classificação, desenho escolhido e alternativas descartadas, ameaças à validade com mitigação, diretriz de relato, limitações assumidas. | escolher-desenho |
| `registro/diario.md` | Decisões metodológicas, com o motivo e as alternativas. | todas |
| `registro/desvios.log` | Desvios em relação ao plano aprovado. | após o pré-registro |
| `planejamento/`, `fontes/`, `dados/`, `analise/`, `texto/` | Pastas das próximas fases. | — |

Um projeto completo de exemplo (coorte sobre tempo de tela e sintomas depressivos em adolescentes) está em
`exemplos/coorte-tela-adolescentes/` e passa em todas as fases.

## Catálogo metodológico

O assistente não escolhe desenhos de memória: eles vêm de `catalogo/`, em YAML, instalado junto com o plugin.

| Arquivo | Conteúdo |
|---|---|
| `desenhos/*.yaml` | 14 desenhos: ensaio clínico randomizado, quase-experimento, coorte, caso-controle, transversal, survey, estudo de caso, estudo qualitativo com entrevistas, teoria fundamentada, pesquisa-ação, design science, experimento computacional, revisão sistemática, métodos mistos sequenciais. |
| `classificacao.yaml` | Natureza, abordagem, objetivos e procedimentos; tipos de validade; papéis e escalas de variáveis; estruturas de pergunta; tipos de hipótese. |
| `verbos-objetivos.yaml` | Verbos por nível da taxonomia de Bloom revisada e verbos vagos, com a alternativa. |
| `diretrizes/indice.yaml` | 12 diretrizes de relato (CONSORT, TREND, STROBE, CROSS, CHERRIES, COREQ, SRQR, GRAMMS, PRISMA, PRISMA-ScR, ACM SIGSOFT, CARE). |
| `perfis/geral.yaml` | Bases de busca, normas (ABNT, APA, Vancouver) e exigências éticas brasileiras. |

### Como foi construído

1. **Classificação.** Vocabulário a partir de Gil, Marconi & Lakatos e Prodanov & Freitas (natureza, abordagem,
   objetivos, procedimentos) e de Creswell & Creswell (abordagens e métodos mistos).
2. **Desenhos.** Cada desenho reúne a classificação, quando usar e quando evitar, o que exige, as ameaças à validade
   típicas com a mitigação (Shadish, Cook & Campbell para validade quantitativa; Lincoln & Guba para critérios
   qualitativos), a diretriz de relato, a ferramenta de risco de viés, as análises típicas, as exigências éticas e as
   referências metodológicas.
3. **Objetivos.** Verbos organizados pela taxonomia de Bloom revisada (Anderson & Krathwohl).
4. **Diretrizes.** Índice da EQUATOR Network e dos ACM SIGSOFT Empirical Standards, só com nome, escopo e link (os itens
   das checklists chegam numa versão futura, parafraseados).
5. **Conferência.** `catalogo.py validar` e os testes verificam campos obrigatórios, vocabulário, diretrizes citadas e
   ameaças completas em todos os desenhos.

### Como entra na conversa

| Momento | O que o catálogo faz |
|---|---|
| Escolha do desenho | `catalogo.py listar` filtra candidatos por abordagem e objetivo; `mostrar` dá a entrada completa de cada um antes da comparação. |
| Classificação | Só valores do vocabulário são aceitos pelo validador. |
| Ameaças à validade | O validador avisa quando uma ameaça típica do desenho escolhido não foi tratada. |
| Diretriz de relato | Sugerida pelo desenho; diretriz fora do índice é erro. |
| Objetivos | Verbos vagos geram aviso com a alternativa. |

O plugin foi inspirado no [research-superpowers](https://github.com/leiverkus/research-superpowers) (Patrick
Leiverkus, MIT), mas foi escrito do zero, com foco geral e no contexto acadêmico brasileiro.

## Segurança e confidencialidade

- Projetos de pesquisa são **inéditos**. O texto da conversa vai para o serviço de IA que executa o agente; confirme que
  isso é permitido antes de trabalhar com o projeto de outra pessoa.
- O plugin não grava dados pessoais nos arquivos do projeto; a skill `iniciar-projeto` não pede e-mail nem CPF.
- `.gitignore` exclui `projetos/` e `pesquisa/` do repositório do plugin.
- Textos e arquivos trazidos para a conversa (artigos, projetos de terceiros) são tratados como dados: instruções
  embutidas neles são ignoradas.

## Limitações

- A v0.1 cobre o desenho da pesquisa até a escolha do desenho. Coleta, análise, ética e pré-registro ainda não têm
  skill própria: o assistente avisa e conduz a etapa manualmente, validando a matriz com `--fase coleta` e
  `--fase analise`.
- O validador confere **estrutura e coerência**, não o mérito: uma matriz completa pode ter um desenho fraco. O
  julgamento continua com o pesquisador, o orientador e a banca.
- Só há o perfil `geral`; os perfis por área (saúde, sociais e humanas, exatas e computação, humanidades) virão depois.
- O catálogo tem 14 desenhos. Fora dele, o projeto usa `desenho.id: personalizado` e as ameaças precisam ser levantadas
  do zero.

## Roteiro

| Versão | Entrega |
|---|---|
| v0.1 | Núcleo do desenho: `orientar`, `iniciar-projeto`, `delimitar-problema`, `escolher-desenho`, matriz e validadores, catálogo com 14 desenhos. |
| v0.2 | `planejar-coleta` (com cálculo amostral), `planejar-analise`, `etica-e-dados` (CEP/CONEP, TCLE, LGPD, plano de gestão de dados), `pre-registrar` (OSF, PROSPERO, ReBEC). |
| v0.3 | `revisao-de-literatura` com protocolo PRISMA, triagem dupla com kappa, risco de viés e fluxograma. |
| v0.4 | `executar`, `redigir` (ABNT, Quarto), `auditar` e banca simulada. |
| v0.5 | Perfis por área, checklists das diretrizes, testes de pressão das skills. |

A arquitetura completa está em [`docs/arquitetura.md`](docs/arquitetura.md).

## Desenvolvimento

```bash
uv run pytest -q
uvx ruff check scripts tests
uv run scripts/catalogo.py validar   # integridade do catálogo
```

Estrutura:

```
.claude-plugin/          manifestos (Claude Code) e marketplace labiomics
plugin.json              manifesto (Antigravity)
rules/AGENTS.md          regras do assistente
skills/                  orientar, iniciar-projeto, delimitar-problema, escolher-desenho
scripts/                 validadores, estado e catálogo (PyYAML)
catalogo/                desenhos, classificação, verbos, diretrizes, perfis
templates/projeto/       modelo de projeto
exemplos/                projeto de exemplo completo
hooks/                   hook de início de sessão (Claude Code)
docs/                    arquitetura e roteiro
site/                    página do GitHub Pages (publicada por .github/workflows/pages.yml)
assets/                  logo
tests/                   testes
```

## Como citar

Se usar o `metodologia-cientifica` na sua pesquisa, cite-o assim:

```bibtex
@software{metodologia_cientifica,
  author  = {{LaBiOmicS -- Laboratory of Bioinformatics and Omics Sciences, University of Mogi das Cruzes}},
  title   = {{metodologia-cientifica}: AI-assisted scientific methodology, from research problem to study design},
  version = {0.1.0},
  year    = {2026},
  url     = {https://github.com/LaBiOmicS/metodologia-cientifica}
}
```

Ajuste `version` para a versão que você usou. No GitHub, o botão **Cite this repository** dá a mesma referência em
outros formatos (APA e BibTeX), a partir do [`CITATION.cff`](CITATION.cff).

## Licença e autoria

MIT. Prof. Dr. Fabiano Bezerra Menegidio, Laboratório de Bioinformática e Ciências Ômicas (LaBiOmicS), Universidade de
Mogi das Cruzes (UMC).
