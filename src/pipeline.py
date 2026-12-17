"""Flujo local. Solo los datos protegidos llegan al clasificador."""

import csv
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.baseline import classify
from src.preprocessing import anonymize

FIELDS = ("derivacion_id", "especialidad", "urgencia", "explicacion", "confianza")
DATA = Path(__file__).resolve().parents[1] / "Data"


def predict(derivacion_id: str, texto: str) -> dict[str, str]:
    return {"derivacion_id": derivacion_id, **classify(anonymize(texto or ""))}


def run(*, safety=False, hybrid=False) -> int:
    predictor = predict
    output = DATA / "Output" / "salida.csv"
    if hybrid:
        from src.hybrid.decision import predict_hybrid
        predictor = predict_hybrid
        output = output.parent / "hibrido" / "salida.csv"
    elif safety:
        from src.hybrid.decision import predict_guarded
        predictor = predict_guarded
        output = output.with_name("seguridad.csv")
    fallback = 0
    rules = 0
    output.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    with (DATA / "Raw" / "derivaciones.csv").open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source)
        if not {"derivacion_id", "texto"}.issubset(rows.fieldnames or []):
            raise ValueError("Faltan columnas obligatorias.")
        with NamedTemporaryFile(dir=output.parent, mode="w", encoding="utf-8",
                                newline="", delete=False) as temp:
            path = Path(temp.name)
        try:
            with path.open("w", encoding="utf-8", newline="") as dest:
                writer = csv.DictWriter(dest, fieldnames=FIELDS)
                writer.writeheader()
                for row in rows:
                    key = row["derivacion_id"]
                    if not key or key in seen:
                        raise ValueError(f"ID vacío o duplicado en la línea {rows.line_num}.")
                    seen.add(key)
                    result = predictor(key, row["texto"])
                    fallback += result["explicacion"].startswith("Respaldo. ")
                    rules += result["explicacion"].startswith("Reglas. ")
                    writer.writerow(result)
                    if hybrid and len(seen) % 10 == 0:
                        print(f"{len(seen)} procesadas, {fallback} con respaldo.", flush=True)
            if not seen:
                raise ValueError("Sin derivaciones.")
            path.replace(output)
        finally:
            path.unlink(missing_ok=True)
    if hybrid:
        print(f"Reglas {rules}, Qwen {len(seen)-rules-fallback}, respaldo {fallback}.")
    return len(seen)
