"""Synthetic fixed-cadence feasibility, not a deployed protocol."""
import itertools
import unittest


def missed(arrivals, slots, delay):
    """FIFO: each arrival at t must be served by t+delay inclusive."""
    pending = []
    lost = 0
    for t in range(len(arrivals)+delay):
        if t < len(arrivals):
            pending.extend([t+delay]*arrivals[t])
        del pending[:slots]
        expired = sum(d <= t for d in pending)
        lost += expired
        pending = [d for d in pending if d > t]
    return lost


def interval_feasible(arrivals, slots, delay):
    return all(sum(arrivals[a:b+1]) <= slots*(b-a+1+delay)
               for a in range(len(arrivals)) for b in range(a,len(arrivals)))


class DeadlineCapacityTests(unittest.TestCase):
    def test_burst_exceeds_capacity(self):
        self.assertEqual(missed([5], 2, 1), 1)
    def test_delay_absorbs_burst(self):
        self.assertEqual(missed([4], 2, 1), 0)
    def test_equal_totals_different_feasibility(self):
        self.assertTrue(interval_feasible([2,2,2], 2, 1))
        self.assertFalse(interval_feasible([6,0,0], 2, 1))
    def test_exhaustive_interval_criterion(self):
        for length in range(1,6):
            for arrivals in itertools.product(range(4),repeat=length):
                for slots in range(1,4):
                    for delay in range(4):
                        self.assertEqual(missed(arrivals,slots,delay)==0,
                                         interval_feasible(arrivals,slots,delay))
    def test_zero_traffic_and_zero_delay(self):
        self.assertEqual(missed([0,0],1,0),0)
        self.assertEqual(missed([2,0],1,0),1)

if __name__ == '__main__':
    unittest.main()
