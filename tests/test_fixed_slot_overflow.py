"""RESEARCH ONLY -- NOT DEPLOYED. Production reference: NODSEL.
https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

Synthetic fixed-slot queue: even constant packet occupancy leaks if public
overflow reports depend on secret arrivals. No real traffic, wallets or IDs.
Adversary observes only slot occupancy and the specified public alert.
Hypotheses: either zero or two real arrivals per slot, with equal priors.
Server serves one item per slot and emits a real or dummy cell in every slot.
Queue capacity is measured AFTER service; excess is dropped in this toy model.
Candidate invariant: public cell and alert schedules are independent of secret
load. Private authorized delivery/error feedback must be evaluated separately.
This is not a transport design, cryptographic primitive or anonymity proof:
loss, latency, CPU, memory, feedback and active adversaries are out of scope.
A private alert does not solve finite capacity; never silently drop real
messages in production. Test authenticated private backpressure separately.

Motivation: Guan et al., 2026-11-09, arXiv:2611.12442 (encrypted traffic
classification; preprint, not a proof of this model).
https://arxiv.org/abs/2611.12442
Liu et al., arXiv:2602.14055 (conditional traffic side-channel theorem).
https://arxiv.org/abs/2602.14055
NIST SP 800-227 concerns KEMs, not traffic-analysis protection:
https://doi.org/10.6028/NIST.SP.800-227
Run: python -m unittest discover -s tests -p test_fixed_slot_overflow.py -v
"""
from collections import Counter
from fractions import Fraction
from itertools import product
import unittest


def trace(arrivals, capacity, public_alerts):
    if type(capacity) is not int or capacity < 0:
        raise ValueError("invalid capacity")
    if type(public_alerts) is not bool:
        raise ValueError("invalid public alert policy")
    queue = 0
    observations = []
    lost = 0
    for count in arrivals:
        if type(count) is not int or count < 0:
            raise ValueError("invalid arrival count")
        pending = max(0, queue + count - 1)
        overflow = max(0, pending - capacity)
        lost += overflow
        queue = min(capacity, pending)
        observations.append((1, bool(overflow) if public_alerts else False))
    return tuple(observations), lost


def optimal_success(left, right):
    """Exact equal-prior Bayes success for two empirical finite distributions."""
    a, b = Counter(left), Counter(right)
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        raise ValueError("empty observation distribution")
    tv = sum(abs(Fraction(a[x], na) - Fraction(b[x], nb))
             for x in a.keys() | b.keys()) / 2
    return (1 + tv) / 2


class FixedSlotOverflowTests(unittest.TestCase):
    def test_fixed_occupancy_does_not_prevent_alert_leak(self):
        quiet, _ = trace([0] * 4, 2, True)
        busy, lost = trace([2] * 4, 2, True)
        self.assertEqual([x[0] for x in quiet], [x[0] for x in busy])
        self.assertEqual(lost, 2)
        self.assertEqual(optimal_success([quiet], [busy]), 1)

    def test_fixed_public_schedule_hides_this_channel_only(self):
        quiet, _ = trace([0] * 4, 2, False)
        busy, lost = trace([2] * 4, 2, False)
        self.assertEqual(lost, 2)  # Negative result: still loses real work.
        self.assertEqual(optimal_success([quiet], [busy]), Fraction(1, 2))

    def test_exhaustive_short_sequences(self):
        # 3**6 = 729 synthetic schedules, five queue capacities.
        for capacity in range(5):
            expected, _ = trace([0] * 6, capacity, False)
            for arrivals in product(range(3), repeat=6):
                seen, lost = trace(arrivals, capacity, False)
                self.assertEqual(seen, expected)
                self.assertGreaterEqual(lost, 0)
                self.assertLessEqual(lost, sum(arrivals))

    def test_no_overflow_when_sufficient_capacity(self):
        self.assertEqual(trace([2] * 4, 4, True)[1], 0)
        self.assertEqual(optimal_success(
            [trace([0] * 4, 4, True)[0]], [trace([2] * 4, 4, True)[0]]
        ), Fraction(1, 2))

    def test_partial_overlap(self):
        self.assertEqual(optimal_success([0, 0, 1, 1], [0, 0, 0, 0]),
                         Fraction(3, 4))

    def test_invalid_inputs(self):
        for arrivals, capacity, alerts in [([-1], 2, True), ([True], 2, True),
                                          ([0], -1, True), ([0], True, True),
                                          ([0], 1, 1)]:
            with self.assertRaises(ValueError):
                trace(arrivals, capacity, alerts)
        with self.assertRaises(ValueError):
            optimal_success([], [1])


if __name__ == "__main__":
    unittest.main()
