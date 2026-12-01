"""Research-only finite classical entropy model, not a random generator or combiner."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import unittest


def guessing_probability(rows):
    """Uniform rows of (hidden value, observed value); classical side information."""
    groups = defaultdict(Counter)
    for hidden, observed in rows:
        groups[observed][hidden] += 1
    return Fraction(sum(max(group.values()) for group in groups.values()), len(rows))


class EntropyDependenceTests(unittest.TestCase):
    def test_independent_sources(self):
        rows = list(product(range(16), repeat=2))
        self.assertEqual(guessing_probability([(pair, None) for pair in rows]), Fraction(1, 256))
        self.assertEqual(guessing_probability([(pair, pair[0]) for pair in rows]), Fraction(1, 16))

    def test_common_source_uniform_marginals(self):
        rows = [(x, x ^ 7) for x in range(16)]
        for i in (0, 1):
            self.assertEqual(guessing_probability([(pair[i], None) for pair in rows]), Fraction(1, 16))
        self.assertEqual(guessing_probability([(pair, None) for pair in rows]), Fraction(1, 16))
        self.assertEqual(guessing_probability([(pair, pair[0]) for pair in rows]), Fraction(1))

    def test_deterministic_processing_cannot_add_entropy(self):
        for rows in (list(product(range(16), repeat=2)), [(x, x ^ 7) for x in range(16)]):
            for observe in (lambda pair: None, lambda pair: pair[0]):
                before = guessing_probability([(pair, observe(pair)) for pair in rows])
                for transform in (lambda pair: pair[0] ^ pair[1], lambda pair: (pair[0], pair[1], 'domain-a'), lambda pair: 0):
                    after = guessing_probability([(transform(pair), observe(pair)) for pair in rows])
                    self.assertGreaterEqual(after, before)

    def test_independent_source_but_shared_observation(self):
        rows = list(product(range(16), repeat=2))
        self.assertEqual(guessing_probability([(pair, pair[0] ^ pair[1]) for pair in rows]), Fraction(1, 16))
        self.assertEqual(guessing_probability([(pair, (pair[0], pair[0] ^ pair[1])) for pair in rows]), Fraction(1))


if __name__ == '__main__':
    unittest.main()
