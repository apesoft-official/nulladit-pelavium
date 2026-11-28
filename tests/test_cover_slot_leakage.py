"""Research only: exact synthetic cover-slot leakage, not a deployed protocol.

A passive observer sees whether a slot carries a packet. Under H0 the slot
has no real traffic; under H1 one real packet is queued. Independent cover
probability q is used under H0, but H1 always transmits. With equal priors,
optimal single-slot distinguishing success is (1 + TV)/2. Compare a
capacity-limited scheduler that sends a fixed cover packet or a real packet
of identical observable size in every slot, regardless of queue state.

This only models slot occupancy, not packet contents, timing jitter, endpoints,
resource exhaustion, or active adversaries. No production security claim.
Background: Jiang et al., arXiv:2504.19566 (2025); Li, doi:10.3390/fi18010012
(2025). Candidate invariant: cover scheduling must not depend on real traffic
within the declared capacity and observation model.
"""
from fractions import Fraction as F
from itertools import product
import unittest


def distribution(q, real):
    if not 0 <= q <= 1:
        raise ValueError('invalid cover probability')
    return {0: F(0) if real else 1-q, 1: F(1) if real else q}


def tv(p, q):
    return sum(abs(p.get(x, 0)-q.get(x, 0)) for x in p.keys() | q.keys()) / 2


def trace_distribution(q, real_slots):
    out = {}
    for bits in product((0, 1), repeat=len(real_slots)):
        weight = F(1)
        for bit, real in zip(bits, real_slots):
            weight *= distribution(q, real)[bit]
        out[bits] = weight
    return out


class CoverSlotLeakageTests(unittest.TestCase):
    def test_no_cover(self):
        self.assertEqual(tv(distribution(F(0), False), distribution(F(0), True)), 1)

    def test_fixed_cover(self):
        self.assertEqual(tv(distribution(F(1), False), distribution(F(1), True)), 0)

    def test_partial_cover(self):
        q = F(9, 10)
        self.assertEqual(tv(distribution(q, False), distribution(q, True)), F(1, 10))

    def test_multiple_slots_amplify(self):
        q = F(9, 10)
        a = trace_distribution(q, [False]*5)
        b = trace_distribution(q, [True]*5)
        self.assertEqual(tv(a, b), 1-q**5)
        self.assertEqual((1+tv(a,b))/2, F(140951, 200000))

    def test_fixed_cover_any_trace(self):
        a = trace_distribution(F(1), [False]*4)
        for pattern in product((False, True), repeat=4):
            self.assertEqual(tv(a, trace_distribution(F(1), pattern)), 0)

    def test_normalization_and_validation(self):
        for q in (F(0), F(1, 3), F(1)):
            self.assertEqual(sum(trace_distribution(q, [False,True,False]).values()), 1)
        for q in (F(-1), F(2)):
            with self.assertRaises(ValueError):
                distribution(q, False)


if __name__ == '__main__':
    unittest.main()
