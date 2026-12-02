"""Laboratorio de ejemplo: formulas basicas y funciones de resumen.

Material ficticio de referencia. Muestra la estructura que debe seguir una
semana real (``contenido/laboratorios/semanaXX.py``):

* ``PUNTAJES``: unica fuente de los puntajes (suma 20).
* ``00_Guia_Laboratorio``: contexto y pasos de cada ejercicio.
* Hojas de ejercicio: tabla de datos + celdas amarillas de respuesta.
* ``99_Solucionario_Docente``: formula esperada (como texto, sin ``=``),
  resultado y criterios, con los resultados calculados del mismo dataset.
"""

from config.settings import LABORATORIOS_OUTPUT_DIR
from modulos.laboratorios.api import (
    ALIGN_LEFT,
    BORDER,
    FILL_GREEN,
    FONT_BOLD,
    FONT_REGULAR,
    FORMATO_MONEDA,
    FORMATO_PORCENTAJE,
    PUNTAJE_TOTAL,
    con_puntaje,
    configurar,
    encabezado,
    ensamblar_libro,
    entrada,
    fila_datos,
    finalizar_hoja,
    lista,
    nota_puntaje,
    parrafo,
    pie_semana,
    seccion,
    sumas_por_bloque,
    tabla_encabezado,
    validar_puntajes,
    zona_preguntas,
)

SEMANA = "01"


def pie(ws, fila, col_fin="E"):
    return pie_semana(ws, fila, SEMANA, col_fin=col_fin)


# Puntaje de cada ejercicio: unica fuente de verdad para la guia, el
# encabezado de cada hoja y el solucionario (validado con validar_puntajes).
PUNTAJES = {"01": 6, "02": 6, "Reto": 8}

# ==============================================================================
# DATASET FICTICIO
# ==============================================================================

# (producto, categoria, cantidad, precio unitario)
DATOS_VENTAS = [
    ("Cuaderno A4", "Papeleria", 40, 6.50),
    ("Lapicero azul", "Papeleria", 120, 1.20),
    ("Mochila escolar", "Accesorios", 8, 85.00),
    ("Calculadora basica", "Tecnologia", 15, 32.00),
    ("Resaltador", "Papeleria", 60, 2.80),
    ("Audifonos", "Tecnologia", 10, 49.90),
    ("Cartuchera", "Accesorios", 25, 18.00),
    ("Memoria USB 32 GB", "Tecnologia", 20, 27.50),
]
CATEGORIAS = ["Papeleria", "Accesorios", "Tecnologia"]

IMPORTES = [cantidad * precio for _, _, cantidad, precio in DATOS_VENTAS]
TOTAL_VENTAS = round(sum(IMPORTES), 2)
PROMEDIO_IMPORTE = round(TOTAL_VENTAS / len(DATOS_VENTAS), 2)
TOTAL_POR_CATEGORIA = {
    categoria: round(sum(i for (_, c, _, _), i in zip(DATOS_VENTAS, IMPORTES) if c == categoria), 2)
    for categoria in CATEGORIAS
}
CATEGORIA_LIDER = max(TOTAL_POR_CATEGORIA, key=TOTAL_POR_CATEGORIA.get)

FILA_DATOS = 5  # primera fila de datos en las hojas de ejercicio
FILA_FIN = FILA_DATOS + len(DATOS_VENTAS) - 1


def _tabla_ventas(ws, fila, con_importe):
    columnas = ["Producto", "Categoria", "Cantidad", "Precio unitario"]
    fila = tabla_encabezado(ws, fila, columnas + (["Importe"] if con_importe else []))
    for indice, (producto, categoria, cantidad, precio) in enumerate(DATOS_VENTAS):
        fila_datos(ws, fila, [producto, categoria, cantidad, precio],
                   zebra=(indice % 2 == 1), formatos={3: FORMATO_MONEDA})
        if con_importe:
            entrada(ws, f"E{fila}", formato=FORMATO_MONEDA)
        fila += 1
    return fila


# ==============================================================================
# HOJA 00 - GUIA
# ==============================================================================

def crear_guia(ws):
    configurar(ws, {"A": 3, "B": 30, "C": 60, "D": 8, "E": 8})
    fila = encabezado(ws, f"Laboratorio {SEMANA}: formulas basicas y funciones de resumen",
                      "Material de ejemplo - Duracion sugerida: 2 horas", "E")
    fila = seccion(ws, fila, "Informacion general", "E")
    for etiqueta, valor in [
        ("Semana", f"Semana {SEMANA}"),
        ("Tema", "Referencias, SUMA, PROMEDIO, SUMAR.SI, MAX y porcentajes"),
        ("Puntaje total", f"{PUNTAJE_TOTAL} puntos"),
    ]:
        ws.cell(fila, 2, etiqueta).font = FONT_BOLD
        ws.merge_cells(f"C{fila}:E{fila}")
        ws.cell(fila, 3, valor).font = FONT_REGULAR
        ws.cell(fila, 3).alignment = ALIGN_LEFT
        fila += 1
    fila += 1
    fila = seccion(ws, fila, "Como usar este archivo", "E")
    fila = lista(ws, fila, [
        "Resuelve cada ejercicio en su hoja. Escribe solo en las celdas amarillas.",
        "Usa funciones en espanol con punto y coma como separador (ej.: =SUMA(...)).",
        "No modifiques los datos de origen ni los nombres de las hojas.",
    ], "E")
    fila += 1
    fila = seccion(ws, fila, "Ejercicios del laboratorio", "E")
    for titulo, contexto, pasos in [
        (con_puntaje("Ejercicio 01 - Importes y totales", PUNTAJES["01"]),
         "Una libreria registra sus ventas del dia y necesita calcular el importe de cada linea.",
         ["Calcula el Importe de cada fila (Cantidad x Precio unitario) en la columna amarilla.",
          "Calcula el total vendido con SUMA y el importe promedio con PROMEDIO."]),
        (con_puntaje("Ejercicio 02 - Resumen por categoria", PUNTAJES["02"]),
         "La administracion quiere saber cuanto aporta cada categoria.",
         ["Usa SUMAR.SI para obtener el total de cada categoria.",
          "Comprueba que la suma de las categorias coincide con el total general."]),
        (con_puntaje("Reto - Categoria lider", PUNTAJES["Reto"]),
         "Hay que destacar la categoria con mas ventas en el informe del dia.",
         ["Identifica la categoria con mayor total (MAX).",
          "Calcula su participacion sobre el total en porcentaje.",
          "Escribe una conclusion breve."]),
    ]:
        fila = seccion(ws, fila, titulo, "E")
        fila = parrafo(ws, fila, f"Situacion: {contexto}", "E")
        fila = lista(ws, fila, pasos, "E")
        fila += 1
    pie(ws, fila, "E")
    finalizar_hoja(ws, fila, "E", "A4")


# ==============================================================================
# HOJAS DE EJERCICIO
# ==============================================================================

def crear_ej01(ws):
    configurar(ws, {"A": 22, "B": 14, "C": 12, "D": 16, "E": 18})
    fila = encabezado(ws, "Ejercicio 01 - Importes y totales", nota_puntaje(PUNTAJES["01"]), "E")
    fila = _tabla_ventas(ws, fila, con_importe=True)
    fila += 1
    _, fila = zona_preguntas(ws, fila, [
        ("Total vendido (SUMA de la columna Importe)", FORMATO_MONEDA),
        ("Importe promedio por linea (PROMEDIO)", FORMATO_MONEDA),
    ])
    fila += 1
    pie(ws, fila, "E")
    finalizar_hoja(ws, fila, "E")


def crear_ej02(ws):
    configurar(ws, {"A": 22, "B": 14, "C": 12, "D": 16, "E": 18})
    fila = encabezado(ws, "Ejercicio 02 - Resumen por categoria", nota_puntaje(PUNTAJES["02"]), "E")
    fila = _tabla_ventas(ws, fila, con_importe=False)
    fila += 1
    _, fila = zona_preguntas(ws, fila, [
        (f"Total de {categoria} (SUMAR.SI sobre Cantidad x Precio)", FORMATO_MONEDA)
        for categoria in CATEGORIAS
    ])
    fila += 1
    pie(ws, fila, "E")
    finalizar_hoja(ws, fila, "E")


def crear_reto(ws):
    configurar(ws, {"A": 22, "B": 14, "C": 12, "D": 16, "E": 30})
    fila = encabezado(ws, "Reto - Categoria lider", nota_puntaje(PUNTAJES["Reto"]), "E")
    fila = parrafo(ws, fila, "Usa los totales por categoria del ejercicio 02.", "E", cursiva=True)
    fila += 1
    _, fila = zona_preguntas(ws, fila, [
        ("Categoria con mayor total", None),
        ("Participacion de esa categoria sobre el total", FORMATO_PORCENTAJE),
        ("Conclusion: que harias con esta informacion?", None),
    ])
    fila += 1
    pie(ws, fila, "E")
    finalizar_hoja(ws, fila, "E")


# ==============================================================================
# HOJA 99 - SOLUCIONARIO
# ==============================================================================

def crear_solucionario(ws):
    configurar(ws, {"A": 26, "B": 42, "C": 18, "D": 36, "E": 8})
    fila = encabezado(ws, "99 - Solucionario docente",
                      f"Uso exclusivo del profesor - Puntaje total: {PUNTAJE_TOTAL} pts", "E")
    rango_importe = f"E{FILA_DATOS}:E{FILA_FIN}"
    participacion = TOTAL_POR_CATEGORIA[CATEGORIA_LIDER] / TOTAL_VENTAS
    bloques = [
        (con_puntaje("Ejercicio 01 - Importes y totales", PUNTAJES["01"]), [
            ("Importe por fila", f"C{FILA_DATOS}*D{FILA_DATOS}, copiada hacia abajo", "Ver tabla",
             "Formula relativa copiada en todas las filas", 2),
            ("Total vendido", f"SUMA({rango_importe})", f"S/ {TOTAL_VENTAS:,.2f}",
             "Rango completo de importes", 2),
            ("Importe promedio", f"PROMEDIO({rango_importe})", f"S/ {PROMEDIO_IMPORTE:,.2f}",
             "Usa PROMEDIO, no SUMA/8 escrito a mano", 2),
        ]),
        (con_puntaje("Ejercicio 02 - Resumen por categoria", PUNTAJES["02"]), [
            (f"Total {categoria}", f'SUMAR.SI sobre la columna Categoria con "{categoria}"',
             f"S/ {total:,.2f}", "Criterio por categoria correcto", 2)
            for categoria, total in TOTAL_POR_CATEGORIA.items()
        ]),
        (con_puntaje("Reto - Categoria lider", PUNTAJES["Reto"]), [
            ("Categoria lider", "MAX sobre los totales por categoria", CATEGORIA_LIDER,
             "Identifica la categoria correcta", 3),
            ("Participacion", "Total de la categoria / total vendido", f"{participacion:.2%}",
             "Formato de porcentaje", 3),
            ("Conclusion", "Texto libre", "Coherente con los datos",
             "Relaciona el resultado con una decision", 2),
        ]),
    ]
    for titulo, filas in bloques:
        fila = seccion(ws, fila, titulo, "E")
        fila = tabla_encabezado(ws, fila, ["Actividad", "Formula esperada", "Resultado",
                                           "Criterio", "Pts"])
        for indice, datos in enumerate(filas):
            fila = fila_datos(ws, fila, list(datos), zebra=(indice % 2 == 1))
        fila += 1
    ws.cell(fila, 1, "PUNTAJE TOTAL").font = FONT_BOLD
    ws.cell(fila, 2, PUNTAJE_TOTAL).font = FONT_BOLD
    ws.cell(fila, 2).fill = FILL_GREEN
    ws.cell(fila, 2).border = BORDER
    validar_puntajes(PUNTAJES, sumas_por_bloque(bloques))
    pie(ws, fila + 2, "E")
    finalizar_hoja(ws, fila, "E", "A4", extra_filas=2)


# ==============================================================================
# FUNCION PRINCIPAL
# ==============================================================================

def crear_semana_01(output_dir=LABORATORIOS_OUTPUT_DIR,
                    nombre_archivo="Laboratorio_Semana01_Ejemplo.xlsx"):
    """Crea y devuelve la ruta del libro de ejemplo de la semana 01."""
    return ensamblar_libro(
        output_dir,
        nombre_archivo,
        [
            ("00_Guia_Laboratorio", crear_guia),
            ("01_Importes", crear_ej01),
            ("02_Resumen_Categoria", crear_ej02),
            ("03_Reto", crear_reto),
        ],
        crear_solucionario,
    )


if __name__ == "__main__":
    crear_semana_01()
