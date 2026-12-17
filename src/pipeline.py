"""Flujo local. Solo los datos protegidos llegan al clasificador."""

import csv
from functools import partial
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.baseline import classify
from src.gestora import generate
from src.preprocessing import anonymize

FIELDS = ("derivacion_id", "especialidad", "urgencia", "explicacion", "confianza")
DATA = Path(__file__).resolve().parents[1] / "Data"


def predict(derivacion_id: str, texto: str) -> dict[str, str]:
    return {"derivacion_id": derivacion_id, **classify(anonymize(texto or ""))}


def run(*, mode="hibrido", source=None, output=None, provider=None) -> int:
    """Procesa un lote sin etiquetas y publica el CSV solo si se completa."""
    if mode == "hibrido":
        from src.hybrid.decision import predict_hybrid
        predictor = partial(predict_hybrid, provider=provider)
        filename = "hibrido/salida.csv"
    elif mode == "seguridad":
        from src.hybrid.decision import predict_guarded
        predictor = predict_guarded
        filename = "seguridad.csv"
    elif mode == "baseline":
        predictor, filename = predict, "salida.csv"
    else:
        raise ValueError("Modo desconocido.")
    source = Path(source) if source is not None else DATA / "Raw/derivaciones.csv"
    output = Path(output) if output is not None else DATA / "Output" / filename
    destination = output.resolve()
    if (output.with_suffix(".gestora.html").resolve() == source.resolve()
            or destination in (source.resolve(), (DATA.parent / "salida.csv").resolve())
            or destination.is_relative_to((DATA / "Raw").resolve())):
        raise ValueError("El destino coincide con la entrada o un archivo protegido.")
    fallback = 0
    rules = 0
    output.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    with source.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        fields = rows.fieldnames or []
        if not {"derivacion_id", "texto"}.issubset(fields) or len(fields) != len(set(fields)):
            raise ValueError("El CSV requiere derivacion_id y texto, sin columnas duplicadas.")
        with NamedTemporaryFile(dir=output.parent, mode="w", encoding="utf-8",
                                newline="", delete=False) as temp:
            path = Path(temp.name)
        try:
            with path.open("w", encoding="utf-8", newline="") as dest:
                writer = csv.DictWriter(dest, fieldnames=FIELDS)
                writer.writeheader()
                for row in rows:
                    if None in row or None in row.values():
                        raise ValueError(f"Cantidad de campos inválida en la línea {rows.line_num}.")
                    key = (row["derivacion_id"] or "").strip()
                    if not key or key in seen or anonymize(key) != key:
                        raise ValueError(f"ID vacío, duplicado o personal en la línea {rows.line_num}.")
                    seen.add(key)
                    result = predictor(key, row["texto"])
                    fallback += result["explicacion"].startswith("Respaldo. ")
                    rules += result["explicacion"].startswith("Reglas. ")
                    writer.writerow(result)
            if not seen:
                raise ValueError("Sin derivaciones.")
            path.replace(output)
        finally:
            path.unlink(missing_ok=True)
    if mode == "hibrido":
        print(f"Reglas {rules}, IA {len(seen)-rules-fallback}, respaldo {fallback}.")
    print(f"{len(seen)} derivaciones procesadas en {output}")
    print(f"Vista para la gestora en {generate(output)}")
    return len(seen)
