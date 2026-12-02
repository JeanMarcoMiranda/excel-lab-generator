"""Funciones compartidas para construir hojas de calculo.

Reemplazan las copias que antes vivian duplicadas en cada modulo. Todas las
funciones reciben un :class:`Tema` (ver ``config.estilos``) para mantener una
apariencia consistente sin redefinir estilos.
"""

import math

from openpyxl.styles import Font
from openpyxl.utils import column_index_from_string, get_column_letter


def _col_letra(col) -> str:
    """Letra de una columna aceptando indice numerico o letra."""
    if isinstance(col, int):
        return get_column_letter(col)
    return str(col).upper()


def _col_indice(col) -> int:
    """Indice numerico (1-based) de una columna."""
    if isinstance(col, int):
        return col
    return column_index_from_string(str(col).upper())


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
    if altura is None:
        altura = _altura_para(texto, _ancho_merge(ws, col_ini, col_fin), minimo=17)
    ws.row_dimensions[fila].height = altura
    return fila + 1


def lista_pasos(ws, fila_ini, pasos, tema, col_ini=1, col_fin="G"):
    """Escribe pasos numerados. Devuelve la siguiente fila libre."""
    fila = fila_ini
    for idx, paso in enumerate(pasos, start=1):
        parrafo(ws, fila, f"{idx}.  {paso}", tema, col_ini=col_ini,
                col_fin=col_fin)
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


# ==============================================================================
# Zona de preguntas (tabla de respuestas con celda amarilla)
# ==============================================================================

def _ancho_merge(ws, col_ini, col_fin) -> float:
    """Ancho total (unidades de columna) del rango horizontal col_ini:col_fin."""
    total = 0.0
    for indice in range(_col_indice(col_ini), _col_indice(col_fin) + 1):
        dims = ws.column_dimensions.get(get_column_letter(indice))
        total += dims.width if dims is not None and dims.width else 8.43
    return total


def _lineas(texto, ancho_total) -> int:
    """Estima cuantas lineas ocupara un texto en celdas fusionadas de ancho dado."""
    chars_por_linea = max(8, int(ancho_total * 0.95))
    return max(1, math.ceil(len(texto) / chars_por_linea))


def _altura_para(texto, ancho_total, minimo=24) -> int:
    """Altura de fila suficiente para mostrar ``texto`` completo (sin cortes)."""
    return max(minimo, _lineas(texto, ancho_total) * 15 + 6)


def zona_preguntas(ws, fila, preguntas, tema):
    """Zona de trabajo: pregunta (texto) en A:D y celda amarilla de resultado en E.

    ``preguntas`` es una lista de (texto, formato) o de solo texto (sin formato).
    La altura de cada fila se calcula para que las preguntas largas se vean
    completas. Retorna ``(fila_inicio, fila_siguiente)``.
    """
    ancho = _ancho_merge(ws, "A", "D")
    ws.merge_cells(f"A{fila}:D{fila}")
    celda_h = ws.cell(row=fila, column=1, value="Pregunta")
    celda_h.font = tema.font_header
    celda_h.fill = tema.fill_header
    celda_h.alignment = tema.align_center
    celda_h.border = tema.border_thin
    for col in ("A", "B", "C", "D", "E"):
        ws[f"{col}{fila}"].border = tema.border_thin
        ws[f"{col}{fila}"].fill = tema.fill_header
    celda_r = ws.cell(row=fila, column=5, value="Resultado")
    celda_r.font = tema.font_header
    celda_r.alignment = tema.align_center
    fila += 1
    inicio = fila
    for item in preguntas:
        texto, formato = (item, None) if isinstance(item, str) else item
        ws.merge_cells(f"A{fila}:D{fila}")
        c = ws.cell(row=fila, column=1, value=texto)
        c.font = tema.font_regular
        c.alignment = tema.align_left
        ws.row_dimensions[fila].height = _altura_para(texto, ancho, minimo=24)
        for col in ("A", "B", "C", "D", "E"):
            ws[f"{col}{fila}"].border = tema.border_thin
        celda_entrada(ws, f"E{fila}", tema, formato=formato)
        fila += 1
    return inicio, fila


def respuesta_texto(ws, fila, tema, col_letra="E", minimo=24, max_altura=90):
    """Prepara una celda amarilla para una respuesta de texto larga.

    Alinea a la izquierda y deja la altura suficiente para leer el texto sin
    que se corte dentro de la columna ``col_letra``.
    """
    ancho = ws.column_dimensions[col_letra].width or 8.43
    ws[f"{col_letra}{fila}"].alignment = tema.align_left
    lineas = max(4, _lineas("a" * 180, ancho))
    altura = min(lineas * 15 + 6, max_altura)
    ws.row_dimensions[fila].height = max(ws.row_dimensions[fila].height or minimo, altura)


# ==============================================================================
# Zona de codigo (transcripcion de procedimientos VBA)
# ==============================================================================

def zona_codigo(ws, fila, tema, lineas=None, filas_libres=0, editable=True,
                numerar=True, col_fin="E"):
    """Zona para transcribir codigo VBA: una instruccion por fila.

    Con ``numerar`` la instruccion va en B hasta ``col_fin`` y el numero de linea
    en A (hojas de ejercicio). Sin numerar ocupa desde A (bloques de referencia).
    ``editable`` pinta la zona con el amarillo de trabajo; si es falso usa la
    zebra de las tablas de referencia. Devuelve ``(fila_inicio, fila_siguiente)``.
    """
    lineas = list(lineas or [])
    total = max(len(lineas), filas_libres)
    relleno = tema.fill_input if editable else tema.fill_zebra
    col_ini = "B" if numerar else "A"
    columna_texto = 2 if numerar else 1
    columnas_fill = ("B", "C", "D", "E") if numerar else ("A", "B", "C", "D", "E")
    inicio = fila
    for indice in range(1, total + 1):
        texto = lineas[indice - 1] if indice <= len(lineas) else None
        if numerar:
            numero = ws.cell(row=fila, column=1, value=indice)
            numero.font = tema.font_small
            numero.alignment = tema.align_center
            numero.border = tema.border_thin
        ws.merge_cells(f"{col_ini}{fila}:{col_fin}{fila}")
        for columna in ("A", "B", "C", "D", "E"):
            ws[f"{columna}{fila}"].border = tema.border_thin
        for columna in columnas_fill:
            ws[f"{columna}{fila}"].fill = relleno
        celda = ws.cell(row=fila, column=columna_texto, value=texto)
        celda.font = tema.font_code
        celda.alignment = tema.align_left
        ws.row_dimensions[fila].height = 16
        fila += 1
    return inicio, fila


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
    "zona_preguntas",
    "respuesta_texto",
    "zona_codigo",
]
