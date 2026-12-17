import unittest
from unittest.mock import patch

import test_acceptance
from src.hybrid.decision import predict_guarded


class GuardedAcceptanceTests(test_acceptance.AcceptanceTests):
    predictor = staticmethod(predict_guarded)


class IntegrationTests(unittest.TestCase):
    def test_alert_overrides_regular(self):
        regular = dict(especialidad="Otra", urgencia="Regular", confianza="alta", explicacion="Control")
        with patch("src.hybrid.decision.classify", return_value=regular):
            result = predict_guarded("test", "Control. Presenta fractura expuesta.")
        self.assertEqual(result["urgencia"], "Urgente")
        self.assertIn("revisión", result["explicacion"].lower())

    def test_review_overrides_regular(self):
        self.assertEqual(predict_guarded("test", "Control anual. Ideas de suicidio.")["urgencia"],
                         "Revisión humana")

    def test_protected_input(self):
        from src.hybrid.safety import assess
        with patch("src.hybrid.decision.assess", wraps=assess) as spy:
            predict_guarded("test", "Contacto paciente@ejemplo.invalid")
        spy.assert_called_once_with("Contacto [EMAIL]")
