"""Actividades en clase del curso.

A diferencia de los laboratorios (que llevan hoja de instrucciones
``00_Guia_Laboratorio`` y solucionario docente), las actividades en clase son
archivos Excel simples: solo dataset + celdas amarillas de trabajo. Las
indicaciones paso a paso viven en LMS, no en el libro.

``REGISTRO_ACTIVIDADES`` se arma solo: cada ``actividadXX.py`` de este paquete
debe definir ``crear_actividad_XX(output_dir=...)``. Para agregar una actividad
basta con crear el archivo.
"""

from modulos.registro import descubrir

REGISTRO_ACTIVIDADES = descubrir(__name__, __path__, "actividad", "crear_actividad_")

__all__ = ["REGISTRO_ACTIVIDADES"]
