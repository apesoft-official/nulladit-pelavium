"""RESEARCH ONLY: synthetic two-epoch outage and retry model; no network or keys."""
from fractions import Fraction
from itertools import product
import unittest


def trace(work, epochs, fixed):
    """Each successful epoch delivers up to two items; failed epochs deliver zero."""
    remaining = work
    emitted = []
    for up in epochs:
        if not fixed and not remaining:
            break
        emitted.append(1)
        remaining = max(0, remaining - 2 * up)
    return tuple(emitted), remaining


INDEPENDENT = tuple(product((0, 1), repeat=2))
PERSISTENT = ((0, 0), (1, 1))


def fail(work, outcomes):
    return Fraction(sum(trace(work, seq, True)[1] > 0 for seq in outcomes), len(outcomes))


class RetryEpochTests(unittest.TestCase):
    def test_same_marginal_different_failure(self):
        for paths in (INDEPENDENT, PERSISTENT):
            for i in range(2):
                self.assertEqual(Fraction(sum(p[i] for p in paths), len(paths)), Fraction(1, 2))
        self.assertEqual(fail(1, INDEPENDENT), Fraction(1, 4))
        self.assertEqual(fail(1, PERSISTENT), Fraction(1, 2))

    def test_burst_incomplete(self):
        self.assertEqual(fail(3, INDEPENDENT), Fraction(3, 4))
        self.assertEqual(fail(3, PERSISTENT), Fraction(1, 2))

    def test_fixed_trace_hides_work_under_model(self):
        for path in INDEPENDENT:
            self.assertEqual(trace(1, path, True)[0], trace(3, path, True)[0])

    def test_adaptive_retry_observability(self):
        # Equal priors: guess quiet on early termination, burst otherwise.
        quiet_early = sum(len(trace(1, p, False)[0]) == 1 for p in INDEPENDENT)
        burst_full = sum(len(trace(3, p, False)[0]) == 2 for p in INDEPENDENT)
        self.assertEqual(Fraction(quiet_early + burst_full, 2 * len(INDEPENDENT)), Fraction(3, 4))

    def test_outage_side_information_can_expose_work(self):
        # Even with a fixed trace, public failure plus the observed path can
        # identify workload on exactly-one-up paths; otherwise it cannot.
        for path in INDEPENDENT:
            distinct = bool(trace(1, path, True)[1]) != bool(trace(3, path, True)[1])
            self.assertEqual(distinct, sum(path) == 1)


if __name__ == '__main__':
    unittest.main()
