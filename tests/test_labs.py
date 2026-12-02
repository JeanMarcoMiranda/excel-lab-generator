"""Tests de laboratorios: registro unico y estructura minima de cada libro."""

from pathlib import Path

from openpyxl import load_workbook

from modulos.laboratorios import REGISTRO_SEMANAS

SEMANAS_ESPERADAS = {"02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "13", "14", "15"}


def test_registro_contiene_semanas_esperadas():
    assert set(REGISTRO_SEMANAS) == SEMANAS_ESPERADAS


def test_cada_semana_genera_libro_valido(tmp_path):
    for clave, fn in sorted(REGISTRO_SEMANAS.items()):
        ruta = Path(fn(output_dir=tmp_path))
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
