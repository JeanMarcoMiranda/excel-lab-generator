"""Esquemas de planilla de ejemplo.

Un curso con estructura propia se registra en ``ESQUEMAS`` con su
``codigo_curso`` (el mismo del JSON de alumnos). Los cursos sin registro usan
el esquema generico de ``modulos.planillas.generador``.
"""

from modulos.planillas.generador import BloqueEvaluacion, EsquemaPlanilla, HojaPlanilla

ESQUEMAS = {
    "curso_ejemplo": EsquemaPlanilla(
        hojas=[
            HojaPlanilla(
                nombre="Laboratorios",
                titulo="Registro de laboratorios",
                subtitulo="Escala 0 a 20",
                bloques=[BloqueEvaluacion(etiqueta="Lab", cantidad=8)],
            ),
            HojaPlanilla(
                nombre="Tareas",
                titulo="Registro de tareas",
                subtitulo="Nota 0 a 20 · cada tarea suma puntos acumulados",
                bloques=[BloqueEvaluacion(etiqueta="Tarea", cantidad=6, puntos=0.5)],
                bloques_puntos=["Tarea"],
                etiqueta_total_puntos="Puntos tareas",
            ),
        ],
    ),
}
