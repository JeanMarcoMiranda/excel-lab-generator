# AGENTS.md

Generador de libros Excel con openpyxl: laboratorios de curso y planillas de notas.

## Comandos

- Ejecutar desde la raíz del repo (los imports son top-level: `config.*`, `modulos.*`, no hay paquete instalado): `.venv/bin/python main.py`
- Flags: `--laboratorios` (hojas de práctica semana 02/03), `--planillas` (planillas de notas); sin flags genera ambos.
- Solo hay una dependencia: `openpyxl` (requirements.txt). No hay tests ni lint; la verificación es ejecutar el generador y abrir el `.xlsx` resultante en `salida/`.

## Estructura

- `config/estilos.py`: temas centrales `Tema` (`TEMA_LAB`, `TEMA_PLANILLA`) + formatos numéricos. Regla del repo: **ningún módulo define sus propios estilos**; se importan de aquí.
- `modulos/helpers.py`: funciones compartidas de construcción de hojas; todas reciben un `Tema`.
- `modulos/laboratorios/`: un archivo por semana (`semana02.py`, `semana03.py`), cada uno con `crear_semana_XX(...)`.
- `modulos/planillas/generador.py`: genera planillas desde JSON en `datos/alumnos/`.

## Planillas

- Datos: `datos/alumnos/<codigo_curso>/<seccion>.json`. Campos obligatorios (validados en `cargar_datos_curso`): `curso`, `codigo_curso`, `seccion`, `alumnos`; cada alumno usa `codigo` y `nombre_completo` (el `seccion` de cada alumno es opcional).
- Cada JSON produce `salida/planillas/<codigo_curso>/planilla_<seccion>.xlsx` (`salida/` está en `.gitignore`, no commitear).
- Esquema por curso: un curso con estructura propia se registra en `esquema_para_curso(codigo_curso)` dentro de `generador.py` devolviendo `EsquemaPlanilla` (dataclasses `EsquemaPlanilla` → `HojaPlanilla` → `BloqueEvaluacion`). Sin registro se usa el esquema genérico. Para agregar un esquema nuevo hay que registrar el `codigo_curso` ahí.
- La celda de puntos acumulados (`bloques_puntos` + `puntos`) es una fórmula Excel construida con literales (`_formula_puntos_tareas`): al cambiar cantidad/orden de bloques o etiquetas las fórmulas se rompen en silencio (solo se ven al abrir en Excel).

## Convenciones

- Código, docstrings, nombres de campos y labels en español.
- Laboratorio: las instrucciones viven solo en la hoja `00_Guia_Laboratorio`; las hojas de ejercicios llevan solo tabla + celdas de trabajo amarillas (`celda_entrada`); `99_Solucionario_Docente` es solo para el docente. `semana02.py` hace `assert` de puntaje total == 20.
- Commits en español con prefijo convencional (`feat:`, `fix:`, ...).