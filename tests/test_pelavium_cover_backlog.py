"""RESEARCH ONLY: finite synthetic cover scheduling, no network or keys."""
import unittest


def schedule(arrivals, mode, tail=0):
    """One real slot per tick; tail is public and fixed in padded mode."""
    backlog = 0
    trace = []
    delivered = 0
    for arrival in (*arrivals, *([0] * tail)):
        backlog += arrival
        real = min(1, backlog)
        delivered += real
        backlog -= real
        trace.append(1 if mode != 'work_conserving' else real)
    if mode == 'flush':
        trace.extend([1] * backlog)
        delivered += backlog
        backlog = 0
    return tuple(trace), delivered, backlog


class CoverBacklogTests(unittest.TestCase):
    quiet = (0, 0, 0, 1)
    burst = (0, 0, 0, 3)

    def test_constant_slots_can_hide_backlog_not_delivery(self):
        q = schedule(self.quiet, 'padded')
        b = schedule(self.burst, 'padded')
        self.assertEqual(q[0], b[0])
        self.assertEqual((q[1:], b[1:]), ((1, 0), (1, 2)))

    def test_adaptive_flush_reveals_hidden_class(self):
        q = schedule(self.quiet, 'flush')
        b = schedule(self.burst, 'flush')
        self.assertEqual((len(q[0]), len(b[0])), (4, 6))
        self.assertEqual((q[2], b[2]), (0, 0))

    def test_public_fixed_tail_hides_two_bounded_workloads(self):
        q = schedule(self.quiet, 'padded', tail=2)
        b = schedule(self.burst, 'padded', tail=2)
        self.assertEqual(q[0], b[0])
        self.assertEqual((q[1:], b[1:]), ((1, 0), (3, 0)))

    def test_fixed_tail_exhaustive_bound_and_counterexample(self):
        from itertools import product
        for arrivals in product(range(4), repeat=4):
            if sum(arrivals) <= 3:
                trace, delivered, backlog = schedule(arrivals, 'padded', tail=2)
                self.assertEqual(trace, (1,) * 6)
                self.assertEqual(delivered, sum(arrivals))
                self.assertEqual(backlog, 0)
        self.assertGreater(schedule((3, 3, 3, 3), 'padded', tail=2)[2], 0)


if __name__ == '__main__':
    unittest.main()
