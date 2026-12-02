"""Research only: synthetic observable fragment counts, no network or cryptography."""
import unittest
from itertools import product


def fragment_count(length, payload_capacity):
    if length < 0 or payload_capacity <= 0:
        raise ValueError('invalid model parameters')
    return (length + payload_capacity - 1) // payload_capacity


def fixed_window(length, capacity, slots):
    if slots < 0:
        raise ValueError('invalid slot budget')
    return slots, fragment_count(length, capacity) <= slots


class FragmentBudgetTests(unittest.TestCase):
    def test_equal_event_count_different_fragment_count(self):
        self.assertEqual((fragment_count(8, 8), fragment_count(9, 8)), (1, 2))

    def test_fixed_window_hides_bounded_lengths_in_count_model(self):
        self.assertEqual({fixed_window(n, 8, 3) for n in range(25)}, {(3, True)})

    def test_overflow_outcome_is_separate_observable(self):
        self.assertEqual(fixed_window(24, 8, 3), (3, True))
        self.assertEqual(fixed_window(25, 8, 3), (3, False))

    def test_exhaustive_capacity_boundary(self):
        for capacity, slots, length in product(range(1, 9), range(1, 9), range(65)):
            self.assertEqual(fixed_window(length, capacity, slots), (slots, length <= capacity * slots))

    def test_invalid_parameters_rejected(self):
        for args in [(-1, 8, 3), (1, 0, 3), (1, 8, -1)]:
            with self.assertRaises(ValueError):
                fixed_window(*args)


if __name__ == '__main__':
    unittest.main()
