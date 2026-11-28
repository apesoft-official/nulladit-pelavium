"""RESEARCH ONLY — NOT DEPLOYED. Synthetic quorum freshness model.
NODSEL: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Extends durable freshness: independent authorities may admit the same ticket.
Assume a fixed authenticated roster of n distinct authorities, <= f Byzantine
authorities, durable honest locks per authenticated ticket, and unforgeable
endorsements binding roster epoch, ticket and destination. Two distinct
destination certificates cannot coexist if 2*q-n > f. Availability against
f withholding authorities requires q <= n-f. This is a set-intersection
argument, not a consensus, signature, or distributed replay implementation.
Same certificate replay at one destination still requires durable local
idempotence. Roster changes need safe state transfer; locks may impair liveness.
Do not publish ticket identifiers, signers' activity, or accusations. A denied
or conflicting request is not evidence of malicious human intent.
References: RFC 9449 section 11.1 https://www.rfc-editor.org/rfc/rfc9449#section-11.1
Malkhi et al. https://arxiv.org/abs/cs/9908011
Kniep et al. (2026 preprint) https://arxiv.org/abs/2607.17700
The latter explores post-quantum quorum-signature communication overhead;
this model uses sets, not cryptographic signatures or a new primitive.
"""
from itertools import combinations
from math import ceil
import unittest


def certificate(roster, endorsements, q):
    # Signature validation is an assumed oracle; these are synthetic IDs.
    return 1 <= q <= len(roster) and len(set(endorsements)) >= q and set(endorsements) <= set(roster)


def conflicting_pair(n, q, f):
    """Find two possible destination certificates whose shared signers
    could all be Byzantine. The identities of faulty nodes are arbitrary."""
    quorums = [set(c) for c in combinations(range(n), q)]
    return next(((a, b) for a in quorums for b in quorums
                 if len(a & b) <= f), None)


class QuorumFreshnessTests(unittest.TestCase):
    def test_exact_intersection_bound(self):
        for n in range(1, 9):
            for q in range(1, n + 1):
                for f in range(n):
                    with self.subTest(n=n, q=q, f=f):
                        self.assertEqual(conflicting_pair(n, q, f) is None, 2*q-n > f)

    def test_three_of_four_one_fault(self):
        self.assertIsNone(conflicting_pair(4, 3, 1))

    def test_two_of_four_negative_control(self):
        self.assertIsNotNone(conflicting_pair(4, 2, 1))

    def test_feasibility_with_withholding(self):
        for n in range(1, 30):
            for f in range(n):
                feasible = any(2*q-n > f and q <= n-f for q in range(1, n+1))
                self.assertEqual(feasible, n > 3*f)

    def test_seventy_percent_rounding_examples(self):
        # Illustrative arithmetic only; not a recommendation to change
        # the founding witness rule or conflate it with replay admission.
        self.assertIsNone(conflicting_pair(10, ceil(0.7*10), 3))
        self.assertIsNotNone(conflicting_pair(10, ceil(0.7*10), 4))
        self.assertGreater(ceil(0.7*10), 10-4)

    def test_duplicate_signers_do_not_count(self):
        self.assertFalse(certificate({0, 1, 2, 3}, [0, 0, 0], 3))
        self.assertFalse(certificate({0, 1, 2, 3}, [0, 1, 9], 3))
        self.assertTrue(certificate({0, 1, 2, 3}, [0, 1, 2], 3))

    def test_roster_change_negative_control(self):
        a, b = {0, 1, 2, 3}, {4, 5, 6, 7}
        self.assertTrue(certificate(a, [0, 1, 2], 3))
        self.assertTrue(certificate(b, [4, 5, 6], 3))
        self.assertFalse(a & b)  # Independent epochs alone do not preserve locks.

    def test_same_certificate_replay_negative_control(self):
        roster, signed = {0, 1, 2, 3}, [0, 1, 2]
        self.assertTrue(certificate(roster, signed, 3))
        self.assertTrue(certificate(roster, signed, 3))  # Not one-time execution.


if __name__ == "__main__":
    unittest.main()
