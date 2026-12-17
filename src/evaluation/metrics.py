"""Evaluación por ID sin importar el clasificador ni leer textos clínicos."""

import argparse
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
SPECIALTIES = ("Cardiología", "Traumatología", "Dermatología",
               "Gastroenterología", "Salud mental", "Otra")
LEVELS = ("Urgente", "Preferente", "Regular")
REVIEW = "Revisión humana"


def read(path):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["derivacion_id"]
            if not key or key in rows:
                raise ValueError("Hay identificadores vacíos o duplicados.")
            rows[key] = (row["especialidad"], row["urgencia"])
    return rows


def score(pairs, classes, abstain=False):
    columns = classes + ((REVIEW,) if abstain else ())
    matrix = {label: dict.fromkeys(columns, 0) for label in classes}
    for truth, prediction in pairs:
        if truth not in classes or prediction not in columns:
            raise ValueError("Categoría fuera del contrato.")
        matrix[truth][prediction] += 1
    f1 = {}
    for label, row in matrix.items():
        actual = sum(row.values())
        predicted = sum(r[label] for r in matrix.values())
        if not actual:
            raise ValueError(f"Faltan referencias para {label}.")
        f1[label] = 2 * row[label] / (actual + predicted)
    return matrix, f1


def report(labels, predictions, name="baseline"):
    if labels.keys() - predictions.keys():
        raise ValueError("Faltan predicciones etiquetadas.")
    lines = [f"# Evaluación del {name}", "",
             f"Se evaluaron {len(labels)} de {len(predictions)} predicciones por ID. "
             "Las filas son referencias y las columnas son propuestas.", "",
             "El F1 macro da el mismo peso a cada clase. Una revisión cuenta como "
             "falso negativo para la prioridad real y queda fuera del promedio como clase propia."]
    for i, (title, classes) in enumerate((("Especialidad", SPECIALTIES), ("Urgencia", LEVELS))):
        pairs = ((ref[i], predictions[k][i]) for k, ref in labels.items())
        matrix, f1 = score(pairs, classes, abstain=i == 1)
        correct = sum(matrix[c][c] for c in classes)
        columns = list(matrix[classes[0]])
        lines.extend(["", f"## {title}", "",
                      f"**F1 macro {mean(f1.values()):.4f}** · {correct}/{len(labels)} aciertos", "",
                      "| Real ↓ | " + " | ".join(columns) + " | F1 |",
                      "|---|" + "---:|" * (len(columns) + 1)])
        for c, row in matrix.items():
            lines.append(f"| {c} | " + " | ".join(map(str, row.values())) + f" | {f1[c]:.4f} |")
    urgent = matrix["Urgente"]
    preferred = matrix["Preferente"]
    reviews = sum(row[REVIEW] for row in matrix.values())
    covered = len(labels) - reviews
    lines.extend(["", f"- Sensibilidad de Urgente {urgent['Urgente']}/{sum(urgent.values())}. "
                  f"Urgentes clasificadas como regulares {urgent['Regular']}.",
                  f"- Urgentes enviadas a revisión {urgent[REVIEW]}. "
                  f"Falsas alarmas urgentes {sum(row['Urgente'] for k,row in matrix.items() if k != 'Urgente')}.",
                  f"- Sensibilidad de Preferente {preferred['Preferente']}/{sum(preferred.values())}. "
                  f"Preferentes como regulares {preferred['Regular']}. En revisión {preferred[REVIEW]}.",
                  f"- Revisiones {reviews}/{len(labels)}. Cobertura {100*covered/len(labels):.1f} %.",
                  f"- Aciertos de prioridad entre casos con propuesta {correct}/{covered}." if covered
                  else "- Todas las derivaciones requieren revisión.",
                  "", "## Discrepancias y abstenciones", "",
                  "| ID | Especialidad real | Propuesta | Urgencia real | Propuesta |",
                  "|---|---|---|---|---|"])
    for key, (s, u) in labels.items():
        ps, pu = predictions[key]
        if (s, u) != (ps, pu):
            lines.append(f"| {key} | {s} | {ps} | {u} | {pu} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--hibrido", action="store_true")
    hybrid = parser.parse_args().hibrido
    directory = ROOT / "Data/Output"
    if hybrid:
        directory /= "hibrido"
    source = directory / "salida.csv"
    labels = read(ROOT / "Data/Raw/etiquetas.csv")
    predictions = read(source)
    if len(labels) != 40 or len(predictions) != 120:
        raise ValueError("Se requieren 40 referencias y 120 predicciones.")
    result = report(labels, predictions, "híbrido" if hybrid else "baseline")
    if hybrid:
        with source.open(encoding="utf-8-sig", newline="") as stream:
            fallback = sum(r["explicacion"].startswith("Respaldo. ") for r in csv.DictReader(stream))
        result += f"\nRespaldo en {fallback}/{len(predictions)} derivaciones del lote completo.\n"
    result += f"\nSHA-256 del CSV evaluado `{sha256(source.read_bytes()).hexdigest()}`\n"
    target = directory / "evaluacion.md"
    target.write_text(result, encoding="utf-8")
    print(result)
