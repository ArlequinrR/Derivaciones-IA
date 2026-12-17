"""Casos sintéticos independientes para las reglas de la guía del ejercicio."""

import unittest

from src.hybrid.safety import assess


class SafetyTests(unittest.TestCase):
    def check_action(self, text, action):
        result = assess(text)
        self.assertEqual(result.action, action)
        self.assertIsInstance(result.signals, tuple)
        if action == "urgent":
            self.assertTrue(result.signals)
        if action != "pass":
            self.assertIsInstance(result.reason, str)
            self.assertTrue(1 <= len(result.reason.split()) <= 25)
        return result

    def test_seven_distinct_alarm_families(self):
        cases = (
            "En reposo aparece dolor de pecho opresivo con náuseas.",
            "Consulta por desmayo con palpitaciones al levantarse.",
            "Sangrado digestivo desde anoche, sin dolor abdominal.",
            "Pérdida de fuerza en las piernas con incontinencia urinaria de inicio reciente.",
            "Presenta fractura expuesta de clavícula tras una caída.",
            "Refiere ideas de suicidio con plan definido.",
            "Erupción extensa con fiebre y ampollas en la mucosa oral.",
        )
        families = set()
        for text in cases:
            with self.subTest(text=text):
                result = self.check_action(text, "urgent")
                families.update(result.signals)
        self.assertGreaterEqual(len(families), 7)

    def test_negated_alarms(self):
        for text in (
            "Control estable. Niega dolor de pecho opresivo y náuseas.",
            "Seguimiento habitual sin sangrado digestivo.",
            "Evolución favorable. No presenta fractura expuesta.",
            "Control de ánimo estable. Niega ideas de suicidio.",
        ):
            with self.subTest(text=text):
                self.check_action(text, "pass")

    def test_negation_does_not_cancel_separate_alarm(self):
        self.check_action(
            "Sin fiebre ni tos. Presenta vómitos con sangre desde el almuerzo.",
            "urgent",
        )

    def test_contradiction_requires_review(self):
        self.check_action(
            "Se confirma sangrado digestivo actual. En la misma consulta se niega sangrado digestivo actual.",
            "review",
        )

    def test_empty_text_requires_review(self):
        for text in ("", "  \n\t "):
            with self.subTest(text=text):
                self.check_action(text, "review")

    def test_incomplete_alarms_require_review(self):
        for text in (
            "Dolor de pecho opresivo. Faltan antecedentes de síntomas asociados.",
            "Ideas de suicidio. No se documenta si existe un plan.",
            "Pérdida de fuerza en ambas piernas. Evaluación de esfínteres pendiente.",
        ):
            with self.subTest(text=text):
                self.check_action(text, "review")

    def test_clear_nonurgent_cases_pass_to_classifier(self):
        for text in (
            "Lunar del brazo que cambia de forma en pocas semanas.",
            "Se solicita tamizaje preventivo de rutina.",
        ):
            with self.subTest(text=text):
                self.check_action(text, "pass")
