"""Guarda de convenciones de AGENTS.md: estilos solo desde config/api."""

import ast
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SEMANAS = sorted((RAIZ / "modulos" / "laboratorios").glob("semana*.py"))

# Definir estilos directamente en una semana esta prohibido; deben importarse.
NODOS_PROHIBIDOS = {"PatternFill", "Font", "Border", "Side", "Alignment"}


def _nombres_definidos(tree: ast.Module) -> set:
    definidos = set()
    for nodo in ast.walk(tree):
        if isinstance(nodo, (ast.ImportFrom, ast.Import)):
            continue
        if isinstance(nodo, ast.Assign):
            for t in nodo.targets:
                if isinstance(t, ast.Name):
                    definidos.add(t.id)
        elif isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            definidos.add(nodo.name)
    return definidos


def test_semanas_no_definen_estilos_propios():
    for archivo in SEMANAS:
        tree = ast.parse(archivo.read_text(encoding="utf-8"))
        definidos = _nombres_definidos(tree)
        interseccion = definidos & NODOS_PROHIBIDOS
        # Se permite importar esos nombres desde api, no definirlos.
        assert not interseccion, f"{archivo.name} define estilos propios: {interseccion}"


def test_semanas_importan_desde_api():
    for archivo in SEMANAS:
        texto = archivo.read_text(encoding="utf-8")
        assert "modulos.laboratorios.api" in texto, f"{archivo.name} no usa api.py"


ACTIVIDADES = sorted((RAIZ / "modulos" / "actividades").glob("actividad[0-9][0-9].py"))


def test_actividades_usan_su_api_y_no_ensamblan_a_mano():
    for archivo in ACTIVIDADES:
        texto = archivo.read_text(encoding="utf-8")
        definidos = _nombres_definidos(ast.parse(texto))
        assert "modulos.actividades.api" in texto, f"{archivo.name} no usa actividades/api.py"
        assert "modulos.laboratorios.api" not in texto, (
            f"{archivo.name} importa de laboratorios.api: usa modulos.actividades.api"
        )
        assert "ensamblar_actividad" not in definidos, (
            f"{archivo.name} redefine ensamblar_actividad: importala de la api"
        )
        assert "Workbook" not in texto, f"{archivo.name} arma el libro a mano"
        assert not definidos & NODOS_PROHIBIDOS, f"{archivo.name} define estilos propios"
