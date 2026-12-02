"""Actividades en clase: motor comun (``api.py``) + registro de actividades.

A diferencia de los laboratorios (guia ``00_Guia_Laboratorio`` + solucionario
docente), una actividad es un libro corto: dataset + celdas amarillas de
trabajo; las indicaciones viven fuera del libro (p. ej. en el aula virtual).

``REGISTRO_ACTIVIDADES`` se arma solo con los ``actividadXX.py`` del subpaquete
``actividades`` del contenido activo. Cada modulo debe definir
``crear_actividad_XX(output_dir=...)``.
"""

from modulos.contenido import subpaquete
from modulos.registro import descubrir

_PAQUETE = subpaquete("actividades")

REGISTRO_ACTIVIDADES = (
    descubrir(_PAQUETE.__name__, _PAQUETE.__path__, "actividad", "crear_actividad_")
    if _PAQUETE else {}
)

__all__ = ["REGISTRO_ACTIVIDADES"]
