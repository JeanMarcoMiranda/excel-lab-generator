"""Modulos para la generacion de laboratorios del curso."""

from modulos.laboratorios.semana02 import crear_semana_02
from modulos.laboratorios.semana03 import crear_semana_03
from modulos.laboratorios.semana04 import crear_semana_04
from modulos.laboratorios.semana05 import crear_semana_05
from modulos.laboratorios.semana06 import crear_semana_06
from modulos.laboratorios.semana07 import crear_semana_07
from modulos.laboratorios.semana08 import crear_semana_08
from modulos.laboratorios.semana09 import crear_semana_09
from modulos.laboratorios.semana10 import crear_semana_10
from modulos.laboratorios.semana11 import crear_semana_11
from modulos.laboratorios.semana12 import crear_semana_12
from modulos.laboratorios.semana13 import crear_semana_13
from modulos.laboratorios.semana14 import crear_semana_14
from modulos.laboratorios.semana15 import crear_semana_15

# Registro unico de semanas: unica fuente de verdad para main.py y --listar.
# Al agregar una semana nueva, registrarla aqui (y en main.py no hay que tocar nada).
REGISTRO_SEMANAS = {
    "02": crear_semana_02,
    "03": crear_semana_03,
    "04": crear_semana_04,
    "05": crear_semana_05,
    "06": crear_semana_06,
    "07": crear_semana_07,
    "08": crear_semana_08,
    "09": crear_semana_09,
    "10": crear_semana_10,
    "11": crear_semana_11,
    "12": crear_semana_12,
    "13": crear_semana_13,
    "14": crear_semana_14,
    "15": crear_semana_15,
}

__all__ = [
    "crear_semana_02",
    "crear_semana_03",
    "crear_semana_04",
    "crear_semana_05",
    "crear_semana_06",
    "crear_semana_07",
    "crear_semana_08",
    "crear_semana_09",
    "crear_semana_10",
    "crear_semana_11",
    "crear_semana_12",
    "crear_semana_13",
    "crear_semana_14",
    "crear_semana_15",
    "REGISTRO_SEMANAS",
]
