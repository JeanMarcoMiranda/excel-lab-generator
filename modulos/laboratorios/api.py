"""API de construccion de hojas de laboratorio fijadas al tema de laboratorio.

Cada modulo de semana solia redefinir el mismo bloque de wrappers que fija
``TEMA_LAB`` a las funciones de ``modulos.helpers``. Este modulo concentra esa
interfaz para que las semanas solo importen los nombres que necesitan de
``modulos.laboratorios.api`` y queden con el contenido (dataset, ejercicios y
guia).

El unico elemento que sigue dependiendo de cada semana es el texto del pie de
pagina, por lo que cada modulo conserva un pequeno ``pie`` propio (y la
semana 02 un par de forwarders extra con ``col_fin="H"`` por defecto).
"""

from config.estilos import TEMA_LAB
from modulos import helpers

# ==============================================================================
# Helpers fijos al tema de laboratorio
# ==============================================================================

nueva_hoja = helpers.nueva_hoja


def configurar(ws, anchos):
    return helpers.ajustar_anchos(ws, anchos)


def encabezado(ws, titulo, nota, col_fin="G"):
    return helpers.encabezado_simple(ws, titulo, nota, TEMA_LAB, col_fin=col_fin)


def encabezado_guia(ws, titulo, subtitulo, col_fin="H"):
    return helpers.encabezado_guia(ws, titulo, subtitulo, TEMA_LAB, col_fin=col_fin)


def titulo_seccion(ws, fila, texto, col_ini=1, col_fin="G"):
    return helpers.titulo_seccion(ws, fila, texto, TEMA_LAB,
                                  col_ini=col_ini, col_fin=col_fin)


def seccion(ws, fila, texto, col_fin):
    return titulo_seccion(ws, fila, texto, col_ini=1, col_fin=col_fin)


def subtitulo_ejercicio(ws, fila, texto, puntaje, col_ini=1, col_fin="G"):
    return helpers.subtitulo_ejercicio(ws, fila, texto, puntaje, TEMA_LAB,
                                       col_ini=col_ini, col_fin=col_fin)


def tabla_encabezado(ws, fila, encabezados, col_ini=1):
    return helpers.tabla_encabezado(ws, fila, encabezados, TEMA_LAB,
                                    col_ini=col_ini)


def fila_datos(ws, fila, valores, zebra=False, formatos=None,
               alinear_texto_col1=True, col_ini=1):
    return helpers.fila_datos(ws, fila, valores, TEMA_LAB, col_ini=col_ini,
                              zebra=zebra, formatos=formatos,
                              alinear_texto_col1=alinear_texto_col1)


def entrada(ws, direccion, formato=None, valor=None):
    return helpers.celda_entrada(ws, direccion, TEMA_LAB,
                                 formato=formato, valor=valor)


def pie_pagina(ws, fila, texto, col_fin="G"):
    return helpers.pie_pagina(ws, fila, texto, TEMA_LAB, col_fin=col_fin)


def parrafo(ws, fila, texto, col_fin, altura=None,
            negrita=False, cursiva=False):
    return helpers.parrafo(ws, fila, texto, TEMA_LAB, col_ini=1,
                           col_fin=col_fin, altura=altura,
                           negrita=negrita, cursiva=cursiva)


def lista(ws, fila, pasos, col_fin):
    return helpers.lista_pasos(ws, fila, pasos, TEMA_LAB, col_ini=1,
                               col_fin=col_fin)


def zona_preguntas(ws, fila, preguntas):
    return helpers.zona_preguntas(ws, fila, preguntas, TEMA_LAB)


def respuesta_texto(ws, fila):
    return helpers.respuesta_texto(ws, fila, TEMA_LAB)


# ==============================================================================
# Estilos y formatos del tema para uso directo
# ==============================================================================

FONT_TITULO = TEMA_LAB.font_titulo
FONT_SUBTITULO = TEMA_LAB.font_subtitulo
FONT_SECCION = TEMA_LAB.font_seccion
FONT_HEADER = TEMA_LAB.font_header
FONT_BOLD = TEMA_LAB.font_bold
FONT_REGULAR = TEMA_LAB.font_regular
FONT_SMALL = TEMA_LAB.font_small
FONT_CODE = TEMA_LAB.font_code

FILL_BAND = TEMA_LAB.fill_band
FILL_HEADER = TEMA_LAB.fill_header
FILL_SECTION = TEMA_LAB.fill_section
FILL_ZEBRA = TEMA_LAB.fill_zebra
FILL_INPUT = TEMA_LAB.fill_input
FILL_GREEN = TEMA_LAB.fill_ok
FILL_RED = TEMA_LAB.fill_red

ALIGN_CENTER = TEMA_LAB.align_center
ALIGN_LEFT = TEMA_LAB.align_left
ALIGN_RIGHT = TEMA_LAB.align_right

BORDER = TEMA_LAB.border_thin

FORMATO_MONEDA = TEMA_LAB.formato_moneda
FORMATO_PORCENTAJE = TEMA_LAB.formato_porcentaje
FORMATO_FECHA = TEMA_LAB.formato_fecha

__all__ = [
    "nueva_hoja",
    "configurar",
    "encabezado",
    "encabezado_guia",
    "titulo_seccion",
    "seccion",
    "subtitulo_ejercicio",
    "tabla_encabezado",
    "fila_datos",
    "entrada",
    "pie_pagina",
    "parrafo",
    "lista",
    "zona_preguntas",
    "respuesta_texto",
    "FONT_TITULO",
    "FONT_SUBTITULO",
    "FONT_SECCION",
    "FONT_HEADER",
    "FONT_BOLD",
    "FONT_REGULAR",
    "FONT_SMALL",
    "FONT_CODE",
    "FILL_BAND",
    "FILL_HEADER",
    "FILL_SECTION",
    "FILL_ZEBRA",
    "FILL_INPUT",
    "FILL_GREEN",
    "FILL_RED",
    "ALIGN_CENTER",
    "ALIGN_LEFT",
    "ALIGN_RIGHT",
    "BORDER",
    "FORMATO_MONEDA",
    "FORMATO_PORCENTAJE",
    "FORMATO_FECHA",
]