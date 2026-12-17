import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.gestora import generate
from src.pipeline import FIELDS


class ViewTests(unittest.TestCase):
    def test_stable_order_escape_and_unchanged_csv(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "turno.csv"
            levels = ["Regular", "Urgente", "Preferente", "Urgente", "Revisión humana"]
            with source.open("w", encoding="utf-8-sig", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(FIELDS)
                for i, level in enumerate(levels):
                    writer.writerow([f"ID-{i}", "Cardiología", level, "<script>malicioso()</script>", "media"])
            original = source.read_bytes()
            target = generate(source)
            self.assertEqual(target.name, "turno.gestora.html")
            self.assertEqual(source.read_bytes(), original)
            html = target.read_text(encoding="utf-8")
            self.assertIn("Cardiología", html)
            self.assertNotIn("<script>malicioso()", html)
            self.assertIn("Urgente <b>2</b>", html)
            positions = [html.index(f">ID-{i}<") for i in [1, 3, 4, 2, 0]]
            self.assertEqual(sorted(positions), positions)
