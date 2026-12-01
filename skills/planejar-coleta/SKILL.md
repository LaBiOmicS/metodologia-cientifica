---
name: planejar-coleta
description: >-
  Use this skill to plan who will be studied and how data will be collected: target and accessible
  population, inclusion and exclusion criteria, sampling technique (random, stratified, cluster,
  convenience, purposive, snowball, theoretical), sample size by script-checked calculation
  (calc_amostra.py: proportion, mean, two proportions with RR/OR, two means, correlation; losses and design
  effect) or by saturation / information power, instruments with validity and reliability evidence, and
  application procedures: "quantos participantes preciso?", "cálculo amostral", "tamanho da amostra",
  "poder estatístico", "critérios de inclusão e exclusão", "amostragem", "saturação", "qual instrumento
  usar?", "questionário validado", or right after escolher-desenho. Writes the amostra and coleta sections
  of matriz.yaml and closes only when validar_matriz.py --fase coleta reports no errors and the user
  approves.
---

# Planejar a coleta

Define **quem** será estudado, **quantos** e **com quê**. Produz as seções
`amostra` e `coleta` de `matriz.yaml` e, se o usuário quiser, o texto
`planejamento/coleta.md` para o capítulo de método.

- `{plugin_dir}` é o diretório do plugin (Claude Code: `${CLAUDE_PLUGIN_ROOT}`; Antigravity: a pasta do plugin instalado).
- **Executar os scripts.** Use `uv run` (`$PY`): cada script declara suas dependências (PEP 723). Sem `uv`, use `python3` (requer PyYAML).

```bash
PY="$(command -v uv >/dev/null && echo 'uv run --quiet' || echo python3)"
```

**Anuncie no início:** "Vamos planejar a coleta: população, critérios,
amostragem, tamanho da amostra e instrumentos. O cálculo amostral é feito
por script e reconferido pelo validador."

<GATE>
A fase só termina quando:
1. `validar_matriz.py matriz.yaml --fase coleta` não aponta erros;
2. os avisos foram discutidos (corrigidos ou aceitos com motivo no diário);
3. o usuário aprovou a amostra e os instrumentos.

Pré-requisito: `validar_matriz.py --fase desenho` sem erros e `desenho.yaml`
aprovado. Se não, volte para `escolher-desenho`.
</GATE>

## Checklist

1. **Ler** `projeto.yaml`, `desenho.yaml`, `matriz.yaml` e o diário. Confirme
   o pré-requisito com `validar_matriz.py matriz.yaml --fase desenho`. Leia
   no catálogo o que o desenho exige (`catalogo.py mostrar <id>`).
2. **População.** Separe população-alvo (a quem a conclusão se refere) e
   população acessível (onde, quando, quem de fato pode ser alcançado).
3. **Elegibilidade.** Critérios de inclusão que definem a população; critérios
   de exclusão para quem, embora elegível, não pode participar ou distorceria
   a medida. Exclusão não é o contrário da inclusão ("ter menos de 18 anos"
   não é exclusão de quem incluiu "18 anos ou mais").
4. **Amostragem.** Proponha a técnica coerente com o desenho e a abordagem
   (`catalogo.py vocab tipos_amostragem`) e descreva o procedimento prático
   (lista usada, sorteio, estratos, recrutamento).
5. **Tamanho da amostra.** Escolha o método (`catalogo.py vocab
   metodos_tamanho_amostra`):
   - **Cálculo** (quantitativa): pergunte o desfecho primário, o efeito
     mínimo de interesse **com fonte** (estudo prévio, piloto, relevância
     clínica), alfa, poder, perdas esperadas e, se houver conglomerados, o
     efeito de desenho. Rode e mostre a frase pronta:
     ```bash
     $PY "{plugin_dir}/scripts/calc_amostra.py" duas-proporcoes --p1 0.08 --rr 1.8 --perdas 0.2 --deff 1.5
     $PY "{plugin_dir}/scripts/calc_amostra.py" <tipo> ... --formato yaml   # bloco para a matriz
     ```
     Opções por tipo (proporções, margens e perdas em fração, 0.05 = 5%):

     | Tipo | Opções obrigatórias |
     |---|---|
     | `proporcao` (estimar com margem de erro) | `--p` (0.5 se desconhecida) `--margem` |
     | `media` (estimar com margem de erro) | `--dp` `--margem` (na unidade da variável) |
     | `duas-proporcoes` | `--p1` e um de `--p2`, `--rr`, `--or` |
     | `duas-medias` | `--d` (Cohen), ou `--diferenca` e `--dp` |
     | `correlacao` | `--r` |

     Comuns: `--alfa` (0.05), `--poder` (0.8), `--unilateral`, `--perdas`,
     `--deff`. Só em `proporcao` e `media`: `--populacao` (correção para
     população finita). Só nos de dois grupos: `--razao` (tamanho do grupo 2
     ÷ grupo 1). Conglomerados (escolas, unidades de saúde): `--icc` e
     `--m` (tamanho médio do conglomerado) calculam o efeito de desenho; sem
     ICC com fonte, mostre cenários e registre que será estimado antes do
     pré-registro. Ajuste pela linha de base em duas médias (ANCOVA): `--r2`.
     Para testes fora desses (ANOVA, regressão múltipla, sobrevida, modelos
     multinível com R² por nível), use G*Power, PowerUp! ou equivalente e
     grave `calculo: {tipo: externo, software, descricao}`.
   - **Saturação** (qualitativa): critério definido a priori (ex.: "duas
     entrevistas seguidas sem códigos novos, a partir da 10ª") ou poder de
     informação (Malterud), com número estimado para o cronograma.
   - **Censo**, **viabilidade** ou **corpus**: justificativa obrigatória. Em
     viabilidade com hipótese confirmatória, calcule o efeito mínimo
     detectável com o n disponível e mostre ao usuário.
6. **Instrumentos.** Para cada técnica de coleta (`C1`, `C2`…): instrumento
   nomeado, evidência de validade e confiabilidade para a população (versão
   brasileira, adaptação transcultural, alfa/ômega, CCI) e procedimento de
   aplicação (quem aplica, quando, onde, como, treinamento, pré-teste). Ligue
   cada variável ao seu instrumento pelo campo `coleta` da variável. Não
   invente evidências de validade: se o usuário não souber, registre como
   pendência a buscar na literatura.
7. **Gravar e validar:**
   ```bash
   $PY "{plugin_dir}/scripts/validar_matriz.py" matriz.yaml --fase coleta --tabela
   ```
   O validador **recalcula** o tamanho com os parâmetros gravados: se `n` for
   menor que o calculado, é erro.
8. **Apresentar para aprovação:** população, critérios, amostragem, a frase do
   cálculo amostral e a tabela da matriz até a coluna "Coleta".
9. **Texto (opcional).** Se o usuário pedir, redija `planejamento/coleta.md`
   com as subseções "População e amostra", "Critérios de elegibilidade",
   "Cálculo amostral" e "Instrumentos e procedimentos", na norma do projeto.
10. **Registrar no diário:** parâmetros do cálculo e de onde vieram.
11. **Próximo passo:** `planejar-analise`.

## Esquema (matriz.yaml)

```yaml
amostra:
  populacao: ""
  elegibilidade: {inclusao: [], exclusao: []}
  amostragem: {tipo: "", descricao: ""}
  tamanho:
    metodo: calculo          # calculo | saturacao | censo | viabilidade | corpus
    n: 0
    calculo: {tipo: duas-proporcoes, p1: 0.08, rr: 1.8, alfa: 0.05, poder: 0.8, perdas: 0.2, deff: 1.5}
    comando: "calc_amostra.py ..."
    criterio_saturacao: ""   # só em saturação
    justificativa: ""        # de onde vieram os parâmetros
  recrutamento: ""
coleta:
  - {id: C1, tecnica: questionario, instrumento: "", evidencia_validade: "", procedimento: ""}
```

## Sinais de alerta

- Efeito esperado "chutado" ou escolhido para caber no n disponível.
- Fórmula de estimar proporção usada para comparar grupos.
- Amostra por conglomerados sem efeito de desenho; seguimento sem perdas.
- "Amostra por conveniência" sem dizer o que isso limita.
- Instrumento traduzido pelo próprio pesquisador tratado como validado.
- Saturação declarada sem critério ou decidida depois da coleta.
