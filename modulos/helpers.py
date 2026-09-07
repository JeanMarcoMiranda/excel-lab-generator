"""Funciones compartidas para construir hojas de calculo.

Reemplazan las copias que antes vivian duplicadas en cada modulo. Todas las
funciones reciben un :class:`Tema` (ver ``config.estilos``) para mantener una
apariencia consistente sin redefinir estilos.
"""

from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from config.estilos import Tema


def _col_letra(col) -> str:
    """Letra de una columna aceptando indice numerico o letra."""
    if isinstance(col, int):
        return get_column_letter(col)
    return str(col).upper()


def _col_indice(col) -> int:
    """Indice numericro (1-based) de una columna."""
    if isinstance(col, int):
        return col
    return ord(str(col).upper()) - 64


def _celda_columna(ws, fila, col):
    """Crea/obtiene una celda en la fila dada y la columna (indice o letra)."""
    return ws.cell(row=fila, column=_col_indice(col))


def nueva_hoja(wb, nombre):
    ws = wb.create_sheet(nombre)
    ws.sheet_view.showGridLines = False
    return ws


def ajustar_anchos(ws, anchos):
    for columna, ancho in anchos.items():
        ws.column_dimensions[columna].width = ancho


def encabezado_simple(ws, titulo, nota, tema, col_fin="H"):
    """Encabezado liviano: titulo + nota (puntaje). Sin bloques oscuros."""
    col_fin = _col_letra(col_fin)

    ws.merge_cells(f"A1:{col_fin}1")
    ws.row_dimensions[1].height = 28
    c1 = ws["A1"]
    c1.value = titulo
    c1.font = tema.font_titulo
    c1.alignment = tema.align_titulo
    for numero in range(1, _col_indice(col_fin) + 1):
        ws.cell(row=1, column=numero).fill = tema.fill_band

    ws.merge_cells(f"A2:{col_fin}2")
    ws.row_dimensions[2].height = 16
    c2 = ws["A2"]
    c2.value = nota
    c2.font = tema.font_subtitulo
    c2.alignment = tema.align_titulo
    return 4


def encabezado_guia(ws, titulo, subtitulo, tema, col_fin="H"):
    """Encabezado de la hoja de guia (mas visible que el de ejercicios)."""
    col_fin = _col_letra(col_fin)

    ws.merge_cells(f"A1:{col_fin}1")
    ws.row_dimensions[1].height = 32
    c1 = ws["A1"]
    c1.value = titulo
    c1.font = Font(name=tema.font_titulo.name, size=22, bold=True, color=tema.color_texto)
    c1.alignment = tema.align_titulo

    ws.merge_cells(f"A2:{col_fin}2")
    ws.row_dimensions[2].height = 18
    c2 = ws["A2"]
    c2.value = subtitulo
    c2.font = tema.font_subtitulo
    c2.alignment = tema.align_titulo

    for fila in (1, 2):
        for numero in range(1, _col_indice(col_fin) + 1):
            ws.cell(row=fila, column=numero).fill = tema.fill_band
    return 4


def titulo_seccion(ws, fila, texto, tema, col_ini=1, col_fin="G"):
    c_ini = _col_letra(col_ini)
    c_fin = _col_letra(col_fin)
    ws.merge_cells(f"{c_ini}{fila}:{c_fin}{fila}")
    celda = _celda_columna(ws, fila, col_ini)
    celda.value = texto
    celda.font = tema.font_seccion
    celda.alignment = tema.align_titulo
    ws.row_dimensions[fila].height = 20
    return fila + 1


def subtitulo_ejercicio(ws, fila, texto, puntaje, tema, col_ini=1, col_fin="G"):
    """Titulo de cada bloque de ejercicio dentro de la guia, con su puntaje."""
    c_ini = _col_letra(col_ini)
    c_fin = _col_letra(col_fin)
    ws.merge_cells(f"{c_ini}{fila}:{c_fin}{fila}")
    celda = _celda_columna(ws, fila, col_ini)
    celda.value = f"{texto}   ·   {puntaje} pts"
    celda.font = tema.font_bold
    celda.fill = tema.fill_header
    celda.alignment = tema.align_seccion
    ws.row_dimensions[fila].height = 20
    return fila + 1


def parrafo(ws, fila, texto, tema, col_ini=1, col_fin="G", altura=None,
            negrita=False, cursiva=False):
    c_ini = _col_letra(col_ini)
    c_fin = _col_letra(col_fin)
    ws.merge_cells(f"{c_ini}{fila}:{c_fin}{fila}")
    celda = _celda_columna(ws, fila, col_ini)
    celda.value = texto
    if negrita:
        celda.font = tema.font_bold
    elif cursiva:
        celda.font = tema.font_small
    else:
        celda.font = tema.font_regular
    celda.alignment = tema.align_left
    if altura:
        ws.row_dimensions[fila].height = altura
    return fila + 1


def lista_pasos(ws, fila_ini, pasos, tema, col_ini=1, col_fin="G"):
    """Escribe pasos numerados. Devuelve la siguiente fila libre."""
    fila = fila_ini
    for idx, paso in enumerate(pasos, start=1):
        parrafo(ws, fila, f"{idx}.  {paso}", tema, col_ini=col_ini, col_fin=col_fin,
                altura=25 if len(paso) > 110 else 17)
        fila += 1
    return fila


def tabla_encabezado(ws, fila, encabezados, tema, col_ini=1):
    for i, texto in enumerate(encabezados):
        celda = ws.cell(row=fila, column=col_ini + i, value=texto)
        celda.font = tema.font_header
        celda.fill = tema.fill_header
        celda.alignment = tema.align_center
        celda.border = tema.border_thin
    ws.row_dimensions[fila].height = 20
    return fila + 1


def fila_datos(ws, fila, valores, tema, col_ini=1, zebra=False, formatos=None,
               alinear_texto_col1=True):
    for i, valor in enumerate(valores):
        celda = ws.cell(row=fila, column=col_ini + i, value=valor)
        celda.font = tema.font_regular
        celda.border = tema.border_thin
        celda.alignment = tema.align_left if (i == 0 and alinear_texto_col1) else tema.align_center
        if zebra:
            celda.fill = tema.fill_zebra
        if formatos and i in formatos:
            celda.number_format = formatos[i]
    return fila + 1


def celda_entrada(ws, direccion, tema, formato=None, valor=None):
    """Celda de trabajo del estudiante: fondo amarillo suave."""
    celda = ws[direccion]
    celda.fill = tema.fill_input
    celda.border = tema.border_thin
    celda.font = tema.font_regular
    celda.alignment = tema.align_center
    if formato:
        celda.number_format = formato
    if valor is not None:
        celda.value = valor
    return celda


def pie_pagina(ws, fila, texto_pie, tema, col_fin="G"):
    col_fin = _col_letra(col_fin)
    ws.merge_cells(f"A{fila}:{col_fin}{fila}")
    celda = ws.cell(row=fila, column=1, value=texto_pie)
    celda.font = tema.font_small
    celda.alignment = tema.align_left
    return fila + 1


__all__ = [
    "nueva_hoja",
    "ajustar_anchos",
    "encabezado_simple",
    "encabezado_guia",
    "titulo_seccion",
    "subtitulo_ejercicio",
    "parrafo",
    "lista_pasos",
    "tabla_encabezado",
    "fila_datos",
    "celda_entrada",
    "pie_pagina",
]