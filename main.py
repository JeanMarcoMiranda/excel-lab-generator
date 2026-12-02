"""Punto de entrada del proyecto.

Genera los laboratorios del curso y las planillas de notas por curso, dejando
todos los archivos creados dentro de ``salida/`` (o del directorio indicado
con ``--salida``).
"""

import argparse
import logging
import subprocess
import sys
from pathlib import Path

from config.settings import (
    ACTIVIDADES_OUTPUT_DIR,
    ALUMNOS_DIR,
    EJEMPLOS_ALUMNOS_DIR,
    LABORATORIOS_OUTPUT_DIR,
    PLANILLAS_OUTPUT_DIR,
    asegurar_directorios,
)
from modulos.actividades import REGISTRO_ACTIVIDADES
from modulos.laboratorios import REGISTRO_SEMANAS
from modulos.planillas import crear_planillas

LOG = logging.getLogger("excel_lab")


def generar_laboratorios(solo=None, output_dir=LABORATORIOS_OUTPUT_DIR):
    funciones = [
        REGISTRO_SEMANAS[clave] for clave in sorted(REGISTRO_SEMANAS)
        if solo is None or clave in solo
    ]
    return [fn(output_dir=output_dir) for fn in funciones]


def generar_actividades(solo=None, output_dir=ACTIVIDADES_OUTPUT_DIR):
    funciones = [
        REGISTRO_ACTIVIDADES[clave] for clave in sorted(REGISTRO_ACTIVIDADES)
        if solo is None or clave in solo
    ]
    return [fn(output_dir=output_dir) for fn in funciones]


def generar_planillas(output_dir=PLANILLAS_OUTPUT_DIR, datos_dir=None):
    """Genera las planillas desde ``datos_dir``.

    Sin ``datos_dir`` usa ``datos/alumnos/`` y, si no hay JSON reales (p. ej. en
    un clon limpio), los alumnos ficticios de ``ejemplos/alumnos/``.
    """
    if datos_dir is None:
        datos_dir = ALUMNOS_DIR
        if not any(Path(ALUMNOS_DIR).rglob("*.json")):
            LOG.info("Sin JSON en %s: se usan los alumnos de ejemplo de %s",
                     ALUMNOS_DIR, EJEMPLOS_ALUMNOS_DIR)
            datos_dir = EJEMPLOS_ALUMNOS_DIR
    rutas = crear_planillas(output_dir=output_dir, datos_dir=datos_dir)
    for ruta in rutas:
        LOG.info("Archivo generado correctamente: %s", ruta)
    return rutas


def verificar(rutas, no_recalc=False, preview=False):
    """Ejecuta verificar.py sobre los archivos generados; devuelve el exit code."""
    if not rutas:
        return 0
    comando = [sys.executable, "verificar.py", *map(str, rutas)]
    if no_recalc:
        comando.append("--no-recalc")
    if preview:
        comando.append("--preview")
    proc = subprocess.run(comando, check=False)
    if proc.returncode != 0:
        LOG.error("La verificación falló; revisa los errores reportados arriba.")
    return proc.returncode


def construir_parser():
    parser = argparse.ArgumentParser(
        description="Genera laboratorios, actividades en clase y planillas de notas.",
    )
    parser.add_argument(
        "--laboratorios",
        action="store_true",
        help="Genera solo los laboratorios del curso.",
    )
    parser.add_argument(
        "--actividades",
        action="store_true",
        help="Genera solo las actividades en clase (dataset + celdas de trabajo, sin guía).",
    )
    parser.add_argument(
        "--planillas",
        action="store_true",
        help="Genera solo las planillas de notas por curso.",
    )
    parser.add_argument(
        "--verificar",
        action="store_true",
        help="Después de generar, verifica la salida con verificar.py.",
    )
    parser.add_argument(
        "--semana",
        action="append",
        default=None,
        help="Genera solo esa semana (ej. --semana 05). Repetible. Requiere --laboratorios o --actividades. Excluyente con --todos.",
    )
    parser.add_argument(
        "--todos",
        action="store_true",
        help="Genera todos los laboratorios/actividades. Requiere --laboratorios o --actividades. Excluyente con --semana.",
    )
    parser.add_argument(
        "--listar",
        action="store_true",
        help="Lista las semanas registradas y sale.",
    )
    parser.add_argument(
        "--salida",
        default=None,
        help="Directorio base de salida (por defecto, salida/).",
    )
    parser.add_argument(
        "--no-recalc",
        action="store_true",
        help="Con --verificar, omite el recálculo con LibreOffice.",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Con --verificar, además renderiza PDF a salida/preview/.",
    )
    grupo_log = parser.add_mutually_exclusive_group()
    grupo_log.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Solo muestra avisos y errores.",
    )
    grupo_log.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Muestra mensajes de depuración.",
    )
    return parser


def main(argv=None):
    parser = construir_parser()
    args = parser.parse_args(argv)

    if args.quiet:
        nivel = logging.WARNING
    elif args.verbose:
        nivel = logging.DEBUG
    else:
        nivel = logging.INFO
    logging.basicConfig(level=nivel, format="%(levelname)s: %(message)s")

    if args.listar:
        for clave in sorted(REGISTRO_SEMANAS):
            print(clave)
        return 0

    if not (args.laboratorios or args.actividades or args.planillas):
        parser.error(
            "indica qué generar: --laboratorios --semana XX, "
            "--laboratorios --todos, --actividades --semana XX, "
            "--actividades --todos o --planillas (usa --listar para ver semanas)."
        )

    if (args.semana is not None or args.todos) and not (args.laboratorios or args.actividades):
        parser.error("--semana y --todos requieren --laboratorios o --actividades.")

    if args.laboratorios:
        if args.semana is not None and args.todos:
            parser.error("--semana y --todos son excluyentes: usa uno de los dos.")
        if args.semana is None and not args.todos:
            parser.error(
                "--laboratorios requiere un selector: usa --semana XX "
                "(repetible) o --todos para generar todos."
            )

    if args.actividades:
        if args.semana is not None and args.todos:
            parser.error("--semana y --todos son excluyentes: usa uno de los dos.")
        if args.semana is None and not args.todos:
            parser.error(
                "--actividades requiere un selector: usa --semana XX "
                "(repetible) o --todos para generar todas."
            )

    if args.salida is not None:
        lab_dir = Path(args.salida) / "laboratorios"
        act_dir = Path(args.salida) / "actividades"
        plan_dir = Path(args.salida) / "planillas"
    else:
        lab_dir = LABORATORIOS_OUTPUT_DIR
        act_dir = ACTIVIDADES_OUTPUT_DIR
        plan_dir = PLANILLAS_OUTPUT_DIR
    asegurar_directorios()

    rutas = []
    if args.laboratorios:
        if args.semana is not None:
            desconocidas = sorted(set(args.semana) - set(REGISTRO_SEMANAS))
            if desconocidas:
                parser.error(f"semana(s) desconocida(s): {', '.join(desconocidas)}")
        rutas.extend(generar_laboratorios(solo=args.semana, output_dir=lab_dir))
    if args.actividades:
        if args.semana is not None:
            desconocidas = sorted(set(args.semana) - set(REGISTRO_ACTIVIDADES))
            if desconocidas:
                parser.error(f"semana(s) desconocida(s): {', '.join(desconocidas)}")
        rutas.extend(generar_actividades(solo=args.semana, output_dir=act_dir))
    if args.planillas:
        rutas.extend(generar_planillas(output_dir=plan_dir))

    if args.verificar:
        return verificar(rutas, no_recalc=args.no_recalc, preview=args.preview)
    return 0


if __name__ == "__main__":
    sys.exit(main())
