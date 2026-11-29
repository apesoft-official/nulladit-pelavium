"""Synthetic evaluation guard; not an anonymity guarantee or deployed crypto.
Reference: https://arxiv.org/abs/2611.07452 (evaluation leakage).
No real session identifiers, messages, or network traces.
"""
import unittest
from fractions import Fraction


def fixture():
    labels = (0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0)
    return [(g, label, r) for g, label in enumerate(labels) for r in range(4)]


def require_disjoint_groups(train, test):
    if not train or not test or {g for g, _, _ in train} & {g for g, _, _ in test}:
        raise ValueError('empty or overlapping evaluation groups')


def lookup_score(train, test):
    labels = {g: label for g, label, _ in train}
    return Fraction(sum(labels.get(g, 0) == label for g, label, _ in test), len(test))


class GroupHoldoutTests(unittest.TestCase):
    def test_row_split_inflates_score(self):
        rows = fixture()
        train, test = [x for x in rows if x[2] < 3], [x for x in rows if x[2] == 3]
        self.assertEqual(lookup_score(train, test), 1)
        with self.assertRaises(ValueError):
            require_disjoint_groups(train, test)

    def test_group_split_balanced_chance(self):
        rows = fixture()
        train, test = [x for x in rows if x[0] < 8], [x for x in rows if x[0] >= 8]
        require_disjoint_groups(train, test)
        self.assertEqual(lookup_score(train, test), Fraction(1, 2))

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            require_disjoint_groups([], fixture())
        with self.assertRaises(ValueError):
            require_disjoint_groups(fixture(), [])

    def test_single_overlap_rejected(self):
        with self.assertRaises(ValueError):
            require_disjoint_groups([(1, 0, 0), (2, 1, 0)], [(2, 1, 1), (3, 0, 0)])

    def test_group_disjointness_not_privacy_proof(self):
        # A feature perfectly correlated with the class still leaks on unseen groups.
        rows = [x for x in fixture() if x[0] >= 8]
        observed = [(g, label, label) for g, label, _ in rows]
        self.assertEqual(sum(label == feature for _, label, feature in observed), len(rows))


if __name__ == '__main__':
    unittest.main()
