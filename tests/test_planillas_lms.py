"""Planillas desde exportes del aula virtual (datos ficticios)."""

from openpyxl import load_workbook

from modulos.planillas.actividades_clase import crear_planilla_actividades
from modulos.planillas.notas_curso import crear_planilla_notas

ALUMNOS = [
    {"codigo": "000001", "nombre_completo": "Apellido Uno, Nombre", "seccion": "A"},
    {"codigo": "000002", "nombre_completo": "Apellido Dos, Nombre", "seccion": "B"},
]


def _valores(ruta):
    wb = load_workbook(ruta)
    try:
        ws = wb.active
        return [[c.value for c in fila] for fila in ws.iter_rows()]
    finally:
        wb.close()


def test_planilla_actividades(tmp_path):
    estados = [{"S01": "enviado", "S02": "no_enviado"},
               {"S01": "calificado_sin_envio", "S02": "enviado"}]
    datos = {
        "curso": "Curso de ejemplo", "consultado": "2026-01-01 08:00",
        "actividades": [{"semana": "S01"}, {"semana": "S02"}],
        "alumnos": [dict(a, estados=e) for a, e in zip(ALUMNOS, estados)],
    }
    ruta = crear_planilla_actividades(datos, tmp_path / "actividades.xlsx")
    texto = str(_valores(ruta))
    assert "Apellido Uno, Nombre" in texto and "S02" in texto


def test_planilla_notas_no_convierte_vacias_en_cero(tmp_path):
    notas = [
        {"Lab 1": {"nota": 15, "estado": "calificado"},
         "PC 1": {"nota": None, "estado": "por_calificar"}},
        {"Lab 1": {"nota": None, "estado": "sin_registro"},
         "PC 1": {"nota": 12.5, "estado": "reenviado"}},
    ]
    datos = {
        "curso": "Curso de ejemplo", "consultado": "2026-01-01 08:00",
        "evaluaciones": [{"etiqueta": "Lab 1", "tipo": "Lab"}, {"etiqueta": "PC 1", "tipo": "PC"}],
        "alumnos": [dict(a, notas=n) for a, n in zip(ALUMNOS, notas)],
    }
    ruta = crear_planilla_notas(datos, tmp_path / "notas.xlsx")
    celdas = [v for fila in _valores(ruta) for v in fila]
    assert 15 in celdas and 12.5 in celdas
    assert "Pend." in celdas and "—" in celdas
