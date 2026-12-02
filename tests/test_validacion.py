"""Tests de la validacion estricta de JSON de alumnos."""

import json

import pytest

from config.settings import EJEMPLOS_ALUMNOS_DIR
from modulos.planillas import generador as gen


def _escribir(tmp_path, datos):
    archivo = tmp_path / "curso.json"
    archivo.write_text(json.dumps(datos), encoding="utf-8")
    return archivo


BASE = {
    "curso": "Curso X",
    "codigo_curso": "curso_x",
    "seccion": "A",
    "alumnos": [{"codigo": "1", "nombre_completo": "A B"}],
}


def test_json_valido_pasa(tmp_path):
    datos = gen.cargar_datos_curso(_escribir(tmp_path, BASE))
    assert datos["seccion"] == "A"


def test_json_invalido(tmp_path):
    archivo = tmp_path / "mal.json"
    archivo.write_text("{no json", encoding="utf-8")
    with pytest.raises(ValueError, match="JSON inválido"):
        gen.cargar_datos_curso(archivo)


def test_campos_vacios_rechazados(tmp_path):
    for campo in ("curso", "codigo_curso", "seccion"):
        datos = dict(BASE, **{campo: "  "})
        with pytest.raises(ValueError, match=campo):
            gen.cargar_datos_curso(_escribir(tmp_path, datos))


def test_alumnos_vacio_rechazado(tmp_path):
    with pytest.raises(ValueError, match="alumnos"):
        gen.cargar_datos_curso(_escribir(tmp_path, dict(BASE, alumnos=[])))


def test_codigo_duplicado_rechazado(tmp_path):
    datos = dict(BASE, alumnos=[
        {"codigo": "1", "nombre_completo": "A B"},
        {"codigo": "1", "nombre_completo": "C D"},
    ])
    with pytest.raises(ValueError, match="duplicado"):
        gen.cargar_datos_curso(_escribir(tmp_path, datos))


def test_alumno_sin_nombre_rechazado(tmp_path):
    datos = dict(BASE, alumnos=[{"codigo": "1", "nombre_completo": " "}])
    with pytest.raises(ValueError, match="nombre_completo"):
        gen.cargar_datos_curso(_escribir(tmp_path, datos))


def test_json_de_alumnos_validos():
    """El JSON de ejemplo (siempre presente) y los reales locales, si existen."""
    archivos = (gen.descubrir_archivos_alumnos(EJEMPLOS_ALUMNOS_DIR)
                + gen.descubrir_archivos_alumnos())
    assert archivos, "falta el JSON de ejemplo en datos/ejemplos/alumnos/"
    for archivo in archivos:
        datos = gen.cargar_datos_curso(archivo)
        assert datos["alumnos"]
