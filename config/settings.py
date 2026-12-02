from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

DATOS_DIR = ROOT_DIR / "datos"
ALUMNOS_DIR = DATOS_DIR / "alumnos"
# JSON ficticio versionado: formato de referencia y datos para los tests.
EJEMPLOS_ALUMNOS_DIR = DATOS_DIR / "ejemplos" / "alumnos"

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
    "DATOS_DIR",
    "ALUMNOS_DIR",
    "EJEMPLOS_ALUMNOS_DIR",
    "OUTPUT_DIR",
    "LABORATORIOS_OUTPUT_DIR",
    "PLANILLAS_OUTPUT_DIR",
    "ACTIVIDADES_OUTPUT_DIR",
    "asegurar_directorios",
]
