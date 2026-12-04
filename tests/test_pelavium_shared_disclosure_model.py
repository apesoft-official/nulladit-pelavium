"""Research-only idealized disclosure model; no real keys or users."""
from fractions import Fraction
from itertools import product
import unittest


def model(n, shared, a, b):
    """Three independent uniform latent variables, shared and component events."""
    assert n > 0 and all(0 <= x <= n for x in (shared, a, b))
    count_a = count_b = count_both = 0
    for c, x, y in product(range(n), repeat=3):
        first = c < shared or x < a
        second = c < shared or y < b
        count_a += first
        count_b += second
        count_both += first and second
    return tuple(Fraction(k, n**3) for k in (count_a, count_b, count_both))


class SharedDependency(unittest.TestCase):
    def test_closed_form(self):
        n = 8
        for c, a, b in product(range(n + 1), repeat=3):
            s, p, q = (Fraction(x, n) for x in (c, a, b))
            self.assertEqual(model(n, c, a, b), (s+(1-s)*p, s+(1-s)*q, s+(1-s)*p*q))

    def test_common_cause_floor(self):
        self.assertEqual(model(10, 1, 0, 0), (Fraction(1,10),)*3)
        self.assertEqual(model(10, 0, 1, 1)[2], Fraction(1,100))

    def test_joint_not_product_of_marginals(self):
        a, b, both = model(10, 1, 1, 1)
        self.assertEqual((a,b,both), (Fraction(19,100), Fraction(19,100), Fraction(109,1000)))
        self.assertGreater(both, a*b)


if __name__ == '__main__':
    unittest.main()
