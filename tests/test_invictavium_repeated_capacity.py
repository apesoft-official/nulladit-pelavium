"""Research only: repeated observations of the prior bounded capacity model."""
import unittest
from itertools import product
from test_invictavium_joint_observation import mutual_information


def repeated_model(n, capacity=2, reused_background=False):
    return [
        (x, tuple(1 + x + b > capacity for b in
                  ((bs[0],) * n if reused_background else bs)))
        for x in range(2)
        for bs in product(range(2), repeat=1 if reused_background else n)
    ]


class RepeatedCapacityTests(unittest.TestCase):
    def test_single_slot_matches_prior_model(self):
        self.assertAlmostEqual(mutual_information(repeated_model(1)),
                               0.31127812445913283)

    def test_independent_background_accumulates_leakage(self):
        values = [mutual_information(repeated_model(n)) for n in (1, 2, 4, 8)]
        self.assertTrue(all(a < b for a, b in zip(values, values[1:])))
        self.assertAlmostEqual(values[-1], 0.9815517399554167)

    def test_repeated_background_does_not_add_information_in_this_model(self):
        self.assertAlmostEqual(mutual_information(repeated_model(8, reused_background=True)),
                               mutual_information(repeated_model(1)))

    def test_sufficient_bounded_capacity_hides_overflow(self):
        self.assertAlmostEqual(mutual_information(repeated_model(8, capacity=3)), 0)
