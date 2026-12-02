"""RESEARCH ONLY: synthetic verifier state model; no cryptography or production IO."""
import itertools
import unittest


def accepts(epoch, local_epoch, trusted_floor, domain_ok, pq_ok, wallet_ok):
    # A wallet proof is deliberately not a substitute for messaging identity.
    return (local_epoch == trusted_floor == epoch and domain_ok and pq_ok)


class EpochFloorTests(unittest.TestCase):
    def test_stale_replica(self):
        self.assertFalse(accepts(1, 1, 2, True, True, True))

    def test_wallet_takeover(self):
        self.assertFalse(accepts(2, 2, 2, True, False, True))

    def test_cross_domain(self):
        self.assertFalse(accepts(2, 2, 2, False, True, True))

    def test_exhaustive_policy(self):
        for e, l, f, d, p, w in itertools.product(range(4), range(4), range(4), (False, True), (False, True), (False, True)):
            if accepts(e, l, f, d, p, w):
                self.assertEqual(e, f)
                self.assertEqual(l, f)
                self.assertTrue(d and p)
            self.assertEqual(accepts(e, l, f, d, p, w), accepts(e, l, f, d, p, not w))

    def test_anchor_rollback_is_outside_guarantee(self):
        self.assertTrue(accepts(1, 1, 1, True, True, True))
        self.assertFalse(accepts(1, 1, 2, True, True, True))


if __name__ == '__main__':
    unittest.main()
