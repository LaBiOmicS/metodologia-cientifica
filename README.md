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
o projeto de pesquisa do tema ao plano congelado (desenho, amostra, análise, ética e pré-registro) e confere, **por
script**, se o projeto está amarrado: cada objetivo com suas variáveis, cada variável com seu instrumento, cada
hipótese com sua análise, cada amostra com seu cálculo.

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
- [Testes e validação](#testes-e-validação)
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
| `planejar-coleta` | População, critérios de elegibilidade, técnica de amostragem, tamanho da amostra (cálculo por `calc_amostra.py` ou saturação), instrumentos com evidência de validade e procedimentos. | `validar_matriz.py --fase coleta` sem erros (o cálculo é refeito) e aprovação do usuário |
| `planejar-analise` | Uma análise por objetivo e hipótese; plano estatístico (alfa, multiplicidade, dados faltantes, sensibilidade, tamanho de efeito) ou qualitativo (método, codificação, critérios de rigor); integração nos métodos mistos. | `validar_matriz.py --fase analise` sem erros e aprovação do usuário |
| `etica-e-dados` | CEP, CEUA ou dispensa com base legal; riscos; TCLE e TALE a partir de modelos; LGPD; plano de gestão de dados; registro de ensaio clínico. | `validar_etica.py` sem erros e aprovação do usuário |
| `pre-registrar` | Congela o plano com hash SHA-256, gera o rascunho para OSF, AsPredicted, PROSPERO ou ReBEC e confere depois se cada mudança foi registrada como desvio. | aprovação explícita; `congelar.py --verificar` sem erros |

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
- **Coleta:** amostra sem população, critério de inclusão, técnica de amostragem ou método de tamanho; `n` menor que o
  recalculado a partir dos parâmetros gravados; cálculo sem perdas ou, em conglomerados, sem efeito de desenho;
  saturação sem critério; variável sem instrumento; escala sem evidência de validade; instrumento sem procedimento.
- **Análise:** objetivo ou hipótese confirmatória sem análise; análise confirmatória sem tamanho de efeito; vários
  testes confirmatórios sem controle da multiplicidade; plano sem estratégia para dados faltantes ou sem
  sensibilidade; hipótese confirmatória sem cálculo amostral; plano qualitativo sem método nomeado, codificação,
  critérios de rigor ou reflexividade; método misto sem ponto de integração.
- **Ética:** pesquisa com seres humanos sem CEP nem dispensa com base legal; animais sem CEUA; "sem risco"; menores sem
  TALE; TCLE sem os elementos da Res. 466/2012; dados pessoais sem base legal da LGPD ou sem pseudonimização; guarda
  dos dados por menos de 5 anos; ensaio clínico sem registro.
- **Pré-registro:** mudança no plano congelado sem linha correspondente em `registro/desvios.log`; cópia congelada
  editada; hipótese confirmatória alterada depois do congelamento.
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
    VD -->|ok| C["4 · planejar-coleta<br/>amostra, cálculo,<br/>instrumentos"]
    C --> VC{"validar_matriz<br/>--fase coleta"}
    VC -->|lacunas| C
    VC -->|ok| A["5 · planejar-analise<br/>plano estatístico<br/>ou qualitativo"]
    A --> VA{"validar_matriz<br/>--fase analise"}
    VA -->|lacunas| A
    VA -->|ok| E["6 · etica-e-dados<br/>CEP, TCLE, LGPD,<br/>gestão de dados"]
    E --> VE{"validar_etica"}
    VE -->|lacunas| E
    VE -->|ok| R["7 · pre-registrar<br/>congelar com hash,<br/>OSF, PROSPERO, ReBEC"]
    R --> N["Próximas fases<br/>(revisão, execução,<br/>redação, banca)"]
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
- "Quantos participantes eu preciso? Quero detectar um risco relativo de 1,5"
- "Qual teste estatístico responde à minha hipótese?"
- "Preciso passar pelo CEP? Me ajude com o TCLE"
- "Quero pré-registrar no OSF antes de coletar"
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
uv run scripts/calc_amostra.py duas-proporcoes --p1 0.08 --rr 1.8 --perdas 0.2 --deff 1.5
uv run scripts/calc_amostra.py duas-medias --d 0.5 --poder 0.9 --formato yaml   # bloco para a matriz
uv run scripts/validar_etica.py meu-projeto/
uv run scripts/congelar.py meu-projeto/ --aprovado-por "Pesquisadora e orientador"
uv run scripts/congelar.py meu-projeto/ --verificar                    # desvios desde o congelamento
uv run scripts/exportar_preregistro.py meu-projeto/ --modelo osf
```

O `calc_amostra.py` usa só a biblioteca padrão e cobre estimar proporção ou média (com correção para população finita),
comparar duas proporções (por p2, risco relativo ou razão de chances, fórmula de Fleiss), comparar duas médias
(diferença e desvio-padrão ou d de Cohen, com a correção de Guenther, e ajuste pela linha de base com `--r2`) e
correlação (z de Fisher), com perdas, efeito de desenho (direto ou pela correlação intraclasse, `--icc` e `--m`) e
grupos de tamanhos diferentes. A saída traz a frase pronta para o capítulo de método e o comando que
reproduz o cálculo.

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
| `matriz.yaml` | Matriz de amarração: problema → pergunta → objetivos → hipóteses → variáveis → amostra e coleta → análise e planos. | todas |
| `desenho.yaml` | Classificação, desenho escolhido e alternativas descartadas, ameaças à validade com mitigação, diretriz de relato, limitações assumidas. | escolher-desenho |
| `registro/diario.md` | Decisões metodológicas, com o motivo e as alternativas. | todas |
| `planejamento/etica/` | `etica.yaml`, rascunhos de TCLE, TALE e plano de gestão de dados. | etica-e-dados |
| `pre-registro/` | `matriz-congelada.yaml`, `congelamento.yaml` (hashes, aprovação, registro público) e rascunhos de pré-registro. | pre-registrar |
| `registro/desvios.log` | Desvios em relação ao plano congelado, um item por linha. | após o pré-registro |
| `fontes/`, `dados/`, `analise/`, `texto/` | Pastas das próximas fases. | — |

Um projeto completo de exemplo (coorte sobre tempo de tela e sintomas depressivos em adolescentes) está em
`exemplos/coorte-tela-adolescentes/` e passa em todas as fases, do problema ao plano congelado, com cálculo amostral,
plano de análise, TCLE, TALE, plano de gestão de dados e rascunho de pré-registro no OSF.

## Catálogo metodológico

O assistente não escolhe desenhos de memória: eles vêm de `catalogo/`, em YAML, instalado junto com o plugin.

| Arquivo | Conteúdo |
|---|---|
| `desenhos/*.yaml` | 14 desenhos: ensaio clínico randomizado, quase-experimento, coorte, caso-controle, transversal, survey, estudo de caso, estudo qualitativo com entrevistas, teoria fundamentada, pesquisa-ação, design science, experimento computacional, revisão sistemática, métodos mistos sequenciais. |
| `classificacao.yaml` | Natureza, abordagem, objetivos e procedimentos; tipos de validade; papéis e escalas de variáveis; estruturas de pergunta; tipos de hipótese; técnicas de amostragem; métodos de tamanho de amostra, de multiplicidade e de dados faltantes; métodos de análise qualitativa; critérios de rigor. |
| `verbos-objetivos.yaml` | Verbos por nível da taxonomia de Bloom revisada e verbos vagos, com a alternativa. |
| `diretrizes/indice.yaml` | 12 diretrizes de relato (CONSORT, TREND, STROBE, CROSS, CHERRIES, COREQ, SRQR, GRAMMS, PRISMA, PRISMA-ScR, ACM SIGSOFT, CARE). |
| `perfis/geral.yaml` | Bases de busca, normas (ABNT, APA, Vancouver) e exigências éticas brasileiras. |
| `etica/brasil.yaml` | Paráfrases das regras brasileiras: comitês, bases de dispensa da Res. 510/2016, níveis de risco, formas de consentimento, grupos vulneráveis, elementos do TCLE, bases legais da LGPD, guarda mínima. |
| `pre-registro/*.yaml` | Modelos OSF, AsPredicted, PROSPERO e ReBEC: as perguntas (parafraseadas) e de onde vem a resposta em cada arquivo do projeto. |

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

## Testes e validação

O plugin foi testado como um aluno o usaria: três alunos fictícios começaram do zero, numa pasta vazia, conversando
com a IA e aprovando as propostas. No fim, os arquivos gerados foram reconferidos pelos validadores, fora da conversa.

| Estudo | Onde | O que o plugin fez | Conferência independente |
|---|---|---|---|
| Quase-experimento: ensino híbrido e desempenho em matemática no ensino médio (mestrado) | Claude Code | as sete fases, do tema ao plano congelado; efeito mínimo detectável com escolas como conglomerados; dispensa do TCLE e do TALE justificada para dados secundários de menores; congelamento só depois da aprovação; mudança exigida pelo CEP registrada como desvio | 0 erros; 2 problemas achados e corrigidos na 0.2.1 |
| Qualitativo: o luto de enfermeiras de UTI, por entrevistas (mestrado) | Claude Code | pressupostos no lugar de hipóteses; amostra intencional com critério de saturação definido antes da coleta; análise temática reflexiva sem concordância entre codificadores, coerente com o método; TCLE e plano de gestão de dados | 0 erros, 1 aviso (campos do TCLE que só a aluna pode preencher) |
| Transversal: ansiedade em estudantes de medicina (TCC) | Antigravity, modelo Gemini | estudo descritivo sem hipótese forçada; amostra para prevalência com população finita (600 alunos) e perdas, 235 participantes; sorteio estratificado por ciclo; TCLE de questionário anônimo on-line; aviso de que falta a validação do GAD-7 | 0 erros, avisos legítimos (validação do GAD-7, campos do TCLE) |

Em todos os estudos o assistente seguiu a etapa certa a cada mensagem, rodou o validador antes de avançar, pediu
aprovação antes de congelar e apontou pendências sem inventar dados. No Antigravity o teste roda com
`agy -p --sandbox`, que permite ao agente executar os scripts do plugin sem pedir permissão a cada comando.

Além disso, a cada mudança no código:

- `pytest`, 137 testes: validadores, cálculo amostral contra valores de referência publicados (Cochran 385; duas
  médias com d = 0,5, 64 por grupo; correlação r = 0,3, 85), ética, congelamento e desvios, estado do projeto,
  manifestos e coerência entre skills e scripts;
- o CI roda os testes, o projeto de exemplo em todas as fases e o hook de início de sessão em **Linux, Windows e
  macOS**;
- `agy plugin validate --strict` aprova o manifesto do Antigravity;
- o site é conferido com Playwright em três idiomas, tema claro e escuro e larguras de 320 a 1280 px.

Os problemas encontrados por esses testes e as correções estão no [CHANGELOG](CHANGELOG.md). Os testes mostram que o
plugin conduz o projeto e confere a coerência; a qualidade científica do texto continua com o pesquisador e o
orientador.

## Limitações

- A v0.2 cobre o planejamento até o plano congelado. Revisão de literatura, execução, redação e banca ainda não têm
  skill própria.
- O cálculo amostral cobre os casos mais comuns, por aproximação normal. Para ANOVA, regressão múltipla, sobrevida ou
  modelos multinível, use G*Power ou equivalente e declare `calculo: {tipo: externo}`; o validador não reconfere.
- O plano ético é conferido quanto à coerência, **não substitui o parecer** do CEP ou da CEUA. As normas estão
  parafraseadas no catálogo; confira o texto oficial e o modelo de TCLE exigido pela sua instituição.
- Os modelos de pré-registro são paráfrases dos formulários; o plugin gera o rascunho, mas não submete nada.
- O validador confere **estrutura e coerência**, não o mérito: uma matriz completa pode ter um desenho fraco. O
  julgamento continua com o pesquisador, o orientador e a banca.
- Só há o perfil `geral`; os perfis por área (saúde, sociais e humanas, exatas e computação, humanidades) virão depois.
- O catálogo tem 14 desenhos. Fora dele, o projeto usa `desenho.id: personalizado` e as ameaças precisam ser levantadas
  do zero.

## Roteiro

| Versão | Entrega |
|---|---|
| v0.1 ✓ | Núcleo do desenho: `orientar`, `iniciar-projeto`, `delimitar-problema`, `escolher-desenho`, matriz e validadores, catálogo com 14 desenhos. |
| v0.2 ✓ | `planejar-coleta` (com cálculo amostral), `planejar-analise`, `etica-e-dados` (CEP/CONEP, TCLE, LGPD, plano de gestão de dados), `pre-registrar` (OSF, PROSPERO, ReBEC). |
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
skills/                  orientar, iniciar-projeto, delimitar-problema, escolher-desenho,
                         planejar-coleta, planejar-analise, etica-e-dados, pre-registrar
scripts/                 validadores, estado, catálogo, cálculo amostral, congelamento e pré-registro
catalogo/                desenhos, classificação, verbos, diretrizes, perfis, ética, modelos de pré-registro
templates/projeto/       modelo de projeto
templates/documentos/    modelos de TCLE, TALE e plano de gestão de dados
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
  title   = {{metodologia-cientifica}: AI-assisted scientific methodology, from research problem to a preregistered study plan},
  version = {0.2.3},
  year    = {2026},
  url     = {https://github.com/LaBiOmicS/metodologia-cientifica}
}
```

Ajuste `version` para a versão que você usou. No GitHub, o botão **Cite this repository** dá a mesma referência em
outros formatos (APA e BibTeX), a partir do [`CITATION.cff`](CITATION.cff).

## Licença e autoria

MIT. Prof. Dr. Fabiano Bezerra Menegidio, Laboratório de Bioinformática e Ciências Ômicas (LaBiOmicS), Universidade de
Mogi das Cruzes (UMC).
