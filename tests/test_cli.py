"""Tests del CLI (main.py) y de settings sin side-effects."""

from pathlib import Path

import main
from config import settings


def test_listar_devuelve_cero(capsys):
    assert main.main(["--listar"]) == 0
    from modulos.laboratorios import REGISTRO_SEMANAS
    assert capsys.readouterr().out.split() == list(REGISTRO_SEMANAS)


def test_semana_desconocida_falla():
    import pytest
    with pytest.raises(SystemExit):
        main.main(["--laboratorios", "--semana", "99"])


def test_laboratorios_sin_selector_falla():
    import pytest
    with pytest.raises(SystemExit):
        main.main(["--laboratorios"])


def test_semana_y_todos_excluyentes():
    import pytest
    with pytest.raises(SystemExit):
        main.main(["--laboratorios", "--semana", "06", "--todos"])


def test_semana_sin_laboratorios_falla():
    import pytest
    with pytest.raises(SystemExit):
        main.main(["--planillas", "--semana", "06"])


def test_todos_sin_laboratorios_falla():
    import pytest
    with pytest.raises(SystemExit):
        main.main(["--planillas", "--todos"])


def test_sin_flags_falla():
    import pytest
    with pytest.raises(SystemExit):
        main.main([])


def test_laboratorios_todos_genera_todas(tmp_path):
    from modulos.laboratorios import REGISTRO_SEMANAS
    rutas = main.generar_laboratorios(solo=None, output_dir=tmp_path / "labs")
    assert len(rutas) == len(REGISTRO_SEMANAS)


def test_generar_laboratorio_en_salida_custom(tmp_path):
    from modulos.laboratorios import REGISTRO_SEMANAS
    primera = next(iter(REGISTRO_SEMANAS))
    rutas = main.generar_laboratorios(solo=[primera], output_dir=tmp_path / "labs")
    assert len(rutas) == 1
    assert Path(rutas[0]).parent == tmp_path / "labs"


def test_generar_planillas_en_salida_custom(tmp_path):
    rutas = main.generar_planillas(output_dir=tmp_path / "plan",
                                   datos_dir=settings.EJEMPLOS_ALUMNOS_DIR)
    assert len(rutas) == 1
    ruta = Path(rutas[0])
    assert ruta.exists()
    assert ruta.parent.parent == tmp_path / "plan"


def test_verificar_sin_rutas_devuelve_cero():
    assert main.verificar([]) == 0


def test_asegurar_directorios_crea_tmp(tmp_path):
    destino = tmp_path / "a" / "b"
    settings.asegurar_directorios(destino)
    assert destino.is_dir()
