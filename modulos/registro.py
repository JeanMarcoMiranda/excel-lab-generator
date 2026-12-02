"""Descubrimiento automatico de modulos semanales (laboratorios y actividades).

Cada paquete arma su registro recorriendo sus propios archivos: un modulo
``<prefijo>XX.py`` (``XX`` = dos digitos) debe exponer la funcion
``<funcion>XX``. Agregar una semana nueva es solo crear el archivo; no hay
listas de imports ni diccionarios que mantener a mano.
"""

import importlib
import pkgutil
import re
from typing import Callable, Dict, Iterable


def descubrir(paquete: str, rutas: Iterable[str], prefijo_modulo: str,
              prefijo_funcion: str) -> Dict[str, Callable]:
    """Devuelve ``{"XX": funcion}`` ordenado por clave.

    ``paquete`` y ``rutas`` son el ``__name__`` y ``__path__`` del paquete que
    llama. Un modulo que cumple el patron de nombre pero no define su funcion
    es un error (falla al importar, no en silencio).
    """
    patron = re.compile(rf"{re.escape(prefijo_modulo)}(\d{{2}})")
    registro = {}
    for info in pkgutil.iter_modules(list(rutas)):
        coincidencia = patron.fullmatch(info.name)
        if not coincidencia:
            continue
        clave = coincidencia.group(1)
        modulo = importlib.import_module(f"{paquete}.{info.name}")
        nombre_funcion = f"{prefijo_funcion}{clave}"
        funcion = getattr(modulo, nombre_funcion, None)
        if not callable(funcion):
            raise ImportError(
                f"{paquete}.{info.name} debe definir {nombre_funcion}(output_dir=...)"
            )
        registro[clave] = funcion
    return dict(sorted(registro.items()))


__all__ = ["descubrir"]
