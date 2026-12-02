# Changelog

Cambios notables del proyecto. Las versiones siguen el flujo gitflow
(`release/x.y` → `main` con tag `vx.y`).

## [1.2] - 2026-12-02

### Agregado
- Laboratorios de las semanas 07 a 15 (guía, hojas de ejercicio y
  solucionario docente, 20 pts cada uno).
- Actividades en clase de las semanas 07 a 15 (`modulos/actividades/`):
  libros cortos con dataset y celdas amarillas, sin guía ni solucionario.
  Enunciados para LMS en `actividadXX.md`.
- CLI `--actividades` con selector requerido (`--semana XX` o `--todos`) y
  atajos `make actividad SEMANA=XX` / `make actividades`.
- Generación selectiva de laboratorios: `--laboratorios` exige `--semana XX`
  o `--todos` (`make lab SEMANA=XX` / `make labs`).
- Helper `zona_codigo` para transcribir procedimientos VBA.
- Planillas de actividades en clase y de notas desde exportes de LMS
  (`modulos/planillas/actividades_clase.py`, `notas_curso.py`).
- Guía de uso (`GUIA_USO.md`).

### Cambiado
- Registro automático de semanas y actividades (`modulos/registro.py`):
  agregar una semana o actividad es solo crear su archivo.
- Las actividades usan su propia interfaz (`modulos/actividades/api.py`)
  con un único `ensamblar_actividad`.
- Tests parametrizados sobre los registros (80 tests).

### Corregido
- Contenido y diseño de las semanas 02 a 06 (formatos, anchos de
  encabezado, print_area, textos de la guía).

### Seguridad
- Los datos reales de alumnos (`datos/alumnos/**/*.json`) dejan de
  versionarse y se eliminaron del historial. Los tests usan un JSON
  ficticio en `datos/ejemplos/alumnos/`.

## [1.1] - 2026-09-28

- Base técnica: tests, registro único de semanas y corrección de anchos.
- Refactor de laboratorios con `modulos/laboratorios/api.py`.
- CLI extendida, logging, lint con ruff, pins de dependencias y README.
