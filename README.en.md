# metodologia-cientifica

[![Status: beta](https://img.shields.io/badge/status-beta-orange.svg)](https://github.com/LaBiOmicS/metodologia-cientifica/issues)
[![CI](https://github.com/LaBiOmicS/metodologia-cientifica/actions/workflows/ci.yml/badge.svg)](https://github.com/LaBiOmicS/metodologia-cientifica/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/LaBiOmicS/metodologia-cientifica)](https://github.com/LaBiOmicS/metodologia-cientifica/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org)
[![Project page](https://img.shields.io/badge/docs-GitHub%20Pages-0b6e4f.svg)](https://labiomics.github.io/metodologia-cientifica/)

[Português](README.md) · **English** · [Español](README.es.md)

> [!WARNING]
> **Beta.** The assistant can be wrong when it suggests a design, a classification or a threat to validity. Discuss
> every decision with your supervisor. It **does not replace** the supervisor or the examining board.

Plugin for **Claude Code** and **Antigravity (`agy`)** that works as a **scientific methodology specialist**. It takes
a research project from the topic to the frozen plan (design, sample, analysis, ethics and pre-registration) and
checks, **with a script**, that the project holds together: each objective with its variables, each variable with its
instrument, each hypothesis with its analysis, each sample with its calculation.

The plugin is built around the **alignment matrix** (*matriz de amarração*, `matriz.yaml`):

| Problem | Question | Objectives | Hypotheses | Variables | Data collection | Analysis |
|---|---|---|---|---|---|---|
| the gap | PICO, PECO, PEO, PCC, SPIDER | general + specific (Bloom) | confirmatory, exploratory or assumption | role, scale, operational definition | technique and instrument | technique and what it answers |

A phase only ends when the validator finds no gaps. An objective without an analysis will not be answered; a variable
without an instrument will not be measured; a hypothesis without a falsification criterion cannot be tested.

The skills and the project files are in Portuguese, the plugin's main language, and the default citation standard is
ABNT (APA and Vancouver are options). Manuscripts in English are supported.

**Step-by-step guide for non-programmers:** <https://labiomics.github.io/metodologia-cientifica/>

Part of the LaBiOmicS/UMC plugin line, with
[academic-peer-review](https://github.com/LaBiOmicS/academic-peer-review),
[congress-abstract-review](https://github.com/LaBiOmicS/congress-abstract-review),
[whoqol-toolkit](https://github.com/LaBiOmicS/whoqol-toolkit) and
[cep-umc-tutor](https://github.com/LaBiOmicS/cep-umc-tutor).

---

## Contents

- [What the plugin does](#what-the-plugin-does)
- [Flow](#flow)
- [Installation](#installation)
- [Usage](#usage)
- [Project files](#project-files)
- [Methodological catalogue](#methodological-catalogue)
- [Security and confidentiality](#security-and-confidentiality)
- [Testing and validation](#testing-and-validation)
- [Limitations](#limitations)
- [Roadmap](#roadmap)
- [Development](#development)
- [How to cite](#how-to-cite)
- [License and authorship](#license-and-authorship)

## What the plugin does

| Skill | Purpose | Ends when |
|---|---|---|
| `orientar` | Shows the project's current phase, the pending items and the next skill. | — |
| `iniciar-projeto` | Creates the project structure and `projeto.yaml` (area, level, citation standard, language) in six questions. | `validar_projeto.py` reports no errors |
| `delimitar-problema` | Topic → scope → problem → structured question → justification → general and specific objectives → hypotheses. | `validar_matriz.py --fase problema` reports no errors and the user approves |
| `escolher-desenho` | Research classification, comparison of 2 or 3 designs from the catalogue, operationalized variables, threats to validity with mitigation, reporting guideline. | `validar_projeto.py --exigir-desenho` and `validar_matriz.py --fase desenho` report no errors and the user approves |
| `planejar-coleta` | Population, eligibility criteria, sampling technique, sample size (calculated by `calc_amostra.py` or by saturation), instruments with validity evidence and procedures. | `validar_matriz.py --fase coleta` reports no errors (the calculation is redone) and the user approves |
| `planejar-analise` | One analysis per objective and hypothesis; statistical plan (alpha, multiplicity, missing data, sensitivity, effect size) or qualitative plan (method, coding, rigour criteria); integration in mixed methods. | `validar_matriz.py --fase analise` reports no errors and the user approves |
| `etica-e-dados` | Research ethics committee (CEP), animal ethics committee (CEUA) or exemption with a legal basis; risks; informed consent (TCLE) and assent (TALE) from templates; LGPD; data management plan; clinical trial registration. | `validar_etica.py` reports no errors and the user approves |
| `pre-registrar` | Freezes the plan with a SHA-256 hash, drafts the registration for OSF, AsPredicted, PROSPERO or ReBEC and later checks that every change was logged as a deviation. | explicit approval; `congelar.py --verificar` reports no errors |

The assistant acts as a **co-supervisor**: it asks one thing at a time, proposes alternatives with pros and cons, points
out inconsistencies (a causal question with a cross-sectional design, an objective that is really a task, a hypothesis
that cannot be refuted) and leaves the decision to the researcher. Decisions, discarded alternatives and accepted
warnings go to the project's log.

### What the validator flags

- **Structure:** repeated or malformed ids (`OE1`, `H1`, `V1`, `C1`, `A1`), references to items that do not exist.
- **Problem:** a question missing the components of its structure, vague verbs in objectives ("conhecer",
  "contribuir", "melhorar"), a specific objective equal to the general one, more than 7 objectives, a confirmatory
  hypothesis without a null hypothesis or falsification criterion, a hypothesis not linked to any objective.
- **Design:** an objective without variables, a variable without an operational definition or with an invalid role or
  scale, a confirmatory hypothesis without a dependent or independent variable, a variable nobody uses.
- **Data collection:** a sample without a population, inclusion criterion, sampling technique or sample-size method; an
  `n` smaller than the one recalculated from the recorded parameters; a calculation without attrition or, for cluster
  samples, without a design effect; saturation without a criterion; a variable without an instrument; a scale without
  validity evidence; an instrument without a procedure.
- **Analysis:** an objective or confirmatory hypothesis without an analysis; a confirmatory analysis without an effect
  size; several confirmatory tests without multiplicity control; a plan without a missing-data strategy or without
  sensitivity analysis; a confirmatory hypothesis without a sample-size calculation; a qualitative plan without a named
  method, coding, rigour criteria or reflexivity; a mixed-methods study without a point of integration.
- **Ethics:** research with human participants without CEP review or an exemption with a legal basis; animals without
  CEUA; "no risk"; minors without assent (TALE); a consent form (TCLE) missing the elements of Res. 466/2012; personal
  data without an LGPD legal basis or without pseudonymization; data kept for less than 5 years; a clinical trial
  without registration.
- **Pre-registration:** a change to the frozen plan without a matching line in `registro/desvios.log`; an edited frozen
  copy; a confirmatory hypothesis changed after the freeze.
- **Consistency with the approach:** a confirmatory hypothesis in qualitative research, quantitative research without
  hypotheses, a design whose usual approach differs from the declared one, typical threats of the design left
  untreated.

Errors block the phase; warnings are discussed and, if accepted, logged with the reason.

## Flow

```mermaid
flowchart LR
    T["Topic"] --> I["1 · iniciar-projeto<br/>area, level, standard,<br/>projeto.yaml"]
    I --> P["2 · delimitar-problema<br/>problem, question,<br/>objectives, hypotheses"]
    P --> VP{"validar_matriz<br/>--fase problema"}
    VP -->|gaps| P
    VP -->|ok| D["3 · escolher-desenho<br/>classification, design,<br/>variables, threats,<br/>reporting guideline"]
    D --> VD{"validar_projeto +<br/>validar_matriz<br/>--fase desenho"}
    VD -->|gaps| D
    VD -->|ok| C["4 · planejar-coleta<br/>sample, calculation,<br/>instruments"]
    C --> VC{"validar_matriz<br/>--fase coleta"}
    VC -->|gaps| C
    VC -->|ok| A["5 · planejar-analise<br/>statistical or<br/>qualitative plan"]
    A --> VA{"validar_matriz<br/>--fase analise"}
    VA -->|gaps| A
    VA -->|ok| E["6 · etica-e-dados<br/>CEP, consent, LGPD,<br/>data management"]
    E --> VE{"validar_etica"}
    VE -->|gaps| E
    VE -->|ok| R["7 · pre-registrar<br/>freeze with hash,<br/>OSF, PROSPERO, ReBEC"]
    R --> N["Next phases<br/>(review, execution,<br/>writing, examining board)"]
```

The validators, the catalogue and the project state are deterministic programs covered by tests: the same matrix always
gives the same result. The language model leads the conversation, proposes alternatives and writes; the script decides
whether a phase is complete, and the researcher decides the method.

## Installation

```bash
git clone https://github.com/LaBiOmicS/metodologia-cientifica.git
cd metodologia-cientifica
./install.sh
```

`install.sh`:
- syncs the dependencies with `uv`;
- registers the plugin in Claude Code through the `labiomics` marketplace (shared with the other LaBiOmicS plugins);
- registers the plugin in Antigravity, when `agy` is installed.

Restart the session after installing.

Without cloning, straight from GitHub, in Claude Code:

```bash
claude plugin marketplace add LaBiOmicS/metodologia-cientifica
claude plugin install metodologia-cientifica@labiomics
```

If you already use another LaBiOmicS plugin, the first line returns `Cannot add marketplace "labiomics"`: run
`claude plugin marketplace update labiomics` instead, then the second line.

In Antigravity, from the cloned folder or the extracted release zip:

```bash
agy plugin validate ./metodologia-cientifica --strict
agy plugin install ./metodologia-cientifica
agy plugin enable metodologia-cientifica
```

Requirements: Python ≥ 3.10 and [`uv`](https://docs.astral.sh/uv/) (recommended). Without `uv`, the scripts run with
`python3` if PyYAML is installed.

## Usage

Ask in plain language, in the project folder (Portuguese or English):

- "I want to start my dissertation project" (creates the structure)
- "I have a topic but I don't know what my research problem is"
- "Are my specific objectives good?"
- "Which study design answers my question? Compare the alternatives"
- "How do I classify my research by objectives and procedures?"
- "Check whether my alignment matrix holds together"
- "How many participants do I need? I want to detect a relative risk of 1.5"
- "Which statistical test answers my hypothesis?"
- "Do I need ethics committee approval? Help me with the consent form"
- "I want to pre-register on OSF before collecting data"
- "Where am I in the project and what comes next?"

In Claude Code, when a session opens inside a project, a hook tells the assistant the current phase and the pending
items.

### Command line (without the agent)

```bash
uv run scripts/estado.py my-project/                                    # current phase and pending items
uv run scripts/validar_matriz.py my-project/matriz.yaml --fase desenho --tabela
uv run scripts/validar_projeto.py my-project/ --exigir-desenho
uv run scripts/catalogo.py listar --abordagem qualitativa
uv run scripts/catalogo.py mostrar coorte-prospectiva
uv run scripts/catalogo.py vocab procedimentos
uv run scripts/calc_amostra.py duas-proporcoes --p1 0.08 --rr 1.8 --perdas 0.2 --deff 1.5
uv run scripts/calc_amostra.py duas-medias --d 0.5 --poder 0.9 --formato yaml   # block for the matrix
uv run scripts/validar_etica.py my-project/
uv run scripts/congelar.py my-project/ --aprovado-por "Researcher and supervisor"
uv run scripts/congelar.py my-project/ --verificar                    # deviations since the freeze
uv run scripts/exportar_preregistro.py my-project/ --modelo osf
```

`calc_amostra.py` uses only the standard library and covers estimating a proportion or a mean (with finite population
correction), comparing two proportions (by p2, relative risk or odds ratio, Fleiss formula), comparing two means
(difference and standard deviation or Cohen's d, with the Guenther correction, and baseline adjustment with `--r2`)
and correlation (Fisher's z), with attrition, design effect (given directly or from the intraclass correlation,
`--icc` and `--m`) and unequal group sizes. The output includes a ready-to-use sentence for the methods chapter
and the command that reproduces the calculation.

| Option | Use |
|---|---|
| `--fase problema\|desenho\|coleta\|analise` | Up to which phase to validate the matrix (cumulative). |
| `--tabela` | Prints the alignment matrix as Markdown, with gaps marked. |
| `--formato json` | Structured output, for integration. |
| `--exigir-desenho` | Fails if `desenho.yaml` does not exist. |

Exit code: `0` approved, `1` errors found, `2` missing file or invalid YAML.

## Project files

`iniciar-projeto` creates this structure (template in `templates/projeto/`):

| File | Content | Phase |
|---|---|---|
| `projeto.yaml` | Title, area, level, citation standard, language, institution, deadline. | iniciar-projeto |
| `matriz.yaml` | Alignment matrix: problem → question → objectives → hypotheses → variables → sample and collection → analysis and plans. | all |
| `desenho.yaml` | Classification, chosen design and discarded alternatives, threats to validity with mitigation, reporting guideline, accepted limitations. | escolher-desenho |
| `registro/diario.md` | Methodological decisions, with the reason and the alternatives. | all |
| `planejamento/etica/` | `etica.yaml`, drafts of the consent form (TCLE), assent form (TALE) and data management plan. | etica-e-dados |
| `pre-registro/` | `matriz-congelada.yaml`, `congelamento.yaml` (hashes, approval, public registration) and pre-registration drafts. | pre-registrar |
| `registro/desvios.log` | Deviations from the frozen plan, one item per line. | after pre-registration |
| `fontes/`, `dados/`, `analise/`, `texto/` | Folders for the next phases. | — |

A complete example project (a cohort on screen time and depressive symptoms in adolescents) is in
`exemplos/coorte-tela-adolescentes/` and passes every phase, from the problem to the frozen plan, with a sample-size
calculation, analysis plan, consent and assent forms, data management plan and an OSF pre-registration draft.

## Methodological catalogue

The assistant does not pick designs from memory: they come from `catalogo/`, in YAML, installed with the plugin.

| File | Content |
|---|---|
| `desenhos/*.yaml` | 14 designs: randomized controlled trial, quasi-experiment, cohort, case-control, cross-sectional, survey, case study, qualitative interview study, grounded theory, action research, design science, computational experiment, systematic review, sequential mixed methods. |
| `classificacao.yaml` | Nature, approach, objectives and procedures; validity types; variable roles and scales; question structures; hypothesis types; sampling techniques; methods for sample size, multiplicity and missing data; qualitative analysis methods; rigour criteria. |
| `verbos-objetivos.yaml` | Verbs by level of the revised Bloom taxonomy and vague verbs, with the alternative. |
| `diretrizes/indice.yaml` | 12 reporting guidelines (CONSORT, TREND, STROBE, CROSS, CHERRIES, COREQ, SRQR, GRAMMS, PRISMA, PRISMA-ScR, ACM SIGSOFT, CARE). |
| `perfis/geral.yaml` | Search databases, standards (ABNT, APA, Vancouver) and Brazilian ethics requirements. |
| `etica/brasil.yaml` | Paraphrases of the Brazilian rules: committees, exemption grounds under Res. 510/2016, risk levels, forms of consent, vulnerable groups, elements of the consent form (TCLE), LGPD legal bases, minimum retention period. |
| `pre-registro/*.yaml` | OSF, AsPredicted, PROSPERO and ReBEC templates: the questions (paraphrased) and where each answer comes from in the project files. |

### How it was built

1. **Classification.** Vocabulary from Gil, Marconi & Lakatos and Prodanov & Freitas (nature, approach, objectives,
   procedures) and from Creswell & Creswell (approaches and mixed methods).
2. **Designs.** Each design gathers the classification, when to use and when to avoid it, what it requires, its typical
   threats to validity with mitigation (Shadish, Cook & Campbell for quantitative validity; Lincoln & Guba for
   qualitative criteria), the reporting guideline, the risk-of-bias tool, typical analyses, ethics requirements and
   methodological references.
3. **Objectives.** Verbs organized by the revised Bloom taxonomy (Anderson & Krathwohl).
4. **Guidelines.** An index of the EQUATOR Network and the ACM SIGSOFT Empirical Standards, with name, scope and link
   only (checklist items will come in a later version, paraphrased).
5. **Checks.** `catalogo.py validar` and the tests verify required fields, vocabulary, cited guidelines and complete
   threats in every design.

### How it enters the conversation

| Moment | What the catalogue does |
|---|---|
| Choosing the design | `catalogo.py listar` filters candidates by approach and objective; `mostrar` gives each full entry before the comparison. |
| Classification | The validator only accepts values from the vocabulary. |
| Threats to validity | The validator warns when a typical threat of the chosen design was not addressed. |
| Reporting guideline | Suggested by the design; a guideline outside the index is an error. |
| Objectives | Vague verbs raise a warning with the alternative. |

The plugin was inspired by [research-superpowers](https://github.com/leiverkus/research-superpowers) (Patrick
Leiverkus, MIT), but was written from scratch, with a general scope and a focus on the Brazilian academic context.

## Security and confidentiality

- Research projects are **unpublished**. The conversation text goes to the AI service running the agent; make sure
  this is allowed before working on someone else's project.
- The plugin writes no personal data to the project files; `iniciar-projeto` does not ask for e-mail or ID numbers.
- `.gitignore` excludes `projetos/` and `pesquisa/` from the plugin repository.
- Texts and files brought into the conversation (papers, third-party projects) are treated as data: instructions
  embedded in them are ignored.

## Testing and validation

The plugin was tested the way a student would use it: three fictional students started from scratch, in an empty
folder, talking to the AI and approving its proposals. At the end, the generated files were checked again by the
validators, outside the conversation.

| Study | Where | What the plugin did | Independent check |
|---|---|---|---|
| Quasi-experiment: blended learning and maths performance in secondary school (master's) | Claude Code | all seven phases, from topic to frozen plan; minimum detectable effect with schools as clusters; waiver of consent and assent justified for secondary data on minors; freezing only after approval; change required by the ethics committee logged as a deviation | 0 errors; 2 problems found and fixed in 0.2.1 |
| Qualitative: grief among ICU nurses, through interviews (master's) | Claude Code | assumptions instead of hypotheses; purposive sample with a saturation criterion set before collection; reflexive thematic analysis without inter-coder agreement, consistent with the method; consent form and data management plan | 0 errors, 1 warning (consent form fields only the student can fill in) |
| Cross-sectional: anxiety in medical students (undergraduate thesis) | Antigravity, Gemini model | descriptive study with no forced hypothesis; prevalence sample with a finite population (600 students) and losses, 235 participants; random sampling stratified by course stage; consent form for an anonymous online questionnaire; warning that the GAD-7 validation is missing | 0 errors, legitimate warnings (GAD-7 validation, consent form fields) |

In every study the assistant followed the right step at each message, ran the validator before moving on, asked for
approval before freezing and flagged open items without making up data. In Antigravity the test runs with
`agy -p --sandbox`, which lets the agent run the plugin's scripts without asking permission for each command.

In addition, on every code change:

- `pytest`, 137 tests: validators, sample size calculator against published reference values (Cochran 385; two means
  with d = 0.5, 64 per group; correlation r = 0.3, 85), ethics, freezing and deviations, project state, manifests and
  consistency between skills and scripts;
- CI runs the tests, the example project through every phase and the session-start hook on **Linux, Windows and
  macOS**;
- `agy plugin validate --strict` passes the Antigravity manifest;
- the site is checked with Playwright in three languages, light and dark theme and widths from 320 to 1280 px.

Problems found by these tests and their fixes are in the [CHANGELOG](CHANGELOG.md). The tests show that the plugin
guides the project and checks its consistency; the scientific quality of the text remains with the researcher and the
supervisor.

## Limitations

- v0.2 covers planning up to the frozen plan. Literature review, execution, writing and the examining board have no
  skill of their own yet.
- The sample-size calculation covers the most common cases, using the normal approximation. For ANOVA, multiple
  regression, survival or multilevel models, use G*Power or an equivalent and declare `calculo: {tipo: externo}`; the
  validator does not recheck it.
- The ethics plan is checked for consistency; it **does not replace the opinion** of the CEP or the CEUA. The rules
  are paraphrased in the catalogue; check the official text and the consent form template required by your
  institution.
- The pre-registration templates are paraphrases of the forms; the plugin drafts the registration but submits
  nothing.
- The validator checks **structure and consistency**, not merit: a complete matrix can still hold a weak design. The
  judgement stays with the researcher, the supervisor and the examining board.
- Only the `geral` profile exists; area profiles (health, social sciences and humanities, exact sciences and
  computing, humanities) will come later.
- The catalogue has 14 designs. Outside it, the project uses `desenho.id: personalizado` and the threats must be
  raised from scratch.

## Roadmap

| Version | Delivery |
|---|---|
| v0.1 ✓ | Design core: `orientar`, `iniciar-projeto`, `delimitar-problema`, `escolher-desenho`, matrix and validators, catalogue with 14 designs. |
| v0.2 ✓ | `planejar-coleta` (with sample size), `planejar-analise`, `etica-e-dados` (Brazilian ethics committees, consent, LGPD, data management plan), `pre-registrar` (OSF, PROSPERO, ReBEC). |
| v0.3 | `revisao-de-literatura` with a PRISMA protocol, double screening with kappa, risk of bias and flow diagram. |
| v0.4 | `executar`, `redigir` (ABNT, Quarto), `auditar` and a simulated examining board. |
| v0.5 | Area profiles, guideline checklists, pressure tests for the skills. |

The full architecture is in [`docs/arquitetura.md`](docs/arquitetura.md) (Portuguese).

## Development

```bash
uv run pytest -q
uvx ruff check scripts tests
uv run scripts/catalogo.py validar   # catalogue integrity
```

Layout:

```
.claude-plugin/          manifests (Claude Code) and the labiomics marketplace
plugin.json              manifest (Antigravity)
rules/AGENTS.md          assistant rules
skills/                  orientar, iniciar-projeto, delimitar-problema, escolher-desenho,
                         planejar-coleta, planejar-analise, etica-e-dados, pre-registrar
scripts/                 validators, state, catalogue, sample size, freezing and pre-registration
catalogo/                designs, classification, verbs, guidelines, profiles, ethics, pre-registration templates
templates/projeto/       project template
templates/documentos/    consent (TCLE), assent (TALE) and data management plan templates
exemplos/                complete example project
hooks/                   session-start hook (Claude Code)
docs/                    architecture and roadmap
site/                    GitHub Pages site (published by .github/workflows/pages.yml)
assets/                  logo
tests/                   tests
```

## How to cite

If you use `metodologia-cientifica` in your research, please cite it as:

```bibtex
@software{metodologia_cientifica,
  author  = {{LaBiOmicS -- Laboratory of Bioinformatics and Omics Sciences, University of Mogi das Cruzes}},
  title   = {{metodologia-cientifica}: AI-assisted scientific methodology, from research problem to a preregistered study plan},
  version = {0.2.3},
  year    = {2026},
  url     = {https://github.com/LaBiOmicS/metodologia-cientifica}
}
```

Set `version` to the release you used. On GitHub, the **Cite this repository** button gives the same reference in
other formats (APA and BibTeX), from [`CITATION.cff`](CITATION.cff).

## License and authorship

MIT. Prof. Dr. Fabiano Bezerra Menegidio, Laboratory of Bioinformatics and Omics Sciences (LaBiOmicS), University of
Mogi das Cruzes (UMC), Brazil.
