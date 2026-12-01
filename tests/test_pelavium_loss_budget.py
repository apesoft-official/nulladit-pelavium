"""RESEARCH ONLY: finite synthetic retry/loss model; no network or keys."""
from fractions import Fraction
from itertools import product
import unittest


def deliver(work, outcomes, padded):
    """Public slot success bits; at most one genuine delivery per successful slot."""
    remaining = work
    trace = []
    for success in outcomes:
        if not padded and not remaining:
            break
        trace.append(1)
        remaining -= int(bool(remaining) and success)
    return tuple(trace), remaining


def failure_probability(work, slots):
    outcomes = list(product((0, 1), repeat=slots))
    return Fraction(sum(deliver(work, seq, True)[1] > 0 for seq in outcomes), len(outcomes))


class LossBudgetTests(unittest.TestCase):
    def test_fixed_slots_equal_for_every_loss_pattern(self):
        for seq in product((0, 1), repeat=6):
            self.assertEqual(deliver(1, seq, True)[0], deliver(3, seq, True)[0])

    def test_delivery_failure_differs_despite_equal_trace(self):
        self.assertEqual(failure_probability(1, 6), Fraction(1, 64))
        self.assertEqual(failure_probability(3, 6), Fraction(22, 64))

    def test_public_failure_indicator_reveals_information(self):
        # Equal priors; guess burst on failure and quiet otherwise.
        self.assertEqual((1-failure_probability(1, 6)+failure_probability(3, 6))/2, Fraction(85, 128))

    def test_adaptive_retry_termination_discloses_work(self):
        self.assertEqual(len(deliver(1, (1,)*6, False)[0]), 1)
        self.assertEqual(len(deliver(3, (1,)*6, False)[0]), 3)

    def test_correlated_outage_breaks_independent_loss_budget(self):
        # All slots fail or succeed together, with the same per-slot marginal.
        traces = [(0,)*6, (1,)*6]
        for work in (1, 3):
            self.assertEqual(Fraction(sum(deliver(work, seq, True)[1]>0 for seq in traces), 2), Fraction(1,2))


if __name__ == '__main__':
    unittest.main()
