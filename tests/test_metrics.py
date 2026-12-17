import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.evaluation.metrics import REVIEW, main, read, report, score


class MetricsTests(unittest.TestCase):
    def test_review_reduces_recall(self):
        pairs = [("A", "A"), ("A", REVIEW), ("B", "A")]
        matrix, f1 = score(pairs, ("A", "B"), abstain=True)
        self.assertEqual(matrix["A"][REVIEW], 1)
        self.assertEqual(f1, {"A": 0.5, "B": 0.0})

    def test_all_review(self):
        _, f1 = score([("A", REVIEW)], ("A",), abstain=True)
        self.assertEqual(f1["A"], 0)

    def test_missing_prediction(self):
        with self.assertRaises(ValueError):
            report({"x": ("Otra", "Regular")}, {})

    def test_invalid_class(self):
        with self.assertRaises(ValueError):
            score([("A", REVIEW)], ("A",))

    def test_predicted_only_included_absent_excluded(self):
        _, f1 = score([("A", "B")], ("A", "B", "C"))
        self.assertEqual(f1, {"A": 0.0, "B": 0.0})
        result = report({"a": ("Otra", "Regular")}, {"a": ("Otra", "Urgente")})
        self.assertIn("Sensibilidad de Urgente N/D", result)
        self.assertIn("Sensibilidad de Preferente N/D", result)
        self.assertIn("Falsas alarmas urgentes 1", result)

    def test_no_references(self):
        with self.assertRaises(ValueError):
            report({}, {})


class MetricsCliTests(unittest.TestCase):
    header = "derivacion_id,especialidad,urgencia\n"

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.labels = self.root / "ref.csv"
        self.predictions = self.root / "pred.csv"
        self.labels.write_text(self.header + "A,Otra,Regular\n", encoding="utf-8-sig")
        self.predictions.write_text(self.header + "B,Otra,Urgente\nA,Otra,Revisión humana\n",
                                    encoding="utf-8")
        self.args = ["--etiquetas", str(self.labels), "--predicciones", str(self.predictions)]

    def test_custom_subset_and_report(self):
        target = self.root / "informes" / "prueba.md"
        with redirect_stdout(StringIO()):
            main(self.args)
            main(self.args + ["--informe", str(target), "--hibrido"])
        result = (self.root / "evaluacion.md").read_text(encoding="utf-8")
        self.assertIn("# Evaluación de predicciones", result)
        self.assertIn("Se evaluaron 1 de 2", result)
        self.assertIn("Falsas alarmas urgentes 0", result)
        self.assertIn("Revisiones 1/1", result)
        self.assertIn("F1 macro 0.0000", result)
        self.assertIn("# Evaluación del híbrido", target.read_text(encoding="utf-8"))

    def test_default_paths(self):
        raw = self.root / "Data/Raw"
        raw.mkdir(parents=True)
        (raw / "etiquetas.csv").write_bytes(self.labels.read_bytes())
        for flags, folder, title in (([], "hibrido", "híbrido"),
                                     (["--hibrido"], "hibrido", "híbrido"),
                                     (["--baseline"], "", "baseline")):
            directory = self.root / "Data/Output" / folder
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "salida.csv").write_bytes(self.predictions.read_bytes())
            with patch("src.evaluation.metrics.ROOT", self.root), redirect_stdout(StringIO()):
                main(flags)
            self.assertIn(f"# Evaluación del {title}",
                          (directory / "evaluacion.md").read_text(encoding="utf-8"))

    def test_protect_both_inputs(self):
        for path in (self.labels, self.predictions):
            before = path.read_bytes()
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                main(self.args + ["--informe", str(path)])
            self.assertEqual(path.read_bytes(), before)

    def test_invalid_csv(self):
        for content in ("", self.header, "derivacion_id,urgencia\nA,Regular\n",
                        self.header.strip() + ",urgencia\nA,Otra,Regular,Regular\n",
                        self.header + "A,Otra,Regular\nA,Otra,Regular\n",
                        self.header + " ,Otra,Regular\n", self.header + "A,Otra\n",
                        self.header + "A,Otra,Regular,extra\n",
                        self.header + "A,Otra,Prioritaria\n",
                        self.header + "A,Otra,Regular\nB,Desconocida,Urgente\n"):
            self.predictions.write_text(content, encoding="utf-8")
            with self.subTest(content=content), self.assertRaises(ValueError):
                read(self.predictions)

    def test_review_is_not_reference_category(self):
        with self.assertRaises(ValueError):
            read(self.predictions, reference=True)
