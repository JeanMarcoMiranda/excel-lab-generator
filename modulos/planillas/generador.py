"""Generacion de planillas de notas por curso a partir de los JSON en
``datos/alumnos``.

Cada archivo JSON describe un curso + seccion con su lista de alumnos. El
generador construye una planilla de registro (notas, practicas, tareas,
teoria, etc.) y la guarda en ``salida/planillas/<curso>/``.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from config.estilos import TEMA_PLANILLA
from config.settings import ALUMNOS_DIR, PLANILLAS_OUTPUT_DIR
from modulos import helpers

FORMATO_NOTA = "0.00"

# ==============================================================================
# Esquemas de planilla
# ==============================================================================
# Cada curso puede definir un esquema propio. En caso de no tener uno, se usa el
# esquema generico (COLUMNAS_NOTA).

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


@dataclass
class BloqueEvaluacion:
    """Un grupo de columnas de evaluacion contiguas dentro de una hoja.

    - ``etiqueta``: texto base que se combina con el indice (p. ej. "Lab 1").
    - ``cantidad``: numeros de columnas dentro del bloque.
    - ``nota_max``: escala maxima de la nota escrita (p. ej. 20).
    - ``puntos``: si se define, cada nota aporta ``nota/nota_max * puntos``
      puntos a una celda de total al final (para tareas teoricas).
    """

    etiqueta: str
    cantidad: int
    nota_max: float = 20.0
    puntos: Optional[float] = None
    ancho: int = 10

    def col_names(self) -> List[str]:
        if self.cantidad == 1:
            return [self.etiqueta]
        return [f"{self.etiqueta} {i}" for i in range(1, self.cantidad + 1)]


@dataclass
class HojaPlanilla:
    """Una pestana (hoja) dentro de la planilla de un curso.

    - ``nombre``: nombre de la pestana.
    - ``titulo`` / ``subtitulo``: texto del encabezado de la hoja.
    - ``bloques``: evaluaciones de esta hoja.
    - ``bloques_puntos``: bloques cuyo total de puntos acumulados se muestra
      en una celda al final de la hoja (p. ej. tareas teoricas).
    """

    nombre: str
    titulo: str
    subtitulo: str
    bloques: List[BloqueEvaluacion] = field(default_factory=list)
    bloques_puntos: List[str] = field(default_factory=list)
    etiqueta_total_puntos: str = "Puntos"

    def columnas(self, columnas_iniciales: List[str]) -> List[str]:
        columnas = list(columnas_iniciales)
        for bloque in self.bloques:
            columnas.extend(bloque.col_names())
        if self.bloques_puntos:
            columnas.append(self.etiqueta_total_puntos)
        return columnas


@dataclass
class EsquemaPlanilla:
    """Estructura de hojas de la planilla de un curso."""

    hojas: List[HojaPlanilla] = field(default_factory=list)
    columnas_iniciales: List[str] = field(
        default_factory=lambda: ["N°", "Codigo", "Apellidos y nombres", "Seccion"]
    )


def esquema_para_curso(codigo_curso: str) -> Optional[EsquemaPlanilla]:
    """Devuelve el esquema de planilla de un curso, o ``None`` si usa el generico."""
    if codigo_curso == "curso_ejemplo":
        return EsquemaPlanilla(
            hojas=[
                HojaPlanilla(
                    nombre="Laboratorios",
                    titulo="Registro de Laboratorios",
                    subtitulo="Laboratorios 1 a 16 · escala 0 a 20",
                    bloques=[BloqueEvaluacion(etiqueta="Lab", cantidad=16)],
                ),
                HojaPlanilla(
                    nombre="Practicas",
                    titulo="Registro de Practicas Calificadas",
                    subtitulo="Practicas calificadas 1 a 4 · escala 0 a 20",
                    bloques=[BloqueEvaluacion(etiqueta="Práctica", cantidad=4)],
                ),
                HojaPlanilla(
                    nombre="Tareas",
                    titulo="Registro de Tareas en Clase Teorica",
                    subtitulo="Tareas 1 a 16 · nota 0 a 20 · suma puntos acumulados",
                    bloques=[
                        BloqueEvaluacion(
                            etiqueta="Tarea",
                            cantidad=16,
                            nota_max=20.0,
                            puntos=0.5,
                        ),
                    ],
                    bloques_puntos=["Tarea"],
                    etiqueta_total_puntos="Puntos tareas",
                ),
            ],
        )
    return None


def construir_planilla(datos: dict) -> EsquemaPlanilla:
    """Elige y materializa el esquema de hojas de una planilla."""
    esquema = esquema_para_curso(datos.get("codigo_curso", ""))
    if esquema is not None:
        return esquema
    return EsquemaPlanilla(
        hojas=[
            HojaPlanilla(
                nombre="Notas",
                titulo="Registro de notas",
                subtitulo="Evaluaciones",
                bloques=[
                    BloqueEvaluacion(etiqueta="Teoria", cantidad=1),
                    BloqueEvaluacion(etiqueta="Practica", cantidad=1),
                    BloqueEvaluacion(etiqueta="Laboratorio", cantidad=1),
                    BloqueEvaluacion(etiqueta="Tarea", cantidad=1),
                    BloqueEvaluacion(etiqueta="PC1", cantidad=1),
                    BloqueEvaluacion(etiqueta="PC2", cantidad=1),
                    BloqueEvaluacion(etiqueta="Promedio", cantidad=1),
                ],
            ),
        ],
    )


def descubrir_archivos_alumnos(directorio: Path = ALUMNOS_DIR) -> List[Path]:
    """Lista los archivos JSON de alumnos, ordenados por ruta."""
    directorio = Path(directorio)
    return sorted(directorio.rglob("*.json"))


def cargar_datos_curso(archivo: Path) -> dict:
    """Lee y valida un archivo JSON de curso/seccion."""
    archivo = Path(archivo)
    try:
        datos = json.loads(archivo.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{archivo}: JSON inválido ({exc})") from exc
    if not isinstance(datos, dict):
        raise ValueError(f"{archivo}: el JSON debe ser un objeto")
    for campo in ("curso", "codigo_curso", "seccion", "alumnos"):
        if campo not in datos:
            raise ValueError(f"{archivo}: falta el campo '{campo}' en el JSON")
    for campo in ("curso", "codigo_curso", "seccion"):
        if not isinstance(datos[campo], str) or not datos[campo].strip():
            raise ValueError(f"{archivo}: el campo '{campo}' debe ser texto no vacío")
    alumnos = datos["alumnos"]
    if not isinstance(alumnos, list) or not alumnos:
        raise ValueError(f"{archivo}: el campo 'alumnos' debe ser una lista no vacía")
    vistos = set()
    for idx, alumno in enumerate(alumnos):
        donde = f"{archivo}: alumno #{idx + 1}"
        if not isinstance(alumno, dict):
            raise ValueError(f"{donde}: debe ser un objeto")
        codigo = alumno.get("codigo")
        if isinstance(codigo, int):
            codigo = str(codigo)
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError(f"{donde}: 'codigo' debe ser texto no vacío")
        if codigo in vistos:
            raise ValueError(f"{donde}: codigo duplicado '{codigo}'")
        vistos.add(codigo)
        if not isinstance(alumno.get("nombre_completo"), str) or not alumno["nombre_completo"].strip():
            raise ValueError(f"{donde}: 'nombre_completo' debe ser texto no vacío")
        if "seccion" in alumno and not isinstance(alumno["seccion"], str):
            raise ValueError(f"{donde}: 'seccion' debe ser texto")
    return datos


def _posiciones_bloques(hoja: HojaPlanilla, n_ini: int) -> dict:
    """Devuelve {etiqueta_bloque: (columna_inicial, columna_final)} 1-based."""
    col = n_ini
    posiciones = {}
    for bloque in hoja.bloques:
        posiciones[bloque.etiqueta] = (col, col + bloque.cantidad - 1)
        col += bloque.cantidad
    return posiciones


def _formula_puntos_tareas(hoja: HojaPlanilla, posiciones: dict, fila: int) -> Optional[str]:
    """Formula Excel del total de puntos de las tareas teoricas.

    Cada tarea con nota ``N`` (escala 0..nota_max) aporta
    ``N / nota_max * puntos``. Ejemplo: nota 16/20 con 0.5 pts por tarea
    aporta ``16/20*0.5 = 0.4`` puntos.
    """
    terminos = []
    for etiqueta in hoja.bloques_puntos:
        inicio, _ = posiciones.get(etiqueta, (None, None))
        if inicio is None:
            continue
        bloque = next(b for b in hoja.bloques if b.etiqueta == etiqueta)
        if not bloque.puntos:
            continue
        for i in range(bloque.cantidad):
            letra = get_column_letter(inicio + i)
            terminos.append(f"({letra}{fila}/{bloque.nota_max}*{bloque.puntos})")
    if not terminos:
        return None
    return "=" + "+".join(terminos)


def _render_hoja(
    ws,
    curso: str,
    seccion: str,
    hoja: HojaPlanilla,
    columnas_iniciales: List[str],
    alumnos: List[dict],
) -> None:
    """Rellena una pestana de la planilla con titulo, encabezado y alumnos."""
    columnas = hoja.columnas(columnas_iniciales)
    n_col = len(columnas)
    n_ini = len(columnas_iniciales) + 1
    ultima_col = get_column_letter(n_col)
    posiciones = _posiciones_bloques(hoja, n_ini)

    # Anchos de columna (offset acumulativo entre bloques)
    anchos = {"A": 6, "B": 12, "C": 42, "D": 10}
    col = n_ini
    for bloque in hoja.bloques:
        for _ in range(bloque.cantidad):
            anchos[get_column_letter(col)] = bloque.ancho
            col += 1
    if hoja.bloques_puntos:
        anchos[ultima_col] = 12
    helpers.ajustar_anchos(ws, anchos)

    # Titulo
    ws.merge_cells(f"A1:{ultima_col}1")
    c_titulo = ws["A1"]
    c_titulo.value = f"{curso} · {hoja.titulo}"
    c_titulo.font = TEMA_PLANILLA.font_titulo
    c_titulo.alignment = TEMA_PLANILLA.align_titulo
    ws.row_dimensions[1].height = 30
    for col in range(1, n_col + 1):
        ws.cell(row=1, column=col).fill = TEMA_PLANILLA.fill_band

    # Subtitulo
    ws.merge_cells(f"A2:{ultima_col}2")
    c_sub = ws["A2"]
    c_sub.value = f"Seccion {seccion} · {hoja.subtitulo}"
    c_sub.font = TEMA_PLANILLA.font_subtitulo
    c_sub.alignment = TEMA_PLANILLA.align_titulo
    for col in range(1, n_col + 1):
        ws.cell(row=2, column=col).fill = TEMA_PLANILLA.fill_band

    # Encabezado de la tabla
    fila = 4
    fila = helpers.tabla_encabezado(ws, fila, columnas, TEMA_PLANILLA)
    fila_ini = fila

    for indice, alumno in enumerate(alumnos):
        helpers.fila_datos(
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
        for letra in range(n_ini, n_col + 1):
            celda = ws.cell(row=fila, column=letra)
            celda.fill = TEMA_PLANILLA.fill_input
            celda.border = TEMA_PLANILLA.border_thin
            celda.font = TEMA_PLANILLA.font_regular
            celda.alignment = TEMA_PLANILLA.align_center
            celda.number_format = FORMATO_NOTA

        # Celda de puntos acumulados por tareas teoricas
        if hoja.bloques_puntos:
            celda_puntos = ws.cell(
                row=fila,
                column=n_col,
                value=_formula_puntos_tareas(hoja, posiciones, fila),
            )
            celda_puntos.fill = TEMA_PLANILLA.fill_ok
            celda_puntos.number_format = "0.00"

        fila += 1

    fila_fin = fila - 1

    ws.freeze_panes = f"A{fila_ini}"
    ws.auto_filter.ref = f"A4:{ultima_col}{fila_fin}"

    helpers.pie_pagina(
        ws,
        fila + 1,
        f"{curso} · {hoja.nombre} · Planilla de notas generada con openpyxl",
        TEMA_PLANILLA,
        col_fin=ultima_col,
    )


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

    esquema = construir_planilla(datos)

    wb = Workbook()
    wb.remove(wb.active)

    for hoja in esquema.hojas:
        ws = new_hoja = wb.create_sheet(hoja.nombre)
        new_hoja.sheet_view.showGridLines = False
        _render_hoja(ws, curso, seccion, hoja, esquema.columnas_iniciales, alumnos)

    wb.active = 0

    carpeta = Path(output_dir) / codigo_curso
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"planilla_{seccion}.xlsx"
    wb.save(ruta)
    return str(ruta)


def crear_planillas(output_dir: Path = PLANILLAS_OUTPUT_DIR,
                    datos_dir: Path = ALUMNOS_DIR) -> List[str]:
    """Genera una planilla por cada JSON de alumnos encontrado en ``datos_dir``."""
    creados = []
    for archivo in descubrir_archivos_alumnos(datos_dir):
        creados.append(crear_planilla_curso(archivo, output_dir=output_dir))
    return creados


__all__ = [
    "BloqueEvaluacion",
    "HojaPlanilla",
    "EsquemaPlanilla",
    "descubrir_archivos_alumnos",
    "cargar_datos_curso",
    "construir_planilla",
    "esquema_para_curso",
    "crear_planilla_curso",
    "crear_planillas",
]
