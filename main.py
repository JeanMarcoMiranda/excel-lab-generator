"""Punto de entrada del proyecto.

Genera los laboratorios del curso y las planillas de notas por curso, dejando
todos los archivos creados dentro de ``salida/``.
"""

import argparse
import subprocess
import sys

from modulos.laboratorios import REGISTRO_SEMANAS
from modulos.planillas import crear_planillas


def generar_laboratorios(solo=None):
    funciones = [
        REGISTRO_SEMANAS[clave] for clave in sorted(REGISTRO_SEMANAS)
        if solo is None or clave in solo
    ]
    return [fn() for fn in funciones]


def generar_planillas():
    rutas = crear_planillas()
    for ruta in rutas:
        print(f"Archivo generado correctamente: {ruta}")
    return rutas


def verificar(rutas):
    """Ejecuta el verificador de salida/ sobre los archivos generados."""
    if not rutas:
        return
    comando = [sys.executable, "verificar.py"] + rutas
    proc = subprocess.run(comando)
    if proc.returncode != 0:
        print("\nLa verificación falló; revisa los errores reportados arriba.")
        sys.exit(proc.returncode)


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
    parser.add_argument(
        "--verificar",
        action="store_true",
        help="Después de generar, verifica la salida con verificar.py.",
    )
    parser.add_argument(
        "--semana",
        action="append",
        default=None,
        help="Genera solo esa semana (ej. --semana 05). Repetible. Requiere --laboratorios.",
    )
    parser.add_argument(
        "--listar",
        action="store_true",
        help="Lista las semanas registradas y sale.",
    )
    args = parser.parse_args()

    if args.listar:
        for clave in sorted(REGISTRO_SEMANAS):
            print(clave)
        return

    if not (args.laboratorios or args.planillas):
        args.laboratorios = True
        args.planillas = True

    rutas = []
    if args.laboratorios:
        if args.semana is not None:
            desconocidas = sorted(set(args.semana) - set(REGISTRO_SEMANAS))
            if desconocidas:
                parser.error(f"semana(s) desconocida(s): {', '.join(desconocidas)}")
        rutas.extend(generar_laboratorios(solo=args.semana))
    if args.planillas:
        rutas.extend(generar_planillas())

    if args.verificar:
        verificar(rutas)


if __name__ == "__main__":
    main()