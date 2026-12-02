"""RESEARCH ONLY — NOT DEPLOYED. Synthetic integer time, no real identities.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Original NULLADIT finite model: a valid authorization window is [start, end).
Given a trusted bound u on absolute clock error, accept only when the entire
possible true-time interval [observed-u, observed+u] lies in that window.
This model assumes authentic timestamps and a credible uncertainty bound;
it does not replace nonce consumption, durable state, signatures or replay checks.
Background: M. Jones, J. Bradley, N. Sakimura, JSON Web Token (JWT), IETF RFC
7519, May 2015, https://www.rfc-editor.org/rfc/rfc7519 (time claims and leeway).
D. Mills, J. Martin (ed.), J. Burbank, W. Kasch, Network Time Protocol Version 4:
Protocol and Algorithms Specification, IETF RFC 5905, June 2010,
https://www.rfc-editor.org/rfc/rfc5905 (clock uncertainty context).
The conservative interval rule and finite tests here are independent toy work,
not a claim that either RFC requires this policy or that NTP bounds are trusted.
"""
import unittest
from itertools import product


def safe_window(observed, uncertainty, start, end):
    return (uncertainty >= 0 and start < end
            and start <= observed - uncertainty
            and observed + uncertainty < end)


class ClockUncertaintyTests(unittest.TestCase):
    def test_exhaustive_soundness(self):
        for start, duration, u, observed in product(range(-2, 3), range(1, 9),
                                                    range(5), range(-8, 16)):
            end = start + duration
            possible = range(observed-u, observed+u+1)
            self.assertEqual(safe_window(observed,u,start,end),
                             all(start <= t < end for t in possible))

    def test_nominal_acceptance_is_not_enough(self):
        self.assertFalse(safe_window(9, 1, 0, 10))
        self.assertFalse(safe_window(0, 1, 0, 10))

    def test_zero_uncertainty_half_open(self):
        self.assertTrue(safe_window(0, 0, 0, 10))
        self.assertFalse(safe_window(10, 0, 0, 10))

    def test_availability_cost(self):
        for duration, u in product(range(1, 20), range(10)):
            count = sum(safe_window(t,u,0,duration) for t in range(duration))
            self.assertEqual(count, max(0, duration-2*u))

    def test_invalid_input(self):
        self.assertFalse(safe_window(4,-1,0,10))
        self.assertFalse(safe_window(4,0,10,0))


if __name__ == '__main__':
    unittest.main()
