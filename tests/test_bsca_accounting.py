import unittest
from random import Random
from experiments.bsca_accounting import (
    Counts,
    TRANSIT_DIRECTIONS,
    prior_accuracy,
    synthetic_amount_observation,
)


class ControlledRng:
    def __init__(self, bit, amount=17):
        self.bit = bit
        self.amount = amount

    def getrandbits(self, width):
        if width != 1:
            raise AssertionError("expected one fair decision bit")
        return self.bit

    def randint(self, minimum, maximum):
        if not minimum <= self.amount <= maximum:
            raise AssertionError("controlled amount is outside domain")
        return self.amount


class AccountingTests(unittest.TestCase):
    def test_cost(self):
        c = Counts(2, 3, 4, 5, 100, 20)
        self.assertEqual(c.total_bytes(), 680)
        self.assertEqual(c.baseline_bytes(), 280)
        self.assertEqual(c.overhead_bytes(), 400)

    def test_prior(self):
        self.assertEqual(prior_accuracy(1, 9), .9)
        self.assertEqual(prior_accuracy(5, 5), .5)
        self.assertIsNone(prior_accuracy(0, 0))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Counts(-1, 0, 0, 0, 1, 1)


    def test_randomization_applies_to_both_directions(self):
        for direction in TRANSIT_DIRECTIONS:
            with self.subTest(direction=direction):
                fixed = synthetic_amount_observation(10, direction, ControlledRng(0))
                randomized = synthetic_amount_observation(10, direction, ControlledRng(1))
                self.assertEqual(fixed.direction, direction)
                self.assertFalse(fixed.amount_randomized)
                self.assertEqual(fixed.observed_amount, 10)
                self.assertTrue(randomized.amount_randomized)
                self.assertEqual(randomized.observed_amount, 17)

    def test_randomization_frequency_is_half_for_each_direction(self):
        for index, direction in enumerate(TRANSIT_DIRECTIONS):
            with self.subTest(direction=direction):
                rng = Random(20261130 + index)
                randomized = sum(
                    synthetic_amount_observation(10, direction, rng).amount_randomized
                    for _ in range(10_000)
                )
                # A deterministic seeded simulation checks the fair-coin rate
                # within a reproducible tolerance; it is not a privacy proof.
                self.assertGreaterEqual(randomized, 4_800)
                self.assertLessEqual(randomized, 5_200)

    def test_invalid_synthetic_amount_input(self):
        with self.assertRaises(ValueError):
            synthetic_amount_observation(1, "unknown", ControlledRng(0))
        with self.assertRaises(ValueError):
            synthetic_amount_observation(300, "outgoing_submission", ControlledRng(0))

if __name__ == "__main__":
    unittest.main()
