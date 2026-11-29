"""Research only: finite-sample leakage gates, not anonymity certification.

Model: independent, identically distributed synthetic trials, fixed event or
classifier chosen before sampling. No real traffic or identifying data.
A zero-event upper bound applies to the event, not all possible attacks.
A classifier lower bound witnesses leakage; poor accuracy cannot upper-bound
an optimal adversary. Select thresholds before collecting holdout samples.
References: Hoeffding (1963), doi:10.1080/01621459.1963.10500830;
Clopper and Pearson (1934), doi:10.1093/biomet/26.4.404.
"""
import math
import unittest


def zero_event_upper(n, alpha=0.05):
    if type(n) is not int or n < 1 or not 0 < alpha < 1:
        raise ValueError('invalid sample size or error probability')
    return -math.expm1(math.log(alpha) / n)


def classifier_lower(correct, n, alpha=0.05):
    if (type(n) is not int or type(correct) is not int or n < 1
            or not 0 <= correct <= n or not 0 < alpha < 1):
        raise ValueError('invalid count or error probability')
    return max(0.0, correct / n - math.sqrt(math.log(1 / alpha) / (2 * n)))


class FiniteLeakageEvidence(unittest.TestCase):
    def test_zero_observations_do_not_prove_zero_risk(self):
        self.assertAlmostEqual(zero_event_upper(100), 0.0295130496)
        self.assertGreater(zero_event_upper(100), 0)

    def test_rare_leakage_can_be_missed(self):
        self.assertGreater((1 - 0.001) ** 100, 0.9)
        self.assertGreater(zero_event_upper(2994), 0.001)
        self.assertLessEqual(zero_event_upper(2995), 0.001)

    def test_multiple_predeclared_checks_require_budget(self):
        self.assertGreater(zero_event_upper(1000, 0.05 / 10),
                           zero_event_upper(1000, 0.05))

    def test_classifier_can_witness_leakage(self):
        self.assertGreater(classifier_lower(6000, 10000), 0.58)
        self.assertLess(classifier_lower(5000, 10000), 0.5)

    def test_correlated_trials_cannot_be_counted_as_independent(self):
        # One Bernoulli draw replicated 100 times: only one trial's evidence.
        self.assertAlmostEqual(zero_event_upper(1), 0.95)
        self.assertLess(zero_event_upper(100), 0.03)

    def test_invalid_arguments(self):
        for n in (0, -1, 1.5, True):
            with self.assertRaises(ValueError):
                zero_event_upper(n)
        with self.assertRaises(ValueError):
            classifier_lower(11, 10)
        with self.assertRaises(ValueError):
            zero_event_upper(1, 0)


if __name__ == '__main__':
    unittest.main()
