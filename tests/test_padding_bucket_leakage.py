"""RESEARCH ONLY — NOT DEPLOYED. Synthetic metadata model, no live traffic.

A passive observer sees padded lengths, not ciphertext contents. With equal
class priors and four equiprobable records, report I(class; observation) and
mean added bytes. A deterministic coarsening cannot increase leakage in this
model, but constant lengths do not hide timing or other observations.
No cryptographic security claim or production change is implied.
References: https://arxiv.org/abs/2110.11188 and https://arxiv.org/abs/2602.14055
"""
from collections import Counter
from math import log2
import unittest

ROWS = ((0, 80), (0, 96), (1, 112), (1, 160))


def pad(length, buckets):
    if type(length) is not int or length <= 0 or not buckets or any(
        type(b) is not int or b <= 0 for b in buckets
    ) or tuple(sorted(set(buckets))) != tuple(buckets):
        raise ValueError('invalid length or buckets')
    for b in buckets:
        if length <= b:
            return b
    raise ValueError('oversize; observable rejection needs separate analysis')


def leakage(pairs):
    n = len(pairs)
    if not n:
        raise ValueError('empty fixture')
    joint = Counter(pairs)
    classes = Counter(s for s, _ in pairs)
    obs = Counter(y for _, y in pairs)
    return sum(c / n * log2(c * n / (classes[s] * obs[y]))
               for (s, y), c in joint.items())


def evaluate(buckets):
    pairs = [(s, pad(length, buckets)) for s, length in ROWS]
    return leakage(pairs), sum(y - length for (_, y), (_, length)
                               in zip(pairs, ROWS)) / len(ROWS)


class PaddingBucketLeakage(unittest.TestCase):
    def test_unpadded(self):
        self.assertAlmostEqual(leakage(ROWS), 1.0)

    def test_two_buckets(self):
        bits, overhead = evaluate((128, 256))
        self.assertAlmostEqual(bits, 0.3112781244591328)
        self.assertEqual(overhead, 48)

    def test_constant_bucket(self):
        self.assertEqual(evaluate((256,)), (0.0, 144.0))

    def test_other_observable(self):
        self.assertEqual(leakage([(s, (pad(n, (256,)), s))
                                  for s, n in ROWS]), 1.0)

    def test_invalid_and_overflow(self):
        for length, buckets in [(0, (128,)), (129, (128,)),
                                (1, (256, 128)), (1, (128, 128)),
                                (True, (128,)), (1, ())]:
            with self.assertRaises(ValueError):
                pad(length, buckets)


if __name__ == '__main__':
    unittest.main()
