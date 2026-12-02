"""API de construccion de las actividades en clase.

Las actividades usan los mismos helpers y estilos que los laboratorios
(``TEMA_LAB``), pero se ensamblan distinto: sin ``00_Guia_Laboratorio`` ni
``99_Solucionario_Docente``. Cada ``actividadXX.py`` importa solo de aqui:
re-exporta los helpers de ``modulos.laboratorios.api`` y agrega
``pie_actividad`` y ``ensamblar_actividad``.
"""

import logging
from pathlib import Path

from openpyxl import Workbook

from modulos.laboratorios.api import (
    ALIGN_CENTER,
    ALIGN_LEFT,
    ALIGN_RIGHT,
    BORDER,
    FILL_GREEN,
    FILL_HEADER,
    FILL_INPUT,
    FILL_RED,
    FILL_ZEBRA,
    FONT_BOLD,
    FONT_CODE,
    FONT_REGULAR,
    FONT_SMALL,
    FORMATO_FECHA,
    FORMATO_MONEDA,
    FORMATO_PORCENTAJE,
    configurar,
    encabezado,
    entrada,
    fila_datos,
    finalizar_hoja,
    lista,
    nueva_hoja,
    parrafo,
    pie_semana,
    respuesta_texto,
    seccion,
    tabla_encabezado,
    titulo_seccion,
    zona_codigo,
    zona_preguntas,
)

LOG = logging.getLogger("excel_lab")


def pie_actividad(ws, fila, semana, col_fin="G"):
    """Pie estandar de la actividad (mismo texto que el del laboratorio)."""
    return pie_semana(ws, fila, semana, col_fin=col_fin)


def ensamblar_actividad(output_dir, nombre_archivo, creadores):
    """Arma el libro de actividad (dataset + hojas de trabajo) y devuelve la ruta.

    ``creadores`` es una lista de ``(nombre_hoja, funcion(ws))``.
    """
    ruta_salida = Path(output_dir)
    ruta_salida.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb.remove(wb.active)
    for nombre, creador in creadores:
        creador(nueva_hoja(wb, nombre))
    wb.active = 0
    ruta = ruta_salida / nombre_archivo
    wb.save(ruta)
    LOG.info("Archivo generado correctamente: %s", ruta)
    return str(ruta)


__all__ = [
    "ALIGN_CENTER",
    "ALIGN_LEFT",
    "ALIGN_RIGHT",
    "BORDER",
    "FILL_GREEN",
    "FILL_HEADER",
    "FILL_INPUT",
    "FILL_RED",
    "FILL_ZEBRA",
    "FONT_BOLD",
    "FONT_CODE",
    "FONT_REGULAR",
    "FONT_SMALL",
    "FORMATO_FECHA",
    "FORMATO_MONEDA",
    "FORMATO_PORCENTAJE",
    "configurar",
    "encabezado",
    "entrada",
    "fila_datos",
    "finalizar_hoja",
    "lista",
    "nueva_hoja",
    "parrafo",
    "respuesta_texto",
    "seccion",
    "tabla_encabezado",
    "titulo_seccion",
    "zona_codigo",
    "zona_preguntas",
    "pie_actividad",
    "ensamblar_actividad",
]
