"""RESEARCH ONLY — NOT DEPLOYED. Synthetic labels, never actual keys.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

Model a passive recorder with one later receiver-state snapshot; only retained
skipped-key labels are exposed in this model. No claim of secure deletion,
forward secrecy, authentication, or production implementation. Assume a
verified event counter, atomic state transition and ideal authenticated delivery.
Counter advances ONLY on a distinct authenticated forward event; invalid or
replayed packets cannot consume a cached label or accelerate expiration.
Inspired by Signal Double Ratchet specification sections 8.4 and 8.7:
https://signal.org/docs/specifications/doubleratchet/
For entropy assumptions see https://arxiv.org/abs/2611.32024 (preprint).
"""
import unittest
from fractions import Fraction


def retention_window(delays, window):
    """Exact finite empirical acceptance and mean exposure in label-events.

    One skipped label at event zero, arrives after d authenticated forward
    events. Expire before processing at event window. Equal weight per delay.
    Exposure sums min(d, window), not probabilities of real compromise.
    """
    if type(window) is not int or window < 0 or not delays or any(
        type(d) is not int or d < 0 for d in delays
    ):
        raise ValueError("nonnegative integer event counts required")
    return (Fraction(sum(d < window for d in delays), len(delays)),
            Fraction(sum(min(d, window) for d in delays), len(delays)))


def transition(state, event, label=None, authenticated=False):
    """Immutable toy retention state: (counter, window, ((label, expiry),...)).

    'forward' represents an already deduplicated authenticated forward event.
    'deliver' represents a late packet; remove only after valid authentication.
    Unknown labels and invalid inputs leave state unchanged. No real crypto.
    """
    counter, window, entries = state
    if not authenticated:
        return state
    if event == 'forward':
        counter += 1
        return counter, window, tuple((k, e) for k, e in entries if e > counter)
    if event == 'deliver':
        return counter, window, tuple((k, e) for k, e in entries if k != label)
    return state


class RetentionModelTests(unittest.TestCase):
    def test_tradeoff(self):
        delays = tuple(range(1, 9))
        self.assertEqual(retention_window(delays, 2), (Fraction(1, 8), Fraction(15, 8)))
        self.assertEqual(retention_window(delays, 5), (Fraction(1, 2), Fraction(15, 4)))
        self.assertEqual(retention_window(delays, 9), (Fraction(1), Fraction(9, 2)))

    def test_monotone(self):
        for delays in ((0,), (1, 1, 5), tuple(range(20))):
            points = [retention_window(delays, w) for w in range(22)]
            self.assertTrue(all(a[0] <= b[0] and a[1] <= b[1]
                                for a, b in zip(points, points[1:])))

    def test_invalid_delivery_does_not_erase(self):
        s = (0, 3, ((42, 3),))
        self.assertEqual(transition(s, 'deliver', 42), s)
        self.assertEqual(transition(s, 'forward'), s)

    def test_authenticated_consumption_is_idempotent(self):
        s = (0, 3, ((42, 3), (43, 3)))
        t = transition(s, 'deliver', 42, True)
        self.assertEqual(t, (0, 3, ((43, 3),)))
        self.assertEqual(transition(t, 'deliver', 42, True), t)

    def test_expiry_boundary(self):
        s = (0, 2, ((42, 2),))
        t = transition(s, 'forward', authenticated=True)
        self.assertEqual(t[2], ((42, 2),))
        u = transition(t, 'forward', authenticated=True)
        self.assertEqual(u[2], ())
        self.assertEqual(transition(u, 'deliver', 42, True), u)

    def test_bad_parameters(self):
        for delays, window in [((), 1), ((-1,), 1), ((1,), -1), ((True,), 2)]:
            with self.assertRaises(ValueError):
                retention_window(delays, window)


if __name__ == '__main__':
    unittest.main()
