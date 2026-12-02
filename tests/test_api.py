"""Tests de los helpers de ensamblaje en modulos.laboratorios.api."""

from pathlib import Path

import pytest
from openpyxl import load_workbook

from modulos.contenido import texto_pie
from modulos.laboratorios import api


def test_pie_semana_texto(tmp_path):
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    api.pie_semana(ws, 3, "06")
    assert ws["A3"].value == texto_pie("06")
    assert "Semana 06" in ws["A3"].value


def test_finalizar_hoja(tmp_path):
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    api.finalizar_hoja(ws, 10, "E", "A4", extra_filas=2)
    assert ws.freeze_panes == "A4"
    assert str(ws.print_area).endswith("$A$1:$E$12")


def test_ensamblar_libro(tmp_path):
    def _creadora(ws):
        ws["A1"] = "hola"

    def _sol(ws):
        ws["A1"] = "sol"

    ruta = api.ensamblar_libro(tmp_path, "Libro.xlsx", [("01_Hoja", _creadora)], _sol)
    assert Path(ruta).exists()
    wb = load_workbook(ruta)
    try:
        assert wb.sheetnames == ["01_Hoja", "99_Solucionario_Docente"]
        assert wb["01_Hoja"]["A1"].value == "hola"
        tab = wb["99_Solucionario_Docente"].sheet_properties.tabColor
        assert str(getattr(tab, "rgb", tab)).endswith("C00000")
        assert wb.active.title == "01_Hoja"
    finally:
        wb.close()


# ------------------------------------------------------------------------------
# Puntajes
# ------------------------------------------------------------------------------

def test_clave_ejercicio():
    assert api.clave_ejercicio("Ejercicio 03 - SI anidado (4 pts)") == "03"
    assert api.clave_ejercicio("Ejercicio 01 · Referencias") == "01"
    assert api.clave_ejercicio("Reto integrador - Decisiones") == "Reto"
    with pytest.raises(ValueError):
        api.clave_ejercicio("99 - Solucionario docente")


def test_textos_de_puntaje():
    assert api.nota_puntaje(4) == "Puntaje: 4 pts"
    assert api.con_puntaje("Ejercicio 01 - X", 3) == "Ejercicio 01 - X (3 pts)"


@pytest.mark.parametrize("puntaje,partes", [(4, 3), (4, 2), (5, 3), (3, 4), (6, 7)])
def test_repartir_puntaje_suma_exacta(puntaje, partes):
    repartos = api.repartir_puntaje(puntaje, partes)
    assert len(repartos) == partes
    assert abs(sum(repartos) - puntaje) < 1e-9


def test_repartir_puntaje_compensa_en_la_ultima_parte():
    assert api.repartir_puntaje(4, 3) == [1.33, 1.33, 1.34]


def test_validar_puntajes_ok():
    puntajes = {"01": 4, "02": 4, "03": 4, "04": 3, "Reto": 5}
    bloques = [("Ejercicio 01 - a", [("x", 2), ("y", 2)]),
               ("Ejercicio 02 - b", [("x", 4)]),
               ("Ejercicio 03 - c", [("x", 1.33), ("y", 1.33), ("z", 1.34)]),
               ("Ejercicio 04 - d", [("x", 3)]),
               ("Reto - e", [("x", 5)])]
    assert api.validar_puntajes(puntajes, api.sumas_por_bloque(bloques)) is puntajes


def test_validar_puntajes_total_distinto_de_20():
    with pytest.raises(ValueError, match="total"):
        api.validar_puntajes({"01": 4, "02": 4})


def test_validar_puntajes_bloque_descuadrado():
    puntajes = {"01": 10, "02": 10}
    with pytest.raises(ValueError, match="ejercicio 02"):
        api.validar_puntajes(puntajes, {"01": 10, "02": 9.99})


def test_validar_puntajes_ejercicio_faltante():
    with pytest.raises(ValueError, match="ejercicios del solucionario"):
        api.validar_puntajes({"01": 10, "02": 10}, {"01": 20})
