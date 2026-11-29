"""RESEARCH ONLY -- NOT DEPLOYED. Symbolic dependency model, not cryptography.

Candidate release-review gate: assess each key stage separately; an exposed
parent exposes descendants even when one original hybrid contribution survives.
Assumptions: ideal one-way labelled derivation, independent classical and PQ
contributions, correct authentication, no side channels or endpoint persistence.
This is a reachability model, not a computational security proof or protocol.
Inspired by https://eprint.iacr.org/2026/1230 and https://doi.org/10.6028/NIST.SP.800-227.
Production provenance: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
"""
import itertools
import unittest

# A tuple of prerequisites denotes AND; a list of alternatives denotes OR.
RULES = {
    'root': (('classical', 'pq'),),
    'confirm': (('root',),),
    'app': (('root',),),
    'exporter': (('root',),),
    'resumption': (('root',),),
    'resumed_app': (('resumption',),),
    'next_app': (('app', 'fresh_pq'),),
}
NODES = frozenset(RULES) | {'classical', 'pq', 'fresh_pq'}


def exposed(reveals):
    known = set(reveals)
    if not known <= NODES:
        raise ValueError('unknown key stage')
    while True:
        expanded = known | {stage for stage, alternatives in RULES.items()
                            if any(set(req) <= known for req in alternatives)}
        if expanded == known:
            return frozenset(known)
        known = expanded


def subsets():
    nodes = sorted(NODES)
    for mask in range(1 << len(nodes)):
        yield frozenset(n for i, n in enumerate(nodes) if mask & (1 << i))


class StageExposureTests(unittest.TestCase):
    def test_single_branch_does_not_expose_root(self):
        for branch in ('classical', 'pq'):
            self.assertNotIn('root', exposed({branch}))
        self.assertIn('app', exposed({'classical', 'pq'}))

    def test_root_reveal_overrides_surviving_branch(self):
        self.assertTrue({'confirm', 'app', 'exporter', 'resumed_app'} <= exposed({'root'}))
        self.assertNotIn('pq', exposed({'root'}))

    def test_sibling_isolation_assumption(self):
        self.assertEqual(exposed({'exporter'}), {'exporter'})
        self.assertEqual(exposed({'confirm'}), {'confirm'})

    def test_resumption_is_not_fresh_handshake(self):
        self.assertIn('resumed_app', exposed({'resumption'}))
        self.assertNotIn('app', exposed({'resumption'}))

    def test_healing_requires_unrevealed_input(self):
        self.assertNotIn('next_app', exposed({'app'}))
        self.assertIn('next_app', exposed({'app', 'fresh_pq'}))

    def test_exhaustive_closure_and_monotonicity(self):
        count = 0
        for initial in subsets():
            count += 1
            result = exposed(initial)
            self.assertTrue(initial <= result)
            self.assertEqual(result, exposed(result))
            for additional in NODES - initial:
                self.assertTrue(result <= exposed(initial | {additional}))
        self.assertEqual(count, 1024)

    def test_unknown_stage_rejected(self):
        with self.assertRaises(ValueError):
            exposed({'unrecognized'})


if __name__ == '__main__':
    unittest.main()
