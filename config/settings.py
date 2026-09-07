from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

DATOS_DIR = ROOT_DIR / "datos"
ALUMNOS_DIR = DATOS_DIR / "alumnos"

OUTPUT_DIR = ROOT_DIR / "salida"
LABORATORIOS_OUTPUT_DIR = OUTPUT_DIR / "laboratorios"
PLANILLAS_OUTPUT_DIR = OUTPUT_DIR / "planillas"

for directorio in (
    ALUMNOS_DIR,
    LABORATORIOS_OUTPUT_DIR,
    PLANILLAS_OUTPUT_DIR,
):
    directorio.mkdir(parents=True, exist_ok=True)