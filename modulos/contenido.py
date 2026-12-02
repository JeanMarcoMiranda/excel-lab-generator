"""Acceso al paquete de contenido activo (``contenido/`` o ``ejemplos/``).

Un paquete de contenido es un paquete Python en la raiz del repo con esta forma
(todo es opcional salvo ``__init__.py``)::

    <paquete>/
        __init__.py
        curso.json           # {"nombre": ..., "institucion": ...} para pies de pagina
        laboratorios/        # semanaXX.py -> crear_semana_XX(output_dir=...)
        actividades/         # actividadXX.py -> crear_actividad_XX(output_dir=...)
        planillas.py         # ESQUEMAS = {codigo_curso: EsquemaPlanilla}
        verificacion.py      # ERRORES_ESPERADOS = {archivo: {(hoja, celda): error}}
        tests/               # tests propios del contenido (opcional)
"""

import importlib
import json
from functools import lru_cache

from config.settings import CONTENIDO_DIR, CONTENIDO_PAQUETE

CURSO_POR_DEFECTO = {"nombre": "Curso", "institucion": ""}


def subpaquete(nombre):
    """Importa ``<paquete>.<nombre>`` o devuelve ``None`` si no existe."""
    modulo = f"{CONTENIDO_PAQUETE}.{nombre}"
    try:
        return importlib.import_module(modulo)
    except ModuleNotFoundError as error:
        if error.name in (CONTENIDO_PAQUETE, modulo):
            return None
        raise


def atributo(modulo, nombre, defecto):
    """``<paquete>.<modulo>.<nombre>`` si existe; si no, ``defecto``."""
    encontrado = subpaquete(modulo)
    return getattr(encontrado, nombre, defecto) if encontrado else defecto


@lru_cache(maxsize=None)
def curso():
    """Datos del curso (``curso.json``) con valores por defecto genericos."""
    ruta = CONTENIDO_DIR / "curso.json"
    datos = dict(CURSO_POR_DEFECTO)
    if ruta.is_file():
        datos.update(json.loads(ruta.read_text(encoding="utf-8")))
    return datos


def texto_pie(semana):
    """``<curso> · Semana XX · <institucion>`` (omite las partes vacias)."""
    datos = curso()
    partes = [datos.get("nombre"), f"Semana {semana}", datos.get("institucion")]
    return " · ".join(parte for parte in partes if parte)


__all__ = ["CURSO_POR_DEFECTO", "subpaquete", "atributo", "curso", "texto_pie"]
