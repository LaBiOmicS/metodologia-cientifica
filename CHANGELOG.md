# Changelog

Todas as mudanças relevantes deste plugin. O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e as versões seguem o [SemVer](https://semver.org/lang/pt-BR/).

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
