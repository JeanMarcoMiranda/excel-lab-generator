"""Verificador de los archivos generados en ``salida/``.

Combina tres niveles de control:

* **Nivel 1 (estático)** -- ``formula_check.py`` de la skill ``minimax-xlsx``
  inspecciona el XML sin abrir el libro: celdas con errores cacheados,
  referencias a hojas inexistentes y errores malformados.
* **Assert estructural de planillas** -- re-computa la formula de puntos
  acumulados ``_formula_puntos_tareas`` con el esquema vigente y la compara
  con la celda escrita en el archivo. Detecta la rotura silenciosa que se
  produce al cambiar cantidad/orden de bloques o etiquetas.
* **Nivel 2 (dinámico)** -- ``libreoffice_recalc.py`` recalculita la
  planilla con el motor de LibreOffice (solo planillas: sus formulas son
  aritmética pura y sí son evaluables; los laboratorios usan funciones en
  español y ``;`` que una instalacion de Calc en ingles no puede evaluar).

Uso (desde la raiz del repo, con el venv del proyecto):

    .venv/bin/python verificar.py [ruta.xlsx ...]
    .venv/bin/python verificar.py --preview          # ademas render PDF a salida/preview/
    .venv/bin/python verificar.py --diff A.xlsx B.xlsx  # diff celda a celda (requiere `xl`)

Sin argumentos revisa todos los ``*.xlsx`` de ``salida/``.

Exit code: 0 si no hay errores (los avisos no bloquean), 1 si hay errores.
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from config.settings import ALUMNOS_DIR

RAIZ = Path(__file__).resolve().parent
SKILL = RAIZ / ".opencode" / "skills" / "minimax-xlsx"
FORMULA_CHECK = SKILL / "scripts" / "formula_check.py"
RECALC = SKILL / "scripts" / "libreoffice_recalc.py"

# Los scripts de la skill exigen Python >= 3.10; el venv del proyecto es 3.9,
# por lo que se ejecutan con el Python del sistema.
PY_SISTEMA = shutil.which("python3")
XL = shutil.which("xl")
SOFFICE = shutil.which("soffice")

# Errores de celda intencionales: la bitacora del solucionario de la semana 02
# muestra #DIV/0! y #REF! como ejemplos pedagogicos. Son celdas de error
# cacheadas, no las produce una formula rota.
ERRORES_ESPERADOS = {
    "Laboratorio_Semana02_ProcesamientoDatos.xlsx": {
        ("99_Solucionario_Docente", "B58"): "#DIV/0!",
        ("99_Solucionario_Docente", "B60"): "#REF!",
    },
    "Laboratorio_Semana06_ProcesamientoDatos.xlsx": {
        # Solucionario: muestra el error #N/A que produce una BUSCARV sin
        # SI.ERROR (es el valor pedagogico que pide el ejercicio 04).
        ("99_Solucionario_Docente", "C29"): "#N/A",
    },
}

TIPOS_HARD = {"broken_sheet_ref", "malformed_error_cell", "file_error"}


def _formula_check_json(ruta):
    """Ejecuta formula_check.py y devuelve el dict con los resultados."""
    proc = subprocess.run(
        [PY_SISTEMA, str(FORMULA_CHECK), str(ruta), "--json"],
        capture_output=True, text=True,
    )
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"sheets_checked": [], "errors": [],
                "desc_error": proc.stderr.strip() or proc.stdout.strip()}


def _clasificar_errores(ruta, resultados):
    """Separa errores (bloquean) de avisos (no bloquean)."""
    errores = []
    avisos = []
    esperados = ERRORES_ESPERADOS.get(ruta.name, {})
    for e in resultados.get("errors", []):
        tipo = e.get("type")
        if tipo in TIPOS_HARD:
            errores.append(f"[{tipo}] {e.get('sheet')}!{e.get('cell')} "
                           f"{(e.get('message') or e.get('missing_sheet') or '')}")
        elif tipo == "error_value":
            clave = (e.get("sheet"), e.get("cell"))
            if esperados.get(clave) == e.get("error"):
                avisos.append(f"[esperado] {e.get('sheet')}!{e.get('cell')} "
                              f"muestra {e.get('error')} (bitacora de errores)")
            else:
                errores.append(f"[error_value] {e.get('sheet')}!{e.get('cell')} "
                               f"contiene {e.get('error')} "
                               f"{(e.get('formula') or '')[:60]}")
        elif tipo == "unknown_name_ref":
            avisos.append(f"[aviso] {e.get('sheet')}!{e.get('cell')} usa un nombre "
                          f"desconocido para el heurístico: "
                          f"{(e.get('formula') or '')[:50]} "
                          f"(funciones en español son falsos positivos esperados)")
    vistos = set()
    avisos_unicos = []
    for aviso in avisos:
        if aviso not in vistos:
            vistos.add(aviso)
            avisos_unicos.append(aviso)
    # El heurístico marca muchas funciones en español como nombres desconocidos;
    # se resumen en 3 ejemplos + contador para no ocultar las notas de preview/tier 2.
    ejemplo_heuristica = None
    ruido = [a for a in avisos_unicos if a.startswith("[aviso]")]
    if len(ruido) > 3:
        otros = [a for a in avisos_unicos if not a.startswith("[aviso]")]
        ejemplo_heuristica = (ruido[:3])
        avisos_unicos = otros + [f"[aviso] {len(ruido) - len(ejemplo_heuristica)} "
                                 f"referencias más a funciones en español "
                                 f"(falsos positivos esperados)"] + ejemplo_heuristica
    return errores, avisos_unicos


# ==============================================================================
# Verificacion estructural de planillas (formula de puntos acumulados)
# ==============================================================================

def _verificar_puntos_planilla(ruta, errores, avisos):
    from openpyxl import load_workbook

    import modulos.planillas.generador as gen

    codigo = ruta.parent.name
    seccion_archivo = ruta.stem[len("planilla_"):]
    jsons = sorted(ALUMNOS_DIR.glob(f"{codigo}/*.json"))
    if not jsons:
        errores.append(f"Planilla: no hay JSON de datos en {ALUMNOS_DIR / codigo}/")
        return

    datos = None
    for archivo in jsons:
        candidato = gen.cargar_datos_curso(archivo)
        if candidato.get("seccion", "") == seccion_archivo:
            datos = candidato
            break
    if datos is None:
        datos = gen.cargar_datos_curso(jsons[0])

    esquema = gen.construir_planilla(datos)
    n_ini = len(esquema.columnas_iniciales) + 1
    wb = load_workbook(ruta, data_only=False)
    primera_fila_alumno = 5  # encabezado en fila 4
    n_alumnos = len(datos.get("alumnos", []))

    for hoja in esquema.hojas:
        if hoja.nombre not in wb.sheetnames:
            errores.append(f"Planilla {hoja.nombre}: hoja ausente en el archivo")
            continue
        if not hoja.bloques_puntos:
            continue
        ws = wb[hoja.nombre]
        n_col = len(hoja.columnas(esquema.columnas_iniciales))
        posiciones = gen._posiciones_bloques(hoja, n_ini)
        filas_malas = []
        for offset in range(n_alumnos):
            fila = primera_fila_alumno + offset
            esperado = gen._formula_puntos_tareas(hoja, posiciones, fila)
            real = ws.cell(row=fila, column=n_col).value
            if real != esperado:
                filas_malas.append(fila)
                if len(filas_malas) == 1:
                    errores.append(
                        f"Planilla {hoja.nombre}: formula de puntos difiere del esquema.\n"
                        f"    Fila {fila} archivo : {real}\n"
                        f"    Fila {fila} esperado: {esperado}\n"
                        "    ¿Cambiaste bloques, etiquetas u orden? Regenera y revisa la formula."
                    )
        if len(filas_malas) > 1:
            errores.append(
                f"Planilla {hoja.nombre}: {len(filas_malas)} filas con formula "
                f"incorrecta (ej. filas {filas_malas[:5]})."
            )
        if not filas_malas:
            ejemplo = gen._formula_puntos_tareas(hoja, posiciones, primera_fila_alumno)
            avisos.append(
                f"Planilla {hoja.nombre}: formula de puntos correcta "
                f"en {n_alumnos} filas ({ejemplo})"
            )
    wb.close()


# ==============================================================================
# Nivel 2: recalculo dinamico con LibreOffice (solo planillas)
# ==============================================================================

def _tier2_planilla(ruta, errores, avisos):
    if SOFFICE is None:
        avisos.append("Tier 2 omitido: LibreOffice no está instalado")
        return
    tmp = Path(tempfile.mkdtemp(prefix="verificar_")) / "recalc.xlsx"
    proc = subprocess.run(
        [PY_SISTEMA, str(RECALC), str(ruta), str(tmp), "--timeout", "90"],
        capture_output=True, text=True,
    )
    if proc.returncode == 2:
        avisos.append("Tier 2 omitido: LibreOffice no disponible")
        return
    if proc.returncode != 0:
        errores.append(f"Tier 2: fallo el recálculo ({proc.returncode}): "
                       f"{(proc.stderr or proc.stdout).strip()[:200]}")
        return
    resultado = _formula_check_json(tmp)
    runtime = [e for e in resultado.get("errors", [])
               if e.get("type") in ("error_value", "malformed_error_cell")]
    if runtime:
        for e in runtime:
            errores.append(f"Tier 2 (recalculo): {e.get('sheet')}!{e.get('cell')} "
                           f"{e.get('error')} "
                           f"{(e.get('formula') or '')[:60]}")
    else:
        avisos.append(f"Tier 2: recálculo sin errores en tiempo de ejecución "
                      f"({resultado.get('formula_count', 0)} formulas re-evaluadas)")


# ==============================================================================
# Previsualizacion PDF y diff opcional
# ==============================================================================

def _render_pdf(ruta, errores, avisos):
    if SOFFICE is None:
        avisos.append("Preview omitido: LibreOffice no está instalado")
        return
    destino = RAIZ / "salida" / "preview"
    destino.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [SOFFICE, "--headless", "--convert-to", "pdf",
         "--outdir", str(destino), str(ruta)],
        capture_output=True, text=True,
    )
    if proc.returncode == 0:
        avisos.append(f"Preview PDF generado en {destino / (ruta.stem + '.pdf')}")
    else:
        avisos.append(f"Preview omitido: soffice devolvió {proc.returncode}")


def _diff_xl(a, b, errores, avisos):
    if XL is None:
        avisos.append("Diff omitido: `xl` (xl-agent-cli) no está instalado")
        return
    proc = subprocess.run(
        [XL, "diff", "compare", "--file-a", str(a), "--file-b", str(b)],
        capture_output=True, text=True,
    )
    if proc.returncode == 0:
        avisos.append(f"Diff: sin diferencias entre {a.name} y {b.name}")
    else:
        avisos.append(f"Diff: hay diferencias ({proc.returncode}). "
                      f"{(proc.stdout or proc.stderr).strip()[:300]}")


# ==============================================================================
# Orquestacion
# ==============================================================================

def _buscar_archivos(args):
    if args.rutas:
        rutas = []
        for r in args.rutas:
            p = Path(r)
            if not p.is_absolute():
                p = RAIZ / p
            rutas.append(p)
        return rutas
    return sorted(
        p for p in (RAIZ / "salida").rglob("*.xlsx")
        if "Nuevo" not in p.name
    )


def _verificar_archivo(ruta, args):
    errores = []
    avisos = []
    nombre = ruta.relative_to(RAIZ) if ruta.is_relative_to(RAIZ) else ruta
    print(f"\n=== {nombre} ===")

    if not ruta.exists():
        errores.append("El archivo no existe")
        return errores, avisos

    resultado = _formula_check_json(ruta)
    if not resultado.get("sheets_checked") and not resultado.get("errors"):
        errores.append(f"No se pudieron inspeccionar las hojas: "
                       f"{resultado.get('desc_error', 'sin salida')}")
    e, a = _clasificar_errores(ruta, resultado)
    errores.extend(e)
    avisos.extend(a)
    avisos.append(f"Nivel 1: {len(resultado.get('sheets_checked', []))} hojas, "
                  f"{resultado.get('formula_count', 0)} fórmulas revisadas")

    es_planilla = "planillas" in ruta.parts
    es_actividad = "actividades" in ruta.parts
    if es_planilla:
        _verificar_puntos_planilla(ruta, errores, avisos)
        if not args.no_recalc:
            _tier2_planilla(ruta, errores, avisos)
    elif es_actividad:
        avisos.append("Actividad en clase: sin guía ni solucionario "
                      "(las indicaciones viven en LMS); solo dataset y celdas de trabajo")
    else:
        faltan = [hoja for hoja in ("00_Guia_Laboratorio", "99_Solucionario_Docente")
                  if hoja not in resultado.get("sheets_checked", [])]
        if faltan:
            errores.append(f"Faltan hojas esperadas: {', '.join(faltan)}")
        avisos.append("Laboratorio: fórmulas en español no se re-evalúan "
                      "(Calc en inglés las marca como error; la revisión visual "
                      "se hace con el PDF)")

    if args.preview:
        _render_pdf(ruta, errores, avisos)

    for aviso in avisos[:10]:
        print(f"  · {aviso}")
    if len(avisos) > 10:
        print(f"  · … y {len(avisos) - 10} avisos más")
    for error in errores:
        print(f"  ! {error}")
    return errores, avisos


def main():
    parser = argparse.ArgumentParser(description="Verifica los xlsx generados en salida/.")
    parser.add_argument("rutas", nargs="*", help="Archivos a revisar (por defecto, todo salida/)")
    parser.add_argument("--preview", action="store_true",
                        help="Además, renderiza cada libro a PDF en salida/preview/")
    parser.add_argument("--no-recalc", action="store_true",
                        help="Omite el recálculo dinámico con LibreOffice (Tier 2)")
    parser.add_argument("--diff", nargs=2, metavar=("A", "B"),
                        help="Compara dos libros con `xl diff compare`")
    args = parser.parse_args()

    total_errores = 0
    for ruta in _buscar_archivos(args):
        errores, _ = _verificar_archivo(ruta, args)
        total_errores += len(errores)

    if args.diff:
        print("\n=== diff (xl) ===")
        errores, avisos = [], []
        _diff_xl(Path(args.diff[0]), Path(args.diff[1]), errores, avisos)
        for aviso in avisos:
            print(f"  · {aviso}")
        for error in errores:
            print(f"  ! {error}")
        total_errores += len(errores)

    if total_errores:
        print(f"\nRESULTADO: {total_errores} error(es) detectado(s)")
        return 1
    print("\nRESULTADO: OK (sin errores)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
