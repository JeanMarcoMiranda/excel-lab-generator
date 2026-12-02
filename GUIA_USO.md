# Guía de uso — Generador de laboratorios y planillas

Genera los libros `.xlsx` del curso **Curso de ejemplo (Institución)** y las
**planillas de notas** por curso/sección. Todo lo generado vive en `salida/`
(ignorado por git, no se commitea).

## 1. Requisitos e instalación

- Python 3.9+ con el venv del proyecto (solo hay una dependencia de runtime:
  `openpyxl==3.1.5`).
- Para desarrollo: `pytest` y `ruff` (`requirements-dev.txt`).
- Herramientas externas opcionales: `LibreOffice` (`soffice`, para el recálculo
  de planillas), `xl` (para `make diff`) y la skill `minimax-xlsx`
  (en `.opencode/skills/`).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt        # runtime: openpyxl
.venv/bin/pip install -r requirements-dev.txt    # dev: pytest + ruff
```

> Nota: el `.venv` es Python 3.9, por eso `verificar.py` ejecuta los scripts
> de la skill con el `python3` del sistema (>= 3.10).

Todos los comandos se ejecutan desde la raíz del repo (los imports son
top-level: `config.*`, `modulos.*`, no hay paquete instalado).

## 2. Conceptos clave

| Concepto       | Qué es | Dónde sale |
|----------------|--------|------------|
| Laboratorios   | Hojas de práctica por semana (`02`–`06`): guía + ejercicios + solucionario docente | `salida/laboratorios/Laboratorio_SemanaXX_ProcesamientoDatos.xlsx` |
| Planillas      | Notas por curso/sección, generadas desde JSON | `salida/planillas/<codigo_curso>/planilla_<seccion>.xlsx` |
| Verificación   | Revisa fórmulas y errores sin abrir Excel | `verificar.py` (niveles 1 y 2, ver §6) |
| Preview        | Render a PDF para revisión visual | `salida/preview/` vía `make preview` |

Semanas disponibles: ver con `.venv/bin/python main.py --listar`
(fuente de verdad: los archivos `modulos/laboratorios/semanaXX.py`, que
`REGISTRO_SEMANAS` descubre automáticamente).

## 3. Uso diario: generar un laboratorio específico

Este es el flujo más común. Genera **solo** la semana indicada:

```bash
make lab SEMANA=06              # genera solo la semana 06
make lab SEMANA=06 VERIFY=1     # genera y verifica
```

Equivalente directo con el CLI:

```bash
.venv/bin/python main.py --laboratorios --semana 06 --verificar
```

- `--semana` es repetible: `--semana 05 --semana 06` genera ese subconjunto.
- `--verificar` corre `verificar.py` solo sobre lo generado.
- `VERIFY=1` en `make` agrega `--verificar` automáticamente.

## 4. Regenerar todos los laboratorios (solo explícito)

Regenerar todo es la excepción, por eso exige el flag `--todos`:

```bash
make labs                       # todos los laboratorios
make labs VERIFY=1              # todos + verificación
```

```bash
.venv/bin/python main.py --laboratorios --todos --verificar
```

Reglas de seguridad del CLI (evitan regenerar todo por accidente):

- `--laboratorios` sin selector falla: hay que pasar `--semana XX` o `--todos`.
- `--semana` y `--todos` son excluyentes y requieren `--laboratorios`.
- Invocar `main.py` sin flags falla con ayuda en vez de generar todo.
- `make gen` exige `SEMANA` (delega en `make lab`); sin `SEMANA` muestra el uso.

## 5. Planillas de notas

Datos de entrada: `datos/alumnos/<codigo_curso>/<seccion>.json`, con campos
`curso`, `codigo_curso`, `seccion` y `alumnos` (cada alumno: `codigo` único y
`nombre_completo` no vacío; `seccion` por alumno opcional).

> Los JSON de `datos/alumnos/` tienen datos personales reales: están en `.gitignore` y **nunca se versionan**. El formato de referencia (alumnos ficticios, usado también por los tests) está en `datos/ejemplos/alumnos/curso_ejemplo/seccion_ejemplo.json`.

```bash
.venv/bin/python main.py --planillas                # solo planillas
.venv/bin/python main.py --planillas --verificar    # + verificación (recomendado)
```

Cada JSON produce `salida/planillas/<codigo_curso>/planilla_<seccion>.xlsx`.
Si el curso tiene estructura propia, debe estar registrada en
`esquema_para_curso()` (`modulos/planillas/generador.py`); si no, se usa el
esquema genérico.

## 6. Verificación y revisión visual

`make lab SEMANA=06 VERIFY=1` ya verifica al generar. Otras formas:

```bash
make verificar                   # verifica lo ya generado en salida/ (no regenera)
.venv/bin/python verificar.py --preview              # además renderiza PDF a salida/preview/
.venv/bin/python verificar.py ruta/al/archivo.xlsx   # verifica archivos puntuales
make diff A=antiguo.xlsx B=nuevo.xlsx                # compara dos libros (requiere `xl`)
```

Qué revisa `verificar.py`:

- **Nivel 1 (estático):** inspecciona el XML (errores cacheados, referencias a
  hojas inexistentes, celdas malformadas). Los avisos `unknown_name_ref` son
  falsos positivos esperados: las funciones están en español (`SUMA`, `SI`,
  `SUMAR.SI.CONJUNTO`…).
- **Assert de planillas:** recomputa la fórmula de puntos acumulados con el
  esquema vigente y la compara con la celda escrita (detecta roturas
  silenciosas al cambiar bloques o etiquetas).
- **Nivel 2 (dinámico):** recalcula **solo las planillas** con LibreOffice
  (aritmética pura). Los laboratorios no se recalculan: Calc en inglés no
  evalúa funciones en español; su revisión es visual (PDF).
- **Errores intencionales:** algunos laboratorios muestran errores a propósito
  (p. ej. `#DIV/0!`/`#REF!` en la semana 02, `#N/A` en la semana 06). Están
  registrados en `ERRORES_ESPERADOS` de `verificar.py`; cualquier otro error
  bloquea.

Flags que se propagan a la verificación:

```bash
.venv/bin/python main.py --laboratorios --semana 06 --verificar --no-recalc  # omite LibreOffice
.venv/bin/python main.py --laboratorios --semana 06 --verificar --preview    # + PDF
.venv/bin/python main.py --laboratorios --semana 06 --salida /tmp/demo       # base de salida alterna
```

## 7. Referencia del CLI (`main.py`)

| Flag | Efecto |
|------|--------|
| `--laboratorios --semana XX` | Genera solo esa semana (repetible). Uso diario |
| `--laboratorios --todos` | Genera todos los laboratorios (solo explícito) |
| `--planillas` | Genera solo las planillas |
| `--verificar` | Verifica lo generado con `verificar.py` |
| `--listar` | Lista las semanas registradas y sale |
| `--salida DIR` | Cambia el directorio base (`DIR/laboratorios`, `DIR/planillas`) |
| `--no-recalc` | Con `--verificar`, omite el recálculo con LibreOffice |
| `--preview` | Con `--verificar`, renderiza PDF a `salida/preview/` |
| `-q/--quiet`, `-v/--verbose` | Controlan el nivel de log |

## 8. Referencia del Makefile

| Comando | Efecto |
|---------|--------|
| `make lab SEMANA=06 [VERIFY=1]` | Genera un laboratorio (uso diario) |
| `make labs [VERIFY=1]` | Genera todos los laboratorios |
| `make verificar` | Verifica lo ya generado (no regenera) |
| `make preview` | Renderiza PDF de `salida/` a `salida/preview/` |
| `make test` | Corre la suite `pytest` |
| `make lint` | Revisa estilo con `ruff` |
| `make diff A=... B=...` | Compara dos libros (requiere `xl`) |
| `make ayuda` | Lista los targets disponibles |

## 9. Agregar una semana nueva

1. Duplica `modulos/laboratorios/semana05.py` como `semana0X.py` (referencia de
   convenciones). Usa solo helpers de `modulos.laboratorios.api`; conserva
   solo el `pie(...)` local. Declara `PUNTAJES = {"01": 4, ...}` (suma 20)
   y deriva de ahí cada puntaje (`nota_puntaje`, `con_puntaje`); el solucionario
   cierra con `validar_puntajes(PUNTAJES, sumas_por_bloque(bloques))`.
2. No hay que registrarla: `REGISTRO_SEMANAS` se arma solo a partir de los archivos `semanaXX.py` (`modulos/registro.py`); basta con que el módulo defina `crear_semana_0X(output_dir=...)`.
3. Genera y verifica: `make lab SEMANA=0X VERIFY=1`. Si un `error_value` nuevo
   es intencional, regístralo en `ERRORES_ESPERADOS` de `verificar.py` con un
   comentario del motivo pedagógico.
4. Revisa visualmente con `make preview`: celda amarilla contigua a su
   etiqueta, encabezados de zona de respuestas distintos de la tabla, sin
   sobre-decoración.

## 10. Agregar una planilla nueva

1. Crea `datos/alumnos/<codigo_curso>/<seccion>.json` con los campos
   obligatorios.
2. Si el curso tiene estructura propia, regístrala en `esquema_para_curso()`
   (`modulos/planillas/generador.py`).
3. Genera y verifica: `.venv/bin/python main.py --planillas --verificar`.
4. Revisa el PDF con `make preview`.

## 11. Solución de problemas

| Síntoma | Causa probable | Solución |
|---------|----------------|----------|
| `error: --laboratorios requiere un selector` | Falta `--semana` o `--todos` | Agrega `--semana XX` (o `--todos`) |
| `error: --semana y --todos son excluyentes` | Se pasaron ambos | Usa solo uno |
| `error: --semana y --todos requieren --laboratorios` | Selector sin `--laboratorios` | Agrega `--laboratorios` |
| `error: semana(s) desconocida(s)` | Semana no registrada | Revisa con `--listar` |
| `Uso: make lab SEMANA=06` | Falta `SEMANA=` | `make lab SEMANA=06` |
| Verificación bloquea por `error_value` | Error no registrado | Si es pedagógico, añádelo a `ERRORES_ESPERADOS` con comentario; si no, corrige la fórmula |
| `unknown_name_ref` en el reporte | Funciones en español | Avisos esperados, no bloquean |

## 12. Desarrollo

```bash
make test    # .venv/bin/python -m pytest tests/ -q
make lint    # ruff check main.py verificar.py config modulos tests
```

Convenciones: código, docstrings y commits en español; commits con prefijo
convencional (`feat:`, `fix:`, `docs:`, …). Ramas (gitflow):
`main` (estable) ← `develop` ← `feature/*` / `docs/*`.
