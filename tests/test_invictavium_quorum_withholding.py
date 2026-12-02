"""Synthetic fixed-roster quorum bounds; no protocol implementation."""
import itertools
import unittest


def safe(n, q, f):
    return 2*q-n > f


def live(n, q, f, u, overlap):
    return q <= n-f-u+overlap


class QuorumWithholding(unittest.TestCase):
    def test_distinct_faults(self):
        self.assertTrue(safe(10, 7, 3))
        self.assertFalse(live(10, 7, 3, 3, 0))

    def test_overlapping_faults(self):
        self.assertTrue(live(10, 7, 3, 3, 3))
        self.assertFalse(live(10, 7, 3, 3, 2))

    def test_exhaustive_sets(self):
        count = 0
        for n in range(1, 7):
            subsets = [set(i for i in range(n) if m >> i & 1) for m in range(1 << n)]
            for faulty, offline in itertools.product(subsets, repeat=2):
                for q in range(1, n+1):
                    self.assertEqual(live(n,q,len(faulty),len(offline),len(faulty & offline)), q <= len(set(range(n)) - (faulty | offline)))
                    count += 1
        self.assertEqual(count, 30948)

    def test_feasible_thresholds(self):
        self.assertEqual([q for q in range(1,11) if safe(10,q,3) and live(10,q,3,3,0)], [])
        self.assertEqual([q for q in range(1,11) if safe(10,q,3) and live(10,q,3,0,0)], [7])

    def test_general_bound(self):
        for n in range(1,31):
            for f in range(n+1):
                for u in range(n-f+1):
                    self.assertEqual(any(safe(n,q,f) and live(n,q,f,u,0) for q in range(1,n+1)), n>3*f+2*u)


if __name__ == '__main__':
    unittest.main()
