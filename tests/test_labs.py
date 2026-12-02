"""Tests de laboratorios: estructura minima de cada libro del registro."""

from pathlib import Path

import pytest
from openpyxl import load_workbook

from modulos.laboratorios import REGISTRO_SEMANAS


@pytest.mark.parametrize("clave", sorted(REGISTRO_SEMANAS))
def test_cada_semana_genera_libro_valido(tmp_path, clave):
    ruta = Path(REGISTRO_SEMANAS[clave](output_dir=tmp_path))
    assert ruta.exists(), f"semana {clave} no genero archivo"
    wb = load_workbook(ruta, data_only=False)
    try:
        assert "00_Guia_Laboratorio" in wb.sheetnames
        assert "99_Solucionario_Docente" in wb.sheetnames
        assert len(wb.sheetnames) >= 3
        sol = wb["99_Solucionario_Docente"]
        tab = sol.sheet_properties.tabColor
        assert tab is not None and str(getattr(tab, "rgb", tab)).endswith("C00000")
        for nombre in wb.sheetnames:
            if nombre.startswith(("00_", "99_")):
                continue
            ws = wb[nombre]
            assert ws.freeze_panes is not None, f"{clave} {nombre} sin freeze_panes"
            assert ws.print_area, f"{clave} {nombre} sin print_area"
    finally:
        wb.close()
