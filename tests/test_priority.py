import unittest

from src.hybrid.decision import protect_priority
from src.hybrid.safety import assess


class PriorityTests(unittest.TestCase):
    def guarded(self, text):
        proposal = dict(urgencia="Regular", confianza="alta", explicacion=text)
        return protect_priority(proposal, text, from_model=True)["urgencia"]

    def test_regular_requires_support(self):
        self.assertEqual(self.guarded("Consulta por molestias."), "Revisión humana")
        self.assertEqual(self.guarded("Control preventivo de rutina."), "Regular")
        self.assertEqual(self.guarded("No está estable."), "Revisión humana")

    def test_change_overrides_routine(self):
        self.assertEqual(self.guarded("Control anual. Aumento de volumen."), "Revisión humana")
        self.assertEqual(self.guarded("Control anual. El dolor impide caminar."), "Preferente")
        self.assertEqual(self.guarded("Control anual. Niega limitación funcional."), "Regular")

    def test_alarm_variants(self):
        for text in ("Presión en el pecho y mareos.", "Síncope con pulso acelerado.",
                     "Exantema difuso febril con vesículas en labios.", "Fractura con exposición ósea."):
            with self.subTest(text=text):
                self.assertEqual(assess(text).action, "urgent")

    def test_negative_or_incomplete(self):
        self.assertEqual(assess("No hay síncope ni taquicardia.").action, "pass")
        self.assertEqual(assess("Síncope sin palpitaciones.").action, "review")
        self.assertNotEqual(assess("Síncope. El corazón no está acelerado.").action, "urgent")
