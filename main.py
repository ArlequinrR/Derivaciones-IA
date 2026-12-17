"""Genera predicciones locales sin consultar las etiquetas."""

import argparse

from src.pipeline import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--seguridad", action="store_true", help="Aplicar el motor de seguridad al baseline")
    mode.add_argument("--hibrido", action="store_true", help="Usar Qwen local con reglas de seguridad")
    args = parser.parse_args()
    target = "seguridad.csv" if args.seguridad else "salida.csv"
    if args.hibrido:
        target = "hibrido/salida.csv"
    print(f"{run(safety=args.seguridad, hybrid=args.hibrido)} derivaciones procesadas en Data/Output/{target}")
