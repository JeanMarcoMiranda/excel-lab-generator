"""Modulos para la generacion de laboratorios del curso.

``REGISTRO_SEMANAS`` se arma solo: cada ``semanaXX.py`` de este paquete debe
definir ``crear_semana_XX(output_dir=...)``. Para agregar una semana basta con
crear el archivo; ``main.py`` y ``--listar`` la toman del registro.
"""

from modulos.registro import descubrir

REGISTRO_SEMANAS = descubrir(__name__, __path__, "semana", "crear_semana_")

__all__ = ["REGISTRO_SEMANAS"]
