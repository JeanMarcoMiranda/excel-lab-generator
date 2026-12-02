# Changelog

Cambios notables del proyecto. Las versiones siguen el flujo gitflow
(`release/x.y` → `main` con tag `vx.y`).

## [1.3] - 2026-12-02

### Cambiado
- El repositorio pasa a ser un **motor genérico**: el material real se lee de un
  paquete de contenido local (`contenido/`, no versionado) y el repositorio trae
  solo `ejemplos/` con material ficticio.
- El pie de página toma el nombre del curso y la institución de `curso.json`.
- Los esquemas de planilla y los errores intencionales se declaran en el paquete
  de contenido (`planillas.py`, `verificacion.py`).
- `make planillas` usa los alumnos de ejemplo cuando no hay datos reales.
- Documentación reescrita de forma general (README, guía de uso, AGENTS).

### Agregado
- Puntajes declarados una sola vez por laboratorio (`PUNTAJES`), con validación
  por ejercicio (`validar_puntajes`) y un test que contrasta guía, hojas y solucionario.
- Laboratorio, actividad, esquema de planilla, alumnos y plantilla de enunciado de ejemplo.
- Tests de las planillas generadas desde exportes del aula virtual.

## [1.2] - 2026-12-02

### Agregado
- Actividades en clase: libros cortos con dataset y celdas de trabajo, con su CLI
  (`--actividades`) y atajos de Make.
- Generación selectiva con selector obligatorio (`--semana XX` o `--todos`).
- Helper `zona_codigo` para transcribir procedimientos de código.
- Planillas desde exportes del aula virtual.
- Guía de uso.

### Cambiado
- Registro automático de semanas y actividades (`modulos/registro.py`).
- Interfaz propia para actividades (`modulos/actividades/api.py`).
- Tests parametrizados sobre los registros.

### Corregido
- Ajustes de contenido y diseño en varios laboratorios.

### Seguridad
- Los datos de alumnos dejan de versionarse; los tests usan datos ficticios.

## [1.1] - 2026-09-28

- Base técnica: tests, registro único de semanas y corrección de anchos.
- Interfaz común de laboratorios (`modulos/laboratorios/api.py`).
- CLI extendida, logging, lint con ruff, dependencias fijadas y README.
