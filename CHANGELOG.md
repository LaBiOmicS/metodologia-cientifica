# Changelog

Todas as mudanças relevantes deste plugin. O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e as versões seguem o [SemVer](https://semver.org/lang/pt-BR/).

## [0.2.3] — 2026-12-01

### Corrigido
- **Windows:** com o console em cp1252, 6 dos 8 scripts paravam com `UnicodeEncodeError` ao imprimir símbolos
  (→, ℹ, ⚠, ₁). A saída agora é sempre UTF-8, e um teste simula esse console.
- Hook de início de sessão: usa `python` quando não há `python3` (comum no Windows).

### Adicionado
- CI em Linux, Windows e macOS, com o hook de início de sessão.
- Teste de ponta a ponta no Antigravity com `agy -p --sandbox` e modelo Gemini (estudo transversal do zero até a
  ética), além dos dois estudos no Claude Code.
- Site: seção "Testes" (com link no menu), com os três estudos de ponta a ponta, o que foi conferido em cada sessão e
  onde o plugin roda. A pergunta "Como o plugin foi testado?" saiu do FAQ.
- README (PT, EN, ES) e `docs/arquitetura.md`: seção de testes reescrita a partir dos estudos de ponta a ponta.
- Teste que reprova se o número de testes citado nos READMEs divergir da contagem real.

## [0.2.2] — 2026-12-01

Correções da bateria completa de testes (Antigravity, site, segundo teste de ponta a ponta) e documentação dos testes.

### Corrigido
- `plugin.json` (Antigravity): `agy plugin validate --strict` reprovava o manifesto, que tinha 5 sugestões de prompt
  para um limite de 3. Ficaram as três de entrada: delimitar o problema, cálculo amostral e CEP/TCLE.
- `planejar-coleta`: a skill não trazia as opções de `proporcao`, `media` e `correlacao`, e o agente, no teste com o
  Antigravity, se recusou a adivinhá-las. Agora há uma tabela com as opções de cada tipo de cálculo.
- Site: a animação do fluxo parava na sexta etapa ("Plano"), porque a lista de tempos tinha só cinco valores.
- Site: em celulares estreitos (320 a 390 px) a tabela de desenhos não quebrava palavras longas e a página rolava para
  o lado, sobretudo em espanhol.
- `calc_amostra.py`: `--m 25` aparecia como "25,0 participantes por conglomerado" na frase e `--m 25.0` no comando.

### Adicionado
- `tests/test_manifestos.py`: versão igual em todos os manifestos, no máximo 3 sugestões de prompt no Antigravity,
  marketplace apontando para o próprio repositório, nome de cada skill igual ao da pasta.
- Teste que exige que toda opção de `calc_amostra.py` apareça na skill `planejar-coleta`.
- README (PT, EN, ES) e site: seção "Testes e validação", com o que foi testado, como, e o que ainda não foi.

## [0.2.1] — 2026-12-01

Correções encontradas no teste de ponta a ponta (sessões reais do Claude Code com o zip da release v0.2.0, do início
do projeto ao congelamento e a um desvio pedido pelo CEP).

### Corrigido
- `validar_projeto.py` reprovava o projeto recém-criado porque validava o `desenho.yaml` vazio do modelo. Agora o
  desenho só é validado quando preenchido ou com `--exigir-desenho`; antes disso sai uma informação
  (`DS-NAO-PREENCHIDO`).

### Adicionado
- `calc_amostra.py`: `--icc` e `--m` calculam o efeito de desenho a partir da correlação intraclasse e do tamanho
  médio do conglomerado; `--r2` ajusta `duas-medias` pela covariável de linha de base (ANCOVA). O validador
  reconfere esses parâmetros.

## [0.2.0] — 2026-12-01

Planejamento completo: do desenho ao plano congelado, com amostra, análise, ética e pré-registro.

### Adicionado
- **Skills:**
  - `planejar-coleta`: população, elegibilidade, técnica de amostragem, tamanho da amostra (cálculo ou saturação),
    instrumentos com evidência de validade e procedimentos de aplicação;
  - `planejar-analise`: uma análise por objetivo e hipótese, plano estatístico (alfa, multiplicidade, dados faltantes,
    sensibilidade, tamanho de efeito, pressupostos) ou qualitativo (método, codificação, critérios de rigor,
    reflexividade) e ponto de integração nos métodos mistos;
  - `etica-e-dados`: CEP, CEUA ou dispensa com base legal, risco, TCLE e TALE, grupos vulneráveis, LGPD, plano de
    gestão de dados e registro de ensaio clínico;
  - `pre-registrar`: congelamento do plano aprovado, rascunho de pré-registro e conferência dos desvios.
- `calc_amostra.py` (só biblioteca padrão): estimar proporção ou média (com correção para população finita), comparar
  duas proporções (p2, RR ou OR; Fleiss), duas médias (diferença e DP ou d; correção de Guenther) e correlação (z de
  Fisher); perdas, efeito de desenho, grupos desiguais, teste unilateral; frase pronta em português e comando que
  reproduz o cálculo; saída em texto, JSON ou bloco YAML para a matriz.
- `validar_matriz.py`:
  - fase `coleta`: seção `amostra` (população, inclusão, exclusão, amostragem, método e tamanho), **recálculo do `n`**
    a partir dos parâmetros gravados, perdas, efeito de desenho em conglomerados, critério de saturação, coerência
    com a abordagem, procedimento de cada instrumento;
  - fase `analise`: `plano_analise` (alfa, multiplicidade, dados faltantes, sensibilidade), tamanho de efeito nas
    análises confirmatórias, hipótese confirmatória sem poder, `plano_qualitativo` (método, codificação, critérios
    de Lincoln e Guba, reflexividade) e `integracao` nos métodos mistos.
- `validar_etica.py`: comitê compatível com o que o projeto envolve, dispensa só com base da Res. 510/2016, previsão de
  submissão e prazo até a coleta, risco nunca nulo, TALE para menores, elementos da Res. 466/2012 no texto do TCLE,
  base legal e pseudonimização (LGPD), repositório, licença e guarda de 5 anos, registro de ensaio clínico.
- `congelar.py`: congela a matriz com hash SHA-256 por seção e quem aprovou; `--verificar` aponta cada item alterado
  (H1, V3, `amostra.tamanho`…) que não tem linha em `registro/desvios.log` e detecta a cópia congelada editada;
  `--registrar` grava o identificador público; `--emenda` refaz o congelamento guardando o anterior.
- `exportar_preregistro.py`: rascunho em Markdown para OSF, AsPredicted, PROSPERO e ReBEC a partir dos arquivos do
  projeto, com aviso quando o modelo não combina com o desenho.
- `estado.py` acompanha as sete fases; depois do pré-registro aponta `executar` (v0.4).
- **Catálogo:** técnicas de amostragem, métodos de tamanho de amostra, de multiplicidade e de dados faltantes, métodos
  de análise qualitativa e critérios de rigor (`classificacao.yaml`); regras brasileiras de ética parafraseadas
  (`etica/brasil.yaml`); modelos de pré-registro (`pre-registro/`). `catalogo.py validar` confere tudo isso.
- **Modelos:** seções novas na `matriz.yaml`, `planejamento/etica/etica.yaml`, TCLE, TALE e plano de gestão de dados
  (`templates/documentos/`).
- O exemplo `coorte-tela-adolescentes` agora vai até o plano congelado: amostra calculada, plano de análise, plano
  ético com TCLE, TALE e PGD, congelamento e rascunho OSF.
- Regras 12 a 14 em `rules/AGENTS.md` (números por script, ética não é parecer, congelar só com aprovação).
- 114 testes (eram 48); CI roda `validar_etica.py`, `congelar.py --verificar` e o cálculo amostral.

### Alterado
- `escolher-desenho` passa a vez para `planejar-coleta`; `orientar` mostra as sete fases.
- Projetos da v0.1 precisam completar as seções `amostra`, `plano_analise` ou `plano_qualitativo` para passar nas
  fases `coleta` e `analise`, que ficaram mais exigentes.

## [0.1.0] — 2026-11-25

Primeira versão: o núcleo do desenho de pesquisa, do tema ao desenho do estudo.

### Adicionado
- **Skills:**
  - `orientar`: fase atual do projeto, pendências e próxima skill;
  - `iniciar-projeto`: estrutura do projeto e `projeto.yaml` em seis perguntas;
  - `delimitar-problema`: tema → problema → pergunta estruturada (PICO, PICOT, PECO, PEO, PCC, SPIDER) → justificativa
    → objetivos (verbos da taxonomia de Bloom) → hipóteses (confirmatória, exploratória ou pressuposto), com os
    critérios FINER;
  - `escolher-desenho`: classificação da pesquisa, comparação de 2 ou 3 desenhos do catálogo, variáveis
    operacionalizadas, ameaças à validade com mitigação, diretriz de relato e ferramenta de risco de viés.
- **Matriz de amarração** (`matriz.yaml`): problema, pergunta, objetivos, hipóteses, variáveis, coleta e análise, com
  cada vínculo declarado num só lugar.
- `validar_matriz.py`: validação cumulativa por fase (`problema`, `desenho`, `coleta`, `analise`):
  - ids, formatos e referências quebradas;
  - pergunta estruturada sem componentes, verbos vagos ("conhecer", "contribuir"), objetivo igual ao geral;
  - hipótese confirmatória sem critério de falsificação, sem variável dependente ou independente, ou sem análise;
  - variável sem definição operacional ou sem instrumento; objetivo sem variável ou sem análise;
  - coerência com a abordagem (hipótese confirmatória em pesquisa qualitativa, pesquisa quantitativa sem hipótese);
  - `--tabela`: a matriz em Markdown, com as lacunas marcadas.
- `validar_projeto.py`: `projeto.yaml` e `desenho.yaml` contra o catálogo, incluindo as ameaças típicas do desenho que
  não foram tratadas.
- `estado.py`: fase atual e pendências; hook de início de sessão no Claude Code, silencioso fora de um projeto.
- `catalogo.py`: `listar`, `mostrar`, `vocab` e `validar` (integridade do catálogo).
- **Catálogo:**
  - 14 desenhos: ensaio clínico randomizado, quase-experimento, coorte, caso-controle, transversal, survey, estudo
    de caso, estudo qualitativo com entrevistas, teoria fundamentada, pesquisa-ação, design science, experimento
    computacional, revisão sistemática e métodos mistos sequenciais. Cada um com classificação, quando usar e
    evitar, exigências, ameaças à validade com mitigação, diretriz de relato, ferramenta de risco de viés, análises
    típicas, exigências éticas e referências;
  - vocabulário de classificação (natureza, abordagem, objetivos, procedimentos), tipos de validade, papéis e escalas
    de variáveis, estruturas de pergunta e tipos de hipótese;
  - verbos para objetivos (Bloom) e verbos vagos;
  - índice de 12 diretrizes de relato (EQUATOR e ACM SIGSOFT);
  - perfil `geral`, com bases de busca, normas e exigências éticas brasileiras.
- Projeto de exemplo completo (`exemplos/coorte-tela-adolescentes/`), que passa em todas as fases.
- Página do GitHub Pages (`site/`, workflow `pages.yml`) no modelo dos outros plugins LaBiOmicS: PT, EN e ES, guia passo
  a passo por sistema operacional e por IA (Claude Code ou Antigravity), terminal e fluxo animados, prompts prontos e
  perguntas frequentes. Logo em `assets/`.
- README em português (`README.md`, língua principal), com versões em inglês (`README.en.md`) e espanhol
  (`README.es.md`).
- Regras (`rules/AGENTS.md`), `install.sh` (marketplace `labiomics`), `CITATION.cff`, CI e 48 testes.
