"""Tests de actividades en clase: registro y estructura minima de cada libro."""

from pathlib import Path

import pytest
from openpyxl import load_workbook

from modulos.actividades import (
    REGISTRO_ACTIVIDADES,
    actividad07,
    actividad08,
    actividad09,
    actividad10,
    actividad11,
    actividad12,
    actividad13,
    actividad14,
    actividad15,
)


@pytest.mark.parametrize("clave", sorted(REGISTRO_ACTIVIDADES))
def test_cada_actividad_genera_libro_sin_guia_ni_solucionario(tmp_path, clave):
    ruta = Path(REGISTRO_ACTIVIDADES[clave](output_dir=tmp_path))
    assert ruta.exists(), f"actividad {clave} no genero archivo"
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames, f"actividad {clave} sin hojas"
        assert "00_Guia_Laboratorio" not in wb.sheetnames
        assert "99_Solucionario_Docente" not in wb.sheetnames
    finally:
        wb.close()


def test_actividad15_hojas_tienen_cierre_y_amarillas(tmp_path):
    from openpyxl.styles import PatternFill

    ruta = Path(actividad15.crear_actividad_15(output_dir=tmp_path))
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames == ["Caso_01_Recursos", "Caso_02_Asignaciones"]
        assert sum(horas for _, recurso, horas in actividad15.ASIGNACIONES
                   if recurso == "Analista") == 24
        assert next(disp for recurso, _, disp, _ in actividad15.RECURSOS
                    if recurso == "Analista") == 20
        amarilla = PatternFill("solid", fgColor="FFF2CC").fgColor.rgb
        for ws in wb.worksheets:
            assert ws.freeze_panes is not None
            assert ws.print_area
            assert sum(
                1 for fila in ws.iter_rows() for celda in fila
                if celda.fill.fgColor.rgb == amarilla
            ) >= 6
        ws_asignaciones = wb["Caso_02_Asignaciones"]
        assert any("Carga ajustada" in str(celda.value)
                   for fila in ws_asignaciones.iter_rows() for celda in fila)
    finally:
        wb.close()


def test_actividad14_hojas_tienen_cierre_y_amarillas(tmp_path):
    from openpyxl.styles import PatternFill

    ruta = Path(actividad14.crear_actividad_14(output_dir=tmp_path))
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames == [
            "Caso_01_Dependencias",
            "Caso_02_Ruta_Critica",
            "Caso_03_Retrasos",
        ]
        amarilla = PatternFill("solid", fgColor="FFF2CC").fgColor.rgb
        for ws in wb.worksheets:
            assert ws.freeze_panes is not None
            assert ws.print_area
            assert sum(
                1 for fila in ws.iter_rows() for celda in fila
                if celda.fill.fgColor.rgb == amarilla
            ) >= 6
    finally:
        wb.close()


def test_actividad13_hojas_tienen_cierre_y_amarillas(tmp_path):
    from openpyxl.styles import PatternFill

    ruta = Path(actividad13.crear_actividad_13(output_dir=tmp_path))
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames == ["Caso_01_Conceptos", "Caso_02_Plan_Proyecto", "Caso_03_Gantt"]
        amarilla = PatternFill("solid", fgColor="FFF2CC").fgColor.rgb
        for ws in wb.worksheets:
            assert ws.freeze_panes is not None
            assert ws.print_area
            assert sum(1 for fila in ws.iter_rows() for celda in fila
                       if celda.fill.fgColor.rgb == amarilla) >= 6
    finally:
        wb.close()


def test_actividad07_dataset_cuadra_con_clave_docente(tmp_path):
    ruta = Path(actividad07.crear_actividad_07(output_dir=tmp_path))
    assert ruta.exists()
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames == [
            "Datos_Ventas",
            "Caso_01_Region_Mes",
            "Caso_02_Categoria_Mes",
            "Caso_03_Vendedores",
        ]
        ws = wb["Datos_Ventas"]
        filas = list(ws.iter_rows(min_row=5, values_only=True))
        filas = [f for f in filas if f[0] is not None and str(f[0]).startswith("V-")]
        assert len(filas) == 25
        total = sum(f[6] for f in filas)
        assert abs(total - actividad07.TOTAL_GENERAL) < 0.01
        por_region = {}
        por_categoria = {}
        por_vendedor = {}
        for f in filas:
            por_region[f[4]] = por_region.get(f[4], 0) + f[6]
            por_categoria[f[5]] = por_categoria.get(f[5], 0) + f[6]
            tot, n = por_vendedor.get(f[3], (0, 0))
            por_vendedor[f[3]] = (tot + f[6], n + 1)
        assert por_region == actividad07.TOTALES_REGION
        assert por_categoria == actividad07.TOTALES_CATEGORIA
        assert por_vendedor == actividad07.TOTALES_VENDEDOR
    finally:
        wb.close()


def test_actividad08_dataset_cuadra_con_clave_docente(tmp_path):
    ruta = Path(actividad08.crear_actividad_08(output_dir=tmp_path))
    assert ruta.exists()
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames == [
            "Datos_Atenciones",
            "Caso_01_Grafico_Sede",
            "Caso_02_Segmentacion",
            "Caso_03_Escala_Tiempo",
        ]
        ws = wb["Datos_Atenciones"]
        filas = list(ws.iter_rows(min_row=5, values_only=True))
        filas = [f for f in filas if f[0] is not None and str(f[0]).startswith("A-")]
        assert len(filas) == 20
        total = sum(f[5] for f in filas)
        assert abs(total - actividad08.TOTAL_GENERAL) < 0.01
        por_sede = {}
        por_categoria = {}
        por_mes = {}
        for f in filas:
            por_sede[f[3]] = por_sede.get(f[3], 0) + f[5]
            por_categoria[f[4]] = por_categoria.get(f[4], 0) + f[5]
            por_mes[f[2]] = por_mes.get(f[2], 0) + f[5]
        assert por_sede == actividad08.TOTALES_SEDE
        assert por_categoria == actividad08.TOTALES_CATEGORIA
        assert por_mes == actividad08.TOTALES_MES
    finally:
        wb.close()


def test_actividad07_hojas_tienen_cierre_y_amarillas(tmp_path):
    from openpyxl.styles import PatternFill

    ruta = Path(actividad07.crear_actividad_07(output_dir=tmp_path))
    wb = load_workbook(ruta, data_only=False)
    try:
        amarilla = PatternFill("solid", fgColor="FFF2CC").fgColor.rgb
        for nombre in wb.sheetnames:
            ws = wb[nombre]
            assert ws.freeze_panes is not None, f"{nombre} sin freeze_panes"
            assert ws.print_area, f"{nombre} sin print_area"
        for nombre, minimo in [
            ("Caso_01_Region_Mes", 4),
            ("Caso_02_Categoria_Mes", 4),
            ("Caso_03_Vendedores", 12),
        ]:
            ws = wb[nombre]
            n_amarillas = sum(
                1 for fila in ws.iter_rows()
                for celda in fila
                if celda.fill.fgColor.rgb == amarilla
            )
            assert n_amarillas >= minimo, f"{nombre}: {n_amarillas} amarillas"
    finally:
        wb.close()


def test_actividad08_hojas_tienen_cierre_y_amarillas(tmp_path):
    from openpyxl.styles import PatternFill

    ruta = Path(actividad08.crear_actividad_08(output_dir=tmp_path))
    wb = load_workbook(ruta, data_only=False)
    try:
        amarilla = PatternFill("solid", fgColor="FFF2CC").fgColor.rgb
        for nombre in wb.sheetnames:
            ws = wb[nombre]
            assert ws.freeze_panes is not None, f"{nombre} sin freeze_panes"
            assert ws.print_area, f"{nombre} sin print_area"
        for nombre, minimo in [
            ("Caso_01_Grafico_Sede", 4),
            ("Caso_02_Segmentacion", 4),
            ("Caso_03_Escala_Tiempo", 5),
        ]:
            ws = wb[nombre]
            n_amarillas = sum(
                1 for fila in ws.iter_rows()
                for celda in fila
                if celda.fill.fgColor.rgb == amarilla
            )
            assert n_amarillas >= minimo, f"{nombre}: {n_amarillas} amarillas"
    finally:
        wb.close()


def test_actividad09_dataset_cuadra_con_clave_docente(tmp_path):
    ruta = Path(actividad09.crear_actividad_09(output_dir=tmp_path))
    assert ruta.exists()
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames == [
            "Datos_Ventas",
            "Caso_01_Entorno_Datos",
            "Caso_02_Primera_Visual",
            "Caso_03_Filtro_Region",
        ]
        ws = wb["Datos_Ventas"]
        filas = list(ws.iter_rows(min_row=5, values_only=True))
        filas = [f for f in filas if f[0] is not None and str(f[0]).startswith("V")]
        assert len(filas) == 20
        total = sum(f[7] for f in filas)
        assert abs(total - actividad09.TOTAL_GENERAL) < 0.01
        unidades = sum(f[5] for f in filas)
        assert unidades == actividad09.TOTAL_UNIDADES
        por_producto = {}
        por_region = {}
        por_categoria = {}
        for f in filas:
            por_producto[f[2]] = por_producto.get(f[2], 0) + f[7]
            por_region[f[4]] = por_region.get(f[4], 0) + f[7]
            por_categoria[f[3]] = por_categoria.get(f[3], 0) + f[7]
        assert por_producto == actividad09.TOTALES_PRODUCTO
        assert por_region == actividad09.TOTALES_REGION
        assert por_categoria == actividad09.TOTALES_CATEGORIA
    finally:
        wb.close()


def test_actividad09_hojas_tienen_cierre_y_amarillas(tmp_path):
    from openpyxl.styles import PatternFill

    ruta = Path(actividad09.crear_actividad_09(output_dir=tmp_path))
    wb = load_workbook(ruta, data_only=False)
    try:
        amarilla = PatternFill("solid", fgColor="FFF2CC").fgColor.rgb
        for nombre in wb.sheetnames:
            ws = wb[nombre]
            assert ws.freeze_panes is not None, f"{nombre} sin freeze_panes"
            assert ws.print_area, f"{nombre} sin print_area"
        for nombre, minimo in [
            ("Caso_01_Entorno_Datos", 4),
            ("Caso_02_Primera_Visual", 4),
            ("Caso_03_Filtro_Region", 5),
        ]:
            ws = wb[nombre]
            n_amarillas = sum(
                1 for fila in ws.iter_rows()
                for celda in fila
                if celda.fill.fgColor.rgb == amarilla
            )
            assert n_amarillas >= minimo, f"{nombre}: {n_amarillas} amarillas"
    finally:
        wb.close()


def test_actividad10_dataset_cuadra_con_clave_docente(tmp_path):
    ruta = Path(actividad10.crear_actividad_10(output_dir=tmp_path))
    assert ruta.exists()
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames == [
            "Ventas",
            "Productos",
            "Caso_01_Relacion",
            "Caso_02_Medida_DAX",
            "Caso_03_Validacion_Cruzada",
        ]
        ws = wb["Ventas"]
        ventas = [
            f for f in ws.iter_rows(min_row=5, values_only=True)
            if f[0] is not None and str(f[0]).startswith("V0")
        ]
        assert len(ventas) == 12
        ws_p = wb["Productos"]
        productos = [
            f for f in ws_p.iter_rows(min_row=5, values_only=True)
            if f[0] is not None and str(f[0]).startswith("P0")
        ]
        assert len(productos) == 4
        precio = {p[0]: p[3] for p in productos}
        categoria = {p[0]: p[2] for p in productos}
        # Toda venta debe apuntar a un producto de la tabla Productos (relacion 1:*).
        assert all(v[2] in precio for v in ventas)
        total = sum(v[4] * precio[v[2]] for v in ventas)
        assert abs(total - actividad10.TOTAL_GENERAL) < 0.01
        assert sum(v[4] for v in ventas) == actividad10.TOTAL_UNIDADES
        por_producto = {}
        por_categoria = {}
        for v in ventas:
            importe = v[4] * precio[v[2]]
            por_producto[v[2]] = round(por_producto.get(v[2], 0) + importe, 2)
            cat = categoria[v[2]]
            por_categoria[cat] = round(por_categoria.get(cat, 0) + importe, 2)
        assert por_producto == actividad10.TOTALES_PRODUCTO
        assert por_categoria == actividad10.TOTALES_CATEGORIA
    finally:
        wb.close()


def test_actividad10_hojas_tienen_cierre_y_amarillas(tmp_path):
    from openpyxl.styles import PatternFill

    ruta = Path(actividad10.crear_actividad_10(output_dir=tmp_path))
    wb = load_workbook(ruta, data_only=False)
    try:
        amarilla = PatternFill("solid", fgColor="FFF2CC").fgColor.rgb
        for nombre in wb.sheetnames:
            ws = wb[nombre]
            assert ws.freeze_panes is not None, f"{nombre} sin freeze_panes"
            assert ws.print_area, f"{nombre} sin print_area"
        for nombre, minimo in [
            ("Caso_01_Relacion", 9),
            ("Caso_02_Medida_DAX", 6),
            ("Caso_03_Validacion_Cruzada", 8),
        ]:
            ws = wb[nombre]
            n_amarillas = sum(
                1 for fila in ws.iter_rows()
                for celda in fila
                if celda.fill.fgColor.rgb == amarilla
            )
            assert n_amarillas >= minimo, f"{nombre}: {n_amarillas} amarillas"
    finally:
        wb.close()


def test_actividad11_dataset_cuadra_con_clave_docente(tmp_path):
    ruta = Path(actividad11.crear_actividad_11(output_dir=tmp_path))
    assert ruta.exists()
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames == [
            "Ventas_Origen",
            "Salida_Macro",
            "Caso_01_Grabar_Macro",
            "Caso_02_Primer_Sub",
            "Caso_03_Celdas_Formato",
            "Caso_04_Bucle_Total",
            "Caso_05_Depurar",
        ]
        ws = wb["Ventas_Origen"]
        filas = [
            f for f in ws.iter_rows(min_row=5, values_only=True)
            if f[0] is not None and str(f[0]).startswith("V00")
        ]
        assert len(filas) == 8
        # La cantidad va en la columna E y el precio en la F, igual que en el
        # laboratorio: las macros leen Cells(fila, 5) y Cells(fila, 6).
        total = round(sum(f[4] * f[5] for f in filas), 2)
        assert abs(total - actividad11.TOTAL_VENTAS) < 0.01
        assert sum(f[4] for f in filas) == actividad11.TOTAL_UNIDADES
        # Las filas se recorren con For fila = 5 To 12.
        assert len(filas) == actividad11.FILA_FIN_VENTAS - actividad11.FILA_INICIO_VENTAS + 1
    finally:
        wb.close()


def test_actividad11_hojas_tienen_cierre_y_amarillas(tmp_path):
    from openpyxl.styles import PatternFill

    ruta = Path(actividad11.crear_actividad_11(output_dir=tmp_path))
    wb = load_workbook(ruta, data_only=False)
    try:
        amarilla = PatternFill("solid", fgColor="FFF2CC").fgColor.rgb
        for nombre in wb.sheetnames:
            ws = wb[nombre]
            assert ws.freeze_panes is not None, f"{nombre} sin freeze_panes"
            assert ws.print_area, f"{nombre} sin print_area"
        for nombre, minimo in [
            ("Caso_01_Grabar_Macro", 15),
            ("Caso_02_Primer_Sub", 10),
            ("Caso_03_Celdas_Formato", 12),
            ("Caso_04_Bucle_Total", 24),
            ("Caso_05_Depurar", 9),
        ]:
            ws = wb[nombre]
            n_amarillas = sum(
                1 for fila in ws.iter_rows()
                for celda in fila
                if celda.fill.fgColor.rgb == amarilla
            )
            assert n_amarillas >= minimo, f"{nombre}: {n_amarillas} amarillas"
    finally:
        wb.close()


def test_actividad11_codigo_del_caso5_tiene_tres_errores():
    """El reto corto mantiene exactamente tres errores y su corrección."""
    from modulos.actividades.actividad11 import (
        CODIGO_CON_ERRORES,
        CODIGO_CORREGIDO,
        ERRORES_ESPERADOS,
    )

    assert len(ERRORES_ESPERADOS) == 3
    # La corrección agrega la línea Next fila que faltaba.
    assert len(CODIGO_CORREGIDO) == len(CODIGO_CON_ERRORES) + 1
    con_errores = "\n".join(CODIGO_CON_ERRORES)
    corregido = "\n".join(CODIGO_CORREGIDO)
    for marca in ["As Doble", "Cells(fila; 5)"]:
        assert marca in con_errores
        assert marca not in corregido
    assert "Next fila" not in con_errores
    assert "Next fila" in corregido


def test_actividad12_dataset_cuadra_con_clave_docente(tmp_path):
    ruta = Path(actividad12.crear_actividad_12(output_dir=tmp_path))
    assert ruta.exists()
    wb = load_workbook(ruta, data_only=False)
    try:
        assert wb.sheetnames == [
            "Inventario",
            "Caso_01_Disenar_Form",
            "Caso_02_Registrar_Ingreso",
            "Caso_03_Validar",
        ]
        ws = wb["Inventario"]
        filas = [
            f for f in ws.iter_rows(min_row=5, values_only=True)
            if f[0] is not None and str(f[0]).startswith("A-1")
        ]
        assert len(filas) == 8
        # Código, Producto, Cantidad, Precio_Unitario y Monto.
        assert sum(f[2] for f in filas) == actividad12.TOTAL_UNIDADES
        monto = round(sum(f[2] * f[3] for f in filas), 2)
        assert abs(monto - actividad12.TOTAL_MONTO) < 0.01
        assert all(
            abs(f[4] - round(f[2] * f[3], 2)) < 0.01 for f in filas
        )
        # Las filas se recorren desde la 5 y la primera libre es la 13.
        assert len(filas) == (
            actividad12.FILA_FIN - actividad12.FILA_INICIO + 1
        )
        assert actividad12.FILA_PRIMER_INGRESO == actividad12.FILA_FIN + 1
    finally:
        wb.close()


def test_actividad12_hojas_tienen_cierre_y_amarillas(tmp_path):
    from openpyxl.styles import PatternFill

    ruta = Path(actividad12.crear_actividad_12(output_dir=tmp_path))
    wb = load_workbook(ruta, data_only=False)
    try:
        amarilla = PatternFill("solid", fgColor="FFF2CC").fgColor.rgb
        for nombre in wb.sheetnames:
            ws = wb[nombre]
            assert ws.freeze_panes is not None, f"{nombre} sin freeze_panes"
            assert ws.print_area, f"{nombre} sin print_area"
        for nombre, minimo in [
            ("Caso_01_Disenar_Form", 30),
            ("Caso_02_Registrar_Ingreso", 16),
            ("Caso_03_Validar", 30),
        ]:
            ws = wb[nombre]
            n_amarillas = sum(
                1 for fila in ws.iter_rows()
                for celda in fila
                if celda.fill.fgColor.rgb == amarilla
            )
            assert n_amarillas >= minimo, f"{nombre}: {n_amarillas} amarillas"
    finally:
        wb.close()


def test_actividad12_controles_usan_los_prefijos_de_vba():
    prefijos = {"Label": "lbl", "TextBox": "txt", "CommandButton": "cmd"}
    assert len(actividad12.CONTROLES_FORMULARIO) == 10
    for _elemento, control, name, _caption in actividad12.CONTROLES_FORMULARIO:
        assert control in prefijos
        assert name.startswith(prefijos[control]), name


def test_actividad12_codigo_registro_escribe_cinco_columnas():
    codigo = "\n".join(actividad12.CODIGO_REGISTRO)
    assert "Cells(Rows.Count, 1).End(xlUp).Row + 1" in codigo
    for columna in range(1, 6):
        assert f"Cells(fila, {columna}).Value" in codigo
    assert "cantidad * precio" in codigo


def test_actividad12_validaciones_cubren_la_clave():
    assert len(actividad12.VALIDACIONES) == 5
    codigo = "\n".join(actividad12.CODIGO_VALIDACION)
    for validacion, condicion, mensaje in actividad12.VALIDACIONES:
        assert condicion in codigo, validacion
        assert mensaje in codigo, validacion


def test_actividad12_confirmacion_limpia_y_devuelve_foco():
    codigo = "\n".join(actividad12.CODIGO_CONFIRMACION)
    assert 'MsgBox "Ingreso registrado"' in codigo
    for campo in ("txtCodigo", "txtProducto", "txtCantidad", "txtPrecio"):
        assert f'{campo}.Text = ""' in codigo
    assert "txtProducto.SetFocus" in codigo
