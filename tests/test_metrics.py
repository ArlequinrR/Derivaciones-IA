import unittest

from src.evaluation.metrics import REVIEW, report, score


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
