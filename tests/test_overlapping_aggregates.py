"""RESEARCH ONLY — NOT DEPLOYED. Synthetic VESTIGIUM disclosure model.
Production encryption: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic
Threat model: observer knows synthetic cohort membership and exact published counts.
No real identities, messages, or evidence are used. See https://arxiv.org/abs/2602.14055
for conditional traffic leakage; this example is a separate elementary counterexample.
Minimum cohort size alone is not a composition guarantee. Test transcript ambiguity
before release, but this toy check cannot account for unknown external information.
"""
from itertools import product
import unittest


def posterior(cohorts, totals, n):
    if len(cohorts) != len(totals) or n < 1 or any(
        not c or any(i < 0 or i >= n for i in c) or len(set(c)) != len(c)
        for c in cohorts
    ):
        raise ValueError("invalid synthetic query")
    return [x for x in product((0, 1), repeat=n)
            if tuple(sum(x[i] for i in c) for c in cohorts) == tuple(totals)]


def possible_values(worlds, target):
    if not worlds:
        raise ValueError("inconsistent synthetic release")
    return {x[target] for x in worlds}


class AggregateCompositionTests(unittest.TestCase):
    def test_nested_cohorts_reveal_target_in_every_world(self):
        cohorts = [(0, 1, 2, 3), (1, 2, 3)]
        for x in product((0, 1), repeat=4):
            totals = [sum(x[i] for i in c) for c in cohorts]
            self.assertEqual(possible_values(posterior(cohorts, totals, 4), 0), {x[0]})

    def test_each_release_alone_can_be_ambiguous(self):
        self.assertEqual(possible_values(posterior([(0, 1, 2, 3)], [2], 4), 0), {0, 1})
        self.assertEqual(possible_values(posterior([(1, 2, 3)], [1], 4), 0), {0, 1})

    def test_non_nested_overlapping_cohorts_can_reveal_target(self):
        cohorts = [(0, 1, 2), (1, 2, 3), (0, 2, 3)]
        self.assertEqual(possible_values(posterior(cohorts, [1, 2, 1], 4), 0), {0})

    def test_disjoint_cohort_midrange_preserves_ambiguity(self):
        self.assertEqual(possible_values(posterior([(0, 1), (2, 3)], [1, 1], 4), 0), {0, 1})

    def test_extreme_total_reveals_all_even_without_overlap(self):
        self.assertEqual(possible_values(posterior([(0, 1, 2, 3)], [0], 4), 0), {0})

    def test_invalid_and_inconsistent_queries(self):
        with self.assertRaises(ValueError):
            posterior([(0, 0)], [1], 4)
        with self.assertRaises(ValueError):
            possible_values(posterior([(0, 1)], [3], 4), 0)


if __name__ == "__main__":
    unittest.main()
