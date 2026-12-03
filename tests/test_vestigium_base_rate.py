"""RESEARCH ONLY: synthetic base-rate checks; no user observations."""
from fractions import Fraction as F
import unittest


def positive_predictive_value(prevalence, sensitivity, false_positive_rate):
    p, s, f = map(F, (prevalence, sensitivity, false_positive_rate))
    if any(x < 0 or x > 1 for x in (p, s, f)):
        raise ValueError("probability out of range")
    denominator = p * s + (1 - p) * f
    if denominator == 0:
        raise ValueError("no positive observations possible")
    return p * s / denominator


class EvidenceBaseRateTests(unittest.TestCase):
    def test_rare_event_example(self):
        self.assertEqual(positive_predictive_value(F(1, 1000), F(99, 100), F(1, 100)), F(11, 122))

    def test_exact_count_oracle(self):
        for positives in range(1, 20):
            for hits in range(positives + 1):
                for false_hits in range(1, 21):
                    negatives = 100 - positives
                    actual = positive_predictive_value(
                        F(positives, 100), F(hits, positives), F(false_hits, negatives))
                    self.assertEqual(actual, F(hits, hits + false_hits))

    def test_perfect_specificity(self):
        self.assertEqual(positive_predictive_value(F(1, 1000), F(1, 2), 0), 1)

    def test_base_rate_matters(self):
        self.assertLess(positive_predictive_value(F(1, 1000), F(99, 100), F(1, 100)),
                        positive_predictive_value(F(1, 10), F(99, 100), F(1, 100)))

    def test_undefined_and_invalid_inputs(self):
        for args in [(0, 1, 0), (1, 0, 1), (-1, 1, 1), (1, 2, 0)]:
            with self.assertRaises(ValueError):
                positive_predictive_value(*args)


if __name__ == "__main__":
    unittest.main()
