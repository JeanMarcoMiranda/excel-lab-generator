"""Tests de planillas: esquemas, posiciones, formula de puntos y validacion."""

import json

import pytest

from modulos.planillas import generador as gen


def test_posiciones_bloques_acumulativas():
    hoja = gen.HojaPlanilla(
        nombre="X",
        titulo="T",
        subtitulo="S",
        bloques=[
            gen.BloqueEvaluacion(etiqueta="A", cantidad=2),
            gen.BloqueEvaluacion(etiqueta="B", cantidad=3),
        ],
    )
    pos = gen._posiciones_bloques(hoja, n_ini=5)
    assert pos == {"A": (5, 6), "B": (7, 9)}


def test_formula_puntos_tareas():
    hoja = gen.HojaPlanilla(
        nombre="Tareas",
        titulo="T",
        subtitulo="S",
        bloques=[gen.BloqueEvaluacion(etiqueta="Tarea", cantidad=2, nota_max=20.0, puntos=0.5)],
        bloques_puntos=["Tarea"],
    )
    pos = gen._posiciones_bloques(hoja, n_ini=5)
    assert gen._formula_puntos_tareas(hoja, pos, 5) == "=(E5/20.0*0.5)+(F5/20.0*0.5)"


def test_formula_sin_bloques_puntos_devuelve_none():
    hoja = gen.HojaPlanilla(nombre="N", titulo="T", subtitulo="S", bloques=[])
    assert gen._formula_puntos_tareas(hoja, {}, 5) is None


def test_esquema_curso_registrado_y_generico():
    esquema = gen.construir_planilla({"codigo_curso": "curso_ejemplo"})
    assert [h.nombre for h in esquema.hojas] == ["Laboratorios", "Practicas", "Tareas"]
    tareas = next(h for h in esquema.hojas if h.nombre == "Tareas")
    assert tareas.bloques_puntos == ["Tarea"]

    generico = gen.construir_planilla({"codigo_curso": "desconocido"})
    assert [h.nombre for h in generico.hojas] == ["Notas"]


def test_cargar_datos_curso_exige_campos(tmp_path):
    archivo = tmp_path / "curso.json"
    archivo.write_text(json.dumps({"curso": "X"}), encoding="utf-8")
    with pytest.raises(ValueError, match="falta el campo"):
        gen.cargar_datos_curso(archivo)


def test_anchos_acumulativos_entre_bloques(tmp_path):
    """El ancho de cada bloque debe caer en su propia columna (bug anterior: colision)."""
    from openpyxl import Workbook

    hoja = gen.HojaPlanilla(
        nombre="Notas",
        titulo="T",
        subtitulo="S",
        bloques=[
            gen.BloqueEvaluacion(etiqueta="Teoria", cantidad=1, ancho=10),
            gen.BloqueEvaluacion(etiqueta="Practica", cantidad=1, ancho=14),
            gen.BloqueEvaluacion(etiqueta="Laboratorio", cantidad=1, ancho=18),
        ],
    )
    wb = Workbook()
    ws = wb.active
    gen._render_hoja(ws, "Curso", "A", hoja, ["N°", "Codigo", "Apellidos y nombres", "Seccion"],
                     [{"codigo": "1", "nombre_completo": "A B", "seccion": "A"}])
    assert ws.column_dimensions["E"].width == 10
    assert ws.column_dimensions["F"].width == 14
    assert ws.column_dimensions["G"].width == 18


def test_crear_planilla_curso_formula_en_todas_las_filas(tmp_path):
    from openpyxl import load_workbook

    import modulos.planillas.generador as gen_mod
    from config.settings import EJEMPLOS_ALUMNOS_DIR

    origen = next(iter(gen_mod.descubrir_archivos_alumnos(EJEMPLOS_ALUMNOS_DIR)))
    ruta = gen_mod.crear_planilla_curso(origen, output_dir=tmp_path)
    datos = gen_mod.cargar_datos_curso(origen)
    esquema = gen_mod.construir_planilla(datos)
    wb = load_workbook(ruta, data_only=False)
    try:
        for hoja in esquema.hojas:
            if not hoja.bloques_puntos:
                continue
            ws = wb[hoja.nombre]
            n_col = len(hoja.columnas(esquema.columnas_iniciales))
            posiciones = gen_mod._posiciones_bloques(hoja, len(esquema.columnas_iniciales) + 1)
            for offset in range(len(datos["alumnos"])):
                fila = 5 + offset
                esperado = gen_mod._formula_puntos_tareas(hoja, posiciones, fila)
                assert ws.cell(row=fila, column=n_col).value == esperado
    finally:
        wb.close()
