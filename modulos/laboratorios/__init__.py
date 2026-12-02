"""Laboratorios: motor comun (``api.py``) + registro de semanas.

``REGISTRO_SEMANAS`` se arma solo con los ``semanaXX.py`` del subpaquete
``laboratorios`` del contenido activo (``contenido/`` o ``ejemplos/``, ver
``config.settings``). Cada modulo debe definir ``crear_semana_XX(output_dir=...)``.
"""

from modulos.contenido import subpaquete
from modulos.registro import descubrir

_PAQUETE = subpaquete("laboratorios")

REGISTRO_SEMANAS = (
    descubrir(_PAQUETE.__name__, _PAQUETE.__path__, "semana", "crear_semana_")
    if _PAQUETE else {}
)

__all__ = ["REGISTRO_SEMANAS"]
