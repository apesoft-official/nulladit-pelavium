"""Research only: minimum cross-roster quorum intersection, synthetic sets."""
import itertools
import unittest


def lower_bound(n_old, n_new, overlap, q_old, q_new):
    return max(0, q_old + q_new - (n_old + n_new - overlap))


class RosterTransitionTests(unittest.TestCase):
    def test_one_replacement_breaks_fixed_roster_guarantee(self):
        self.assertEqual(lower_bound(10, 10, 10, 7, 7), 4)
        self.assertEqual(lower_bound(10, 10, 9, 7, 7), 3)

    def test_explicit_witness_sets(self):
        old = set(range(7))
        new = {4, 5, 6, 7, 8, 9, 10}
        self.assertEqual(old & new, {4, 5, 6})

    def test_disjoint_rosters(self):
        self.assertEqual(lower_bound(4, 4, 0, 4, 4), 0)

    def test_unequal_rosters(self):
        self.assertEqual(lower_bound(5, 7, 4, 4, 6), 2)

    def test_exhaustive_small_rosters(self):
        for a in range(1, 7):
            for b in range(1, 7):
                for k in range(min(a, b)+1):
                    old = range(a)
                    new = list(range(k)) + list(range(a, a+b-k))
                    for q in range(1, a+1):
                        for r in range(1, b+1):
                            actual = min(len(set(x)&set(y)) for x in itertools.combinations(old,q) for y in itertools.combinations(new,r))
                            self.assertEqual(actual, lower_bound(a,b,k,q,r))


if __name__ == '__main__':
    unittest.main()
