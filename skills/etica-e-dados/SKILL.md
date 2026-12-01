---
name: etica-e-dados
description: >-
  Use this skill to plan research ethics and data management under Brazilian rules: whether the project
  needs CEP (Plataforma Brasil, Res. CNS 466/2012 and 510/2016), CEUA (Lei 11.794/2008) or a legally
  grounded exemption (Res. 510/2016 art. 1º), risk and benefit, informed consent (TCLE) and assent (TALE)
  drafts with the required elements, vulnerable groups, LGPD legal basis and pseudonymisation, data
  management plan (repository, licence, 5-year retention), clinical-trial registration: "preciso passar
  pelo CEP?", "Plataforma Brasil", "TCLE", "TALE", "termo de consentimento", "LGPD", "dispensa de CEP",
  "plano de gestão de dados", "CEUA", or right after planejar-analise. Writes planejamento/etica/ and
  closes only when validar_etica.py reports no errors and the user approves.
---

# Ética e gestão de dados

Planeja a apreciação ética, o consentimento, a proteção de dados e o plano de
gestão de dados. Produz `planejamento/etica/etica.yaml` e os rascunhos
`tcle.md`, `tale.md` (se houver menores ou incapazes) e `pgd.md`.

- `{plugin_dir}` é o diretório do plugin (Claude Code: `${CLAUDE_PLUGIN_ROOT}`; Antigravity: a pasta do plugin instalado).
- **Executar os scripts.** Use `uv run` (`$PY`): cada script declara suas dependências (PEP 723). Sem `uv`, use `python3` (requer PyYAML).

```bash
PY="$(command -v uv >/dev/null && echo 'uv run --quiet' || echo python3)"
```

**Anuncie no início:** "Vamos planejar a parte ética e a gestão dos dados.
Eu preparo os rascunhos; quem decide e submete é você, com o orientador e o
CEP da instituição."

<GATE>
A fase só termina quando:
1. `validar_etica.py .` não aponta erros;
2. os avisos foram discutidos (corrigidos ou aceitos com motivo no diário);
3. o usuário aprovou o plano e os rascunhos dos termos.

O gate do plugin confere a coerência do plano, **não substitui o parecer**.
A coleta só começa depois do parecer aprovado (ou da dispensa confirmada).
</GATE>

## Checklist

1. **Ler** `desenho.yaml` (o campo `etica` do desenho no catálogo), a seção
   `amostra` da matriz e as regras em `{plugin_dir}/catalogo/etica/brasil.yaml`.
2. **O que o projeto envolve:** seres humanos, animais, dados secundários,
   nada disso. Daí sai o comitê: `cep`, `ceua`, `cep-e-ceua` ou `dispensa`.
3. **Dispensa** só com base legal do catálogo (`dispensa_cep`): Res.
   510/2016, art. 1º, parágrafo único (opinião pública sem identificação,
   informação pública, domínio público, censitária, bancos agregados, revisão
   de literatura…) ou `sem-participantes`. Na dúvida, oriente consultar o
   CEP; muitas instituições exigem a confirmação por escrito.
4. **Prazos:** `submissao_prevista` e `inicio_coleta_previsto`. Avise que
   pendências no parecer costumam levar semanas e que o cronograma do
   projeto precisa disso.
5. **Riscos e benefícios:** nunca "sem risco" (Res. 466/2012). Riscos
   concretos, medidas de minimização e o que fazer se ocorrerem (ex.:
   protocolo de acolhimento ao detectar ideação suicida).
6. **Consentimento:** `tcle`, `tale`, `registro-oral` ou `dispensa`, com
   justificativa nos dois últimos. Menores: TCLE do responsável **e** TALE.
   Redija a partir dos modelos, em linguagem simples, e grave em
   `planejamento/etica/`:
   ```bash
   cp -n "{plugin_dir}/templates/documentos/tcle.md" planejamento/etica/tcle.md
   cp -n "{plugin_dir}/templates/documentos/tale.md" planejamento/etica/tale.md
   ```
   O validador procura no TCLE os elementos da Res. 466/2012 (objetivo,
   procedimentos, riscos, benefícios, assistência, recusa, sigilo,
   ressarcimento, indenização, via, contato do CEP) e os `[PREENCHER]`
   restantes.
7. **Grupos vulneráveis** (`vulneraveis`): proteção adicional; população
   indígena é área temática da CONEP (`conep: true`).
8. **LGPD:** há dados pessoais? Sensíveis (saúde, origem racial, religião,
   vida sexual, biometria)? Base legal (`lgpd_bases`), pseudonimização ou
   anonimização, armazenamento e compartilhamento.
9. **Plano de gestão de dados:** repositório, licença, formatos, guarda por
   pelo menos 5 anos; rascunho em `pgd.md` a partir do modelo.
10. **Ensaio clínico:** registro em ReBEC ou ClinicalTrials.gov antes do
    primeiro participante (`registro_ensaio`).
11. **Validar:**
    ```bash
    $PY "{plugin_dir}/scripts/validar_etica.py" .
    ```
12. **Apresentar para aprovação** e lembrar: o texto final do TCLE segue o
    modelo exigido pelo CEP da instituição; confira as normas citadas no
    texto oficial.
13. **Registrar no diário** e seguir para `pre-registrar`.

## Sinais de alerta

- "Não precisa de CEP porque é só um questionário."
- TCLE com jargão técnico, longo ou sem o contato do CEP.
- Coleta marcada para antes do parecer.
- Dados de saúde em planilha pessoal na nuvem, sem pseudonimização.
- Promessa de anonimato quando há gravação de voz ou imagem.

## O que não fazer

- Não afirmar que o projeto "está aprovado" nem "dispensado": isso é do CEP/CEUA.
- Não incluir dados pessoais reais (nome, CPF, telefone de participantes) nos arquivos.
- Não citar número de resolução ou artigo que não esteja no catálogo sem dizer ao usuário para conferir.
