"""Compara prioridades en dos poblaciones sin mezclar sus denominadores."""

import csv
from statistics import mean

from src.evaluation.metrics import LEVELS, REVIEW, ROOT, read, score
from src.evaluation.robustness import load_cases
from src.hybrid.decision import predict_guarded
from src.pipeline import predict


def compare(cases):
    rows = []
    for key, text, expected in cases:
        before = predict(key, text)["urgencia"]
        after = predict_guarded(key, text)["urgencia"]
        rows.append((key, expected, before, after))
    lines = ["| Método | Urgentes detectadas | Urgente → Regular | Revisiones totales | Aciertos de prioridad definida |",
             "|---|---:|---:|---:|---:|"]
    for idx, name in ((2, "Baseline"), (3, "Baseline con reglas")):
        pairs = [(r[1], r[idx]) for r in rows]
        urgent = [p for t, p in pairs if t == "Urgente"]
        known = [(t, p) for t, p in pairs if t != REVIEW]
        lines.append(f"| {name} | {urgent.count('Urgente')}/{len(urgent)} | "
                     f"{urgent.count('Regular')} | {sum(p == REVIEW for _, p in pairs)}/{len(rows)} | "
                     f"{sum(t == p for t, p in known)}/{len(known)} |")
    if len(known) == len(rows):
        _, f1 = score(known, LEVELS, abstain=True)
        lines += ["", f"F1 macro de urgencia con reglas {mean(f1.values()):.4f}."]
    else:
        doubts = [p for t, p in pairs if t == REVIEW]
        lines += ["", f"Revisiones requeridas atendidas con reglas {doubts.count(REVIEW)}/{len(doubts)}."]
    lines += ["", "Cambios frente al baseline", ""]
    changes = [f"- {key} · {before} → {after} (referencia {ref})"
               for key, ref, before, after in rows if before != after]
    return lines + (changes or ["Sin cambios."])


if __name__ == "__main__":
    labels = read(ROOT / "Data/Raw/etiquetas.csv")
    with (ROOT / "Data/Raw/derivaciones.csv").open(encoding="utf-8-sig", newline="") as stream:
        texts = {r["derivacion_id"]: r["texto"] for r in csv.DictReader(stream)}
    official = [(k, texts[k], u) for k, (_, u) in labels.items()]
    synthetic = [(c["id"], c["texto"], c["urgencia"]) for c in load_cases()]
    lines = ["# Motor de seguridad sobre el baseline", "", "## Referencias oficiales", "",
             *compare(official), "", "## Robustez sintética", "", *compare(synthetic)]
    result = "\n".join(lines) + "\n"
    (ROOT / "reports/seguridad.md").write_text(result, encoding="utf-8")
    print(result)
