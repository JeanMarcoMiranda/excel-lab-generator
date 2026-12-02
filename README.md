# Generador de laboratorios y planillas (Excel + openpyxl)

Genera los libros `.xlsx` del curso **Curso de ejemplo (Institución)** y las
**planillas de notas** por curso/sección. Todo lo generado vive en `salida/`
(ignorado por git, no se commitea).

> Guía completa de uso: [`GUIA_USO.md`](GUIA_USO.md).

## Instalación

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt        # runtime: openpyxl
.venv/bin/pip install -r requirements-dev.txt    # dev: pytest + ruff
```

> Nota: el `.venv` del entorno de trabajo es Python 3.9, por eso
> `verificar.py` ejecuta los scripts de la skill con el `python3` del
> sistema (>= 3.10). Detalle en `AGENTS.md`.

## Uso

```bash
.venv/bin/python main.py --laboratorios --semana 06 --verificar  # un lab (uso diario)
.venv/bin/python main.py --laboratorios --todos --verificar      # todos los labs (solo explícito)
.venv/bin/python main.py --planillas                             # solo planillas
.venv/bin/python main.py --listar                                # semanas registradas
.venv/bin/python main.py --salida /tmp/demo --planillas
```

> `--laboratorios` requiere selector: `--semana XX` (repetible) o `--todos`.
> Sin flags el CLI falla con ayuda en vez de regenerar todo por accidente.

Atajos `make`: `lab SEMANA=06` (un lab), `labs` (todos), `verificar`
(solo verifica lo ya generado), `test`, `lint`, `preview` (PDF en
`salida/preview/` para revisión visual), `diff A=... B=...` (requiere `xl`).
Agrega `VERIFY=1` a `lab`/`labs` para verificar al generar
(ej. `make lab SEMANA=06 VERIFY=1`).

## Estructura

```text
main.py                  # CLI (laboratorios + planillas + verificación)
verificar.py             # Nivel 1 estático + assert de puntos + Nivel 2 LibreOffice
config/estilos.py        # TEMA_LAB / TEMA_PLANILLA (únicos estilos permitidos)
config/settings.py       # rutas + asegurar_directorios()
modulos/helpers.py       # constructores de hoja (reciben un Tema)
modulos/registro.py      # autodescubrimiento semanaXX.py / actividadXX.py
modulos/laboratorios/    # una semana por archivo + api.py (REGISTRO_SEMANAS automático)
modulos/actividades/     # una actividad por archivo + api.py (REGISTRO_ACTIVIDADES automático)
modulos/planillas/       # generador desde datos/alumnos/<curso>/<seccion>.json
datos/alumnos/           # JSON reales de alumnos (no versionados)
datos/ejemplos/alumnos/  # JSON ficticio de referencia (tests)
tests/                   # pytest
```

## Agregar una semana

1. Duplica `modulos/laboratorios/semana05.py` como `semana0X.py` (referencia
   de convenciones). Usa solo `modulos.laboratorios.api` (`pie_semana` vía tu
   `pie(...)` local, `finalizar_hoja` por hoja, `ensamblar_libro` al final).
2. No hay que registrarla: `REGISTRO_SEMANAS` se arma solo a partir de los archivos `semanaXX.py` (`modulos/registro.py`); basta con que el módulo defina `crear_semana_0X(output_dir=...)`.
3. Genera y verifica: `.venv/bin/python main.py --laboratorios --semana 0X --verificar`.
4. Revisa el PDF con `make preview`.

## Agregar una planilla

1. Crea `datos/alumnos/<codigo_curso>/<seccion>.json` (`curso`,
   `codigo_curso`, `seccion`, `alumnos` con `codigo` único y
   `nombre_completo` no vacío). Copia el formato de
   `datos/ejemplos/alumnos/`; los JSON reales quedan fuera de git
   (`.gitignore`) porque contienen datos personales.
2. Si el curso tiene estructura propia, regístrala en `esquema_para_curso()`
   (`modulos/planillas/generador.py`).
3. Genera y verifica: `.venv/bin/python main.py --planillas --verificar`.

## Errores de celda intencionales

Algunos laboratorios muestran errores de Excel **a propósito** (valor
pedagógico, p. ej. la bitácora de errores de la semana 02 o el `#N/A` de la
BUSCARV sin `SI.ERROR` en la semana 06). `verificar.py` los tolera solo si
están registrados en `ERRORES_ESPERADOS`:

```python
ERRORES_ESPERADOS = {
    "Laboratorio_Semana06_ProcesamientoDatos.xlsx": {
        ("99_Solucionario_Docente", "C29"): "#N/A",  # por qué es intencional
    },
}
```

Receta: si tu ejercicio necesita mostrar un error (`#DIV/0!`, `#N/A`,
`#REF!`), añade la entrada con un comentario que explique el motivo
pedagógico y vuelve a correr la verificación. Cualquier otro `error_value`
bloquea.

## Ramas (gitflow)

`main` (estable) ← `develop` ← `feature/*` / `docs/*`. Detalle de trabajo
interno para agentes en `AGENTS.md`.
