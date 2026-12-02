"""Registro automatico de semanas y actividades (modulos.registro)."""

import sys

import pytest

from config.settings import CONTENIDO_DIR
from modulos.actividades import REGISTRO_ACTIVIDADES
from modulos.laboratorios import REGISTRO_SEMANAS
from modulos.registro import descubrir


def _claves_en_disco(carpeta, prefijo):
    return {p.stem[len(prefijo):]
            for p in (CONTENIDO_DIR / carpeta).glob(f"{prefijo}[0-9][0-9].py")}


def test_registro_semanas_coincide_con_archivos():
    assert REGISTRO_SEMANAS, "el contenido activo no define laboratorios"
    assert set(REGISTRO_SEMANAS) == _claves_en_disco("laboratorios", "semana")
    for clave, funcion in REGISTRO_SEMANAS.items():
        assert funcion.__name__ == f"crear_semana_{clave}"


def test_registro_actividades_coincide_con_archivos():
    assert REGISTRO_ACTIVIDADES, "el contenido activo no define actividades"
    assert set(REGISTRO_ACTIVIDADES) == _claves_en_disco("actividades", "actividad")
    for clave, funcion in REGISTRO_ACTIVIDADES.items():
        assert funcion.__name__ == f"crear_actividad_{clave}"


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
