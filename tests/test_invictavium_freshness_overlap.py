"""RESEARCH ONLY — NOT DEPLOYED. Abstract freshness overlap, no keys or traffic."""
import itertools
import unittest

CONFIGS = (
    (4, 3, 2, 1, 24, 12, 24),
    (4, 3, 3, 1, 16, 0, 12),
    (7, 5, 3, 2, 735, 525, 735),
    (7, 5, 4, 2, 735, 210, 735),
    (7, 5, 5, 2, 441, 0, 420),
    (9, 7, 7, 2, 1296, 0, 0),
)

def sets(n, k):
    return tuple(map(frozenset, itertools.combinations(range(n), k)))

def counts(n, w, r, f):
    faults = sets(n, f)
    mobile = {a | b for a, b in itertools.product(faults, repeat=2)}
    total = static_bad = mobile_bad = 0
    for written, read in itertools.product(sets(n, w), sets(n, r)):
        overlap = written & read
        total += 1
        static_bad += any(overlap <= c for c in faults)
        mobile_bad += any(overlap <= c for c in mobile)
    return total, static_bad, mobile_bad

class FreshnessOverlapTests(unittest.TestCase):
    def test_exhaustive_pairs(self):
        for n, w, r, f, total, static_bad, mobile_bad in CONFIGS:
            with self.subTest(n=n, w=w, r=r, f=f):
                self.assertEqual(counts(n,w,r,f), (total,static_bad,mobile_bad))

    def test_intersection_bound(self):
        for n in range(2, 9):
            for w in range(1, n+1):
                for r in range(1, n+1):
                    smallest = min(len(a & b) for a,b in
                                   itertools.product(sets(n,w),sets(n,r)))
                    self.assertEqual(smallest,max(0,w+r-n))

if __name__ == '__main__':
    unittest.main()
