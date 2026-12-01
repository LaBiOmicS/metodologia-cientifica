# Pré-registro — OSF Preregistration

> Rascunho gerado por metodologia-cientifica a partir de matriz.yaml, desenho.yaml e etica.yaml.
> As perguntas são paráfrases do formulário: confira o oficial em https://osf.io/registries.
> Idioma do formulário: en. Itens [PREENCHER] precisam ser completados por você.

## Informações do estudo

### Título

Tempo de tela e sintomas depressivos em adolescentes escolares

### Descrição breve (problema e pergunta)

O tempo de tela recreativo de adolescentes aumentou após 2020, e estudos transversais associam tela a sintomas depressivos, mas há poucas evidências longitudinais em adolescentes brasileiros e não está claro se a associação é explicada por sono e atividade física.

Pergunta: Em adolescentes de 12 a 15 anos de escolas públicas, o tempo de tela recreativo elevado (≥ 4 h/dia) está associado a maior incidência de sintomas depressivos clinicamente relevantes em 12 meses, comparado ao tempo de tela < 2 h/dia?

### Hipóteses (direção e critério de falsificação)

- H1: Adolescentes com tempo de tela ≥ 4 h/dia têm maior risco de sintomas depressivos em 12 meses do que os com < 2 h/dia. H0: O risco relativo ajustado é igual a 1. Critério de falsificação: IC 95% do risco relativo ajustado inclui 1 ou fica inteiramente abaixo de 1.

## Desenho

### Tipo de estudo

Estudo de coorte (prospectivo ou retrospectivo). A pergunta é sobre risco ao longo do tempo e a exposição não pode ser atribuída; a coorte estabelece a temporalidade entre tela e sintomas.

### Cegamento

[PREENCHER]

### Desenho do estudo (fatores, grupos, ondas)

Natureza aplicada; abordagem quantitativa; objetivos explicativa; procedimentos observacional, levantamento.

### Randomização

[PREENCHER]

## Amostragem

### Os dados já existem? Algum deles já foi acessado?

[PREENCHER]

### Procedimentos de coleta (população, recrutamento, elegibilidade)

População: Adolescentes de 12 a 15 anos matriculados no 7º, 8º e 9º anos das escolas públicas estaduais de um município de médio porte, no ano letivo de 2027.

Inclusão:
- Idade entre 12 e 15 anos na linha de base
- Matrícula numa das escolas sorteadas
- TALE assinado pelo adolescente e TCLE assinado pelo responsável

Exclusão:
- PHQ-A ≥ 10 na linha de base (casos prevalentes)
- Deficiência que impeça responder ao questionário autoaplicado

Amostragem: conglomerados. Sorteio de 12 escolas com probabilidade proporcional ao número de matrículas; todos os alunos elegíveis das turmas sorteadas são convidados.

Recrutamento: Convite em sala após autorização da secretaria de educação e da direção de cada escola.

### Tamanho da amostra

n = 1426

### Justificativa do tamanho (cálculo de poder ou outra)

Incidência de 8% em 12 meses no grupo < 2 h/dia (estimada de coortes prévias) e risco relativo mínimo de interesse de 1,8; efeito de desenho de 1,5 pela amostragem por escolas e 20% de perdas.

Reproduzível com: `calc_amostra.py duas-proporcoes --p1 0.08 --rr 1.8 --alfa 0.05 --poder 0.8 --perdas 0.2 --deff 1.5`

### Regra de parada da coleta

[PREENCHER]

## Variáveis

### Variáveis manipuladas ou exposições

- **Tempo de tela recreativo** (V1, ordinal): Autorrelato em horas/dia (dia de semana e fim de semana ponderados 5:2), categorizado em <2 h, 2–<4 h, ≥4 h. Instrumento: Questionário estruturado autoaplicado (tela, sono, sexo, ABEP).

### Variáveis medidas (desfechos e covariáveis) e instrumentos

- **Sintomas depressivos clinicamente relevantes** (V2, nominal): Escore PHQ-A ≥ 10 aos 12 meses, entre os sem sintomas na linha de base. Instrumento: PHQ-A (Patient Health Questionnaire for Adolescents).
- **Duração do sono** (V3, razao): Horas/noite autorrelatadas aos 6 meses (horário de dormir e acordar). Instrumento: Questionário estruturado autoaplicado (tela, sono, sexo, ABEP).
- **Sexo** (V4, nominal): Autorrelato (feminino/masculino). Instrumento: Questionário estruturado autoaplicado (tela, sono, sexo, ABEP).
- **Nível socioeconômico** (V5, ordinal): Critério de Classificação Econômica Brasil (ABEP), estratos A–DE. Instrumento: Questionário estruturado autoaplicado (tela, sono, sexo, ABEP).
- **Atividade física** (V6, razao): Minutos/semana pelo PAQ-A. Instrumento: PAQ-A (Physical Activity Questionnaire for Adolescents).

### Índices e escores derivados

[PREENCHER]

## Plano de análise

### Modelos estatísticos para cada hipótese

- A2 (H1): Regressão de Poisson com variância robusta (risco relativo ajustado), ajuste definido por DAG. Medida de efeito: Risco relativo ajustado (≥ 4 h/dia vs. < 2 h/dia) com IC 95%. Pressupostos: Independência entre escolas tratada com erros-padrão robustos por conglomerado; ausência de colinearidade (VIF < 5).

### Transformações e codificações

[PREENCHER]

### Critérios de inferência (alfa, unilateral ou bilateral, multiplicidade)

α = 0.05. Multiplicidade: desfecho-primario-unico. H1 é o único teste confirmatório; H2 e as análises descritivas são relatadas como exploratórias.

### Exclusão de dados e outliers

Critérios de exclusão:
- PHQ-A ≥ 10 na linha de base (casos prevalentes)
- Deficiência que impeça responder ao questionário autoaplicado

### Dados faltantes

imputacao-multipla. Perdas de seguimento devem depender de variáveis observadas na linha de base (falta ao acaso); 20 imputações por equações encadeadas

### Análises exploratórias

- A1 (OE1, OE2): Estatística descritiva com proporções e IC 95%.
- A3 (H2): Análise de mediação contrafactual (efeitos direto e indireto natural) com bootstrap.

Toda análise não listada como confirmatória sai rotulada como exploratória nos resultados.

## Outros

### Outras informações (sensibilidade, ética)

Análises de sensibilidade:
- Análise de casos completos.
- Ponderação pelo inverso da probabilidade de permanência.
- Exclusão de quem tinha PHQ-A ≥ 5 na linha de base.
- E-value para confusão não medida.

Apreciação pelo CEP; submissão prevista em 2027-01-15. CAAE: [PREENCHER].
