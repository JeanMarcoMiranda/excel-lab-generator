"""Planilla de notas de laboratorios, practicas calificadas y proyecto final.

Lee un JSON exportado desde el aula virtual (LMS) y crea una hoja con un
alumno por fila y una columna por evaluacion, agrupadas por tipo. Las notas
vacias no se convierten en 0.

Formato esperado del JSON::

    {
      "curso": "...", "consultado": "AAAA-MM-DD HH:MM",
      "evaluaciones": [{"etiqueta": "Lab 1", "tipo": "Lab" | "PC" | "PF"}, ...],
      "alumnos": [{"codigo": "...", "nombre_completo": "...", "seccion": "...",
                   "notas": {"Lab 1": {"nota": 15 | null,
                                       "estado": "calificado" | "por_calificar" |
                                                 "reenviado" | "sin_registro"}}}]
    }

Uso (desde la raiz del repo)::

    .venv/bin/python -m modulos.planillas.notas_curso DATOS.json SALIDA.xlsx
"""

import argparse
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter

from config.estilos import TEMA_PLANILLA
from modulos import helpers
from modulos.planillas.actividades_clase import COLUMNAS_INICIALES, _banda

TITULOS_GRUPO = {"Lab": "Laboratorios", "PC": "Prácticas calificadas", "PF": "Proyecto"}
TEXTO_SIN_NOTA = {"por_calificar": "Pend.", "sin_registro": "—"}
FILA_GRUPOS = 3
FILA_ENCABEZADO = 4


def _encabezado_grupos(ws, evaluaciones, n_ini):
    """Agrupa las columnas por tipo (laboratorios / practicas / proyecto)."""
    for tipo, titulo in TITULOS_GRUPO.items():
        cols = [n_ini + 1 + i for i, e in enumerate(evaluaciones) if e["tipo"] == tipo]
        if not cols:
            continue
        ws.merge_cells(start_row=FILA_GRUPOS, start_column=cols[0],
                       end_row=FILA_GRUPOS, end_column=cols[-1])
        ws.cell(row=FILA_GRUPOS, column=cols[0], value=titulo)
        for col in cols:
            celda = ws.cell(row=FILA_GRUPOS, column=col)
            celda.font = TEMA_PLANILLA.font_bold
            celda.fill = TEMA_PLANILLA.fill_section
            celda.alignment = TEMA_PLANILLA.align_center
            celda.border = TEMA_PLANILLA.border_thin


def crear_planilla_notas(datos: dict, ruta: Path) -> str:
    """Construye la planilla de notas y devuelve su ruta."""
    evaluaciones = datos["evaluaciones"]
    etiquetas = [e["etiqueta"] for e in evaluaciones]
    columnas = COLUMNAS_INICIALES + etiquetas
    n_ini = len(COLUMNAS_INICIALES)
    n_col = len(columnas)
    ultima_col = get_column_letter(n_col)

    wb = Workbook()
    ws = wb.active
    ws.title = "Notas"
    ws.sheet_view.showGridLines = False

    anchos = {"A": 6, "B": 14, "C": 50, "D": 15}
    anchos.update({get_column_letter(c): 9 for c in range(n_ini + 1, n_col + 1)})
    anchos.update({get_column_letter(n_ini + 1 + i): 14
                   for i, e in enumerate(evaluaciones) if e["tipo"] == "PF"})
    helpers.ajustar_anchos(ws, anchos)

    tipos = {e["tipo"] for e in evaluaciones}
    contenido = ("Laboratorios, prácticas calificadas y proyecto final" if "PF" in tipos
                 else "Laboratorios y prácticas calificadas")
    _banda(ws, 1, f"{datos['curso']} · {contenido}",
           TEMA_PLANILLA.font_titulo, n_col)
    ws.row_dimensions[1].height = 30
    _banda(ws, 2, f"Notas de 0 a 20 · Consultado: {datos['consultado']}",
           TEMA_PLANILLA.font_subtitulo, n_col)
    _encabezado_grupos(ws, evaluaciones, n_ini)

    fila = helpers.tabla_encabezado(ws, FILA_ENCABEZADO, columnas, TEMA_PLANILLA)
    fila_ini = fila

    for indice, alumno in enumerate(datos["alumnos"]):
        notas = [alumno["notas"][etiqueta] for etiqueta in etiquetas]
        valores = [indice + 1, alumno["codigo"], alumno["nombre_completo"], alumno["seccion"]]
        valores += [
            n["nota"] if n["nota"] is not None else TEXTO_SIN_NOTA[n["estado"]]
            for n in notas
        ]
        formatos = {i: "0.##" if n["nota"] is not None and n["nota"] % 1 else "0"
                    for i, n in enumerate(notas, start=n_ini)}
        helpers.fila_datos(ws, fila, valores, TEMA_PLANILLA, zebra=indice % 2 == 1,
                           formatos=formatos, alinear_texto_col1=False)
        ws.cell(row=fila, column=3).alignment = TEMA_PLANILLA.align_left

        for col, nota in enumerate(notas, start=n_ini + 1):
            celda = ws.cell(row=fila, column=col)
            if nota["estado"] == "reenviado":
                celda.fill = TEMA_PLANILLA.fill_input
                celda.comment = Comment(
                    "Hay un envío posterior a esta nota, sin recalificar", "Planilla")
            elif nota["estado"] == "por_calificar":
                celda.fill = TEMA_PLANILLA.fill_input
            elif nota["nota"] == 0:
                celda.fill = TEMA_PLANILLA.fill_red
        fila += 1

    ws.freeze_panes = ws.cell(row=fila_ini, column=n_ini + 1)
    ws.auto_filter.ref = f"A{FILA_ENCABEZADO}:{ultima_col}{fila - 1}"

    fila = helpers.pie_pagina(
        ws, fila + 1,
        "Rojo: nota 0. Pend.: enviado, por calificar. —: sin nota ni envío. "
        "Nota en amarillo: reenviado después de calificar.",
        TEMA_PLANILLA, col_fin=ultima_col,
    )

    ws.print_area = f"A1:{ultima_col}{fila - 1}"
    ws.print_title_rows = f"{FILA_GRUPOS}:{FILA_ENCABEZADO}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    wb.save(ruta)
    return str(ruta)


def main():
    parser = argparse.ArgumentParser(description="Planilla de laboratorios, practicas y proyecto final.")
    parser.add_argument("datos", type=Path)
    parser.add_argument("salida", type=Path)
    args = parser.parse_args()
    datos = json.loads(args.datos.read_text(encoding="utf-8"))
    print(f"Planilla generada: {crear_planilla_notas(datos, args.salida)}")


if __name__ == "__main__":
    main()
