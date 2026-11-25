# metodologia-cientifica

[![Status: beta](https://img.shields.io/badge/status-beta-orange.svg)](https://github.com/LaBiOmicS/metodologia-cientifica/issues)
[![CI](https://github.com/LaBiOmicS/metodologia-cientifica/actions/workflows/ci.yml/badge.svg)](https://github.com/LaBiOmicS/metodologia-cientifica/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/LaBiOmicS/metodologia-cientifica)](https://github.com/LaBiOmicS/metodologia-cientifica/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org)
[![Página del proyecto](https://img.shields.io/badge/docs-GitHub%20Pages-0b6e4f.svg)](https://labiomics.github.io/metodologia-cientifica/)

[Português](README.md) · [English](README.en.md) · **Español**

> [!WARNING]
> **Beta.** El asistente puede equivocarse al sugerir un diseño, una clasificación o una amenaza a la validez. Discuta
> cada decisión con su director. **No sustituye** al director ni al tribunal.

Plugin para **Claude Code** y **Antigravity (`agy`)** que actúa como **especialista en metodología científica**. Lleva
el proyecto de investigación del tema al diseño del estudio y verifica, **con un script**, que el proyecto esté
articulado: cada objetivo con sus variables, cada variable con su instrumento, cada hipótesis con su análisis.

El centro del plugin es la **matriz de congruencia** (*matriz de amarração*, `matriz.yaml`):

| Problema | Pregunta | Objetivos | Hipótesis | Variables | Recolección | Análisis |
|---|---|---|---|---|---|---|
| el vacío | PICO, PECO, PEO, PCC, SPIDER | general + específicos (Bloom) | confirmatoria, exploratoria o supuesto | papel, escala, definición operacional | técnica e instrumento | técnica y lo que responde |

Una fase solo termina cuando el validador no encuentra vacíos. Un objetivo sin análisis no será respondido; una
variable sin instrumento no será medida; una hipótesis sin criterio de falsación no puede ponerse a prueba.

Las skills y los archivos del proyecto están en portugués, la lengua principal del plugin, y la norma de citación por
defecto es ABNT (APA y Vancouver son opciones). Admite manuscritos en inglés y español.

**Guía paso a paso para quien no programa:** <https://labiomics.github.io/metodologia-cientifica/>

Forma parte de la línea de plugins de LaBiOmicS/UMC, con
[academic-peer-review](https://github.com/LaBiOmicS/academic-peer-review),
[congress-abstract-review](https://github.com/LaBiOmicS/congress-abstract-review),
[whoqol-toolkit](https://github.com/LaBiOmicS/whoqol-toolkit) y
[cep-umc-tutor](https://github.com/LaBiOmicS/cep-umc-tutor).

---

## Contenido

- [Qué hace el plugin](#qué-hace-el-plugin)
- [Flujo](#flujo)
- [Instalación](#instalación)
- [Uso](#uso)
- [Archivos del proyecto](#archivos-del-proyecto)
- [Catálogo metodológico](#catálogo-metodológico)
- [Seguridad y confidencialidad](#seguridad-y-confidencialidad)
- [Limitaciones](#limitaciones)
- [Hoja de ruta](#hoja-de-ruta)
- [Desarrollo](#desarrollo)
- [Cómo citar](#cómo-citar)
- [Licencia y autoría](#licencia-y-autoría)

## Qué hace el plugin

| Skill | Para qué | Termina cuando |
|---|---|---|
| `orientar` | Muestra la fase actual del proyecto, los pendientes y la próxima skill. | — |
| `iniciar-projeto` | Crea la estructura del proyecto y el `projeto.yaml` (área, nivel, norma, idioma) en seis preguntas. | `validar_projeto.py` sin errores |
| `delimitar-problema` | Tema → recorte → problema → pregunta estructurada → justificación → objetivo general y específicos → hipótesis. | `validar_matriz.py --fase problema` sin errores y aprobación del usuario |
| `escolher-desenho` | Clasificación de la investigación, comparación de 2 o 3 diseños del catálogo, variables operacionalizadas, amenazas a la validez con mitigación, guía de reporte. | `validar_projeto.py --exigir-desenho` y `validar_matriz.py --fase desenho` sin errores y aprobación del usuario |

El asistente actúa como **codirector**: pregunta una cosa por vez, propone alternativas con ventajas y desventajas,
señala incoherencias (pregunta causal con diseño transversal, objetivo que en realidad es una tarea, hipótesis que no
puede refutarse) y deja la decisión al investigador. Las decisiones, las alternativas descartadas y los avisos
aceptados quedan en el diario del proyecto.

### Qué señala el validador

- **Estructura:** ids repetidos o fuera del patrón (`OE1`, `H1`, `V1`, `C1`, `A1`), referencias a ítems que no existen.
- **Problema:** pregunta sin los componentes de su estructura, verbos vagos en los objetivos ("conhecer",
  "contribuir", "melhorar"), objetivo específico igual al general, más de 7 objetivos, hipótesis confirmatoria sin
  hipótesis nula o sin criterio de falsación, hipótesis sin objetivo.
- **Diseño:** objetivo sin variables, variable sin definición operacional o con papel o escala inválidos, hipótesis
  confirmatoria sin variable dependiente o independiente, variable que nadie usa.
- **Recolección:** variable sin instrumento, escala o cuestionario sin evidencias de validez.
- **Análisis:** objetivo o hipótesis confirmatoria sin un análisis que los responda.
- **Coherencia con el enfoque:** hipótesis confirmatoria en investigación cualitativa, investigación cuantitativa sin
  hipótesis, diseño cuyo enfoque habitual difiere del declarado, amenazas típicas del diseño sin tratar.

Los errores bloquean la fase; los avisos se discuten y, si se aceptan, se registran con el motivo.

## Flujo

```mermaid
flowchart LR
    T["Tema"] --> I["1 · iniciar-projeto<br/>área, nivel, norma,<br/>projeto.yaml"]
    I --> P["2 · delimitar-problema<br/>problema, pregunta,<br/>objetivos, hipótesis"]
    P --> VP{"validar_matriz<br/>--fase problema"}
    VP -->|vacíos| P
    VP -->|ok| D["3 · escolher-desenho<br/>clasificación, diseño,<br/>variables, amenazas,<br/>guía de reporte"]
    D --> VD{"validar_projeto +<br/>validar_matriz<br/>--fase desenho"}
    VD -->|vacíos| D
    VD -->|ok| N["Próximas fases<br/>(v0.2: recolección, análisis,<br/>ética, prerregistro)"]
```

Los validadores, el catálogo y el estado del proyecto son programas deterministas cubiertos por pruebas: la misma
matriz da siempre el mismo resultado. El modelo de lenguaje conduce la conversación, propone alternativas y redacta;
quien decide si la fase terminó es el script, y quien decide el método es el investigador.

## Instalación

```bash
git clone https://github.com/LaBiOmicS/metodologia-cientifica.git
cd metodologia-cientifica
./install.sh
```

El `install.sh`:
- sincroniza las dependencias con `uv`;
- registra el plugin en Claude Code mediante el marketplace `labiomics` (el mismo de los otros plugins de LaBiOmicS);
- registra el plugin en Antigravity, cuando `agy` está instalado.

Reinicie la sesión después de instalar.

Sin clonar, directo desde GitHub, en Claude Code:

```bash
claude plugin marketplace add LaBiOmicS/metodologia-cientifica
claude plugin install metodologia-cientifica@labiomics
```

Si ya usa otro plugin de LaBiOmicS, la primera línea devuelve `Cannot add marketplace "labiomics"`: en su lugar, ejecute
`claude plugin marketplace update labiomics` y luego la segunda.

En Antigravity, desde la carpeta clonada o el zip del release extraído:

```bash
agy plugin validate ./metodologia-cientifica --strict
agy plugin install ./metodologia-cientifica
agy plugin enable metodologia-cientifica
```

Requisitos: Python ≥ 3.10 y [`uv`](https://docs.astral.sh/uv/) (recomendado). Sin `uv`, los scripts funcionan con
`python3` si PyYAML está instalado.

## Uso

Pida en lenguaje natural, en la carpeta del proyecto (en portugués, español o inglés):

- "Quiero empezar el proyecto de mi tesis de maestría" (crea la estructura)
- "Tengo un tema, pero no sé cuál es mi problema de investigación"
- "¿Están bien mis objetivos específicos?"
- "¿Qué diseño de estudio responde a mi pregunta? Compara las alternativas"
- "¿Cómo clasifico mi investigación según los objetivos y los procedimientos?"
- "Verifica si mi matriz de congruencia está articulada"
- "¿En qué fase está el proyecto y cuál es el próximo paso?"

En Claude Code, al abrir una sesión dentro de un proyecto, un hook informa al asistente la fase actual y los
pendientes.

### Línea de comandos (sin el agente)

```bash
uv run scripts/estado.py mi-proyecto/                                   # fase actual y pendientes
uv run scripts/validar_matriz.py mi-proyecto/matriz.yaml --fase desenho --tabela
uv run scripts/validar_projeto.py mi-proyecto/ --exigir-desenho
uv run scripts/catalogo.py listar --abordagem qualitativa
uv run scripts/catalogo.py mostrar coorte-prospectiva
uv run scripts/catalogo.py vocab procedimentos
```

| Opción | Uso |
|---|---|
| `--fase problema\|desenho\|coleta\|analise` | Hasta qué fase validar la matriz (acumulativo). |
| `--tabela` | Imprime la matriz en Markdown, con los vacíos marcados. |
| `--formato json` | Salida estructurada, para integración. |
| `--exigir-desenho` | Falla si `desenho.yaml` no existe. |

Código de salida: `0` aprobado, `1` hay errores, `2` archivo ausente o YAML inválido.

## Archivos del proyecto

`iniciar-projeto` crea esta estructura (modelo en `templates/projeto/`):

| Archivo | Contenido | Fase |
|---|---|---|
| `projeto.yaml` | Título, área, nivel, norma de citación, idioma, institución, plazo. | iniciar-projeto |
| `matriz.yaml` | Matriz de congruencia: problema → pregunta → objetivos → hipótesis → variables → recolección → análisis. | todas |
| `desenho.yaml` | Clasificación, diseño elegido y alternativas descartadas, amenazas a la validez con mitigación, guía de reporte, limitaciones asumidas. | escolher-desenho |
| `registro/diario.md` | Decisiones metodológicas, con el motivo y las alternativas. | todas |
| `registro/desvios.log` | Desvíos respecto del plan aprobado. | después del prerregistro |
| `planejamento/`, `fontes/`, `dados/`, `analise/`, `texto/` | Carpetas de las próximas fases. | — |

Un proyecto de ejemplo completo (una cohorte sobre tiempo de pantalla y síntomas depresivos en adolescentes) está en
`exemplos/coorte-tela-adolescentes/` y pasa todas las fases.

## Catálogo metodológico

El asistente no elige diseños de memoria: vienen de `catalogo/`, en YAML, instalado con el plugin.

| Archivo | Contenido |
|---|---|
| `desenhos/*.yaml` | 14 diseños: ensayo clínico aleatorizado, cuasiexperimento, cohorte, casos y controles, transversal, encuesta, estudio de caso, estudio cualitativo con entrevistas, teoría fundamentada, investigación-acción, design science, experimento computacional, revisión sistemática, métodos mixtos secuenciales. |
| `classificacao.yaml` | Naturaleza, enfoque, objetivos y procedimientos; tipos de validez; papeles y escalas de variables; estructuras de pregunta; tipos de hipótesis. |
| `verbos-objetivos.yaml` | Verbos por nivel de la taxonomía de Bloom revisada y verbos vagos, con la alternativa. |
| `diretrizes/indice.yaml` | 12 guías de reporte (CONSORT, TREND, STROBE, CROSS, CHERRIES, COREQ, SRQR, GRAMMS, PRISMA, PRISMA-ScR, ACM SIGSOFT, CARE). |
| `perfis/geral.yaml` | Bases de búsqueda, normas (ABNT, APA, Vancouver) y exigencias éticas brasileñas. |

### Cómo se construyó

1. **Clasificación.** Vocabulario a partir de Gil, Marconi & Lakatos y Prodanov & Freitas (naturaleza, enfoque,
   objetivos, procedimientos) y de Creswell & Creswell (enfoques y métodos mixtos).
2. **Diseños.** Cada diseño reúne la clasificación, cuándo usarlo y cuándo evitarlo, lo que exige, sus amenazas típicas
   a la validez con la mitigación (Shadish, Cook & Campbell para la validez cuantitativa; Lincoln & Guba para los
   criterios cualitativos), la guía de reporte, la herramienta de riesgo de sesgo, los análisis típicos, las
   exigencias éticas y las referencias metodológicas.
3. **Objetivos.** Verbos organizados según la taxonomía de Bloom revisada (Anderson & Krathwohl).
4. **Guías.** Índice de la EQUATOR Network y de los ACM SIGSOFT Empirical Standards, solo con nombre, alcance y enlace
   (los ítems de las listas de verificación llegarán en una versión futura, parafraseados).
5. **Verificación.** `catalogo.py validar` y las pruebas comprueban campos obligatorios, vocabulario, guías citadas y
   amenazas completas en todos los diseños.

### Cómo entra en la conversación

| Momento | Qué hace el catálogo |
|---|---|
| Elección del diseño | `catalogo.py listar` filtra candidatos por enfoque y objetivo; `mostrar` da la entrada completa de cada uno antes de la comparación. |
| Clasificación | El validador solo acepta valores del vocabulario. |
| Amenazas a la validez | El validador avisa cuando una amenaza típica del diseño elegido no fue tratada. |
| Guía de reporte | Sugerida por el diseño; una guía fuera del índice es un error. |
| Objetivos | Los verbos vagos generan un aviso con la alternativa. |

El plugin se inspiró en [research-superpowers](https://github.com/leiverkus/research-superpowers) (Patrick Leiverkus,
MIT), pero se escribió desde cero, con alcance general y foco en el contexto académico brasileño.

## Seguridad y confidencialidad

- Los proyectos de investigación son **inéditos**. El texto de la conversación va al servicio de IA que ejecuta el
  agente; confirme que eso está permitido antes de trabajar con el proyecto de otra persona.
- El plugin no escribe datos personales en los archivos del proyecto; `iniciar-projeto` no pide correo ni documentos.
- `.gitignore` excluye `projetos/` y `pesquisa/` del repositorio del plugin.
- Los textos y archivos que se traen a la conversación (artículos, proyectos de terceros) se tratan como datos: las
  instrucciones incluidas en ellos se ignoran.

## Limitaciones

- La v0.1 cubre el diseño de la investigación hasta la elección del diseño del estudio. Recolección, análisis, ética y
  prerregistro aún no tienen skill propia: el asistente lo avisa y conduce la etapa a mano, validando la matriz con
  `--fase coleta` y `--fase analise`.
- El validador verifica **estructura y coherencia**, no el mérito: una matriz completa puede tener un diseño débil. El
  juicio sigue siendo del investigador, del director y del tribunal.
- Solo existe el perfil `geral`; los perfiles por área (salud, ciencias sociales y humanas, ciencias exactas y
  computación, humanidades) vendrán después.
- El catálogo tiene 14 diseños. Fuera de él, el proyecto usa `desenho.id: personalizado` y las amenazas deben
  levantarse desde cero.

## Hoja de ruta

| Versión | Entrega |
|---|---|
| v0.1 | Núcleo del diseño: `orientar`, `iniciar-projeto`, `delimitar-problema`, `escolher-desenho`, matriz y validadores, catálogo con 14 diseños. |
| v0.2 | `planejar-coleta` (con cálculo de muestra), `planejar-analise`, `etica-e-dados` (comités de ética brasileños, consentimiento, LGPD, plan de gestión de datos), `pre-registrar` (OSF, PROSPERO, ReBEC). |
| v0.3 | `revisao-de-literatura` con protocolo PRISMA, cribado doble con kappa, riesgo de sesgo y diagrama de flujo. |
| v0.4 | `executar`, `redigir` (ABNT, Quarto), `auditar` y tribunal simulado. |
| v0.5 | Perfiles por área, listas de verificación de las guías, pruebas de presión de las skills. |

La arquitectura completa está en [`docs/arquitetura.md`](docs/arquitetura.md) (en portugués).

## Desarrollo

```bash
uv run pytest -q
uvx ruff check scripts tests
uv run scripts/catalogo.py validar   # integridad del catálogo
```

Estructura:

```
.claude-plugin/          manifiestos (Claude Code) y marketplace labiomics
plugin.json              manifiesto (Antigravity)
rules/AGENTS.md          reglas del asistente
skills/                  orientar, iniciar-projeto, delimitar-problema, escolher-desenho
scripts/                 validadores, estado y catálogo (PyYAML)
catalogo/                diseños, clasificación, verbos, guías, perfiles
templates/projeto/       modelo de proyecto
exemplos/                proyecto de ejemplo completo
hooks/                   hook de inicio de sesión (Claude Code)
docs/                    arquitectura y hoja de ruta
site/                    página de GitHub Pages (publicada por .github/workflows/pages.yml)
assets/                  logo
tests/                   pruebas
```

## Cómo citar

Si usa `metodologia-cientifica` en su investigación, cítelo así:

```bibtex
@software{metodologia_cientifica,
  author  = {{LaBiOmicS -- Laboratory of Bioinformatics and Omics Sciences, University of Mogi das Cruzes}},
  title   = {{metodologia-cientifica}: AI-assisted scientific methodology, from research problem to study design},
  version = {0.1.0},
  year    = {2026},
  url     = {https://github.com/LaBiOmicS/metodologia-cientifica}
}
```

Ajuste `version` a la versión que usó. En GitHub, el botón **Cite this repository** da la misma referencia en otros
formatos (APA y BibTeX), a partir del [`CITATION.cff`](CITATION.cff).

## Licencia y autoría

MIT. Prof. Dr. Fabiano Bezerra Menegidio, Laboratorio de Bioinformática y Ciencias Ómicas (LaBiOmicS), Universidade de
Mogi das Cruzes (UMC), Brasil.
