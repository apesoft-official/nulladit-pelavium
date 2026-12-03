"""RESEARCH ONLY — NOT DEPLOYED.

Synthetic fixed-slot capacity counterexample; no network, identities or data.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

A service that emits exactly one cell per slot (real when queued, otherwise
cover) has an identical *outbound count* trace until capacity, delay, or other
observable constraints interfere. After each slot, Q = max(0, Q + arrivals - 1).
A finite post-service buffer B requires a policy when Q exceeds B. Such a
policy might change availability, drop, latency or observable response; the
model does not prescribe it. An average cover ratio cannot prove privacy.

All 70 binary burst arrangements with four slots containing two arrivals and
four containing zero are equally weighted for this deliberately conditioned
toy ensemble. This is not a measured workload, probability forecast, leakage
estimate, novel primitive, or anonymity claim. An overloaded queue is not
evidence of a participant's intent (VESTIGIUM). No telemetry or real data.
Read AGENTS, constitution and 2026-11-29 legal note; no change to data handling.

Motivation (not the source of this toy recurrence): Ignazio Pedone and Stefano
Pirandola, "Post-Quantum Cryptography in Data Centres: Fat-tree and Jellyfish
Case Studies", 30 November 2026, arXiv preprint,
https://arxiv.org/abs/2611.41023 . Their work considers cryptographic network
capacity at shared load; these enumerations are a separate NULLADIT experiment.
"""

from collections import Counter
from itertools import combinations
import unittest


def peak_backlog(arrivals):
    q = peak = 0
    for a in arrivals:
        q = max(0, q + a - 1)
        peak = max(peak, q)
    return peak


def conditioned_peaks():
    return Counter(
        peak_backlog([2 if i in positions else 0 for i in range(8)])
        for positions in combinations(range(8), 4)
    )


class FixedSlotCapacityTests(unittest.TestCase):
    def test_same_volume_different_required_buffer(self):
        self.assertEqual(peak_backlog([2, 2, 2, 2, 0, 0, 0, 0]), 4)
        self.assertEqual(peak_backlog([2, 0, 2, 0, 2, 0, 2, 0]), 1)
        self.assertEqual(peak_backlog([1] * 8), 0)

    def test_exhaustive_conditioned_peak_distribution(self):
        self.assertEqual(conditioned_peaks(), {1: 5, 2: 36, 3: 24, 4: 5})

    def test_finite_buffer_overflow_required_counts(self):
        peaks = conditioned_peaks()
        self.assertEqual(sum(peaks.values()), 70)
        self.assertEqual(
            [sum(v for k, v in peaks.items() if k > b) for b in range(5)],
            [70, 65, 29, 5, 0],
        )


if __name__ == "__main__":
    unittest.main()
