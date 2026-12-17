"""Genera predicciones locales sin consultar las etiquetas."""

import argparse
import csv
from pathlib import Path

from src.pipeline import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--baseline", dest="mode", action="store_const", const="baseline", help="Solo palabras clave")
    mode.add_argument("--seguridad", dest="mode", action="store_const", const="seguridad", help="Reglas sin IA")
    mode.add_argument("--hibrido", dest="mode", action="store_const", const="hibrido", help="Reglas y modelo local (predeterminado)")
    parser.set_defaults(mode="hibrido")
    parser.add_argument("--entrada", type=Path, help="CSV UTF-8 con derivacion_id y texto")
    parser.add_argument("--salida", type=Path, help="CSV de destino")
    args = parser.parse_args()
    try:
        run(mode=args.mode, source=args.entrada, output=args.salida)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
