# AGENTS.md

Generador de libros Excel con openpyxl: laboratorios de curso, actividades en clase y planillas de notas.

## Comandos

- Ejecutar desde la raíz del repo (los imports son top-level: `config.*`, `modulos.*`, no hay paquete instalado): `.venv/bin/python main.py`
- Flags: `--laboratorios` (hojas de práctica de las semanas 02 a 15) **requiere selector**: `--semana XX` (repetible, uso diario, ej. `make lab SEMANA=06` / `main.py --laboratorios --semana 06 --verificar`) o `--todos` (`make labs` / `main.py --laboratorios --todos`) para regenerar todos; `--laboratorios` solo, `--semana`/`--todos` sin `--laboratorios` ni `--actividades`, o sin flags, falla con ayuda (evita regenerar todo por accidente). `--actividades` (actividades en clase: dataset + celdas amarillas, sin guía ni solucionario) también **requiere selector** (`make actividad SEMANA=07` / `main.py --actividades --semana 07 --verificar`, o `--todos` / `make actividades`). `--planillas` (planillas de notas) sigue funcionando sola; `--verificar` corre `verificar.py` sobre lo generado. `--listar` muestra las semanas registradas en `REGISTRO_SEMANAS`. `--salida DIR` cambia el directorio base (`DIR/laboratorios`, `DIR/actividades`, `DIR/planillas`); `--no-recalc` y `--preview` se pasan a `verificar.py`. `-q/--quiet` y `-v/--verbose` controlan el log (los `print` de generación usan `logging`). Atajos make: `lab SEMANA=XX [VERIFY=1]`, `labs [VERIFY=1]`, `actividad SEMANA=XX [VERIFY=1]`, `actividades [VERIFY=1]`, `verificar` (solo verifica lo ya generado, no regenera).
- Solo hay una dependencia de runtime: `openpyxl==3.1.5` (requirements.txt); `requirements-dev.txt` agrega `pytest` y `ruff`. Tests con `make test` o `.venv/bin/python -m pytest tests/ -q`; lint con `make lint` (`ruff check main.py verificar.py config modulos tests`, config en `pyproject.toml`). Nota: el `.venv` es Python 3.9, por eso `verificar.py` invoca los scripts de la skill con el `python3` del sistema (>= 3.10); no recrear el venv a la ligera (contiene otros paquetes del entorno de trabajo).

## Verificación de salida (verificar.py)

`verificar.py` (corre con el venv del proyecto, pero llama a los scripts de la skill `minimax-xlsx` con el Python del sistema, `python3 > 3.10`):

- **Nivel 1 (estático):** `formula_check.py` inspecciona el XML: celdas con error cacheado, referencias a hojas inexistentes y celdas malformadas. Los `unknown_name_ref` son **avisos** (no bloquean): las funciones en español (`SUMA`, `SI`, `SUMAR.SI.CONJUNTO`…) son falsos positivos esperados del heurístico.
- **Assert de planillas:** re-computa `_formula_puntos_tareas(hoja, posiciones, fila)` con el esquema vigente y lo compara contra la celda escrita en el archivo. Es la guarda contra la rotura silenciosa de la fórmula de puntos.
- **Nivel 2 (dinámico):** recalcula **solo las planillas** con `libreoffice_recalc.py` (sus fórmulas son aritmética pura). En los laboratorios no se recalcula: Calc en inglés no evalúa funciones en español y marcaría errores falsos; la revisión ahí es visual (PDF).
- **Errores de celda permitidos** (no bloquean): la bitácora de la semana 02 muestra `#DIV/0!` en `99_Solucionario_Docente!B58` y `#REF!` en `B60` a propósito; la semana 06 muestra `#N/A` en `C29` (BUSCARV sin `SI.ERROR`). Si aparece otro `error_value`, se bloquea a menos que se registre en `ERRORES_ESPERADOS` con un comentario del motivo pedagógico (receta en `README.md`).
- Herramientas externas (no son dependencia del proyecto): skill `minimax-xlsx` en `.opencode/skills/`, `LibreOffice` (brew), y opcional `xl` (`uv tool install xl-agent-cli`).

## Estructura

- `config/estilos.py`: temas centrales `Tema` (`TEMA_LAB`, `TEMA_PLANILLA`) + formatos numéricos. Regla del repo: **ningún módulo define sus propios estilos**; se importan de aquí.
- `modulos/helpers.py`: funciones compartidas de construcción de hojas; todas reciben un `Tema`. Incluye `zona_codigo` (transcripción de procedimientos VBA: una instrucción por fila, numerada en A y amarilla en B:E, o en zebra cuando es bloque de referencia).
- `modulos/laboratorios/api.py`: interfaz común de las semanas — wrappers de los helpers de `modulos/helpers.py` fijados a `TEMA_LAB` + re-export de las constantes de estilo, más `pie_semana(ws, fila, semana)` (texto `Curso de ejemplo · Semana XX · Institución`), `finalizar_hoja(ws, fila, col_fin, freeze, extra_filas)` (freeze + print_area), los helpers de puntaje (`PUNTAJE_TOTAL`, `nota_puntaje`, `con_puntaje`, `repartir_puntaje`, `sumas_por_bloque`, `validar_puntajes`, `clave_ejercicio`) y `ensamblar_libro(output_dir, nombre, creadores, crear_solucionario)` (hojas + solucionario rojo + guardado). Las semanas **no definen sus propios estilos ni wrappers**: importan de `modulos.laboratorios.api`. Cada semana conserva solo un `pie(...)` delgado que delega en `pie_semana` con su número; la semana 02 además mantiene forwarders delgados con `col_fin="H"` por defecto (las demás usan `"G"`). Los `DATOS_*` quedan como constantes locales de cada semana (son específicos del escenario semanal, no hay duplicación entre semanas).
- `modulos/laboratorios/`: un archivo por semana (`semana02.py` … `semana15.py`), cada uno con `crear_semana_XX(...)`. La semana 12 (`semana12.py`, UserForm y registro de datos) es la referencia más reciente; la semana 05 sigue siendo el ejemplo canónico de diseño de hojas.
- `modulos/registro.py`: `descubrir(...)` arma los registros recorriendo el paquete: cada `semanaXX.py` debe definir `crear_semana_XX` y cada `actividadXX.py` `crear_actividad_XX` (si falta la función, falla al importar). `REGISTRO_SEMANAS` (`modulos/laboratorios/__init__.py`) y `REGISTRO_ACTIVIDADES` (`modulos/actividades/__init__.py`) son dicts ordenados `"XX"` → función; los archivos son la única fuente de verdad y `main.py` genera iterando el registro. No se registran a mano.
- `modulos/actividades/`: un archivo por actividad (`actividad07.py` … `actividad15.py`), una versión más corta del tema del laboratorio para resolver en clase. `modulos/actividades/api.py` es su interfaz: re-exporta los helpers de `modulos.laboratorios.api` y agrega `pie_actividad(ws, fila, semana, col_fin)` y `ensamblar_actividad(output_dir, nombre, creadores)` (sin guía ni solucionario). Las actividades importan **solo** de `modulos.actividades.api` y no arman el `Workbook` a mano (lo comprueba `tests/test_convenciones.py`). Cada actividad se acompaña de un `actividadXX.md` en la raíz (enunciado para LMS, con la clave del docente al final; no se genera desde el código).
- `modulos/planillas/generador.py`: genera planillas desde JSON en `datos/alumnos/`.

## Planillas

- Datos: `datos/alumnos/<codigo_curso>/<seccion>.json`. Campos obligatorios (validados en `cargar_datos_curso`: textos no vacíos, `alumnos` no vacía, `codigo` único, `nombre_completo` no vacío): `curso`, `codigo_curso`, `seccion`, `alumnos`; cada alumno usa `codigo` y `nombre_completo` (el `seccion` de cada alumno es opcional).
- Los JSON de `datos/alumnos/` tienen datos personales reales: están en `.gitignore` y **nunca se versionan**. El formato de referencia (alumnos ficticios, usado también por los tests) está en `datos/ejemplos/alumnos/curso_ejemplo/seccion_ejemplo.json`. `crear_planillas(output_dir, datos_dir)` y `main.generar_planillas` aceptan `datos_dir` (por defecto `ALUMNOS_DIR`; los tests usan `EJEMPLOS_ALUMNOS_DIR`). Nunca commitear datos reales de alumnos.
- Cada JSON produce `salida/planillas/<codigo_curso>/planilla_<seccion>.xlsx` (`salida/` está en `.gitignore`, no commitear).
- Esquema por curso: un curso con estructura propia se registra en `esquema_para_curso(codigo_curso)` dentro de `generador.py` devolviendo `EsquemaPlanilla` (dataclasses `EsquemaPlanilla` → `HojaPlanilla` → `BloqueEvaluacion`). Sin registro se usa el esquema genérico. Para agregar un esquema nuevo hay que registrar el `codigo_curso` ahí.
- La celda de puntos acumulados (`bloques_puntos` + `puntos`) es una fórmula Excel construida con literales (`_formula_puntos_tareas`): al cambiar cantidad/orden de bloques o etiquetas las fórmulas se rompen en silencio (solo se ven al abrir en Excel).

## Cómo crear un laboratorio nuevo (nueva semana)

1. Duplica `modulos/laboratorios/semana05.py` como `semana0X.py` (es la referencia de convenciones). Usa solo helpers de `modulos.laboratorios.api` (`pie_semana` vía tu `pie(...)` local, `finalizar_hoja` por hoja, `ensamblar_libro` en `crear_semana_0X`); conserva solo el `pie(...)` local. `crear_semana_0X(...)` arma `00_Guia_Laboratorio` (instrucciones), hojas de ejercicio (tabla + celdas amarillas) y `99_Solucionario_Docente`; declara `PUNTAJES = {"01": 4, ..., "Reto": 5}` (suma 20) junto a su `pie(...)` y **nunca escribe un puntaje a mano**: el encabezado de cada hoja usa `nota_puntaje(PUNTAJES["01"])`, los títulos de la guía y del solucionario `con_puntaje("Ejercicio 01 - ...", PUNTAJES["01"])`, y el solucionario cierra con `validar_puntajes(PUNTAJES, sumas_por_bloque(bloques))` (total 20 y cada bloque suma su ejercicio). Para repartir el puntaje entre criterios usa `repartir_puntaje(pts, n)` (compensa el redondeo en el último).
2. No hay que registrarla: basta con que `semana0X.py` defina `crear_semana_0X(output_dir=...)`; `REGISTRO_SEMANAS` la descubre y `main.py` la toma sola.
3. Genera y verifica: `.venv/bin/python main.py --laboratorios --semana 0X --verificar` (o `make lab SEMANA=0X VERIFY=1`). Si un `error_value` nuevo es intencional, regístralo en `ERRORES_ESPERADOS` de `verificar.py` con un comentario (ver bitácora semana 02).
4. Revisa visualmente con `make preview` (PDF en `salida/preview/`): celda amarilla contigua, encabezados de zona de respuestas distintos de la tabla, sin sobre-decoración.

## Cómo crear una actividad en clase nueva

1. Duplica `modulos/actividades/actividad07.py` como `actividad0X.py` (para temas de código, `actividad12.py` es la referencia más reciente: tres casos con `zona_codigo` y tablas de validación; `actividad11.py` sirve para macros y `Sub`). Importa solo de `modulos.actividades.api` (helpers + `pie_actividad` vía tu `pie(...)` local); arma solo hojas de trabajo (dataset + celdas amarillas con `entrada`/`zona_preguntas`/`zona_codigo`), sin `00_Guia_Laboratorio` ni solucionario (las indicaciones viven en LMS). Expón las constantes de totales esperados (`TOTAL_GENERAL`, etc.) como clave del docente, valida el dataset con `assert` al generar y cierra con `ensamblar_actividad` (de la api) en `crear_actividad_0X(...)`.
2. No hay que registrarla: basta con que `actividad0X.py` defina `crear_actividad_0X(output_dir=...)`; `REGISTRO_ACTIVIDADES` la descubre y `main.py` la toma sola.
3. Escribe el `actividadXX.md` de la raíz con el enunciado para LMS (objetivo, reglas, dataset, paso a paso por caso, rúbrica de 20 pts y clave del docente al final).
4. Genera y verifica: `.venv/bin/python main.py --actividades --semana 0X --verificar` (o `make actividad SEMANA=0X VERIFY=1`). `verificar.py` no exige guía ni solucionario en `salida/actividades/`.
5. Agrega el caso en `tests/test_actividades.py` (dataset cuadra con la clave, amarillas mínimas, freeze + print_area). La generación básica de cada actividad y semana ya la cubren los tests parametrizados sobre el registro.

## Cómo crear una planilla nueva (curso o esquema)

1. Crea `datos/alumnos/<codigo_curso>/<seccion>.json` con los campos obligatorios.
2. Si el curso no usa el esquema genérico, registra su `codigo_curso` en `esquema_para_curso()` de `generador.py` devolviendo `EsquemaPlanilla` (`HojaPlanilla`/`BloqueEvaluacion`); la fórmula de puntos se deriva de `bloques_puntos` + `puntos` vía `_formula_puntos_tareas`.
3. Genera y verifica: `.venv/bin/python main.py --planillas --verificar`. La verificación corre el assert de la fórmula de puntos (recomputa contra el esquema) y el Tier 2 (recálculo con LibreOffice).
4. Revisa el PDF con `make preview`.

## Convenciones

- Código, docstrings, nombres de campos y labels en español.
- Laboratorio: las instrucciones viven solo en la hoja `00_Guia_Laboratorio`; las hojas de ejercicios llevan solo tabla + celdas de trabajo amarillas (`celda_entrada`); `99_Solucionario_Docente` es solo para el docente. Cada semana define `PUNTAJES` (única fuente de los puntajes, suma 20) y lo valida con `validar_puntajes`; `tests/test_puntajes.py` compara guía, hojas y solucionario del libro generado contra ese dict.
- Commits en español con prefijo convencional (`feat:`, `fix:`, ...).

## Claves de diseño de laboratorios (claridad para el alumno)

El objetivo es que el alumno entienda sin ambigüedad qué debe hacer y dónde escribir su respuesta. Reglas concretas:

- **Distinguir tabla de datos vs. zona de respuestas.** La tabla de datos lleva encabezado con `fill_header` (p. ej. `00BDD7EE`) y se separa de la zona de respuestas con una fila en blanco. La zona de respuestas repite su propio encabezado ("Pregunta" / "Concepto") con el mismo `fill_header`, para que sea obvio que es un bloque nuevo de trabajo y no parte de los datos.
- **La celda amarilla de respuesta es la única zona editable** y es siempre `celda_entrada` (fill `00FFF2CC`). El alumno escribe su fórmula allí.
- **Sin huecos entre etiqueta y respuesta.** La etiqueta/pregunta y su celda amarilla deben quedar contiguas. Evitar columnas vacías entre ambas, ya que confunde al alumno sobre dónde escribir:
  - En hojas con dataset ancho (01-04): la pregunta se **fusiona en `A:D`** (`ws.merge_cells(f"A{fil}:D{fil}")`, con `wrap_text` y `row_dimensions.height`) y la celda amarilla va en la columna **E**, inmediatamente a la derecha del bloque de preguntas. Usar el helper `zona_preguntas(ws, fila, preguntas)` (exportado por `modulos.laboratorios.api`), que devuelve `(fila_inicio, fila_siguiente)`; cada pregunta es un `str` o una tupla `(texto, formato)`.
  - Con `celda_entrada` predeterminado y encabezado "Concepto | Resultado" (hoja 05): la etiqueta va en la columna A y la celda amarilla en la **columna B contigua** (nunca saltar a C dejando B vacía). Los parámetros de entrada (datos editables) también usan `celda_entrada` en la columna "Valor", y su celda de observación va en la columna siguiente.
- **Formato de respuesta coherente con lo que se pide** (`FORMATO_MONEDA`, `FORMATO_PORCENTAJE`, o `None` si es un conteo/entero). Una respuesta no debe llevar formato numérico aplicado por error.
- **Zebra en filas de tabla** (`FILL_ZEBRA`) para leer filas largas, pero **nunca sobrescribir el relleno amarillo** de una celda editable; no pintar de zebra celdas de respuesta.
- **Convención regional de fórmulas del curso:** separador de argumentos `;` (español), moneda `"S/" #,##0.00`, porcentaje `0.00%`. Específicamente, `SUMAR.SI.CONJUNTO(rango_suma; criterios...)`: el rango de suma va **primero** (a diferencia de `SUMAR.SI`).
- **Cada hoja de ejercicio** lleva: encabezado con su puntaje (`nota_puntaje(PUNTAJES[clave])` → "Puntaje: N pts"; la clave es `"01"`…`"05"` o `"Reto"`, según el título de la hoja). Todo ejercicio de `PUNTAJES` debe tener su hoja (las semanas 13 y 14 aún no cumplen: ver `SIN_HOJA_PROPIA` en `tests/test_puntajes.py`), `freeze_panes`, y `print_area` ajustada al contenido. El solucionario `99_Solucionario_Docente` usa `tabColor="C00000"`.
- **El dataset está alineado** con la guía: la guía (`00_Guia_Laboratorio`) describe el contexto y los pasos de cada ejercicio, y las hojas de ejercicio presentan exactamente los mismos datos y nombres de columnas (no inventar campos que la guía no menciona).
- **Verificar visualmente** abriendo el `.xlsx` en Excel: revisar que cada pregunta tenga su celda amarilla contigua, que los encabezados de la zona de respuestas se distinguan de los de la tabla de datos, y que no sobre decoren (zebra, fuentes o rellenos) la zona editable.