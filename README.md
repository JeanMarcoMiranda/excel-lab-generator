# Excel Lab Generator

Generador de material docente en Excel con Python y [openpyxl](https://openpyxl.readthedocs.io/):
**laboratorios** con guía y solucionario, **actividades en clase** y **planillas de
notas**. El material se describe en código (datasets, ejercicios y puntajes) y el
motor produce libros `.xlsx` consistentes, verificados y listos para distribuir.

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![openpyxl](https://img.shields.io/badge/openpyxl-3.1.5-green)
![tests](https://img.shields.io/badge/tests-pytest-informational)
![lint](https://img.shields.io/badge/lint-ruff-informational)

---

## Características

- **Laboratorios completos**: hoja de guía, hojas de ejercicio con celdas de trabajo
  resaltadas y un solucionario docente separado.
- **Actividades en clase**: libros cortos con dataset y zonas de respuesta, sin guía.
- **Planillas de notas** por curso y sección a partir de JSON, con esquemas de
  evaluación configurables y fórmulas de puntos acumulados.
- **Puntajes con una sola fuente de verdad**: cada laboratorio declara sus puntajes una
  vez; guía, hojas y solucionario se derivan de ahí y se validan automáticamente.
- **Registro automático**: agregar material es crear un archivo; no hay listas que
  mantener a mano.
- **Estilo uniforme**: temas centralizados y helpers de construcción de hojas.
- **Verificación**: inspección estática de fórmulas, comprobación de las fórmulas de
  planillas, recálculo con LibreOffice y vista previa en PDF.
- **Contenido separado del motor**: el material real vive fuera del repositorio;
  el repositorio trae solo ejemplos ficticios.

## Requisitos

| Herramienta | Uso | Obligatoria |
|---|---|---|
| Python 3.9+ | Motor y tests | Sí |
| `openpyxl` 3.1.5 | Generación de libros | Sí |
| `pytest`, `ruff` | Tests y lint | Solo desarrollo |
| Python 3.10+ del sistema | Scripts de verificación incluidos en `.opencode/skills/minimax-xlsx` (MIT) | Para `--verificar` |
| LibreOffice (`soffice`) | Recálculo y vista previa PDF | Opcional |
| [`xl`](https://pypi.org/project/xl-agent-cli/) | Diff celda a celda | Opcional |

## Instalación

```bash
git clone <url-del-repositorio>
cd excel-lab-generator
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt       # runtime
.venv/bin/pip install -r requirements-dev.txt   # desarrollo (pytest, ruff)
```

## Inicio rápido

Un clon recién descargado funciona con el material de `ejemplos/`:

```bash
make lab SEMANA=01 VERIFY=1     # laboratorio de ejemplo + verificación
make actividad SEMANA=01        # actividad de ejemplo
make planillas                  # planilla con alumnos ficticios
make test                       # suite de tests
```

Los libros se escriben en `salida/` (no versionado):

```
salida/
├── laboratorios/   Laboratorio_SemanaXX_*.xlsx
├── actividades/    Actividad_SemanaXX_*.xlsx
├── planillas/      <codigo_curso>/planilla_<seccion>.xlsx
└── preview/        PDF de revisión visual (make preview)
```

## Contenido propio

El motor genera lo que define un **paquete de contenido**. Usa `contenido/` si
existe (está en `.gitignore`); si no, usa `ejemplos/`. La variable de entorno
`EXCEL_LAB_CONTENIDO` permite forzar uno u otro.

Para empezar con tu material, copia la estructura de `ejemplos/`:

```bash
cp -R ejemplos contenido
```

```
contenido/
├── __init__.py
├── curso.json          # nombre del curso e institución (pie de página)
├── laboratorios/       # semanaXX.py  → crear_semana_XX(output_dir=...)
├── actividades/        # actividadXX.py → crear_actividad_XX(output_dir=...)
├── enunciados/         # enunciados de las actividades (Markdown)
├── planillas.py        # ESQUEMAS = {codigo_curso: EsquemaPlanilla}
├── verificacion.py     # ERRORES_ESPERADOS intencionales
└── tests/              # tests propios del contenido (opcional)
```

> **Privacidad.** `contenido/` (material, solucionarios y claves) y
> `datos/alumnos/**/*.json` (datos personales) nunca se versionan. Respáldalos por
> separado, por ejemplo en un repositorio privado.

## Uso

### CLI

```bash
.venv/bin/python main.py --laboratorios --semana 01 [--semana 02 ...] [--verificar]
.venv/bin/python main.py --laboratorios --todos
.venv/bin/python main.py --actividades --semana 01
.venv/bin/python main.py --planillas
.venv/bin/python main.py --listar
```

| Opción | Descripción |
|---|---|
| `--laboratorios` / `--actividades` | Qué generar. Exigen un selector: `--semana XX` (repetible) o `--todos`. |
| `--planillas` | Una planilla por cada JSON de alumnos. |
| `--verificar` | Verifica lo generado (`--no-recalc` omite LibreOffice; `--preview` genera PDF). |
| `--listar` | Muestra las semanas de laboratorio disponibles. |
| `--salida DIR` | Directorio base de salida (por defecto `salida/`). |
| `-q` / `-v` | Menos o más detalle en el log. |

Sin selector, el CLI se detiene con un mensaje de ayuda en lugar de regenerar todo.

### Makefile

| Objetivo | Acción |
|---|---|
| `make lab SEMANA=XX [VERIFY=1]` | Un laboratorio |
| `make labs [VERIFY=1]` | Todos los laboratorios |
| `make actividad SEMANA=XX [VERIFY=1]` | Una actividad |
| `make actividades [VERIFY=1]` | Todas las actividades |
| `make planillas [VERIFY=1]` | Planillas de notas |
| `make verificar` | Verifica lo ya generado en `salida/` |
| `make preview` | Renderiza cada libro a PDF |
| `make diff A=... B=...` | Compara dos libros celda a celda |
| `make test` / `make lint` | Tests y lint |

## Crear material

Las recetas detalladas están en la [guía de uso](GUIA_USO.md). En resumen:

**Laboratorio.** Crea `contenido/laboratorios/semanaXX.py` a partir del ejemplo.
Declara `PUNTAJES` (suma 20), arma la guía, las hojas de ejercicio y el
solucionario con los helpers de `modulos.laboratorios.api` y expón
`crear_semana_XX(output_dir=...)`. No hace falta registrarlo.

**Actividad.** Crea `contenido/actividades/actividadXX.py` con los helpers de
`modulos.actividades.api`, valida el dataset contra los valores esperados y expón
`crear_actividad_XX(output_dir=...)`. Redacta su enunciado en `contenido/enunciados/`.

**Planilla.** Agrega `datos/alumnos/<codigo_curso>/<seccion>.json`. Si el curso
necesita columnas propias, registra su esquema en `contenido/planillas.py`.

## Estructura del proyecto

```
├── main.py                 CLI
├── verificar.py            Verificación de los libros generados
├── config/
│   ├── settings.py         Rutas y selección del paquete de contenido
│   └── estilos.py          Temas y formatos numéricos (única fuente de estilos)
├── modulos/
│   ├── helpers.py          Construcción de hojas (independiente del tema)
│   ├── contenido.py        Acceso al contenido activo (curso, esquemas, errores)
│   ├── registro.py         Descubrimiento automático de semanas y actividades
│   ├── laboratorios/api.py Interfaz para laboratorios (helpers, puntajes, ensamblado)
│   ├── actividades/api.py  Interfaz para actividades
│   └── planillas/          Planillas desde JSON y desde exportes del aula virtual
├── ejemplos/               Contenido ficticio de referencia
├── datos/alumnos/          JSON de alumnos (solo locales)
└── tests/                  Tests del motor
```

## Verificación

`--verificar` (o `make verificar`) aplica varios controles sobre cada libro:

1. **Estático**: busca errores de fórmula cacheados, referencias a hojas inexistentes
   y celdas malformadas. Las funciones en español aparecen como avisos, no como errores.
2. **Planillas**: recalcula la fórmula de puntos esperada y la compara con la escrita.
3. **Dinámico**: recalcula las planillas con LibreOffice.
4. **Visual**: `make preview` genera un PDF por libro para revisarlo.

Los errores mostrados a propósito, con fines didácticos, se declaran en
`ERRORES_ESPERADOS` del paquete de contenido; cualquier otro bloquea la verificación.

## Desarrollo

```bash
make test   # tests del motor (+ contenido/tests si existe)
make lint   # ruff
```

- Código, documentación y mensajes de commit en español.
- Commits con prefijo convencional (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`).
- Flujo gitflow: `feature/*` → `develop` → `release/*` → `main`.
- Las pautas para asistentes de código están en [`AGENTS.md`](AGENTS.md) y los
  cambios por versión, en [`CHANGELOG.md`](CHANGELOG.md).
