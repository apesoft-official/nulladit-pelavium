"""Synthetic fault-domain checkpoint model; no production inputs."""
from itertools import combinations
from fractions import Fraction
import unittest


def quorums(members, threshold):
    return tuple(map(frozenset, combinations(members, threshold)))


def conflicting_pair_exists(members, threshold, compromised):
    return any((a & b) <= compromised for a, b in combinations(quorums(members, threshold), 2))


def availability(domains, threshold, failure_probability):
    p = failure_probability
    total = Fraction(0)
    for n in range(len(domains) + 1):
        for failed in combinations(domains, n):
            alive = sum(len(d) for d in domains if d not in failed)
            if alive >= threshold:
                total += p**n * (1-p)**(len(domains)-n)
    return total


class FaultDomainTests(unittest.TestCase):
    def test_independent_one_failure(self):
        self.assertFalse(conflicting_pair_exists('ABCD', 3, {'A'}))

    def test_single_shared_domain_breaks_safety(self):
        self.assertTrue(conflicting_pair_exists('ABCD', 3, {'A', 'B'}))

    def test_independent_availability(self):
        self.assertEqual(availability(('A','B','C','D'), 3, Fraction(1,10)), Fraction(9477,10000))

    def test_correlated_availability(self):
        self.assertEqual(availability(('AB','C','D'), 3, Fraction(1,10)), Fraction(891,1000))

    def test_single_domain_availability(self):
        self.assertEqual(availability(('ABCD',), 3, Fraction(1,10)), Fraction(9,10))
