"""Research-only synthetic finite observation models; no production data or crypto."""
from collections import Counter
from itertools import product
from math import log2
import unittest


def mutual_information(rows):
    joint = Counter(rows)
    x_counts = Counter(x for x, _ in rows)
    y_counts = Counter(y for _, y in rows)
    n = len(rows)
    return sum(c / n * log2(c * n / (x_counts[x] * y_counts[y]))
               for (x, y), c in joint.items())


def observations(independent=False):
    # X = synthetic recovery class; R/S = independent uniform symbolic bits.
    # These model two observable metadata features, NOT secret-key encryption.
    return [(x, (r, x ^ (s if independent else r)))
            for x, r, s in product(range(2), repeat=3)]


class JointObservationModel(unittest.TestCase):
    def test_marginals_hide_class_but_joint_reveals_it(self):
        rows = observations()
        for index in range(2):
            self.assertAlmostEqual(mutual_information([(x, y[index]) for x, y in rows]), 0)
        self.assertAlmostEqual(mutual_information(rows), 1)

    def test_independent_masks_in_this_model(self):
        self.assertAlmostEqual(mutual_information(observations(independent=True)), 0)

    def test_reused_or_exposed_mask_defeats_isolation(self):
        rows = [(x, (r, x ^ s, s)) for x, r, s in product(range(2), repeat=3)]
        self.assertAlmostEqual(mutual_information(rows), 1)

    def test_public_recovery_status_can_reintroduce_leakage(self):
        rows = [(x, (y, x)) for x, y in observations(independent=True)]
        self.assertAlmostEqual(mutual_information(rows), 1)


if __name__ == '__main__':
    unittest.main()
