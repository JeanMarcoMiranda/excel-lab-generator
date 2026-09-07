"""Generacion de planillas de notas por curso a partir de los JSON en
``datos/alumnos``.

Cada archivo JSON describe un curso + seccion con su lista de alumnos. El
generador construye una planilla de registro (notas, practicas, tareas,
teoria, etc.) y la guarda en ``salida/planillas/<curso>/``.
"""

import json
from pathlib import Path
from typing import List

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from config.estilos import TEMA_PLANILLA
from config.settings import ALUMNOS_DIR, PLANILLAS_OUTPUT_DIR
from modulos import helpers

FORMATO_NOTA = "0.00"

COLUMNAS_NOTA = [
    "Teoria",
    "Practica",
    "Laboratorio",
    "Tarea",
    "PC1",
    "PC2",
    "Promedio",
]

COLUMNAS = ["N°", "Codigo", "Apellidos y nombres", "Seccion"] + COLUMNAS_NOTA
N_COLUMNAS = len(COLUMNAS)
ULTIMA_COLUMNA = get_column_letter(N_COLUMNAS)


def descubrir_archivos_alumnos(directorio: Path = ALUMNOS_DIR) -> List[Path]:
    """Lista los archivos JSON de alumnos, ordenados por ruta."""
    directorio = Path(directorio)
    return sorted(directorio.rglob("*.json"))


def cargar_datos_curso(archivo: Path) -> dict:
    """Lee y valida un archivo JSON de curso/seccion."""
    archivo = Path(archivo)
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    for campo in ("curso", "codigo_curso", "seccion", "alumnos"):
        if campo not in datos:
            raise ValueError(f"{archivo}: falta el campo '{campo}' en el JSON")
    return datos


def crear_planilla_curso(
    archivo_json: Path,
    output_dir: Path = PLANILLAS_OUTPUT_DIR,
) -> str:
    """Construye la planilla de notas de un curso/seccion y devuelve su ruta."""
    datos = cargar_datos_curso(archivo_json)
    curso = datos["curso"]
    codigo_curso = datos["codigo_curso"]
    seccion = datos["seccion"]
    alumnos = datos["alumnos"]

    wb = Workbook()
    ws = wb.active
    ws.title = f"Planilla {seccion}"
    ws.sheet_view.showGridLines = False
    helpers.ajustar_anchos(
        ws,
        {
            "A": 6,
            "B": 12,
            "C": 42,
            "D": 10,
            **{get_column_letter(i): 12 for i in range(5, N_COLUMNAS + 1)},
        },
    )

    # Titulo y subtitulo
    ws.merge_cells(f"A1:{ULTIMA_COLUMNA}1")
    c_titulo = ws["A1"]
    c_titulo.value = curso
    c_titulo.font = TEMA_PLANILLA.font_titulo
    c_titulo.alignment = TEMA_PLANILLA.align_titulo
    ws.row_dimensions[1].height = 30
    for col in range(1, N_COLUMNAS + 1):
        ws.cell(row=1, column=col).fill = TEMA_PLANILLA.fill_band

    ws.merge_cells(f"A2:{ULTIMA_COLUMNA}2")
    c_sub = ws["A2"]
    c_sub.value = f"Seccion {seccion} · Registro de notas y evaluaciones"
    c_sub.font = TEMA_PLANILLA.font_subtitulo
    c_sub.alignment = TEMA_PLANILLA.align_titulo
    for col in range(1, N_COLUMNAS + 1):
        ws.cell(row=2, column=col).fill = TEMA_PLANILLA.fill_band

    # Encabezado de la tabla
    fila = 4
    fila = helpers.tabla_encabezado(ws, fila, COLUMNAS, TEMA_PLANILLA)
    fila_ini = fila

    for indice, alumno in enumerate(alumnos):
        fila_datos = helpers.fila_datos(
            ws,
            fila,
            [
                indice + 1,
                alumno["codigo"],
                alumno["nombre_completo"],
                alumno.get("seccion", ""),
            ],
            TEMA_PLANILLA,
            zebra=(indice % 2 == 1),
        )
        for letra in range(5, N_COLUMNAS + 1):
            celda = ws.cell(row=fila, column=letra)
            celda.fill = TEMA_PLANILLA.fill_input
            celda.border = TEMA_PLANILLA.border_thin
            celda.font = TEMA_PLANILLA.font_regular
            celda.alignment = TEMA_PLANILLA.align_center
            celda.number_format = FORMATO_NOTA
        fila = fila_datos

    fila_fin = fila - 1

    ws.freeze_panes = f"A{fila_ini}"
    ws.auto_filter.ref = f"A4:{ULTIMA_COLUMNA}{fila_fin}"

    helpers.pie_pagina(
        ws,
        fila + 1,
        f"{curso} · Planilla de notas generada con openpyxl",
        TEMA_PLANILLA,
        col_fin=ULTIMA_COLUMNA,
    )

    carpeta = Path(output_dir) / codigo_curso
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"planilla_{seccion}.xlsx"
    wb.save(ruta)
    return str(ruta)


def crear_planillas(output_dir: Path = PLANILLAS_OUTPUT_DIR) -> List[str]:
    """Genera todas las planillas de los cursos encontrados en datos/alumnos."""
    creados = []
    for archivo in descubrir_archivos_alumnos():
        creados.append(crear_planilla_curso(archivo, output_dir=output_dir))
    return creados


__all__ = [
    "descubrir_archivos_alumnos",
    "cargar_datos_curso",
    "crear_planilla_curso",
    "crear_planillas",
]