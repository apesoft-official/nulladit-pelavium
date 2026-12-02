"""RESEARCH ONLY - synthetic replay-marker retention boundary, not deployed."""
import unittest


def accepts(verifier_time, expires):
    return verifier_time < expires


def safe_gc(gc_time, expires, skew_bound):
    # GC and verifier clocks can differ by at most skew_bound.
    return gc_time >= expires + skew_bound


class RetentionBoundaryTests(unittest.TestCase):
    def test_early_gc_counterexample(self):
        self.assertTrue(accepts(98, 100))
        self.assertFalse(safe_gc(100, 100, 2))

    def test_exact_boundary(self):
        self.assertTrue(safe_gc(102, 100, 2))
        self.assertFalse(accepts(100, 100))

    def test_exhaustive_clock_bound(self):
        for expiry in range(1, 21):
            for bound in range(0, 11):
                for gc_time in range(0, 41):
                    for delta in range(-bound, bound + 1):
                        if safe_gc(gc_time, expiry, bound):
                            self.assertFalse(accepts(gc_time + delta, expiry))

    def test_one_tick_earlier_is_unsafe(self):
        for expiry in range(1, 21):
            for bound in range(0, 11):
                self.assertTrue(accepts(expiry + bound - 1 - bound, expiry))

    def test_clock_rollback_outside_assumptions(self):
        self.assertTrue(safe_gc(102, 100, 2))
        self.assertTrue(accepts(97, 100))


if __name__ == '__main__':
    unittest.main()
