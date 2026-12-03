"""Research only: exact synthetic queue fairness enumeration, not deployed."""
from collections import deque
from fractions import Fraction
from itertools import permutations, product
import unittest


def mean_wait(phases, order):
    queue = deque()
    waits = [[] for _ in phases]
    for slot in range(7):
        for source in order:
            if phases[source] == slot:
                queue.extend([(source, slot)] * 2)
        for _ in range(min(2, len(queue))):
            source, arrival = queue.popleft()
            waits[source].append(slot - arrival)
    if queue or any(len(w) != 2 for w in waits):
        raise AssertionError("synthetic traffic was not fully delivered")
    return tuple(Fraction(sum(w), len(w)) for w in waits)


def expected_wait(histories, orders):
    rows = [mean_wait(p, o) for p in histories for o in orders]
    return tuple(sum(row[i] for row in rows) / len(rows) for i in range(4))


class SharedBurstFairness(unittest.TestCase):
    def test_fixed_tie_breaking_independent(self):
        self.assertEqual(expected_wait(product(range(4), repeat=4), [(0, 1, 2, 3)]),
                         tuple(Fraction(n, 256) for n in (41, 105, 169, 233)))

    def test_uniform_tie_breaking_independent(self):
        self.assertEqual(expected_wait(product(range(4), repeat=4), list(permutations(range(4)))),
                         (Fraction(137, 256),) * 4)

    def test_synchronized(self):
        histories = [(p,) * 4 for p in range(4)]
        self.assertEqual(expected_wait(histories, [(0, 1, 2, 3)]), (0, 1, 2, 3))
        self.assertEqual(expected_wait(histories, list(permutations(range(4)))),
                         (Fraction(3, 2),) * 4)

    def test_balanced(self):
        self.assertEqual(expected_wait(permutations(range(4)), list(permutations(range(4)))),
                         (0,) * 4)


if __name__ == "__main__":
    unittest.main()
