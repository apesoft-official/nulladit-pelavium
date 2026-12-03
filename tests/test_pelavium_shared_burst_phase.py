"""RESEARCH ONLY — NOT DEPLOYED.
Synthetic four-source burst-phase dependence, not a production traffic model.
See NODSEL for release-specific deployed-source evidence:
https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
from collections import Counter
from itertools import permutations, product
from fractions import Fraction
import unittest


def peak_and_tail(phases):
    """Four slots, two cells per source, two service cells per slot."""
    assert len(phases) == 4 and all(0 <= p < 4 for p in phases)
    backlog = peak = 0
    for slot in range(4):
        backlog = max(0, backlog + 2 * phases.count(slot) - 2)
        peak = max(peak, backlog)
    return peak, backlog


def ensemble(mode):
    if mode == "independent":
        return list(product(range(4), repeat=4))
    if mode == "synchronous":
        return [(i,) * 4 for i in range(4)]
    if mode == "balanced":
        return list(permutations(range(4)))
    raise ValueError(mode)


class SharedBurstPhaseTests(unittest.TestCase):
    def test_equal_marginals_and_total_volume(self):
        for mode in ("independent", "synchronous", "balanced"):
            histories = ensemble(mode)
            for user in range(4):
                counts = Counter(h[user] for h in histories)
                self.assertEqual([Fraction(counts[i], len(histories)) for i in range(4)],
                                 [Fraction(1, 4)] * 4)
            for h in histories:
                self.assertEqual(sum(2 * h.count(i) for i in range(4)), 8)

    def test_exact_peak_distributions(self):
        expected = {"independent": {0: 24, 2: 162, 4: 66, 6: 4},
                    "synchronous": {6: 4}, "balanced": {0: 24}}
        for mode, distribution in expected.items():
            self.assertEqual(Counter(peak_and_tail(h)[0] for h in ensemble(mode)),
                             distribution)

    def test_capacity_two_overflow_probability(self):
        probabilities = {}
        for mode in ("independent", "synchronous", "balanced"):
            histories = ensemble(mode)
            probabilities[mode] = Fraction(sum(peak_and_tail(h)[0] > 2 for h in histories),
                                           len(histories))
        self.assertEqual(probabilities, {"independent": Fraction(35, 128),
                                         "synchronous": Fraction(1),
                                         "balanced": Fraction(0)})

    def test_fixed_tail_budget_sufficient(self):
        for h in ensemble("independent"):
            peak, tail = peak_and_tail(h)
            self.assertLessEqual(tail, peak)
            self.assertLessEqual(peak, 6)
            self.assertEqual(max(0, tail - 3 * 2), 0)


if __name__ == "__main__":
    unittest.main()
