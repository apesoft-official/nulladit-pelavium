"""RESEARCH ONLY — NOT DEPLOYED. Original synthetic budget regressions."""
from fractions import Fraction
import unittest

from experiments.bsca_accounting import Counts
from experiments.bsca_delivery_cost import reconcile_cover_checkpoints


def checkpoint(real_out, cover_out, real_in, cover_in, sizes=(4096, 4096)):
    return Counts(real_out, cover_out, real_in, cover_in, *sizes)


class CoverCheckpointTests(unittest.TestCase):
    def test_credit_carries_across_idle_and_offline_intervals(self):
        checkpoints = [checkpoint(2, 0, 0, 0), checkpoint(3, 0, 0, 0),
                       checkpoint(3, 0, 0, 0), checkpoint(3, 1, 0, 0),
                       checkpoint(3, 1, 6, 1)]
        self.assertEqual(reconcile_cover_checkpoints(checkpoints), (0, 1))
        self.assertEqual(reconcile_cover_checkpoints(checkpoints[:2]), (1, 0))
        self.assertEqual(checkpoints[-1].total_bytes(), 45056)

    def test_global_share_can_hide_directional_violation(self):
        for invalid in (checkpoint(0, 1, 3, 0), checkpoint(3, 0, 0, 1)):
            self.assertEqual(Fraction(invalid.overhead_bytes(), invalid.total_bytes()),
                             Fraction(1, 4))
            with self.assertRaisesRegex(ValueError, "directional cover budget"):
                reconcile_cover_checkpoints([invalid])

    def test_final_valid_totals_do_not_erase_earlier_invalid_checkpoint(self):
        for invalid, final in ((checkpoint(2, 1, 0, 0), checkpoint(3, 1, 0, 0)),
                               (checkpoint(0, 0, 2, 1), checkpoint(0, 0, 3, 1))):
            self.assertEqual(reconcile_cover_checkpoints([final]), (0, 0))
            with self.assertRaisesRegex(ValueError, "directional cover budget"):
                reconcile_cover_checkpoints([invalid, final])

    def test_each_cumulative_counter_cannot_move_backwards(self):
        opening = checkpoint(6, 2, 6, 2)
        for closing in (checkpoint(5, 1, 6, 2), checkpoint(6, 1, 6, 2),
                        checkpoint(6, 2, 5, 1), checkpoint(6, 2, 6, 1)):
            with self.subTest(closing=closing):
                with self.assertRaisesRegex(ValueError, "backwards"):
                    reconcile_cover_checkpoints([opening, closing])

    def test_fixed_positive_sizes_and_nonempty_input(self):
        with self.assertRaisesRegex(ValueError, "checkpoint"):
            reconcile_cover_checkpoints([])
        with self.assertRaisesRegex(ValueError, "aggregate Counts"):
            reconcile_cover_checkpoints([None])
        for sizes in ((0, 4096), (4096, 0)):
            with self.assertRaisesRegex(ValueError, "positive"):
                reconcile_cover_checkpoints([checkpoint(0, 0, 0, 0, sizes)])
        with self.assertRaisesRegex(ValueError, "sizes changed"):
            reconcile_cover_checkpoints([checkpoint(0, 0, 0, 0),
                                         checkpoint(3, 1, 3, 1, (8192, 4096))])
        self.assertEqual(reconcile_cover_checkpoints([checkpoint(0, 0, 0, 0)]), (0, 0))

    def test_exhaustive_small_cumulative_grid(self):
        valid = rejected = 0
        for real_out in range(7):
            for real_in in range(7):
                for cover_out in range(4):
                    for cover_in in range(4):
                        counts = checkpoint(real_out, cover_out, real_in, cover_in)
                        # Independent exact ratio oracle, including empty directions.
                        allowed = all(not (r + c) or Fraction(c, r + c) <= Fraction(1, 4)
                                      for r, c in ((real_out, cover_out), (real_in, cover_in)))
                        if allowed:
                            credits = reconcile_cover_checkpoints([counts])
                            self.assertTrue(all(c >= 0 for c in credits))
                            valid += 1
                        else:
                            with self.assertRaises(ValueError):
                                reconcile_cover_checkpoints([counts])
                            rejected += 1
        self.assertEqual((valid, rejected), (144, 640))
