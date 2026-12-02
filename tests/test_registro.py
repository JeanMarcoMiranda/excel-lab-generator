"""Registro automatico de semanas y actividades (modulos.registro)."""

import sys
from pathlib import Path

import pytest

from modulos.actividades import REGISTRO_ACTIVIDADES
from modulos.laboratorios import REGISTRO_SEMANAS
from modulos.registro import descubrir

RAIZ = Path(__file__).resolve().parent.parent


def _claves_en_disco(carpeta, prefijo):
    return {p.stem[len(prefijo):] for p in (RAIZ / "modulos" / carpeta).glob(f"{prefijo}[0-9][0-9].py")}


def test_registro_semanas_coincide_con_archivos():
    assert set(REGISTRO_SEMANAS) == _claves_en_disco("laboratorios", "semana")
    assert REGISTRO_SEMANAS["05"].__name__ == "crear_semana_05"


def test_registro_actividades_coincide_con_archivos():
    assert set(REGISTRO_ACTIVIDADES) == _claves_en_disco("actividades", "actividad")
    assert REGISTRO_ACTIVIDADES["07"].__name__ == "crear_actividad_07"


def test_registros_ordenados():
    assert list(REGISTRO_SEMANAS) == sorted(REGISTRO_SEMANAS)
    assert list(REGISTRO_ACTIVIDADES) == sorted(REGISTRO_ACTIVIDADES)


@pytest.fixture
def paquete_temporal(tmp_path, monkeypatch):
    """Crea un paquete importable ``pkg_prueba`` en tmp_path."""
    paquete = tmp_path / "pkg_prueba"
    paquete.mkdir()
    (paquete / "__init__.py").write_text("")
    (paquete / "api.py").write_text("")  # no cumple el patron: se ignora
    monkeypatch.syspath_prepend(str(tmp_path))
    yield paquete
    for nombre in [m for m in sys.modules if m.startswith("pkg_prueba")]:
        del sys.modules[nombre]


def test_descubrir_ignora_modulos_sin_patron(paquete_temporal):
    (paquete_temporal / "semana03.py").write_text("def crear_semana_03(output_dir=None): return 3\n")
    (paquete_temporal / "semana_borrador.py").write_text("")
    registro = descubrir("pkg_prueba", [str(paquete_temporal)], "semana", "crear_semana_")
    assert list(registro) == ["03"]
    assert registro["03"]() == 3


def test_descubrir_falla_si_falta_la_funcion(paquete_temporal):
    (paquete_temporal / "semana04.py").write_text("def otra(): pass\n")
    with pytest.raises(ImportError, match="crear_semana_04"):
        descubrir("pkg_prueba", [str(paquete_temporal)], "semana", "crear_semana_")
