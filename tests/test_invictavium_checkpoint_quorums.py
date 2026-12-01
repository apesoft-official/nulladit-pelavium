"""Synthetic checkpoint intersection model; no keys, network, or production code."""
import itertools
import unittest


def quorums(n, q):
    return [frozenset(s) for s in itertools.combinations(range(n), q)]


def conflicting_pairs(n, q, bad):
    # A correct witness remembers its vote and never signs two different
    # checkpoints for the same context/epoch. Bad witnesses may equivocate.
    return [(a, b) for a in quorums(n, q) for b in quorums(n, q)
            if a & b <= bad]


class CheckpointQuorumTests(unittest.TestCase):
    def test_three_of_four_one_bad(self):
        for bad in quorums(4, 1):
            self.assertEqual(conflicting_pairs(4, 3, bad), [])

    def test_two_of_four_counterexample(self):
        self.assertTrue(conflicting_pairs(4, 2, frozenset({0})))

    def test_rolled_back_witness_breaks_assumption(self):
        self.assertTrue(conflicting_pairs(4, 3, frozenset({0, 1})))

    def test_availability_cost(self):
        for unavailable in quorums(4, 1):
            self.assertTrue(any(not (q & unavailable) for q in quorums(4, 3)))
        for unavailable in quorums(4, 2):
            self.assertFalse(any(not (q & unavailable) for q in quorums(4, 3)))

    def test_general_intersection_bound(self):
        for n in range(1, 8):
            for q in range(1, n + 1):
                self.assertEqual(min(len(a & b) for a in quorums(n, q)
                                     for b in quorums(n, q)), max(0, 2*q-n))


if __name__ == '__main__':
    unittest.main()
