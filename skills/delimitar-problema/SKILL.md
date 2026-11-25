---
name: delimitar-problema
description: >-
  Use this skill to turn a research topic into a research problem, a structured research question
  (PICO, PICOT, PECO, PEO, PCC, SPIDER), justification, general objective, specific objectives and
  hypotheses, written to the project's matriz de amarração (matriz.yaml): "tenho um tema", "não sei qual é
  meu problema de pesquisa", "me ajude com a pergunta de pesquisa", "escrever objetivos", "objetivos
  específicos", "formular hipóteses", "delimitar o tema", or right after iniciar-projeto. Works as a
  co-supervisor, one question at a time (FINER criteria, Bloom verbs, falsification criteria), and closes
  only when validar_matriz.py --fase problema reports no errors and the user approves.
---

# Delimitar o problema

Leva o usuário de um tema amplo até uma pergunta respondível, com objetivos
verificáveis e hipóteses (ou pressupostos) explícitos. O resultado fica nas
seções da fase `problema` de `matriz.yaml`.

- `{plugin_dir}` é o diretório do plugin (Claude Code: `${CLAUDE_PLUGIN_ROOT}`; Antigravity: a pasta do plugin instalado).
- **Executar os scripts.** Use `uv run` (`$PY`): cada script declara suas dependências (PEP 723). Sem `uv`, use `python3` (requer PyYAML).

```bash
PY="$(command -v uv >/dev/null && echo 'uv run --quiet' || echo python3)"
```

**Anuncie no início:** "Vamos delimitar o problema. Eu pergunto, você
responde; no fim, valido a matriz antes de seguir."

<GATE>
A fase só termina quando:
1. `validar_matriz.py matriz.yaml --fase problema` não aponta **erros**;
2. todos os **avisos** foram discutidos com o usuário (corrigidos ou aceitos
   com motivo registrado em `registro/diario.md`);
3. o usuário aprovou explicitamente a pergunta, os objetivos e as hipóteses.

Se o usuário quiser pular a fase, registre o motivo no diário e siga.
</GATE>

## Postura

Você é coorientador, não redator. Faça uma pergunta por mensagem, de
preferência com opções. Aponte problemas cedo (escopo grande demais, pergunta
que não pode ser respondida, objetivo que é etapa), mas a decisão é do
usuário. Não escreva o projeto por ele: proponha versões e peça escolha.

## Checklist

Crie uma tarefa (TodoWrite) para cada item e siga a ordem.

1. **Ler o contexto:** `projeto.yaml` (nível e área), `matriz.yaml` (pode já
   ter conteúdo), `registro/diario.md`.
2. **Do tema ao recorte** (funil de delimitação). Pergunte, um de cada vez:
   - Qual é o tema?
   - Qual aspecto do tema interessa?
   - Em que população ou objeto?
   - Onde e em que período?

   O recorte deve caber no prazo e no nível (um TCC não comporta o que cabe
   num doutorado).
3. **Formular o problema** como lacuna, em três partes: o que já se sabe, o
   que não se sabe ou é controverso, por que isso importa. Pergunte ao
   usuário em que ele se apoia para afirmar a lacuna. Se for só impressão,
   anote no diário que a lacuna precisa ser confirmada na revisão de
   literatura.
4. **Escolher a estrutura da pergunta** (tabela abaixo) e preencher os
   componentes com o usuário.
5. **Escrever a pergunta** em uma frase interrogativa, com os componentes
   visíveis. Teste-a com os critérios FINER (abaixo).
6. **Justificativa:** relevância científica, relevância social e viabilidade,
   uma ou duas frases cada.
7. **Objetivo geral:** um só, iniciado por verbo no infinitivo, que responda
   à pergunta.
8. **Objetivos específicos:** em geral 2 a 5. Cada um com verbo operacional
   (taxonomia de Bloom; veja `catalogo/verbos-objetivos.yaml`), e juntos
   devem cobrir o objetivo geral.
9. **Hipóteses ou pressupostos:** para cada objetivo que testa uma relação,
   defina o tipo (abaixo) e ligue-o ao objetivo pelo campo `hipoteses` do
   objetivo específico.
10. **Gravar e validar:**
    ```bash
    $PY "{plugin_dir}/scripts/validar_matriz.py" matriz.yaml --fase problema
    ```
    Corrija os erros com o usuário e discuta cada aviso.
11. **Apresentar para aprovação:** a pergunta, os objetivos e as hipóteses em
    texto corrido curto, e a tabela gerada por `--tabela` (nesta fase as
    colunas de variáveis, coleta e análise ainda aparecem como lacuna, o que é
    esperado).
12. **Registrar** no diário: data, decisão e as alternativas descartadas
    (ex.: "pergunta restringida a escolas públicas por viabilidade").
13. **Passar a vez:** invoque `escolher-desenho`.

## Estruturas de pergunta

| Estrutura | Quando usar | Componentes |
|---|---|---|
| PICO / PICOT | efeito de uma intervenção | População, Intervenção, Comparação, Desfecho (Tempo) |
| PECO | efeito de uma exposição não atribuída | População, Exposição, Comparação, Desfecho |
| PEO | associação ou experiência sem comparação explícita | População, Exposição, Desfecho |
| PCC | revisão de escopo | População, Conceito, Contexto |
| SPIDER | qualitativo ou misto | Amostra, Fenômeno de interesse, Desenho, Avaliação, Tipo de pesquisa |
| livre | nenhuma se aplica (ex. design science, pesquisa histórica) | registrar o motivo em `justificativa_estrutura` |

Na matriz, os componentes usam as chaves `P, I, C, O, T, E, Ct, S, PI, D, R`
(veja `catalogo/classificacao.yaml`).

## Critérios FINER (Hulley et al.)

- **F**actível: dá para fazer com o tempo, os recursos e o acesso disponíveis?
- **I**nteressante: para o pesquisador e para a área?
- **N**ovo: confirma, refuta ou estende algo?
- **É**tico: pode ser aprovado por um comitê de ética?
- **R**elevante: muda conhecimento, prática ou política?

Quando um critério falhar, diga qual falhou e por quê, e proponha um recorte
que o resolva.

## Tipos de hipótese

| Tipo | Quando | Exige |
|---|---|---|
| `confirmatoria` | relação prevista antes dos dados, a ser testada | `texto`, `h0`, `falsificacao` (que resultado a refuta) |
| `exploratoria` | relação investigada sem previsão firme | `texto`; o resultado gera hipótese, não confirma |
| `pressuposto` | pesquisa qualitativa ou interpretativa | `texto`: proposição que orienta o olhar, sem teste estatístico |

Pesquisa puramente descritiva (estimar uma prevalência, por exemplo) pode não
ter hipótese. Nesse caso, diga isso ao usuário e registre no diário.

## Sinais de alerta (pare e discuta)

- **Objetivo que é etapa:** "fazer uma revisão de literatura", "aplicar
  questionário". São etapas do método, não objetivos.
- **Objetivo que é impacto:** "contribuir para", "melhorar". Vai para a
  justificativa.
- **Pergunta de sim/não sem medida:** "X influencia Y?". Peça o quanto, em
  quem, comparado a quê.
- **Pergunta dupla:** duas perguntas numa frase; separe ou escolha uma.
- **Objetivos específicos que não cobrem o geral,** ou que vão além dele.
- **Hipótese não falseável:** "pode haver relação". Pergunte: que resultado
  faria você abandoná-la?
- **Escopo maior que o nível:** mais de 7 objetivos específicos, ou população
  inacessível no prazo.

## Formato na matriz

```yaml
problema: >
  O que se sabe…, o que falta…, por que importa…
pergunta:
  texto: "Em <P>, <E/I> está associado a <O> comparado a <C>?"
  estrutura: PECO
  componentes: {P: "...", E: "...", C: "...", O: "..."}
objetivo_geral: "Analisar ..."
objetivos_especificos:
  - {id: OE1, texto: "Estimar ...", verbo: estimar}
  - {id: OE2, texto: "Verificar ...", verbo: verificar, hipoteses: [H1]}
hipoteses:
  - id: H1
    tipo: confirmatoria
    texto: "..."
    h0: "..."
    falsificacao: "IC 95% do efeito inclui o nulo"
```

Um exemplo completo está em
`{plugin_dir}/exemplos/coorte-tela-adolescentes/matriz.yaml`.
