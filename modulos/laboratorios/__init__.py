"""Modulos para la generacion de laboratorios del curso."""

from modulos.laboratorios.semana02 import crear_semana_02
from modulos.laboratorios.semana03 import crear_semana_03
from modulos.laboratorios.semana04 import crear_semana_04
from modulos.laboratorios.semana05 import crear_semana_05
from modulos.laboratorios.semana06 import crear_semana_06

# Registro unico de semanas: unica fuente de verdad para main.py y --listar.
# Al agregar una semana nueva, registrarla aqui (y en main.py no hay que tocar nada).
REGISTRO_SEMANAS = {
    "02": crear_semana_02,
    "03": crear_semana_03,
    "04": crear_semana_04,
    "05": crear_semana_05,
    "06": crear_semana_06,
}

__all__ = ["crear_semana_02", "crear_semana_03", "crear_semana_04", "crear_semana_05",
           "crear_semana_06", "REGISTRO_SEMANAS"]
