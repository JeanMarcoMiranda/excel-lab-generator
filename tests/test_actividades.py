"""Tests de actividades en clase: estructura minima de cada libro del registro."""

from pathlib import Path

import pytest
from openpyxl import load_workbook

from config.estilos import TEMA_LAB
from modulos.actividades import REGISTRO_ACTIVIDADES

AMARILLO = TEMA_LAB.fill_input.fgColor.rgb


@pytest.mark.parametrize("clave", sorted(REGISTRO_ACTIVIDADES))
def test_cada_actividad_genera_libro_sin_guia_ni_solucionario(tmp_path, clave):
    ruta = Path(REGISTRO_ACTIVIDADES[clave](output_dir=tmp_path))
    assert ruta.exists(), f"actividad {clave} no genero archivo"
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames, f"actividad {clave} sin hojas"
        assert "00_Guia_Laboratorio" not in wb.sheetnames
        assert "99_Solucionario_Docente" not in wb.sheetnames
        for ws in wb.worksheets:
            assert ws.freeze_panes is not None, f"{clave} {ws.title} sin freeze_panes"
            assert ws.print_area, f"{clave} {ws.title} sin print_area"
        amarillas = sum(1 for ws in wb.worksheets for fila in ws.iter_rows()
                        for celda in fila if celda.fill.fgColor.rgb == AMARILLO)
        assert amarillas, f"actividad {clave} sin celdas de trabajo amarillas"
    finally:
        wb.close()
