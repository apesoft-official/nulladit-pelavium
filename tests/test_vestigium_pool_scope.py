"""VESTIGIUM, 2026-12-17. Synthetic authorization model only. No network I/O."""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
import unittest


ROLES = ("guest", "account", "recipient", "worker")
PROOFS = ("absent", "invalid", "expired", "repeat", "wrong-domain", "fresh")
ACTIONS = ("retrieve", "route", "list", "count", "unknown")
SLOTS = range(4)
WORLDS = tuple(product((0, 1), repeat=4))
DENIED = b"denied"


@dataclass(frozen=True)
class Request:
    role: str       # Trusted fixture classification, never client-supplied.
    proof: str      # Abstract output of a separate verifier.
    action: str
    slot: int


class Pool:
    """Record reads so a uniform answer cannot mask an unauthorized lookup."""
    def __init__(self, bits):
        self._bits = bits
        self.reads = []

    def read(self, i):
        self.reads.append(i)
        return self._bits[i]


def respond(req, pool):
    # One synthetic recipient grant and one independently assigned routing task.
    if req.proof != "fresh" or type(req.slot) is not int:
        return DENIED
    if req.role == "recipient" and req.action == "retrieve" and req.slot == 1:
        return b"recipient/" + bytes([pool.read(req.slot)])
    if req.role == "worker" and req.action == "route" and req.slot == 2:
        return b"worker/" + bytes([pool.read(req.slot)])
    return DENIED


def audit():
    # Independent, explicit allowlist. A deny-everything model fails here.
    grants = {Request("recipient", "fresh", "retrieve", 1): b"recipient/",
              Request("worker", "fresh", "route", 2): b"worker/"}
    totals = Counter()
    for args in product(ROLES, PROOFS, ACTIONS, SLOTS):
        req = Request(*args)
        results = []
        for bits in WORLDS:
            pool = Pool(bits)
            answer = respond(req, pool)
            totals["cases"] += 1
            if req in grants:
                expected = grants[req] + bytes([bits[req.slot]])
                if pool.reads != [req.slot] or answer != expected:
                    raise AssertionError(("scoped result", req))
                totals["scoped"] += 1
            else:
                if answer != DENIED or pool.reads:
                    raise AssertionError(("denial", req))
                totals["denied"] += 1
                if req.role == "guest":
                    totals["guest_denials"] += 1
                if req.action in ("list", "count"):
                    totals["bulk_denials"] += 1
            results.append((bits, answer))
        for (a, left), (b, right) in combinations(results, 2):
            if req in grants and a[req.slot] != b[req.slot]:
                continue
            totals["scoped_pairs" if req in grants else "denial_pairs"] += 1
            if left != right:
                raise AssertionError(("unrelated state affected reply", req))
    return totals


class PoolScopeTests(unittest.TestCase):
    def test_finite_model(self):
        self.assertEqual(audit(), Counter(cases=7680, denied=7648, scoped=32,
                                          guest_denials=1920, bulk_denials=3072,
                                          denial_pairs=57360, scoped_pairs=112))

    def test_reject_invalid_slot_without_reading(self):
        for slot in (-1, 4, True, 1.0, None, "1"):
            pool = Pool(WORLDS[-1])
            req = Request("recipient", "fresh", "retrieve", slot)
            self.assertEqual(respond(req, pool), DENIED)
            self.assertEqual(pool.reads, [])

    def test_unrecognized_authority_gets_no_grant(self):
        for req in (Request("unknown", "fresh", "retrieve", 1),
                    Request("recipient", "unknown", "retrieve", 1)):
            pool = Pool(WORLDS[-1])
            self.assertEqual(respond(req, pool), DENIED)
            self.assertEqual(pool.reads, [])

    def test_same_length_alone_is_insufficient(self):
        # Negative control. Invented replies of equal length contain one varying bit.
        replies = [b"denied" + bytes([bits[0]]) for bits in WORLDS]
        self.assertEqual(len({len(x) for x in replies}), 1)
        self.assertEqual(sum(a != b for a, b in combinations(replies, 2)), 64)


if __name__ == "__main__":
    print(dict(audit()))
    unittest.main(verbosity=2)
