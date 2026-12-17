import csv
import unittest
from collections import Counter
from pathlib import Path

from src.preprocessing import anonymize, normalize


class PreprocessingTests(unittest.TestCase):
    def test_raw_privacy_templates(self):
        # Independiente de las expresiones regulares del componente.
        suffixes = {
            "Paciente ": "Paciente [NOMBRE], teléfono [TELEFONO].",
            "Contacto del paciente: ": "Contacto del paciente: [TELEFONO].",
            "RUT ": "RUT [RUT].",
            "Escribir a ": "Escribir a [EMAIL].",
        }
        counts = Counter()
        path = Path(__file__).resolve().parents[1] / "Data/Raw/derivaciones.csv"
        with path.open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), 120)
        for index, row in enumerate(rows, 1):
            original = row["texto"]
            prefix, _, tail = original.rstrip(".").rpartition(". ")
            expected = original
            for label, replacement in suffixes.items():
                if label == "Paciente " and ", teléfono " not in tail:
                    continue
                if tail.startswith(label):
                    counts[label] += 1
                    expected = prefix + ". " + replacement
                    break
            # Nunca imprimir la derivación en un informe de error.
            if anonymize(original) != expected:
                self.fail(f"Ocultamiento incorrecto en la fila de datos {index}")
        self.assertEqual(counts, dict(zip(suffixes, [2, 3, 2, 3])))

    def test_preserves_clinical_information(self):
        text = "Paciente con presión 170/100, sin fiebre; baja de 4 kg en 2 meses."
        self.assertEqual(anonymize(text), text)
        self.assertEqual(normalize("\n SIN  dolor\tni náuseas; NO. "), "sin dolor ni nauseas; no.")

    def test_empty_and_idempotent(self):
        self.assertEqual(anonymize(""), "")
        self.assertEqual(normalize("  \n"), "")
        protected = "Paciente [NOMBRE], [EMAIL], [RUT], [TELEFONO]."
        self.assertEqual(anonymize(protected), protected)
