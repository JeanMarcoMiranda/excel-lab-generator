"""Actividad en clase de ejemplo: resumen de ventas.

Material ficticio de referencia. Una actividad es un libro corto: dataset +
hojas de trabajo con celdas amarillas, sin guia ni solucionario (las
indicaciones van en el enunciado, ver ``ejemplos/enunciados/``). Los valores
esperados se exponen como constantes (clave del docente) y se validan al
generar.
"""

from config.settings import ACTIVIDADES_OUTPUT_DIR
from modulos.actividades.api import (
    FORMATO_MONEDA,
    configurar,
    encabezado,
    ensamblar_actividad,
    fila_datos,
    finalizar_hoja,
    pie_actividad,
    tabla_encabezado,
    zona_preguntas,
)

SEMANA = "01"


def pie(ws, fila, col_fin="E"):
    return pie_actividad(ws, fila, SEMANA, col_fin=col_fin)


# (region, mes, importe)
DATOS_VENTAS = [
    ("Norte", "Enero", 1200), ("Sur", "Enero", 950), ("Centro", "Enero", 1100),
    ("Norte", "Febrero", 1350), ("Sur", "Febrero", 1020), ("Centro", "Febrero", 980),
    ("Norte", "Marzo", 1500), ("Sur", "Marzo", 1180), ("Centro", "Marzo", 1240),
]

# Clave del docente (no va en el libro).
TOTAL_GENERAL = 10520
TOTAL_POR_REGION = {"Norte": 4050, "Sur": 3150, "Centro": 3320}


def _validar_dataset():
    assert sum(importe for *_, importe in DATOS_VENTAS) == TOTAL_GENERAL
    for region, total in TOTAL_POR_REGION.items():
        assert sum(i for r, _, i in DATOS_VENTAS if r == region) == total, region


def crear_datos(ws):
    configurar(ws, {"A": 14, "B": 14, "C": 14})
    fila = encabezado(ws, "Ventas por region (origen de la actividad)",
                      "No modifiques estos datos", "C")
    fila = tabla_encabezado(ws, fila, ["Region", "Mes", "Importe"])
    for indice, (region, mes, importe) in enumerate(DATOS_VENTAS):
        fila = fila_datos(ws, fila, [region, mes, importe], zebra=(indice % 2 == 1),
                          formatos={2: FORMATO_MONEDA})
    pie(ws, fila + 1, "C")
    finalizar_hoja(ws, fila, "C")


def crear_caso01(ws):
    configurar(ws, {"A": 14, "B": 14, "C": 14, "D": 14, "E": 20})
    fila = encabezado(ws, "Caso 1 - Total por region", "Resume la hoja de datos", "E")
    _, fila = zona_preguntas(ws, fila, [
        *[(f"Total de la region {region}", FORMATO_MONEDA) for region in TOTAL_POR_REGION],
        ("Total general", FORMATO_MONEDA),
    ])
    fila += 1
    pie(ws, fila, "E")
    finalizar_hoja(ws, fila, "E")


def crear_actividad_01(output_dir=ACTIVIDADES_OUTPUT_DIR,
                       nombre_archivo="Actividad_Semana01_Ejemplo.xlsx"):
    """Crea y devuelve la ruta del libro de la actividad de ejemplo."""
    _validar_dataset()
    return ensamblar_actividad(output_dir, nombre_archivo, [
        ("Datos_Ventas", crear_datos),
        ("Caso_01_Region", crear_caso01),
    ])


if __name__ == "__main__":
    crear_actividad_01()
