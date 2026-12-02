# AGENTS.md

Generador de libros Excel con openpyxl: laboratorios (guía + ejercicios +
solucionario), actividades en clase y planillas de notas. Uso general en
`README.md` y recetas en `GUIA_USO.md`.

## Comandos

- Ejecutar desde la raíz (imports de nivel superior `config.*`, `modulos.*`): `.venv/bin/python main.py ...`.
- `--laboratorios` y `--actividades` **requieren selector** (`--semana XX` repetible o `--todos`); sin él, el CLI falla con ayuda. `--planillas` funciona solo. `--verificar` corre `verificar.py` sobre lo generado (`--no-recalc`, `--preview`). `--listar`, `--salida DIR`, `-q`/`-v`.
- Make: `lab SEMANA=XX [VERIFY=1]`, `labs`, `actividad SEMANA=XX`, `actividades`, `planillas`, `verificar`, `preview`, `diff A= B=`, `test`, `lint`.
- Dependencia de runtime: `openpyxl==3.1.5`; desarrollo: `pytest`, `ruff` (`pyproject.toml`). Los scripts de verificación (`.opencode/skills/minimax-xlsx`) se ejecutan con el `python3` del sistema (>= 3.10).

## Contenido vs. motor

- El **motor** (este repo) genera lo que define el **paquete de contenido activo**: `contenido/` si existe (privado, en `.gitignore`), si no `ejemplos/` (ficticio, versionado). `EXCEL_LAB_CONTENIDO` lo fuerza. Ver `config/settings.py` y `modulos/contenido.py`.
- **Nunca** agregues al repo material real de cursos, solucionarios, claves de docente, nombres de instituciones o personas, ni datos de alumnos. El material real va en `contenido/`; los datos de alumnos en `datos/alumnos/` (JSON ignorados). Si existe `contenido/README.md`, léelo: tiene las notas propias del material.
- Estructura de un paquete de contenido: `curso.json` (nombre/institución del pie), `laboratorios/semanaXX.py`, `actividades/actividadXX.py`, `enunciados/`, `planillas.py` (`ESQUEMAS`), `verificacion.py` (`ERRORES_ESPERADOS`), `tests/`.

## Estructura del motor

- `config/estilos.py`: temas `Tema` (`TEMA_LAB`, `TEMA_PLANILLA`) y formatos. **Ningún módulo define estilos propios.**
- `modulos/helpers.py`: construcción de hojas; todas las funciones reciben un `Tema` (`zona_preguntas`, `zona_codigo`, `celda_entrada`, …).
- `modulos/registro.py`: `descubrir(...)`; cada `semanaXX.py` debe definir `crear_semana_XX` y cada `actividadXX.py` `crear_actividad_XX` (si falta, falla al importar). Los registros `REGISTRO_SEMANAS` / `REGISTRO_ACTIVIDADES` se arman solos; no se registra nada a mano.
- `modulos/laboratorios/api.py`: helpers fijados a `TEMA_LAB`, constantes de estilo, `pie_semana` (texto desde `curso.json`), `finalizar_hoja`, `ensamblar_libro` y helpers de puntaje (`PUNTAJE_TOTAL`, `nota_puntaje`, `con_puntaje`, `repartir_puntaje`, `sumas_por_bloque`, `validar_puntajes`, `clave_ejercicio`).
- `modulos/actividades/api.py`: re-exporta los helpers + `pie_actividad`, `ensamblar_actividad`. Las actividades importan **solo** de aquí y no arman el `Workbook` a mano (`tests/test_convenciones.py`).
- `modulos/planillas/generador.py`: planillas desde `datos/alumnos/<codigo_curso>/<seccion>.json` (o `ejemplos/alumnos/` si no hay datos). Esquemas propios en `<contenido>/planillas.py`. `actividades_clase.py` / `notas_curso.py`: planillas desde exportes del aula virtual (formato JSON en sus docstrings).
- `verificar.py`: nivel 1 estático (`unknown_name_ref` son avisos: funciones en español), assert de la fórmula de puntos de planillas, nivel 2 con LibreOffice (solo planillas). Errores intencionales en `<contenido>/verificacion.py`.

## Convenciones de laboratorios

- Hojas: `00_Guia_Laboratorio` (instrucciones), hojas de ejercicio (tabla + celdas amarillas `celda_entrada`), `99_Solucionario_Docente` (`tabColor="C00000"`).
- **Puntajes**: cada semana declara `PUNTAJES = {"01": n, ..., "Reto": n}` (suma 20) y nunca escribe un puntaje a mano: `nota_puntaje(...)` en encabezados, `con_puntaje(...)` en títulos de guía y solucionario, `validar_puntajes(PUNTAJES, sumas_por_bloque(bloques))` al cerrar el solucionario. `tests/test_puntajes.py` contrasta el libro generado con `PUNTAJES`. Un ejercicio sin hoja propia se declara en `EJERCICIOS_SIN_HOJA` (queda en xfail estricto).
- Cada hoja de ejercicio: encabezado con su puntaje, `freeze_panes` y `print_area` (`finalizar_hoja`).
- Claridad para el estudiante:
  - Tabla de datos y zona de respuestas separadas por una fila en blanco; la zona de respuestas repite su propio encabezado.
  - La celda amarilla es la única editable y va **contigua** a su pregunta (`zona_preguntas`: pregunta en `A:D`, respuesta en `E`).
  - Formato de la respuesta coherente con lo pedido (moneda, porcentaje o ninguno).
  - Zebra solo en filas de datos; nunca sobre celdas editables.
  - Fórmulas en español con `;` como separador; `SUMAR.SI.CONJUNTO(rango_suma; criterios...)`.
  - La guía y las hojas usan los mismos datos y nombres de columna.
- En el solucionario, las fórmulas esperadas que no deben evaluarse se escriben como texto (sin `=` inicial).

## Flujo de trabajo

1. Generar y verificar: `make lab SEMANA=XX VERIFY=1` (o `actividad`, `planillas`).
2. Revisión visual: `make preview`.
3. `make lint` y `make test` antes de commitear.
- Código, docstrings y commits en español, con prefijo convencional (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`). Gitflow: `feature/*` → `develop` → `release/*` → `main`.
