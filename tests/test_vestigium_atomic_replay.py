"""Synthetic concurrency model; no cryptographic or production implementation."""
from itertools import combinations
import unittest


def interleavings(n):
    for left in combinations(range(2*n), n):
        yield tuple(0 if i in left else 1 for i in range(2*n))


def simulate(schedule, atomic):
    seen = False
    eligible = [False, False]
    steps = [0, 0]
    accepted = 0
    for worker in schedule:
        step = steps[worker]
        steps[worker] += 1
        if step == 0:
            eligible[worker] = not seen
        elif eligible[worker] and (not atomic or not seen):
            seen = True
            accepted += 1
    return accepted


class AtomicReplayTests(unittest.TestCase):
    def test_all_schedules(self):
        self.assertEqual(len(list(interleavings(2))), 6)

    def test_nonatomic_counterexample(self):
        self.assertEqual(simulate((0, 1, 0, 1), False), 2)

    def test_nonatomic_four_of_six(self):
        self.assertEqual(sum(simulate(s, False) == 2 for s in interleavings(2)), 4)

    def test_atomic_all_schedules(self):
        self.assertTrue(all(simulate(s, True) == 1 for s in interleavings(2)))

    def test_rollback_counterexample(self):
        # A stale snapshot restores unseen state after a committed acceptance.
        self.assertEqual(simulate((0, 0, 1, 1), True) + simulate((0, 0, 1, 1), True), 2)


if __name__ == '__main__':
    unittest.main()
