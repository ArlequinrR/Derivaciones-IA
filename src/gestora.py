"""Vista local de las propuestas. No consulta textos clínicos ni ejecuta el modelo."""

import csv
from collections import Counter
from html import escape
from pathlib import Path
from string import Template


PRIORITIES = ("Urgente", "Revisión humana", "Preferente", "Regular")


def generate(source: Path) -> Path:
    source = Path(source)
    target = source.with_suffix(".gestora.html")
    with source.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    # La ordenación estable conserva el orden de llegada al archivo en cada grupo.
    rows.sort(key=lambda row: PRIORITIES.index(row["urgencia"]))
    counts = Counter(row["urgencia"] for row in rows)
    tabs = "".join(
        f'<button type="button" class="p{i}" aria-pressed="false">{name} <b>{counts[name]}</b></button>'
        for i, name in enumerate(PRIORITIES)
    )
    options = "".join(f"<option>{escape(name)}</option>"
                      for name in sorted({row["especialidad"] for row in rows}))
    body = []
    for row in rows:
        level = PRIORITIES.index(row["urgencia"])
        cells = "".join(f"<td>{escape(row[key])}</td>" for key in
                        ("derivacion_id", "especialidad", "explicacion", "confianza"))
        body.append(f'<tr class="p{level}"><td><span>{PRIORITIES[level]}</span></td>{cells}</tr>')
    template = Template(Path(__file__).with_name("gestora.html").read_text(encoding="utf-8"))
    page = template.substitute(total=len(rows), tabs=tabs, options=options, rows="\n".join(body))
    target.write_text(page, encoding="utf-8")
    return target


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    print(generate(parser.parse_args().csv))
