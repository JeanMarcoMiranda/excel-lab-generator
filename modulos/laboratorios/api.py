"""API de construccion de hojas de laboratorio fijadas al tema de laboratorio.

Cada modulo de semana solia redefinir el mismo bloque de wrappers que fija
``TEMA_LAB`` a las funciones de ``modulos.helpers``. Este modulo concentra esa
interfaz para que las semanas solo importen los nombres que necesitan de
``modulos.laboratorios.api`` y queden con el contenido (dataset, ejercicios y
guia).

El unico elemento que sigue dependiendo de cada semana es el numero de semana
del pie de pagina, por lo que cada modulo conserva un ``pie`` delgado que delega
en ``pie_semana`` (y la semana 02 unos forwarders extra con ``col_fin="H"``
por defecto). El ensamblaje del libro (``ensamblar_libro``) y el cierre de cada
hoja (``finalizar_hoja``: freeze + print_area) tambien viven aqui.
"""

import logging
import re
from pathlib import Path

from openpyxl import Workbook

from config.estilos import TEMA_LAB
from modulos import helpers

LOG = logging.getLogger("excel_lab")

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


def zona_codigo(ws, fila, lineas=None, filas_libres=0, editable=True,
                numerar=True, col_fin="E"):
    return helpers.zona_codigo(ws, fila, TEMA_LAB, lineas=lineas,
                               filas_libres=filas_libres, editable=editable,
                               numerar=numerar, col_fin=col_fin)


# ==============================================================================
# Puntajes: una sola fuente de verdad por semana
# ==============================================================================
#
# Cada semana declara ``PUNTAJES = {"01": 4, ..., "Reto": 5}`` una sola vez. El
# encabezado de cada hoja (``nota_puntaje``), los titulos de la guia y del
# solucionario (``con_puntaje``) se derivan de ese dict, y ``validar_puntajes``
# comprueba el total y que cada bloque del solucionario sume su ejercicio.

PUNTAJE_TOTAL = 20

_CLAVE_EJERCICIO = re.compile(r"^\s*(?:Ejercicio\s+(\d{2})|(Reto))")


def clave_ejercicio(titulo):
    """``"Ejercicio 03 - ..."`` -> ``"03"``; ``"Reto ..."`` -> ``"Reto"``."""
    coincidencia = _CLAVE_EJERCICIO.match(titulo)
    if not coincidencia:
        raise ValueError(f"titulo sin clave de ejercicio: {titulo!r}")
    return coincidencia.group(1) or coincidencia.group(2)


def nota_puntaje(puntaje):
    """Nota del encabezado de una hoja de ejercicio: ``Puntaje: N pts``."""
    return f"Puntaje: {puntaje} pts"


def con_puntaje(titulo, puntaje):
    """Titulo de ejercicio con su puntaje: ``titulo (N pts)``."""
    return f"{titulo} ({puntaje} pts)"


def repartir_puntaje(puntaje, partes):
    """Reparte ``puntaje`` en ``partes`` criterios con 2 decimales.

    La ultima parte absorbe el redondeo para que la suma sea exacta
    (4 en 3 partes -> 1.33, 1.33, 1.34).
    """
    base = round(puntaje / partes, 2)
    return [base] * (partes - 1) + [round(puntaje - base * (partes - 1), 2)]


def sumas_por_bloque(bloques):
    """``{clave: suma}`` de bloques ``(titulo, filas)`` con el puntaje al final de cada fila."""
    sumas = {}
    for titulo, filas in bloques:
        clave = clave_ejercicio(titulo)
        sumas[clave] = sumas.get(clave, 0) + sum(fila[-1] for fila in filas)
    return sumas


def validar_puntajes(puntajes, sumas=None):
    """Valida el total (20) y, si se dan, las sumas por ejercicio del solucionario."""
    total = sum(puntajes.values())
    if abs(total - PUNTAJE_TOTAL) > 1e-6:
        raise ValueError(f"el puntaje total debe ser {PUNTAJE_TOTAL}, se obtuvo {total}")
    if sumas is None:
        return puntajes
    if set(sumas) != set(puntajes):
        raise ValueError(f"ejercicios del solucionario {sorted(sumas)} != {sorted(puntajes)}")
    for clave, suma in sumas.items():
        if abs(suma - puntajes[clave]) > 1e-6:
            raise ValueError(
                f"el solucionario asigna {suma} pts al ejercicio {clave}, "
                f"pero vale {puntajes[clave]}"
            )
    return puntajes


# ==============================================================================
# Pie, cierre de hoja y ensamblaje del libro (comunes a todas las semanas)
# ==============================================================================

TEXTO_PIE_BASE = "Curso de ejemplo · Semana {semana} · Institución"


def pie_semana(ws, fila, semana, col_fin="G"):
    """Pie de pagina estandar; solo varia el numero de semana."""
    return helpers.pie_pagina(
        ws, fila, TEXTO_PIE_BASE.format(semana=semana), TEMA_LAB,
        col_fin=col_fin,
    )


def finalizar_hoja(ws, fila, col_fin="G", freeze="A5", extra_filas=0):
    """Cierre estandar de hoja de ejercicio: freeze + print_area.

    ``fila`` es la ultima fila de contenido; ``extra_filas`` ajusta el area
    de impresion (p. ej. +2 si el pie quedo dos filas mas abajo).
    """
    ws.freeze_panes = freeze
    ws.print_area = f"A1:{col_fin}{fila + extra_filas}"
    return fila


def ensamblar_libro(output_dir, nombre_archivo, creadores, crear_solucionario):
    """Arma el libro: hojas de ejercicios + solucionario rojo, guarda y devuelve la ruta.

    ``creadores`` es una lista de (nombre_hoja, funcion(ws)).
    """
    ruta_salida = Path(output_dir)
    ruta_salida.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb.remove(wb.active)
    for nombre, creador in creadores:
        creador(nueva_hoja(wb, nombre))
    solucionario = nueva_hoja(wb, "99_Solucionario_Docente")
    solucionario.sheet_properties.tabColor = "C00000"
    crear_solucionario(solucionario)
    wb.active = 0
    ruta = ruta_salida / nombre_archivo
    wb.save(ruta)
    LOG.info("Archivo generado correctamente: %s", ruta)
    return str(ruta)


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
    "zona_codigo",
    "pie_semana",
    "finalizar_hoja",
    "ensamblar_libro",
    "PUNTAJE_TOTAL",
    "clave_ejercicio",
    "nota_puntaje",
    "con_puntaje",
    "repartir_puntaje",
    "sumas_por_bloque",
    "validar_puntajes",
    "TEXTO_PIE_BASE",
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
