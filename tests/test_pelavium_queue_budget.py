"""Research only: synthetic fixed-rate queue; no production traffic."""
from itertools import product
import unittest


def backlog_trace(arrivals, service):
    if service <= 0 or any(a < 0 for a in arrivals):
        raise ValueError('invalid synthetic queue inputs')
    backlog = 0
    trace = []
    for a in arrivals:
        backlog = max(0, backlog + a - service)
        trace.append(backlog)
    return tuple(trace)


def suffix_bound(arrivals, service):
    return max([0] + [sum(arrivals[i:]) - service * (len(arrivals)-i)
                      for i in range(len(arrivals))])


def observable(arrivals, service, budget):
    if budget < 0:
        raise ValueError('invalid synthetic budget')
    trace = backlog_trace(arrivals, service)
    return (len(arrivals)*service, any(b > budget for b in trace),
            bool(trace and trace[-1]))


class FixedRateQueueTests(unittest.TestCase):
    def test_equal_total_different_overflow(self):
        self.assertEqual(observable((2,2,2,2), 2, 2), (8, False, False))
        self.assertEqual(observable((8,0,0,0), 2, 2), (8, True, False))

    def test_equal_total_different_completion(self):
        self.assertEqual(observable((4,0), 2, 4), (4, False, False))
        self.assertEqual(observable((0,4), 2, 4), (4, False, True))

    def test_sufficient_peak_budget(self):
        trace = backlog_trace((8,0,0,0), 2)
        self.assertEqual(trace, (6,4,2,0))
        self.assertFalse(observable((8,0,0,0), 2, max(trace))[1])

    def test_suffix_formula_exhaustive(self):
        for service in range(1,5):
            for arrivals in product(range(4), repeat=5):
                trace = backlog_trace(arrivals, service)
                self.assertEqual(trace[-1], suffix_bound(arrivals, service))
                self.assertEqual(max(trace), max(suffix_bound(arrivals[:i], service)
                                                for i in range(1,6)))

    def test_invalid_inputs(self):
        for arrivals, service, budget in [((1,),0,0),((-1,),1,0),((1,),1,-1)]:
            with self.assertRaises(ValueError):
                observable(arrivals, service, budget)


if __name__ == '__main__':
    unittest.main()
