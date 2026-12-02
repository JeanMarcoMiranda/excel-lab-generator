"""Planilla de puntos por actividades en clase.

Lee un JSON exportado desde el aula virtual (LMS) y crea una hoja con un
alumno por fila y una columna por actividad: 0.5 si cumplio, 0 si no.

Formato esperado del JSON::

    {
      "curso": "...", "consultado": "AAAA-MM-DD HH:MM",
      "actividades": [{"semana": "S01"}, ...],
      "alumnos": [{"codigo": "...", "nombre_completo": "...", "seccion": "...",
                   "estados": {"S01": "enviado" | "calificado_sin_envio" | "no_enviado"}}]
    }

Uso (desde la raiz del repo)::

    .venv/bin/python -m modulos.planillas.actividades_clase DATOS.json SALIDA.xlsx
"""

import argparse
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter

from config.estilos import TEMA_PLANILLA
from modulos import helpers

PUNTOS_ACTIVIDAD = 0.5
FORMATO_PUNTOS = "0.0"
COLUMNAS_INICIALES = ["N°", "Código", "Apellidos y nombres", "Sección"]
FILA_ENCABEZADO = 4

PUNTOS_POR_ESTADO = {
    "enviado": PUNTOS_ACTIVIDAD,
    "calificado_sin_envio": PUNTOS_ACTIVIDAD,
    "no_enviado": 0,
}


def _banda(ws, fila, texto, fuente, n_col):
    ws.merge_cells(start_row=fila, start_column=1, end_row=fila, end_column=n_col)
    celda = ws.cell(row=fila, column=1, value=texto)
    celda.font = fuente
    celda.alignment = TEMA_PLANILLA.align_titulo
    for col in range(1, n_col + 1):
        ws.cell(row=fila, column=col).fill = TEMA_PLANILLA.fill_band


def crear_planilla_actividades(datos: dict, ruta: Path) -> str:
    """Construye la planilla de actividades en clase y devuelve su ruta."""
    semanas = [a["semana"] for a in datos["actividades"]]
    columnas = COLUMNAS_INICIALES + semanas + ["Cumplidas", "Total puntos"]
    n_ini = len(COLUMNAS_INICIALES)
    n_col = len(columnas)
    col_ini = get_column_letter(n_ini + 1)
    col_fin = get_column_letter(n_ini + len(semanas))
    col_cumplidas, col_total = n_col - 1, n_col
    ultima_col = get_column_letter(n_col)

    wb = Workbook()
    ws = wb.active
    ws.title = "Actividades en clase"
    ws.sheet_view.showGridLines = False

    anchos = {"A": 6, "B": 14, "C": 42, "D": 15}
    anchos.update({get_column_letter(n_ini + i): 8 for i in range(1, len(semanas) + 1)})
    anchos.update({get_column_letter(col_cumplidas): 13, ultima_col: 15})
    helpers.ajustar_anchos(ws, anchos)

    _banda(ws, 1, f"{datos['curso']} · Actividades en clase",
           TEMA_PLANILLA.font_titulo, n_col)
    ws.row_dimensions[1].height = 30
    _banda(ws, 2,
           f"{semanas[0]} a {semanas[-1]} · {PUNTOS_ACTIVIDAD} puntos por actividad "
           f"cumplida · Consultado: {datos['consultado']}",
           TEMA_PLANILLA.font_subtitulo, n_col)

    fila = helpers.tabla_encabezado(ws, FILA_ENCABEZADO, columnas, TEMA_PLANILLA)
    fila_ini = fila

    for indice, alumno in enumerate(datos["alumnos"]):
        estados = [alumno["estados"][semana] for semana in semanas]
        rango = f"{col_ini}{fila}:{col_fin}{fila}"
        valores = [indice + 1, alumno["codigo"], alumno["nombre_completo"], alumno["seccion"]]
        valores += [PUNTOS_POR_ESTADO[estado] for estado in estados]
        valores += [f'=COUNTIF({rango},">0")', f"=SUM({rango})"]
        formatos = {i: FORMATO_PUNTOS for i in range(n_ini, n_ini + len(semanas))}
        formatos[col_total - 1] = FORMATO_PUNTOS
        helpers.fila_datos(ws, fila, valores, TEMA_PLANILLA, zebra=indice % 2 == 1,
                           formatos=formatos, alinear_texto_col1=False)
        ws.cell(row=fila, column=3).alignment = TEMA_PLANILLA.align_left

        for i, estado in enumerate(estados):
            celda = ws.cell(row=fila, column=n_ini + 1 + i)
            if estado == "calificado_sin_envio":
                celda.fill = TEMA_PLANILLA.fill_input
                celda.comment = Comment("Calificado sin envío en el aula virtual", "Planilla")
            elif estado == "no_enviado":
                celda.fill = TEMA_PLANILLA.fill_red
        for col in (col_cumplidas, col_total):
            celda = ws.cell(row=fila, column=col)
            celda.font = TEMA_PLANILLA.font_bold
            celda.fill = TEMA_PLANILLA.fill_ok
        fila += 1

    fila_fin = fila - 1
    ws.freeze_panes = ws.cell(row=fila_ini, column=n_ini + 1)
    ws.auto_filter.ref = f"A{FILA_ENCABEZADO}:{ultima_col}{fila_fin}"

    fila = helpers.pie_pagina(
        ws, fila + 1,
        "Rojo: sin envío (0). Amarillo: calificado sin envío en el aula virtual (0.5).",
        TEMA_PLANILLA, col_fin=ultima_col,
    )

    ws.print_area = f"A1:{ultima_col}{fila - 1}"
    ws.print_title_rows = f"{FILA_ENCABEZADO}:{FILA_ENCABEZADO}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    wb.save(ruta)
    return str(ruta)


def main():
    parser = argparse.ArgumentParser(description="Planilla de actividades en clase.")
    parser.add_argument("datos", type=Path)
    parser.add_argument("salida", type=Path)
    args = parser.parse_args()
    datos = json.loads(args.datos.read_text(encoding="utf-8"))
    print(f"Planilla generada: {crear_planilla_actividades(datos, args.salida)}")


if __name__ == "__main__":
    main()
