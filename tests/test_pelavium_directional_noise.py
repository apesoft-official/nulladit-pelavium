"""RESEARCH ONLY: exact synthetic count-observation model, no network or keys."""
from collections import Counter
from fractions import Fraction
from itertools import product
import unittest


def observed(world, bound, shared=False, windows=1):
    """Equal-weight dummy counts 0..bound per direction and window."""
    if bound < 0 or windows < 1:
        raise ValueError('invalid model parameters')
    choices = [(n, n) for n in range(bound + 1)] if shared else list(product(range(bound + 1), repeat=2))
    return Counter(tuple((world[0] + a, world[1] + b) for a, b in seq)
                   for seq in product(choices, repeat=windows))


def distance(left, right):
    n, m = sum(left.values()), sum(right.values())
    return sum(abs(Fraction(left[k], n) - Fraction(right[k], m))
               for k in left.keys() | right.keys()) / 2


class DirectionalNoiseTests(unittest.TestCase):
    a, b = (1, 0), (0, 1)

    def test_shared_cover_does_not_hide_direction(self):
        for bound in range(8):
            self.assertEqual(distance(observed(self.a, bound, True), observed(self.b, bound, True)), 1)

    def test_independent_cover_exact_overlap(self):
        for bound in range(8):
            self.assertEqual(distance(observed(self.a, bound), observed(self.b, bound)),
                             1 - Fraction(bound, bound + 1) ** 2)

    def test_finite_cover_has_distinguishable_boundary(self):
        for bound in range(1, 8):
            self.assertIn(((bound + 1, 0),), observed(self.a, bound))
            self.assertNotIn(((bound + 1, 0),), observed(self.b, bound))

    def test_repeated_windows_increase_distinguishability(self):
        for windows in range(1, 5):
            self.assertEqual(distance(observed(self.a, 2, windows=windows), observed(self.b, 2, windows=windows)),
                             1 - Fraction(2, 3) ** (2 * windows))

    def test_ideal_fixed_public_counts_hide_this_observable(self):
        # An ideal schedule has one slot per direction regardless of the world.
        self.assertEqual(distance(Counter({((1, 1),): 1}), Counter({((1, 1),): 1})), 0)


if __name__ == '__main__':
    unittest.main()
