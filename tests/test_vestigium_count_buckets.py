"""Research only: exact enumeration of synthetic aggregate-count releases."""
import unittest
from itertools import product


def bucket(count, width, offset=0):
    if count < 0 or width < 1 or not 0 <= offset < width:
        raise ValueError('invalid count bucket')
    return (count + offset) // width


def compatible(limit, width, observations):
    return {n for n in range(limit + 1)
            if all(bucket(n, width, shift) == value
                   for shift, value in observations)}


class CountBucketTests(unittest.TestCase):
    def test_one_bucket_is_ambiguous(self):
        self.assertEqual(compatible(30, 5, [(0, 2)]), set(range(10, 15)))

    def test_repeated_identical_release_does_not_refine(self):
        self.assertEqual(compatible(30, 5, [(0, 2)] * 8), set(range(10, 15)))

    def test_shifted_buckets_can_identify(self):
        self.assertEqual(compatible(30, 5, [(0, 2), (2, 2), (3, 3)]), {12})

    def test_all_offsets_recover_count(self):
        for width, n in product(range(2, 17), range(65)):
            observations = [(s, bucket(n, width, s)) for s in range(width)]
            self.assertEqual(compatible(64, width, observations), {n})

    def test_omitting_counts_does_not_refine_model(self):
        self.assertEqual(compatible(30, 5, []), set(range(31)))
