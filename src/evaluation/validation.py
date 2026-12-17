"""Evalúa prioridades en casos nuevos sin mezclarlos con la evaluación oficial."""

import json
from hashlib import sha256

from src.evaluation.metrics import ROOT, REVIEW
from src.hybrid.decision import predict_hybrid


def summary(name, pairs):
    def count(ref, label):
        return sum(t == ref and p == label for t, p in pairs)

    def recall(label):
        return f"{count(label, label)}/{sum(t == label for t, _ in pairs)}"

    return (f"| {name} | {recall('Urgente')} | {count('Urgente', 'Regular')} | "
            f"{recall('Preferente')} | {count('Preferente', 'Regular')} | "
            f"{sum(p == REVIEW for _, p in pairs)} | {recall(REVIEW)} | "
            f"{sum(t != 'Urgente' and p == 'Urgente' for t,p in pairs)} |")


if __name__ == "__main__":
    source = (ROOT / "tests/fixtures/validacion_v2.json").read_text(encoding="utf-8-sig")
    if sha256(source.encode()).hexdigest() != "b6961d02e99dd5706a40be6eb572bc4b073935162e917df4c8f933beab1611c2":
        raise ValueError("La batería reservada ha cambiado.")
    cases = json.loads(source)
    directory = ROOT / "Data/Output/hibrido"
    directory.mkdir(parents=True, exist_ok=True)
    lines = ["# Validación sintética adicional · 16 casos", "",
             "| Versión | Recall urgente | U → R | Recall preferente | P → R | Revisiones | Dudas revisadas | Falsas urgencias |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    previous = directory / "anterior.json"
    if previous.exists():
        old = {r["derivacion_id"]: r["urgencia"] for r in json.loads(previous.read_text())}
        lines.append(summary("380bdcd", [(c["urgencia"], old[c["id"]]) for c in cases]))
    predictions = [predict_hybrid(c["id"], c["texto"]) for c in cases]
    pairs = [(c["urgencia"], p["urgencia"]) for c, p in zip(cases, predictions)]
    lines.append(summary("Actual", pairs))
    lines.extend(["", "| ID | Referencia | Propuesta | Evidencia |", "|---|---|---|---|"])
    for case, pred in zip(cases, predictions):
        lines.append(f"| {case['id']} | {case['urgencia']} | {pred['urgencia']} | {pred['explicacion']} |")
    report = "\n".join(lines) + "\n"
    (directory / "validacion.md").write_text(report, encoding="utf-8")
    print(report)
