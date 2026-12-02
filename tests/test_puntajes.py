"""Coherencia de puntajes: guia, hojas y solucionario contra PUNTAJES.

Se revisa el libro generado (no el codigo): asi el test no depende de como
arme cada semana sus textos y detecta cualquier numero escrito a mano.
"""

import importlib
import re

import pytest
from openpyxl import load_workbook

from modulos.laboratorios import REGISTRO_SEMANAS
from modulos.laboratorios.api import PUNTAJE_TOTAL, clave_ejercicio

# "Ejercicio 03 - ... (4 pts)" o "Ejercicio 03 · ...   ·   4 pts" (semana 02)
TITULO = re.compile(r"^\s*(?:Ejercicio\s+\d{2}|Reto).*?(?:\((\d+) pts\)|·\s+(\d+) pts)\s*$", re.S)
NOTA = re.compile(r"^Puntaje: (\d+) pts$")

def _modulo(clave):
    return importlib.import_module(REGISTRO_SEMANAS[clave].__module__)


def _puntajes(clave):
    return _modulo(clave).PUNTAJES


# Una semana puede declarar EJERCICIOS_SIN_HOJA = {"Reto": "motivo"} si algun
# ejercicio aun no tiene hoja propia donde el alumno responda. El xfail es
# estricto: cuando la hoja exista, el test avisa para quitar la declaracion.
SIN_HOJA_PROPIA = {
    clave: "; ".join(f"{k}: {v}" for k, v in _modulo(clave).EJERCICIOS_SIN_HOJA.items())
    for clave in REGISTRO_SEMANAS
    if getattr(_modulo(clave), "EJERCICIOS_SIN_HOJA", None)
}


def _titulos(ws):
    """``{clave: puntaje}`` de los titulos de ejercicio con puntaje de una hoja."""
    encontrados = {}
    for fila in ws.iter_rows():
        for celda in fila:
            if isinstance(celda.value, str):
                coincidencia = TITULO.match(celda.value)
                if coincidencia:
                    puntaje = int(coincidencia.group(1) or coincidencia.group(2))
                    encontrados.setdefault(clave_ejercicio(celda.value), puntaje)
    return encontrados


def _hojas(wb):
    """``{clave: puntaje}`` segun el encabezado (A1 titulo, A2 nota) de cada hoja."""
    encontrados = {}
    for ws in wb.worksheets:
        nota = NOTA.match(str(ws["A2"].value or ""))
        if nota:
            encontrados[clave_ejercicio(str(ws["A1"].value))] = int(nota.group(1))
    return encontrados


@pytest.fixture(scope="module")
def libros(tmp_path_factory):
    salida = tmp_path_factory.mktemp("labs")
    rutas = {clave: fn(output_dir=salida) for clave, fn in REGISTRO_SEMANAS.items()}
    abiertos = {clave: load_workbook(ruta) for clave, ruta in rutas.items()}
    yield abiertos
    for wb in abiertos.values():
        wb.close()


@pytest.mark.parametrize("clave", sorted(REGISTRO_SEMANAS))
def test_puntajes_suman_el_total(clave):
    assert sum(_puntajes(clave).values()) == PUNTAJE_TOTAL


@pytest.mark.parametrize("clave", sorted(REGISTRO_SEMANAS))
def test_puntajes_coherentes(libros, clave):
    puntajes = _puntajes(clave)
    wb = libros[clave]

    guia = _titulos(wb["00_Guia_Laboratorio"])
    assert guia == puntajes, f"semana {clave}: la guia no coincide con PUNTAJES"

    for ejercicio, puntaje in _hojas(wb).items():
        assert puntajes.get(ejercicio) == puntaje, (
            f"semana {clave}: la hoja del ejercicio {ejercicio} dice {puntaje} pts"
        )

    solucionario = _titulos(wb["99_Solucionario_Docente"])
    if solucionario:  # la semana 15 lista criterios sin titulo por ejercicio
        assert solucionario == puntajes, f"semana {clave}: el solucionario no coincide"


@pytest.mark.parametrize("clave", [
    pytest.param(c, marks=pytest.mark.xfail(reason=SIN_HOJA_PROPIA[c], strict=True))
    if c in SIN_HOJA_PROPIA else c
    for c in sorted(REGISTRO_SEMANAS)
])
def test_cada_ejercicio_tiene_su_hoja(libros, clave):
    assert set(_hojas(libros[clave])) == set(_puntajes(clave))
