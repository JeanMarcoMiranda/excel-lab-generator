"""Tests de los helpers de ensamblaje en modulos.laboratorios.api."""

from pathlib import Path

from openpyxl import load_workbook

from modulos.laboratorios import api


def test_pie_semana_texto(tmp_path):
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    api.pie_semana(ws, 3, "06")
    assert ws["A3"].value == "Curso de ejemplo · Semana 06 · Institución"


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
