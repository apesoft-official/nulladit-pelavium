"""Synthetic INVICTAVIUM response-selection model; no actual signatures or deployment."""
import itertools
import unittest

STATES = ((1, "A"), (2, "B"), (2, "C"), (3, "D"))

def select(responses, trusted_floor):
    """Only model authenticated responses, not certificate verification."""
    if not responses:
        return "missing"
    epoch = max(e for e, _ in responses)
    if epoch < trusted_floor:
        return "below_floor"
    roots = {root for e, root in responses if e == epoch}
    return "accept" if len(roots) == 1 else "conflict"

class FreshnessSelectionTests(unittest.TestCase):
    def test_exhaustive_ordered_pairs(self):
        counts = {"accept": 0, "conflict": 0, "below_floor": 0}
        order_dependent = 0
        for a, b in itertools.product(STATES, repeat=2):
            counts[select((a, b), 2)] += 1
            if max((a, b), key=lambda x: x[0]) != max((b, a), key=lambda x: x[0]):
                order_dependent += 1
            self.assertEqual(select((a, b), 2), select((b, a), 2))
        self.assertEqual(counts, {"accept": 13, "conflict": 2, "below_floor": 1})
        self.assertEqual(order_dependent, 2)

    def test_unanchored_stale_state_not_detected(self):
        self.assertEqual(select(((1, "A"), (1, "A")), 0), "accept")
        self.assertEqual(select(((1, "A"), (1, "A")), 2), "below_floor")
        self.assertEqual(select((), 2), "missing")

if __name__ == "__main__":
    unittest.main()
