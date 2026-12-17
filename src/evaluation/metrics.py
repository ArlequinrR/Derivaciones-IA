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


def read(path, *, reference=False):
    rows = {}
    levels = LEVELS if reference else LEVELS + (REVIEW,)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        fields = reader.fieldnames or []
        required = {"derivacion_id", "especialidad", "urgencia"}
        if not required.issubset(fields) or len(fields) != len(set(fields)) or "" in fields:
            raise ValueError("Se requieren columnas únicas con derivacion_id, especialidad y urgencia.")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Número de columnas inválido en línea {reader.line_num}.")
            key = row["derivacion_id"].strip()
            if not key or key in rows:
                raise ValueError("Hay identificadores vacíos o duplicados.")
            if row["especialidad"] not in SPECIALTIES or row["urgencia"] not in levels:
                raise ValueError(f"Categoría fuera del contrato en línea {reader.line_num}.")
            rows[key] = (row["especialidad"], row["urgencia"])
    if not rows:
        raise ValueError("El CSV no contiene registros.")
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
        if actual + predicted:
            f1[label] = 2 * row[label] / (actual + predicted)
    return matrix, f1


def sensitivity(matrix, label):
    total = sum(matrix[label].values())
    return f"{matrix[label][label]}/{total}" if total else "N/D"


def report(labels, predictions, name="baseline"):
    if not labels:
        raise ValueError("Se requiere al menos una referencia.")
    if labels.keys() - predictions.keys():
        raise ValueError("Faltan predicciones etiquetadas.")
    heading = f"Evaluación del {name}" if name else "Evaluación de predicciones"
    lines = [f"# {heading}", "",
             f"Se evaluaron {len(labels)} de {len(predictions)} predicciones por ID. "
             "Las filas son referencias y las columnas son propuestas.", "",
             "El F1 macro pondera por igual las clases presentes en las referencias o "
             "propuestas evaluadas. Una revisión cuenta como "
             "falso negativo para la prioridad real y queda fuera del promedio como clase propia."]
    for i, (title, classes) in enumerate((("Especialidad", SPECIALTIES), ("Urgencia", LEVELS))):
        pairs = ((ref[i], predictions[k][i]) for k, ref in labels.items())
        matrix, f1 = score(pairs, classes, abstain=i == 1)
        correct = sum(matrix[c][c] for c in classes)
        columns = list(matrix[classes[0]])
        lines.extend(["", f"## {title}", "",
                      f"**F1 macro {mean(f1.values()):.4f}** · {correct}/{len(labels)} aciertos", "",
                      "| Real ↓ | " + " | ".join(columns) + " | F1 | Falsos positivos |",
                      "|---|" + "---:|" * (len(columns) + 2)])
        for c, row in matrix.items():
            value = f"{f1[c]:.4f}" if c in f1 else "N/D"
            fp = sum(r[c] for r in matrix.values()) - row[c]
            lines.append(f"| {c} | " + " | ".join(map(str, row.values())) + f" | {value} | {fp} |")
    urgent = matrix["Urgente"]
    preferred = matrix["Preferente"]
    reviews = sum(row[REVIEW] for row in matrix.values())
    covered = len(labels) - reviews
    lines.extend(["", f"- Sensibilidad de Urgente {sensitivity(matrix, 'Urgente')}. "
                  f"Urgentes clasificadas como regulares {urgent['Regular']}.",
                  f"- Urgentes enviadas a revisión {urgent[REVIEW]}. "
                  f"Falsas alarmas urgentes {sum(row['Urgente'] for k,row in matrix.items() if k != 'Urgente')}.",
                  f"- Sensibilidad de Preferente {sensitivity(matrix, 'Preferente')}. "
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
            safe_key = " ".join(key.splitlines()).replace("|", "&#124;")
            lines.append(f"| {safe_key} | {s} | {ps} | {u} | {pu} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--hibrido", action="store_true")
    mode.add_argument("--baseline", action="store_true")
    parser.add_argument("--etiquetas", type=Path, default=ROOT / "Data/Raw/etiquetas.csv")
    parser.add_argument("--predicciones", type=Path)
    parser.add_argument("--informe", type=Path)
    args = parser.parse_args(argv)
    directory = ROOT / "Data/Output"
    if not args.baseline:
        directory /= "hibrido"
    source = args.predicciones or directory / "salida.csv"
    target = args.informe or source.parent / "evaluacion.md"
    name = "baseline" if args.baseline else "híbrido"
    if args.predicciones and not (args.baseline or args.hibrido):
        name = None
    try:
        labels = read(args.etiquetas, reference=True)
        predictions = read(source)
        result = report(labels, predictions, name)
        if name != "baseline":
            with source.open(encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                if "explicacion" in reader.fieldnames:
                    fallback = sum(r["explicacion"].startswith("Respaldo. ") for r in reader)
                    result += f"\nRespaldo en {fallback}/{len(predictions)} derivaciones del lote completo.\n"
        result += f"\nSHA-256 del CSV evaluado `{sha256(source.read_bytes()).hexdigest()}`\n"
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and any(target.samefile(p) for p in (source, args.etiquetas)):
            raise ValueError("El informe no puede sobrescribir las entradas.")
        target.write_text(result, encoding="utf-8")
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    # El detalle por ID se queda en el informe UTF-8, no en la consola.
    print(f"Evaluadas {len(labels)} de {len(predictions)} predicciones. Informe: {target}")


if __name__ == "__main__":
    main()
