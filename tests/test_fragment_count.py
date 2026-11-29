"""RESEARCH ONLY — NOT DEPLOYED. Synthetic record-count leakage model.
An observer sees only count, assumes a uniform binary class prior and knows
synthetic size distributions. Not a packet capture, cryptographic primitive,
or anonymity guarantee. Ignores timing, headers, retransmission, active attacks.
No production data. Source motivation: https://arxiv.org/abs/2610.13026
Candidate: equal-size buckets before transport framing; include cover and real
envelopes in the same policy. Applies also to evidence submission metadata.
Requires independent review and comparison against standard AEAD, unchanged.
"""
from collections import Counter
from fractions import Fraction
import unittest


def record_count(size, capacity, overhead=0):
    if type(size) is not int or type(capacity) is not int or type(overhead) is not int or size < 1 or capacity < 1 or overhead < 0:
        raise ValueError('positive integer sizes and nonnegative overhead required')
    return (size + overhead + capacity - 1) // capacity


def accuracy(a, b):
    if not a or not b:
        raise ValueError('nonempty conditional distributions required')
    x, y = Counter(a), Counter(b)
    return sum(max(Fraction(x[k], len(a)), Fraction(y[k], len(b))) for k in x.keys() | y.keys()) / 2


def pad_bucket(size, bucket):
    if size < 1 or bucket < 1:
        raise ValueError('invalid bucket')
    return ((size + bucket - 1) // bucket) * bucket


class FragmentCountTests(unittest.TestCase):
    def test_boundary(self):
        self.assertEqual([record_count(n, 100) for n in (99, 100, 101)], [1, 1, 2])

    def test_disjoint_classes(self):
        self.assertEqual(accuracy([1, 1], [2, 2]), 1)

    def test_partial_overlap(self):
        self.assertEqual(accuracy([1, 1, 2, 2], [2, 2, 3, 3]), Fraction(3, 4))

    def test_fixed_bucket_hides_count_only(self):
        a, b = [90, 95, 99], [101, 110, 119]
        self.assertEqual(accuracy([record_count(n, 100) for n in a], [record_count(n, 100) for n in b]), 1)
        self.assertEqual(accuracy([record_count(pad_bucket(n, 200), 100) for n in a], [record_count(pad_bucket(n, 200), 100) for n in b]), Fraction(1, 2))
        self.assertEqual(sum(pad_bucket(n, 200)-n for n in a+b), 586)

    def test_transport_overhead_shifts_boundary(self):
        self.assertEqual(record_count(100, 100, 1), 2)
        self.assertEqual(record_count(99, 100, 1), 1)

    def test_invalid(self):
        for args in [(0, 100), (10, 0), (10, 100, -1), (True, 100)]:
            with self.assertRaises(ValueError):
                record_count(*args)
        with self.assertRaises(ValueError):
            accuracy([], [1])


if __name__ == '__main__':
    unittest.main()
