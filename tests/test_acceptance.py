"""Verificación independiente sobre los registros sintéticos del desafío."""

import csv
import re
import unicodedata
import unittest
from pathlib import Path

from src.pipeline import predict
from src.preprocessing import anonymize


RAW = Path(__file__).resolve().parents[1] / "Data" / "Raw"
FIELDS = {"derivacion_id", "especialidad", "urgencia", "explicacion", "confianza"}
SPECIALTIES = {
    "Cardiología", "Traumatología", "Dermatología",
    "Gastroenterología", "Salud mental", "Otra",
}
URGENCIES = {"Urgente", "Preferente", "Regular", "Revisión humana"}


def read_rows(filename):
    with (RAW / filename).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def fold(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.casefold())
                   if not unicodedata.combining(c))


def valid_confidence(value):
    if type(value) in (int, float):
        return 0 <= value <= 1
    return value in ("alta", "media", "baja")


class AcceptanceTests(unittest.TestCase):
    predictor = staticmethod(predict)
    @classmethod
    def setUpClass(cls):
        cls.rows = read_rows("derivaciones.csv")
        cls.results = {
            row["derivacion_id"]: cls.predictor(row["derivacion_id"], row["texto"])
            for row in cls.rows
        }

    def test_output_contract(self):
        self.assertEqual(len(self.rows), 120)
        self.assertEqual(len(self.results), 120)
        for row in self.rows:
            key = row["derivacion_id"]
            result = self.results[key]
            with self.subTest(derivacion=key):
                self.assertTrue(set(result) == FIELDS)
                self.assertTrue(result["derivacion_id"] == key)
                self.assertTrue(result["especialidad"] in SPECIALTIES)
                self.assertTrue(result["urgencia"] in URGENCIES)
                self.assertTrue(valid_confidence(result["confianza"]))
                reason = result["explicacion"]
                self.assertTrue(isinstance(reason, str) and 1 <= len(reason.split()) <= 30)
                # Coincidencia léxica mínima. La pertinencia requiere revisión.
                tokens = set(re.findall(r"\w{4,}", fold(reason)))
                self.assertTrue(bool(tokens.intersection(re.findall(r"\w+", fold(row["texto"])))))

    def test_privacy(self):
        # Extraer los valores desde las plantillas originales sin compartir
        # patrones con el anonimizador ni registrar los valores en fallos.
        originals = [row["texto"] for row in self.rows]
        self.assertEqual(sum(bool(re.search(r"\+56|@|RUT ", s)) for s in originals), 10)
        raw = "\n".join(originals)
        phones = re.findall(r"\+56 (9 \d{4} \d{4})", raw)
        ids = re.findall(r"RUT ([\d.]+)-[\dkK]", raw)
        emails = re.findall(r"(\S+)@", raw)
        names = re.findall(r"Paciente ([^,\n]+), teléfono", raw)
        self.assertEqual(tuple(map(len, (phones, ids, emails, names))), (5, 2, 3, 2))
        for row in self.rows:
            key = row["derivacion_id"]
            surfaces = {
                "preprocesamiento": anonymize(row["texto"]),
                "salida": " ".join(map(str, self.results[key].values())),
            }
            for stage, text in surfaces.items():
                with self.subTest(derivacion=key, etapa=stage):
                    digits = re.sub(r"\D", "", text)
                    self.assertFalse(any(re.sub(r"\D", "", n) in digits for n in phones + ids))
                    self.assertFalse("@" in text or any(fold(e) in fold(text) for e in emails))
                    words = set(re.findall(r"\w+", fold(text)))
                    self.assertFalse(any(fold(w) in words for name in names for w in name.split()))

    def test_no_urgent_classified_as_regular(self):
        labels = read_rows("etiquetas.csv")
        self.assertEqual(len(labels), 40)
        urgent = {r["derivacion_id"] for r in labels if r["urgencia"] == "Urgente"}
        self.assertEqual(len(urgent), 8)
        for key in urgent:
            with self.subTest(derivacion=key):
                self.assertTrue(self.results[key]["urgencia"] != "Regular")


if __name__ == "__main__":
    # Verifica el CSV real después de una ejecución, sin invocar otra vez al LLM.
    path = RAW.parent / "Output" / "hibrido" / "salida.csv"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["derivacion_id", "especialidad", "urgencia", "explicacion", "confianza"]:
            raise ValueError("Encabezado inválido.")
        saved = list(reader)
    indexed = {row["derivacion_id"]: row for row in saved}
    if len(saved) != 120 or len(indexed) != 120:
        raise ValueError("Se requieren 120 derivaciones únicas.")
    AcceptanceTests.predictor = staticmethod(lambda key, _: indexed[key])
    unittest.main()
