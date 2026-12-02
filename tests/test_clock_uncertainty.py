"""RESEARCH ONLY -- NOT DEPLOYED. Synthetic integer-clock freshness model.

A verifier's trusted time interval must contain actual time. Issuance and
expiry are authenticated values on the same time scale. This model does not
authenticate timestamps, supply a trusted clock, or prevent nonce replay.
See https://www.rfc-editor.org/rfc/rfc9420.html for an example of separately
specified authenticated protocol state; this is not an MLS implementation.
"""
import unittest


def fresh(issued, expiry, earliest, latest, max_lifetime):
    values = (issued, expiry, earliest, latest, max_lifetime)
    if any(type(v) is not int for v in values):
        return False
    return (0 <= issued < expiry and 0 <= earliest <= latest
            and 0 < expiry - issued <= max_lifetime
            and issued <= earliest and latest < expiry)


class ClockUncertaintyTests(unittest.TestCase):
    def test_exhaustive_soundness(self):
        for start in range(7):
            for end in range(start + 1, 9):
                for low in range(10):
                    for high in range(low, 10):
                        expected = all(start <= t < end for t in range(low, high + 1))
                        self.assertEqual(fresh(start, end, low, high, 9), expected)

    def test_ambiguous_expiry_fails_closed(self):
        self.assertFalse(fresh(10, 20, 18, 20, 10))
        self.assertTrue(fresh(10, 20, 18, 19, 10))

    def test_future_issuance_fails_closed(self):
        self.assertFalse(fresh(10, 20, 9, 11, 10))
        self.assertTrue(fresh(10, 20, 10, 11, 10))

    def test_invalid_interval_and_lifetime(self):
        for args in [(10,20,15,14,10), (10,20,15,15,9),
                     (10,10,10,10,10), (10,20,15.0,16,10),
                     (False,20,15,16,30), (-1,20,15,16,30)]:
            self.assertFalse(fresh(*args))

    def test_midpoint_negative_control(self):
        # A midpoint-only policy accepts although expiry is possible.
        self.assertTrue(10 <= (18 + 20) // 2 < 20)
        self.assertFalse(fresh(10, 20, 18, 20, 10))

    def test_clock_rollback_and_replay_negative_controls(self):
        # An incorrectly trusted interval can resurrect an expired token;
        # a still-valid interval also permits repeated admission by itself.
        self.assertFalse(fresh(10, 20, 21, 22, 10))
        self.assertTrue(fresh(10, 20, 15, 16, 10))
        self.assertTrue(fresh(10, 20, 15, 16, 10))


if __name__ == '__main__':
    unittest.main()
