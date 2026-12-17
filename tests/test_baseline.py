import unittest

from src.baseline import classify


class BaselineTests(unittest.TestCase):
    def test_alarm_precedes_routine(self):
        result = classify("Control anual. FRACTURA EXPUESTA de tibia.")
        self.assertEqual(result["especialidad"], "Traumatología")
        self.assertEqual(result["urgencia"], "Urgente")
        self.assertIn("fractura expuesta", result["explicacion"])

    def test_negated_alarm(self):
        result = classify("Sin dolor de pecho ni falta de aire. Control de rutina.")
        self.assertIn("«sin dolor de pecho»", result["explicacion"])
        self.assertEqual(result["urgencia"], "Regular")
        self.assertEqual(classify("Reflujo estable, sin sangrado digestivo.")["urgencia"], "Regular")
        self.assertEqual(classify("Sin desmayo, palpitaciones frecuentes.")["urgencia"], "Preferente")

    def test_review(self):
        for text in ("", "Sin detalles", "Dolor lumbar", "Acné leve y reflujo"):
            with self.subTest(text=text):
                result = classify(text)
                self.assertEqual(result["urgencia"], "Revisión humana")
                self.assertEqual(result["confianza"], "baja")
                self.assertLessEqual(len(result["explicacion"].split()), 30)

    def test_word_boundaries(self):
        self.assertEqual(classify("Calendario lunarizado estable.")["especialidad"], "Otra")
