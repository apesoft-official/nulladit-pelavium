"""Synthetic state-machine and size model; not production cryptography."""
from itertools import permutations
import unittest

OLD = (7, 'key-a')
A = (8, 'key-b')
B = (8, 'key-c')


def split_prefix(before, after, order, writes):
    result = list(before)
    for index in order[:writes]:
        result[index] = after[index]
    return tuple(result)


def commit_if_current(current, expected, replacement):
    # Abstract indivisible durable compare-and-swap; not a storage implementation.
    if current != expected or replacement[0] != expected[0] + 1:
        return current, False
    return replacement, True


def cells(length, capacity=16384):
    return (length + capacity - 1) // capacity


class AtomicRecoveryModel(unittest.TestCase):
    def test_crash_prefixes(self):
        outcomes = [split_prefix(OLD, A, order, writes)
                    for order in permutations(range(2)) for writes in range(3)]
        self.assertEqual(sum(s not in (OLD, A) for s in outcomes), 2)
        self.assertEqual(set(outcomes) - {OLD, A}, {(7, 'key-b'), (8, 'key-a')})

    def test_concurrent_authorizations(self):
        for order in permutations((A, B)):
            state = OLD
            decisions = []
            for next_state in order:
                state, accepted = commit_if_current(state, OLD, next_state)
                decisions.append(accepted)
            self.assertEqual(decisions, [True, False])
            self.assertEqual(state, order[0])

    def test_replay_and_snapshot_rollback(self):
        state, ok = commit_if_current(OLD, OLD, A)
        self.assertTrue(ok)
        self.assertEqual(commit_if_current(state, OLD, A), (A, False))
        # A restored obsolete trusted snapshot defeats local CAS alone.
        self.assertEqual(commit_if_current(OLD, OLD, A), (A, True))
        self.assertEqual(commit_if_current(OLD, OLD, (9, 'key-c')), (OLD, False))

    def test_signature_fragment_count_leakage(self):
        # FIPS 205 Table 2: 192s and 192f signature bytes, plus illustrative overhead.
        lengths = [16224 + 256, 35664 + 256]
        self.assertEqual([cells(n) for n in lengths], [2, 3])
        padded = max(cells(n) for n in lengths) * 16384
        self.assertEqual(padded, 49152)
        self.assertEqual([padded - n for n in lengths], [32672, 13232])


if __name__ == '__main__':
    unittest.main()
