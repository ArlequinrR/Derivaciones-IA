import csv
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from src.pipeline import FIELDS, run


class BatchTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "nuevas.csv"
        self.output = Path(tmp.name) / "informes" / "lote.csv"

    def batch(self, body, **options):
        self.source.write_text("derivacion_id,texto\n" + body, encoding="utf-8-sig")
        with redirect_stdout(io.StringIO()):
            run(source=self.source, output=self.output, **options)
        with self.output.open(encoding="utf-8", newline="") as saved:
            rows = csv.DictReader(saved)
            self.assertEqual(tuple(rows.fieldnames), FIELDS)
            return list(rows)

    def test_large_batch_and_no_model_for_alerts(self):
        model = Mock()
        rows = self.batch("".join(f"X-{i},Fractura expuesta.\n" for i in range(5000)), provider=model)
        model.assert_not_called()
        self.assertEqual(len(rows), 5000)
        self.assertTrue(self.output.with_suffix(".gestora.html").exists())
        self.assertEqual(rows[-1]["derivacion_id"], "X-4999")
        self.assertTrue(all(r["urgencia"] == "Urgente" for r in rows))

    def test_custom_provider_sees_only_protected_text(self):
        model = Mock(return_value=dict(especialidad="Otra", urgencia="Regular",
                                      confianza="media", explicacion="Control preventivo"))
        row, = self.batch("X,Control preventivo. correo@example.invalid\n", provider=model)
        model.assert_called_once_with("Control preventivo. [EMAIL]")
        self.assertEqual(row["urgencia"], "Regular")
        self.assertNotIn("@", str(row))

    def test_invalid_or_unavailable_provider(self):
        for model in (Mock(return_value={}), Mock(side_effect=TimeoutError())):
            row, = self.batch("X,Consulta inespecífica\n", provider=model)
            self.assertTrue(row["explicacion"].startswith("Respaldo. "))
            self.assertEqual(row["urgencia"], "Revisión humana")

    def test_failure_preserves_previous_output(self):
        self.batch("X,Control\n", mode="baseline")
        original = self.output.read_bytes()
        for body in ("", "X,Control\nX,Control\n", "X,Texto,suelto\n", "a@example.invalid,Control\n"):
            with self.assertRaises(ValueError):
                self.batch(body, mode="baseline")
            self.assertEqual(self.output.read_bytes(), original)
        with self.assertRaises(ValueError):
            run(source=self.source, output=self.source)
