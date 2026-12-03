"""RESEARCH ONLY — NOT DEPLOYED. Synthetic queue schedules, no user data.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
from collections import Counter, deque
from itertools import combinations
import math
import unittest


def simulate(positions, fixed=True):
    """One cell per slot; arrivals precede FIFO service; fixed four-slot tail."""
    queue = deque()
    delays, backlog, emitted = [], [], []
    for slot in range(12):
        if not fixed and slot >= 8 and not queue:
            break
        if slot in positions:
            queue.extend((slot, slot))
        if queue:
            delays.append(slot - queue.popleft())
        emitted.append(slot)
        backlog.append(len(queue))
    return delays, backlog, tuple(emitted)


class FixedWindowDrainTests(unittest.TestCase):
    def test_all_conditioned_histories_delivered_and_wait_conserved(self):
        for positions in combinations(range(8), 4):
            for fixed in (True, False):
                delays, backlog, _ = simulate(positions, fixed)
                self.assertEqual(len(delays), 8)
                self.assertEqual(backlog[-1], 0)
                self.assertEqual(sum(delays), sum(backlog))

    def test_tail_distribution_and_fixed_window_bound(self):
        tails = Counter(simulate(p)[1][7] for p in combinations(range(8), 4))
        self.assertEqual(tails, {0: 14, 1: 28, 2: 20, 3: 7, 4: 1})
        self.assertEqual(sum(n for t, n in tails.items() if t > 0), 56)
        self.assertEqual(max(tails), 4)

    def test_adaptive_length_not_constant_under_conditioned_ensemble(self):
        positions = list(combinations(range(8), 4))
        lengths = Counter(len(simulate(p, False)[2]) for p in positions)
        self.assertEqual(lengths, {8: 14, 9: 28, 10: 20, 11: 7, 12: 1})
        entropy = -sum((n / 70) * math.log2(n / 70) for n in lengths.values())
        self.assertAlmostEqual(entropy, 1.929297972965397)
        self.assertEqual({simulate(p, True)[2] for p in positions}, {tuple(range(12))})


if __name__ == '__main__':
    unittest.main()
