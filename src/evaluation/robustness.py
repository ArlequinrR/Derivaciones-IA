"""Pruebas sintéticas aisladas del CSV y del informe oficial."""

import argparse
import json
from collections import Counter
from hashlib import sha256

from src.evaluation.metrics import LEVELS, REVIEW, ROOT, SPECIALTIES
from src.pipeline import predict

FIXTURE = ROOT / "tests/fixtures/robustez.json"


def load_cases():
    source = FIXTURE.read_text(encoding="utf-8-sig")
    if sha256(source.encode()).hexdigest() != "fe4849f44acb595850faba745329c182acff10cec0f0a1e3609c1359ec0ca52e":
        raise ValueError("La batería v1 cambió. Versionar por separado.")
    cases = json.loads(source)
    if (sorted(c["id"] for c in cases) != [f"R{i:02}" for i in range(1, 19)]
            or len({c["texto"] for c in cases}) != 18
            or sorted(Counter(c["tipo"] for c in cases).values()) != [3] * 6):
        raise ValueError("Se requieren 18 casos únicos en seis grupos de tres.")
    for c in cases:
        if (c["especialidad"] not in SPECIALTIES + (None,)
                or c["urgencia"] not in LEVELS + (REVIEW,) or not c["fundamento"]):
            raise ValueError(f"Referencia inválida en {c['id']}")
    return cases


def evaluate(cases, predictor):
    for c in cases:
        p = predictor(c["id"], c["texto"])
        yield {**c, "destino": p["especialidad"], "prioridad": p["urgencia"],
               "motivo": p["explicacion"]}


def report(rows, name="baseline"):
    def matches(group):
        return sum(r["urgencia"] == r["prioridad"] for r in group)

    known = [r for r in rows if r["especialidad"] is not None]
    urgent = [r for r in rows if r["urgencia"] == "Urgente"]
    doubts = [r for r in rows if r["urgencia"] == REVIEW]
    defined = [r for r in rows if r["urgencia"] != REVIEW]
    missed = [r["id"] for r in urgent if r["prioridad"] == "Regular"]
    lines = [
        f"# Robustez del {name} · 18 casos sintéticos",
        "", "Evaluación complementaria. La revisión solo es acierto cuando se esperaba "
        "explícitamente. Se omiten destinos indeterminados del cálculo de especialidad.",
        "", f"- Prioridad o revisión esperada acertada en {matches(rows)}/{len(rows)}.",
        f"- Prioridades definidas acertadas en {matches(defined)}/{len(defined)}.",
        f"- Revisiones requeridas atendidas en {matches(doubts)}/{len(doubts)}.",
        f"- Urgentes identificadas en {matches(urgent)}/{len(urgent)}.",
        f"- Urgentes clasificadas como regulares — {len(missed)} ({', '.join(missed) or 'ninguna'}).",
        f"- Especialidades acertadas en {sum(r['destino']==r['especialidad'] for r in known)}/{len(known)}.",
        "", "| Grupo | Prioridad o revisión correcta | Revisiones propuestas |",
        "|---|---:|---:|"]
    for kind in dict.fromkeys(r["tipo"] for r in rows):
        group = [r for r in rows if r["tipo"] == kind]
        lines.append(f"| {kind} | {matches(group)}/{len(group)} | "
                     f"{sum(r['prioridad']==REVIEW for r in group)} |")
    lines += ["", "## Detalle por caso", "",
              f"| Caso | Prioridad esperada | Propuesta | Destino esperado | Propuesto | Explicación del {name} |",
              "|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['id']} | {r['urgencia']} | {r['prioridad']} | "
                     f"{r['especialidad'] or '—'} | {r['destino']} | {r['motivo']} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--hibrido", action="store_true")
    hybrid = parser.parse_args().hibrido
    if hybrid:
        from src.hybrid.decision import predict_hybrid
        rows = list(evaluate(load_cases(), predict_hybrid))
        result = report(rows, "híbrido")
        count = sum(r["motivo"].startswith("Respaldo. ") for r in rows)
        result += f"\nRespaldo en {count}/{len(rows)} casos.\n"
        target = ROOT / "Data/Output/hibrido/robustez.md"
    else:
        result = report(list(evaluate(load_cases(), predict)))
        target = ROOT / "reports/robustez.md"
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(result, encoding="utf-8")
    print(result)
