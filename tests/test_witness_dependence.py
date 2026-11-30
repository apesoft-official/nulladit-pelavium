"""RESEARCH ONLY — NOT DEPLOYED. Synthetic witness liveness model.

Motivation: Reginald Frank, Soujanya Ponnapalli, Octavio Lomeli, Neil
Giridharan, Marcos K. Aguilera and Natacha Crooks, Real Life Is Uncertain.
Consensus Should Be Too!, HotOS 2025, doi:10.1145/3713082.3730374;
arXiv version posted 2026-02-11, https://arxiv.org/abs/2602.11362.
The authors motivate probabilistic fault models; this small exact model is
original project experimentation, not their protocol or a copied algorithm.

Hypothesis: equal marginal witness availability is insufficient to establish
threshold liveness. Independent Bernoulli domains are assumed; members within
a domain always share availability. This is not a Byzantine safety model,
cryptographic proof, measured network uptime, or proposed threshold change.
A synthetic common outage can prevent honest witnesses from responding;
absence of a receipt must never be classified as evidence of malicious intent.
No personal data, production observations, keys, or telemetry are used. Before
any live diagnostic, independently review data necessity, custody, retention,
access and applicable Canadian law (see docs/legal/ and AGENTS.md).
NODSEL production boundary: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
from fractions import Fraction as F
from itertools import product
from math import comb
import unittest


def independent_tail(n, k, p):
    return sum((comb(n, j)*p**j*(1-p)**(n-j) for j in range(k, n+1)), F(0))


def domain_tail(sizes, k, p):
    """Exact finite enumeration: each entire failure domain is up with p."""
    if not sizes or any(type(s) is not int or s <= 0 for s in sizes):
        raise ValueError('positive integer domain sizes required')
    if type(k) is not int or not 1 <= k <= sum(sizes) or not 0 <= p <= 1:
        raise ValueError('invalid threshold or probability')
    answer = F(0)
    for up in product((0, 1), repeat=len(sizes)):
        if sum(s*b for s,b in zip(sizes, up)) >= k:
            j = sum(up)
            answer += p**j * (1-p)**(len(sizes)-j)
    return answer


class WitnessDependenceTests(unittest.TestCase):
    def test_independent_matches_binomial(self):
        for n in range(1, 9):
            for k in range(1,n+1):
                for p in (F(0), F(1,4), F(1,2), F(3,4), F(1)):
                    self.assertEqual(domain_tail([1]*n,k,p), independent_tail(n,k,p))

    def test_shared_failure(self):
        p = F(19,20)
        self.assertEqual(domain_tail([10],7,p),p)
        self.assertGreater(domain_tail([1]*10,7,p),p)

    def test_two_domains_both_needed(self):
        p = F(19,20)
        self.assertEqual(domain_tail([5,5],7,p),p*p)
        self.assertLess(domain_tail([5,5],7,p),domain_tail([10],7,p))

    def test_same_expected_online_count(self):
        p = F(19,20)
        for sizes in ([1]*10,[5,5],[10],[3,3,4]):
            expected = sum((domain_tail(sizes,k,p) for k in range(1,11)),F(0))
            self.assertEqual(expected,10*p)

    def test_reject_invalid_parameters(self):
        for sizes,k,p in (([],1,F(1,2)),([0],1,F(1,2)),([2],3,F(1,2)),([2],1,F(2))):
            with self.assertRaises(ValueError):
                domain_tail(sizes,k,p)


if __name__ == '__main__':
    unittest.main()
