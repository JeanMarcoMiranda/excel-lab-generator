"""Punto de entrada del proyecto.

Genera los laboratorios del curso y las planillas de notas por curso, dejando
todos los archivos creados dentro de ``salida/``.
"""

import argparse

from modulos.laboratorios import (
    crear_semana_02,
    crear_semana_03,
    crear_semana_04,
    crear_semana_05,
)
from modulos.planillas import crear_planillas


def generar_laboratorios():
    rutas = [
        crear_semana_02(),
        crear_semana_03(),
        crear_semana_04(),
        crear_semana_05(),
    ]
    return rutas


def generar_planillas():
    rutas = crear_planillas()
    for ruta in rutas:
        print(f"Archivo generado correctamente: {ruta}")
    return rutas


def main():
    parser = argparse.ArgumentParser(
        description="Genera laboratorios de Excel y planillas de notas.",
    )
    parser.add_argument(
        "--laboratorios",
        action="store_true",
        help="Genera solo los laboratorios del curso.",
    )
    parser.add_argument(
        "--planillas",
        action="store_true",
        help="Genera solo las planillas de notas por curso.",
    )
    args = parser.parse_args()

    if not (args.laboratorios or args.planillas):
        args.laboratorios = True
        args.planillas = True

    if args.laboratorios:
        generar_laboratorios()
    if args.planillas:
        generar_planillas()


if __name__ == "__main__":
    main()