"""Rutas del proyecto y seleccion del paquete de contenido."""

import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

# ------------------------------------------------------------------------------
# Contenido: el motor genera lo que define un paquete de contenido.
#   * ``contenido/`` (local, no versionado): el material real de tus cursos.
#   * ``ejemplos/`` (versionado): material ficticio de referencia; se usa
#     cuando no existe ``contenido/`` (p. ej. en un clon limpio o en CI).
# La variable de entorno EXCEL_LAB_CONTENIDO fuerza un paquete concreto.
# ------------------------------------------------------------------------------
PAQUETE_CONTENIDO_LOCAL = "contenido"
PAQUETE_EJEMPLOS = "ejemplos"


def _paquete_por_defecto() -> str:
    if (ROOT_DIR / PAQUETE_CONTENIDO_LOCAL / "__init__.py").is_file():
        return PAQUETE_CONTENIDO_LOCAL
    return PAQUETE_EJEMPLOS


CONTENIDO_PAQUETE = os.environ.get("EXCEL_LAB_CONTENIDO") or _paquete_por_defecto()
CONTENIDO_DIR = ROOT_DIR / CONTENIDO_PAQUETE

DATOS_DIR = ROOT_DIR / "datos"
# JSON reales de alumnos: solo locales (ver .gitignore).
ALUMNOS_DIR = DATOS_DIR / "alumnos"
# JSON ficticio versionado: formato de referencia y datos para los tests.
EJEMPLOS_ALUMNOS_DIR = ROOT_DIR / PAQUETE_EJEMPLOS / "alumnos"

OUTPUT_DIR = ROOT_DIR / "salida"
LABORATORIOS_OUTPUT_DIR = OUTPUT_DIR / "laboratorios"
PLANILLAS_OUTPUT_DIR = OUTPUT_DIR / "planillas"
ACTIVIDADES_OUTPUT_DIR = OUTPUT_DIR / "actividades"


def asegurar_directorios(*directorios):
    """Crea los directorios de trabajo (llamar desde el punto de entrada)."""
    if not directorios:
        directorios = (ALUMNOS_DIR, LABORATORIOS_OUTPUT_DIR, PLANILLAS_OUTPUT_DIR,
                       ACTIVIDADES_OUTPUT_DIR)
    for directorio in directorios:
        Path(directorio).mkdir(parents=True, exist_ok=True)


__all__ = [
    "ROOT_DIR",
    "PAQUETE_CONTENIDO_LOCAL",
    "PAQUETE_EJEMPLOS",
    "CONTENIDO_PAQUETE",
    "CONTENIDO_DIR",
    "DATOS_DIR",
    "ALUMNOS_DIR",
    "EJEMPLOS_ALUMNOS_DIR",
    "OUTPUT_DIR",
    "LABORATORIOS_OUTPUT_DIR",
    "PLANILLAS_OUTPUT_DIR",
    "ACTIVIDADES_OUTPUT_DIR",
    "asegurar_directorios",
]
