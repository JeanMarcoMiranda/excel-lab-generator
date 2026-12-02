# Guía de uso

Guía detallada para instalar, generar, verificar y crear material con Excel Lab
Generator. Para una visión general, consulta el [README](README.md).

## 1. Instalación

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -r requirements-dev.txt   # solo para desarrollo
```

Ejecuta todos los comandos desde la raíz del repositorio. Los imports son de nivel
superior (`config.*`, `modulos.*`) y no hace falta instalar un paquete.

Para usar `--verificar` se necesita además:

- Python 3.10+ del sistema (`python3`), que ejecuta los scripts de verificación
  incluidos en `.opencode/skills/minimax-xlsx/` (licencia MIT).
- LibreOffice (`soffice`) para el recálculo de planillas y la vista previa en PDF.

## 2. Conceptos

| Concepto | Qué es | Dónde vive |
|---|---|---|
| Laboratorio | Libro con guía (`00_Guia_Laboratorio`), hojas de ejercicio y solucionario (`99_Solucionario_Docente`) | `<contenido>/laboratorios/semanaXX.py` |
| Actividad | Libro corto: dataset y hojas de trabajo, sin guía ni solucionario | `<contenido>/actividades/actividadXX.py` |
| Enunciado | Instrucciones de una actividad para el aula virtual | `<contenido>/enunciados/` |
| Planilla | Registro de notas por curso y sección | `datos/alumnos/<codigo_curso>/<seccion>.json` |
| Paquete de contenido | Conjunto de todo lo anterior | `contenido/` (privado) o `ejemplos/` |

**Paquete de contenido activo.** Si existe `contenido/__init__.py` se usa
`contenido/`; si no, `ejemplos/`. Para forzar uno: `EXCEL_LAB_CONTENIDO=ejemplos make test`.

**Celdas de trabajo.** El estudiante escribe solo en las celdas amarillas. El resto
del libro (datos, encabezados y pies) es de referencia.

## 3. Generar

```bash
make lab SEMANA=01               # un laboratorio
make lab SEMANA=01 VERIFY=1      # generar y verificar
make labs                        # todos los laboratorios (solo de forma explícita)
make actividad SEMANA=01         # una actividad
make actividades                 # todas las actividades
make planillas                   # planillas de notas
```

Equivalentes con el CLI:

```bash
.venv/bin/python main.py --laboratorios --semana 01 --semana 02 --verificar
.venv/bin/python main.py --actividades --todos
.venv/bin/python main.py --planillas --salida /tmp/prueba
.venv/bin/python main.py --listar
```

`--laboratorios` y `--actividades` exigen `--semana XX` o `--todos`. Así se evita
regenerar todo por accidente.

## 4. Verificar y revisar

```bash
make verificar      # verifica lo ya generado en salida/
make preview        # PDF por libro en salida/preview/
make diff A=antes.xlsx B=despues.xlsx
```

| Resultado | Significado | Acción |
|---|---|---|
| `broken_sheet_ref`, `malformed_error_cell` | Error estructural | Corregir el generador |
| `error_value` | Una celda muestra un error | Corregir la fórmula o, si es intencional, declararlo en `ERRORES_ESPERADOS` |
| `unknown_name_ref` | Función que el verificador no reconoce | Aviso; las funciones en español son falsos positivos |
| Diferencia en la fórmula de puntos | La planilla no coincide con su esquema | Regenerar y revisar el esquema |

En la revisión visual, comprueba que cada pregunta tenga su celda amarilla al lado,
que la zona de respuestas se distinga de la tabla de datos y que el área de
impresión cubra todo el contenido.

## 5. Crear un laboratorio

1. Copia `ejemplos/laboratorios/semana01.py` a `contenido/laboratorios/semanaXX.py`
   (`XX` con dos dígitos) y renombra la función a `crear_semana_XX`.
2. Declara `PUNTAJES = {"01": ..., "02": ..., "Reto": ...}`. Debe sumar 20 y es la
   única fuente de los puntajes:
   - Encabezado de cada hoja: `nota_puntaje(PUNTAJES["01"])`.
   - Títulos de la guía y del solucionario: `con_puntaje("Ejercicio 01 - ...", PUNTAJES["01"])`.
   - Reparto entre criterios: `repartir_puntaje(PUNTAJES["01"], n)`.
   - Cierre del solucionario: `validar_puntajes(PUNTAJES, sumas_por_bloque(bloques))`.
3. Construye las hojas solo con `modulos.laboratorios.api`. No definas estilos
   propios ni armes el `Workbook` a mano: usa `ensamblar_libro`.
4. Cierra cada hoja con `finalizar_hoja` (inmovilizar paneles y área de impresión).
5. Genera y verifica: `make lab SEMANA=XX VERIFY=1`, y luego `make preview`.

No hace falta registrar nada: el archivo se descubre solo. Si un ejercicio
puntuado aún no tiene hoja propia, decláralo en
`EJERCICIOS_SIN_HOJA = {"clave": "motivo"}` hasta agregarla.

## 6. Crear una actividad

1. Copia `ejemplos/actividades/actividad01.py` a `contenido/actividades/actividadXX.py`.
2. Usa solo `modulos.actividades.api` (`pie_actividad`, `ensamblar_actividad` y helpers).
3. Expón los valores esperados como constantes y valídalos al generar.
4. Redacta el enunciado en `contenido/enunciados/` siguiendo la plantilla de
   `ejemplos/enunciados/`.
5. Genera y verifica: `make actividad SEMANA=XX VERIFY=1`.

## 7. Crear una planilla

1. Crea `datos/alumnos/<codigo_curso>/<seccion>.json` con el formato de
   `ejemplos/alumnos/`. Campos obligatorios: `curso`, `codigo_curso`, `seccion` y
   `alumnos` (cada alumno con `codigo` único y `nombre_completo`).
2. Si el curso necesita otra estructura, registra su esquema en
   `contenido/planillas.py` (`ESQUEMAS`, con `EsquemaPlanilla` → `HojaPlanilla` →
   `BloqueEvaluacion`). Sin registro se usa el esquema genérico.
3. Genera y verifica: `make planillas VERIFY=1`.

Si `datos/alumnos/` no tiene JSON, `make planillas` usa los alumnos ficticios de
`ejemplos/alumnos/`.

**Exportes del aula virtual.** `modulos/planillas/actividades_clase.py` y
`modulos/planillas/notas_curso.py` convierten un JSON exportado del LMS en planillas
de cumplimiento de actividades y de notas. El formato esperado está en el docstring
de cada módulo:

```bash
.venv/bin/python -m modulos.planillas.notas_curso DATOS.json SALIDA.xlsx
```

## 8. Privacidad

- `contenido/` (material, solucionarios y claves del docente) y
  `datos/alumnos/**/*.json` (datos personales) están en `.gitignore`.
- No subas al repositorio datos reales de estudiantes ni enunciados con respuestas.
- Respalda `contenido/` y `datos/alumnos/` por separado.

## 9. Solución de problemas

| Síntoma | Causa | Solución |
|---|---|---|
| `requiere un selector` | Falta `--semana` o `--todos` | Agrega uno de los dos |
| `--semana y --todos son excluyentes` | Se pasaron ambos | Usa solo uno |
| `semana(s) desconocida(s)` | No existe el archivo de esa semana | Revisa con `--listar` |
| `debe definir crear_semana_XX` | El archivo no expone la función esperada | Renombra la función |
| `el puntaje total debe ser 20` | `PUNTAJES` no suma 20 | Ajusta los puntajes |
| `el solucionario asigna N pts al ejercicio X` | Los criterios no suman lo que vale el ejercicio | Ajusta los criterios o usa `repartir_puntaje` |
| Se genera el ejemplo y no tu material | No existe `contenido/__init__.py` | Créalo o define `EXCEL_LAB_CONTENIDO` |

## 10. Desarrollo

```bash
make test   # tests del motor + contenido/tests (si existe)
make lint
```

Los tests del motor se ejecutan sobre el contenido activo. En un clon limpio
validan `ejemplos/`; en tu equipo, también tu material.
