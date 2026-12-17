import unittest
from unittest.mock import patch

from src.hybrid.decision import predict_hybrid
from src.hybrid.llm import ModelError


class HybridTests(unittest.TestCase):
    @patch("src.hybrid.decision.propose")
    def test_privacy_and_safety(self, model):
        model.return_value = dict(especialidad="Traumatología", urgencia="Regular",
                                  explicacion="Control", confianza="alta")
        result = predict_hybrid("X", "Control. Fractura expuesta. Contacto: p@example.invalid")
        model.assert_not_called()
        self.assertEqual(result["urgencia"], "Urgente")
        self.assertNotIn("@", result["explicacion"])
        predict_hybrid("X", "Control. Contacto: p@example.invalid")
        model.assert_called_once_with("Control. Contacto: [EMAIL]")

    @patch("src.hybrid.decision.propose")
    def test_clear_priority_bypasses_model(self, model):
        result = predict_hybrid("X", "Dolor persistente de rodilla.")
        model.assert_not_called()
        self.assertEqual(result["urgencia"], "Preferente")

    @patch("src.hybrid.decision.propose", side_effect=ModelError())
    def test_fallback(self, model):
        result = predict_hybrid("X", "Dolor de rodilla.")
        self.assertEqual(result["urgencia"], "Revisión humana")
        self.assertTrue(result["explicacion"].startswith("Respaldo. "))
        self.assertLessEqual(len(result["explicacion"].split()), 30)

    @patch("src.hybrid.decision.propose")
    def test_abstention(self, model):
        self.assertEqual(predict_hybrid("X", "")["urgencia"], "Revisión humana")
        model.assert_not_called()
        model.return_value = dict(especialidad="Otra", urgencia="Regular",
                                  explicacion="Control", confianza="baja")
        self.assertEqual(predict_hybrid("X", "Control")["urgencia"], "Revisión humana")

    @patch("src.hybrid.decision.propose")
    def test_positive_model_alarm_without_rule_confirmation(self, model):
        model.return_value = dict(especialidad="Otra", urgencia="Urgente",
                                  explicacion="Deterioro agudo", confianza="alta")
        result = predict_hybrid("X", "Deterioro agudo")
        self.assertEqual(result["urgencia"], "Revisión humana")
