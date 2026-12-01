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
el proyecto de investigación del tema al plan congelado (diseño, muestra, análisis, ética y prerregistro) y
verifica, **con un script**, que el proyecto esté articulado: cada objetivo con sus variables, cada variable con su
instrumento, cada hipótesis con su análisis, cada muestra con su cálculo.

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
- [Pruebas y validación](#pruebas-y-validación)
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
| `planejar-coleta` | Población, criterios de elegibilidad, técnica de muestreo, tamaño de la muestra (cálculo con `calc_amostra.py` o saturación), instrumentos con evidencias de validez y procedimientos. | `validar_matriz.py --fase coleta` sin errores (el cálculo se rehace) y aprobación del usuario |
| `planejar-analise` | Un análisis por objetivo e hipótesis; plan estadístico (alfa, multiplicidad, datos faltantes, sensibilidad, tamaño del efecto) o cualitativo (método, codificación, criterios de rigor); integración en los métodos mixtos. | `validar_matriz.py --fase analise` sin errores y aprobación del usuario |
| `etica-e-dados` | Comité de ética en investigación (CEP), comité de ética en el uso de animales (CEUA) o dispensa con base legal; riesgos; consentimiento (TCLE) y asentimiento (TALE) a partir de modelos; LGPD; plan de gestión de datos; registro de ensayo clínico. | `validar_etica.py` sin errores y aprobación del usuario |
| `pre-registrar` | Congela el plan con un hash SHA-256, genera el borrador para OSF, AsPredicted, PROSPERO o ReBEC y luego verifica que cada cambio se haya registrado como desvío. | aprobación explícita; `congelar.py --verificar` sin errores |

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
- **Recolección:** muestra sin población, criterio de inclusión, técnica de muestreo o método de tamaño; `n` menor que
  el recalculado a partir de los parámetros registrados; cálculo sin pérdidas o, en conglomerados, sin efecto de
  diseño; saturación sin criterio; variable sin instrumento; escala sin evidencias de validez; instrumento sin
  procedimiento.
- **Análisis:** objetivo o hipótesis confirmatoria sin análisis; análisis confirmatorio sin tamaño del efecto; varias
  pruebas confirmatorias sin control de la multiplicidad; plan sin estrategia para datos faltantes o sin análisis de
  sensibilidad; hipótesis confirmatoria sin cálculo de muestra; plan cualitativo sin método nombrado, codificación,
  criterios de rigor o reflexividad; método mixto sin punto de integración.
- **Ética:** investigación con seres humanos sin CEP ni dispensa con base legal; animales sin CEUA; "sin riesgo";
  menores sin asentimiento (TALE); consentimiento (TCLE) sin los elementos de la Res. 466/2012; datos personales sin
  base legal de la LGPD o sin seudonimización; conservación de los datos por menos de 5 años; ensayo clínico sin
  registro.
- **Prerregistro:** cambio en el plan congelado sin la línea correspondiente en `registro/desvios.log`; copia congelada
  editada; hipótesis confirmatoria modificada después del congelamiento.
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
    VD -->|ok| C["4 · planejar-coleta<br/>muestra, cálculo,<br/>instrumentos"]
    C --> VC{"validar_matriz<br/>--fase coleta"}
    VC -->|vacíos| C
    VC -->|ok| A["5 · planejar-analise<br/>plan estadístico<br/>o cualitativo"]
    A --> VA{"validar_matriz<br/>--fase analise"}
    VA -->|vacíos| A
    VA -->|ok| E["6 · etica-e-dados<br/>CEP, TCLE, LGPD,<br/>gestión de datos"]
    E --> VE{"validar_etica"}
    VE -->|vacíos| E
    VE -->|ok| R["7 · pre-registrar<br/>congelar con hash,<br/>OSF, PROSPERO, ReBEC"]
    R --> N["Próximas fases<br/>(revisión, ejecución,<br/>redacción, tribunal)"]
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
- "¿Cuántos participantes necesito? Quiero detectar un riesgo relativo de 1,5"
- "¿Qué prueba estadística responde a mi hipótesis?"
- "¿Tengo que pasar por el comité de ética? Ayúdame con el consentimiento informado"
- "Quiero prerregistrar en OSF antes de recolectar los datos"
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
uv run scripts/calc_amostra.py duas-proporcoes --p1 0.08 --rr 1.8 --perdas 0.2 --deff 1.5
uv run scripts/calc_amostra.py duas-medias --d 0.5 --poder 0.9 --formato yaml   # bloque para la matriz
uv run scripts/validar_etica.py mi-proyecto/
uv run scripts/congelar.py mi-proyecto/ --aprovado-por "Investigadora y director"
uv run scripts/congelar.py mi-proyecto/ --verificar                   # desvíos desde el congelamiento
uv run scripts/exportar_preregistro.py mi-proyecto/ --modelo osf
```

`calc_amostra.py` usa solo la biblioteca estándar y cubre la estimación de una proporción o una media (con corrección
para población finita), la comparación de dos proporciones (por p2, riesgo relativo u odds ratio, fórmula de Fleiss),
la comparación de dos medias (diferencia y desviación estándar o d de Cohen, con la corrección de Guenther, y ajuste
por la línea de base con `--r2`) y la correlación (z de Fisher), con pérdidas, efecto de diseño (directo o a partir de
la correlación intraclase, `--icc` y `--m`) y grupos de tamaños distintos. La salida trae la frase lista
para el capítulo de métodos y el comando que reproduce el cálculo.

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
| `matriz.yaml` | Matriz de congruencia: problema → pregunta → objetivos → hipótesis → variables → muestra y recolección → análisis y planes. | todas |
| `desenho.yaml` | Clasificación, diseño elegido y alternativas descartadas, amenazas a la validez con mitigación, guía de reporte, limitaciones asumidas. | escolher-desenho |
| `registro/diario.md` | Decisiones metodológicas, con el motivo y las alternativas. | todas |
| `planejamento/etica/` | `etica.yaml`, borradores de TCLE, TALE y plan de gestión de datos. | etica-e-dados |
| `pre-registro/` | `matriz-congelada.yaml`, `congelamento.yaml` (hashes, aprobación, registro público) y borradores de prerregistro. | pre-registrar |
| `registro/desvios.log` | Desvíos respecto del plan congelado, un ítem por línea. | después del prerregistro |
| `fontes/`, `dados/`, `analise/`, `texto/` | Carpetas de las próximas fases. | — |

Un proyecto de ejemplo completo (una cohorte sobre tiempo de pantalla y síntomas depresivos en adolescentes) está en
`exemplos/coorte-tela-adolescentes/` y pasa todas las fases, del problema al plan congelado, con cálculo de muestra,
plan de análisis, TCLE, TALE, plan de gestión de datos y borrador de prerregistro en OSF.

## Catálogo metodológico

El asistente no elige diseños de memoria: vienen de `catalogo/`, en YAML, instalado con el plugin.

| Archivo | Contenido |
|---|---|
| `desenhos/*.yaml` | 14 diseños: ensayo clínico aleatorizado, cuasiexperimento, cohorte, casos y controles, transversal, encuesta, estudio de caso, estudio cualitativo con entrevistas, teoría fundamentada, investigación-acción, design science, experimento computacional, revisión sistemática, métodos mixtos secuenciales. |
| `classificacao.yaml` | Naturaleza, enfoque, objetivos y procedimientos; tipos de validez; papeles y escalas de variables; estructuras de pregunta; tipos de hipótesis; técnicas de muestreo; métodos de tamaño de muestra, de multiplicidad y de datos faltantes; métodos de análisis cualitativo; criterios de rigor. |
| `verbos-objetivos.yaml` | Verbos por nivel de la taxonomía de Bloom revisada y verbos vagos, con la alternativa. |
| `diretrizes/indice.yaml` | 12 guías de reporte (CONSORT, TREND, STROBE, CROSS, CHERRIES, COREQ, SRQR, GRAMMS, PRISMA, PRISMA-ScR, ACM SIGSOFT, CARE). |
| `perfis/geral.yaml` | Bases de búsqueda, normas (ABNT, APA, Vancouver) y exigencias éticas brasileñas. |
| `etica/brasil.yaml` | Paráfrasis de las reglas brasileñas: comités, bases de dispensa de la Res. 510/2016, niveles de riesgo, formas de consentimiento, grupos vulnerables, elementos del TCLE, bases legales de la LGPD, plazo mínimo de conservación. |
| `pre-registro/*.yaml` | Modelos OSF, AsPredicted, PROSPERO y ReBEC: las preguntas (parafraseadas) y de dónde sale la respuesta en cada archivo del proyecto. |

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

## Pruebas y validación

El plugin se probó como lo usaría un estudiante: tres estudiantes ficticios empezaron desde cero, en una carpeta vacía,
conversando con la IA y aprobando sus propuestas. Al final, los archivos generados se verificaron de nuevo con los
validadores, fuera de la conversación.

| Estudio | Dónde | Qué hizo el plugin | Verificación independiente |
|---|---|---|---|
| Cuasiexperimento: enseñanza híbrida y desempeño en matemáticas en la secundaria (maestría) | Claude Code | las siete fases, del tema al plan congelado; efecto mínimo detectable con escuelas como conglomerados; dispensa del consentimiento y del asentimiento justificada para datos secundarios de menores; congelamiento solo después de la aprobación; cambio exigido por el comité de ética registrado como desvío | 0 errores; 2 problemas encontrados y corregidos en la 0.2.1 |
| Cualitativo: el duelo de enfermeras de UCI, con entrevistas (maestría) | Claude Code | supuestos en lugar de hipótesis; muestra intencional con criterio de saturación definido antes de la recolección; análisis temático reflexivo sin concordancia entre codificadores, coherente con el método; consentimiento y plan de gestión de datos | 0 errores, 1 aviso (campos del consentimiento que solo la estudiante puede llenar) |
| Transversal: ansiedad en estudiantes de medicina (trabajo de grado) | Antigravity, modelo Gemini | estudio descriptivo sin hipótesis forzada; muestra para prevalencia con población finita (600 alumnos) y pérdidas, 235 participantes; sorteo estratificado por ciclo; consentimiento para un cuestionario anónimo en línea; aviso de que falta la validación del GAD-7 | 0 errores, avisos legítimos (validación del GAD-7, campos del consentimiento) |

En todos los estudios el asistente siguió la etapa correcta en cada mensaje, corrió el validador antes de avanzar,
pidió aprobación antes de congelar y señaló pendientes sin inventar datos. En Antigravity la prueba corre con
`agy -p --sandbox`, que permite al agente ejecutar los scripts del plugin sin pedir permiso en cada comando.

Además, en cada cambio del código:

- `pytest`, 137 pruebas: validadores, cálculo de muestra contra valores de referencia publicados (Cochran 385; dos
  medias con d = 0,5, 64 por grupo; correlación r = 0,3, 85), ética, congelamiento y desvíos, estado del proyecto,
  manifiestos y coherencia entre skills y scripts;
- el CI corre las pruebas, el proyecto de ejemplo en todas las fases y el hook de inicio de sesión en **Linux, Windows
  y macOS**;
- `agy plugin validate --strict` aprueba el manifiesto de Antigravity;
- el sitio se verifica con Playwright en tres idiomas, tema claro y oscuro y anchos de 320 a 1280 px.

Los problemas encontrados por estas pruebas y sus correcciones están en el [CHANGELOG](CHANGELOG.md). Las pruebas
muestran que el plugin conduce el proyecto y verifica su coherencia; la calidad científica del texto sigue con el
investigador y el director.

## Limitaciones

- La v0.2 cubre la planificación hasta el plan congelado. Revisión de la literatura, ejecución, redacción y tribunal
  aún no tienen skill propia.
- El cálculo de muestra cubre los casos más comunes, por aproximación normal. Para ANOVA, regresión múltiple,
  supervivencia o modelos multinivel, use G*Power o un equivalente y declare `calculo: {tipo: externo}`; el validador
  no lo vuelve a verificar.
- El plan ético se verifica en cuanto a su coherencia; **no sustituye el dictamen** del CEP o de la CEUA. Las normas
  están parafraseadas en el catálogo; consulte el texto oficial y el modelo de TCLE que exige su institución.
- Los modelos de prerregistro son paráfrasis de los formularios; el plugin genera el borrador, pero no envía nada.
- El validador verifica **estructura y coherencia**, no el mérito: una matriz completa puede tener un diseño débil. El
  juicio sigue siendo del investigador, del director y del tribunal.
- Solo existe el perfil `geral`; los perfiles por área (salud, ciencias sociales y humanas, ciencias exactas y
  computación, humanidades) vendrán después.
- El catálogo tiene 14 diseños. Fuera de él, el proyecto usa `desenho.id: personalizado` y las amenazas deben
  levantarse desde cero.

## Hoja de ruta

| Versión | Entrega |
|---|---|
| v0.1 ✓ | Núcleo del diseño: `orientar`, `iniciar-projeto`, `delimitar-problema`, `escolher-desenho`, matriz y validadores, catálogo con 14 diseños. |
| v0.2 ✓ | `planejar-coleta` (con cálculo de muestra), `planejar-analise`, `etica-e-dados` (comités de ética brasileños, consentimiento, LGPD, plan de gestión de datos), `pre-registrar` (OSF, PROSPERO, ReBEC). |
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
skills/                  orientar, iniciar-projeto, delimitar-problema, escolher-desenho,
                         planejar-coleta, planejar-analise, etica-e-dados, pre-registrar
scripts/                 validadores, estado, catálogo, cálculo de muestra, congelamiento y prerregistro
catalogo/                diseños, clasificación, verbos, guías, perfiles, ética, modelos de prerregistro
templates/projeto/       modelo de proyecto
templates/documentos/    modelos de TCLE, TALE y plan de gestión de datos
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
  title   = {{metodologia-cientifica}: AI-assisted scientific methodology, from research problem to a preregistered study plan},
  version = {0.2.3},
  year    = {2026},
  url     = {https://github.com/LaBiOmicS/metodologia-cientifica}
}
```

Ajuste `version` a la versión que usó. En GitHub, el botón **Cite this repository** da la misma referencia en otros
formatos (APA y BibTeX), a partir del [`CITATION.cff`](CITATION.cff).

## Licencia y autoría

MIT. Prof. Dr. Fabiano Bezerra Menegidio, Laboratorio de Bioinformática y Ciencias Ómicas (LaBiOmicS), Universidade de
Mogi das Cruzes (UMC), Brasil.
