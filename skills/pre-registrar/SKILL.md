---
name: pre-registrar
description: >-
  Use this skill to freeze the approved study plan (hypotheses, variables, sample, collection and analysis
  plan) with SHA-256 hashes before data collection, export a draft preregistration for OSF, AsPredicted,
  PROSPERO or ReBEC/ClinicalTrials.gov from the project files, record the public registration ID, and
  later check every change against the frozen plan (deviations must be logged in registro/desvios.log):
  "pré-registro", "pré-registrar", "registrar no OSF", "PROSPERO", "ReBEC", "congelar hipóteses",
  "registrar o ensaio", "mudei a análise depois de registrar", "desvio do protocolo", or right after
  etica-e-dados. Freezes only after the user's explicit approval.
---

# Pré-registrar

Congela o plano aprovado e prepara o pré-registro público. Depois do
congelamento, toda mudança no plano vira **desvio registrado**, e o que mudar
nas hipóteses confirmatórias passa a ser relatado como exploratório.

- `{plugin_dir}` é o diretório do plugin (Claude Code: `${CLAUDE_PLUGIN_ROOT}`; Antigravity: a pasta do plugin instalado).
- **Executar os scripts.** Use `uv run` (`$PY`): cada script declara suas dependências (PEP 723). Sem `uv`, use `python3` (requer PyYAML).

```bash
PY="$(command -v uv >/dev/null && echo 'uv run --quiet' || echo python3)"
```

**Anuncie no início:** "Vamos congelar o plano do estudo. Depois disso, o que
mudar vai para o registro de desvios. Só congelo com a sua aprovação
explícita."

<GATE>
O congelamento só acontece quando:
1. `validar_matriz.py --fase analise` e `validar_projeto.py --exigir-desenho`
   não apontam erros (o script confere e recusa se houver);
2. o usuário leu o resumo do plano e **aprovou explicitamente** ("aprovo",
   "pode congelar"). Silêncio, "acho que sim" ou "depois vejo" não são
   aprovação.

A fase termina quando `congelar.py --verificar` não aponta erros.
</GATE>

## Checklist

1. **Conferir o estado:** `estado.py .`. Se `etica-e-dados` tiver pendências,
   avise: congelar antes é possível, mas registre o motivo no diário.
2. **Escolher onde registrar** (`exportar_preregistro.py --listar`):
   - ensaio clínico: ReBEC ou ClinicalTrials.gov, antes do primeiro
     participante (exigência do ICMJE e das revistas que o seguem);
   - revisão sistemática em saúde: PROSPERO (antes da extração);
   - demais estudos quantitativos ou mistos: OSF ou AsPredicted;
   - qualitativo: o congelamento interno já documenta o plano; OSF é opcional.
3. **Mostrar o resumo para aprovação:** a tabela da matriz
   (`validar_matriz.py --fase analise --tabela`), as hipóteses confirmatórias
   com o critério de falsificação, o n e o plano de análise.
4. **Congelar** com o nome de quem aprovou (papel, não e-mail):
   ```bash
   $PY "{plugin_dir}/scripts/congelar.py" . --aprovado-por "Pesquisador(a) e orientador(a)"
   ```
   Isso grava `pre-registro/matriz-congelada.yaml` e
   `pre-registro/congelamento.yaml` (hashes). Sugira um commit no git.
5. **Exportar o rascunho** e completar os `[PREENCHER]` com o usuário:
   ```bash
   $PY "{plugin_dir}/scripts/exportar_preregistro.py" . --modelo osf
   ```
   As perguntas são paráfrases; o usuário confere no formulário oficial e
   submete. O plugin não submete nada.
6. **Registrar o identificador** depois da submissão:
   ```bash
   $PY "{plugin_dir}/scripts/congelar.py" . --registrar osf --identificador <DOI ou ID>
   ```
7. **Verificar** e registrar no diário:
   ```bash
   $PY "{plugin_dir}/scripts/congelar.py" . --verificar
   ```

## Depois do congelamento

- Mudou algo no plano? Acrescente uma linha em `registro/desvios.log`
  **citando o item** (`H1`, `V3`, `amostra.tamanho`, `plano_analise`):
  `AAAA-MM-DD | fase | item | o que mudou | por quê | impacto`. O
  `--verificar` aponta erro para mudança sem registro.
- Mudança grande antes de iniciar a coleta (ex.: exigência do CEP)?
  `congelar.py . --emenda "motivo" --aprovado-por "..."` guarda a versão
  anterior e cria um novo congelamento. Se já houver registro público,
  a emenda também precisa ser feita na plataforma.
- Nunca edite `pre-registro/matriz-congelada.yaml`: o hash denuncia.

## Sinais de alerta

- Pedir para congelar "sem as hipóteses, que ainda não sei".
- Pré-registro feito depois de olhar os dados.
- Desfecho primário trocado sem registro do desvio.
