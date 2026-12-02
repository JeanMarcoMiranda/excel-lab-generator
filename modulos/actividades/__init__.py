"""Actividades en clase del curso.

A diferencia de los laboratorios (que llevan hoja de instrucciones
``00_Guia_Laboratorio`` y solucionario docente), las actividades en clase son
archivos Excel simples: solo dataset + celdas amarillas de trabajo. Las
indicaciones paso a paso viven en LMS, no en el libro.
"""

from modulos.actividades.actividad07 import crear_actividad_07
from modulos.actividades.actividad08 import crear_actividad_08
from modulos.actividades.actividad09 import crear_actividad_09
from modulos.actividades.actividad10 import crear_actividad_10
from modulos.actividades.actividad11 import crear_actividad_11
from modulos.actividades.actividad12 import crear_actividad_12
from modulos.actividades.actividad13 import crear_actividad_13
from modulos.actividades.actividad14 import crear_actividad_14
from modulos.actividades.actividad15 import crear_actividad_15

# Registro unico de actividades: unica fuente de verdad para main.py.
# Al agregar una actividad nueva, registrarla aqui (en main.py no hay que
# tocar nada).
REGISTRO_ACTIVIDADES = {
    "07": crear_actividad_07,
    "08": crear_actividad_08,
    "09": crear_actividad_09,
    "10": crear_actividad_10,
    "11": crear_actividad_11,
    "12": crear_actividad_12,
    "13": crear_actividad_13,
    "14": crear_actividad_14,
    "15": crear_actividad_15,
}

__all__ = [
    "crear_actividad_07",
    "crear_actividad_08",
    "crear_actividad_09",
    "crear_actividad_10",
    "crear_actividad_11",
    "crear_actividad_12",
    "crear_actividad_13",
    "crear_actividad_14",
    "crear_actividad_15",
    "REGISTRO_ACTIVIDADES",
]
