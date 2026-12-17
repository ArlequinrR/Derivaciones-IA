import unittest

from src.evaluation.robustness import evaluate, load_cases, report
from src.evaluation.metrics import REVIEW


class RobustnessTests(unittest.TestCase):
    def test_blind_input(self):
        cases = load_cases()
        received = []

        def spy(key, text):
            received.append((key, text))
            return dict(especialidad="Otra", urgencia=REVIEW, explicacion="Duda")

        rows = list(evaluate(cases, spy))
        self.assertEqual(received, [(c["id"], c["texto"]) for c in cases])
        self.assertEqual(len(rows), 18)

    def test_review_and_missed_urgency(self):
        rows = [dict(id=key, tipo="x", especialidad=None, destino="Otra",
                     urgencia=ref, prioridad=prediction, motivo="Prueba")
                for key, ref, prediction in [("A", REVIEW, REVIEW),
                                             ("B", "Urgente", REVIEW),
                                             ("C", "Urgente", "Regular")]]
        summary = report(rows)
        self.assertIn("acertada en 1/3", summary)
        self.assertIn("definidas acertadas en 0/2", summary)
        self.assertIn("regulares — 1 (C)", summary)
