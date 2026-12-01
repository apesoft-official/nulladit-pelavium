"""Research only: finite synthetic cross-epoch metadata correlation model."""
import unittest
from itertools import product
from test_invictavium_joint_observation import mutual_information


def transition_model(reuse=False, expose_mask=False):
    rows = []
    for initial, changed, r, s in product(range(2), repeat=4):
        second_mask = r if reuse else s
        transcript = (initial ^ r, initial ^ changed ^ second_mask)
        if expose_mask:
            transcript += (r ^ second_mask,)
        rows.append((changed, transcript))
    return rows


class TransitionPrivacyTests(unittest.TestCase):
    def test_single_epoch_does_not_reveal_change(self):
        rows = transition_model(reuse=True)
        for i in range(2):
            self.assertAlmostEqual(mutual_information([(x, y[i]) for x, y in rows]), 0)

    def test_reused_mask_reveals_transition(self):
        rows = transition_model(reuse=True)
        self.assertTrue(all(x == (y[0] ^ y[1]) for x, y in rows))
        self.assertAlmostEqual(mutual_information(rows), 1)

    def test_independent_epoch_masks_hide_transition_in_model(self):
        self.assertAlmostEqual(mutual_information(transition_model()), 0)

    def test_disclosed_mask_relation_reintroduces_leakage(self):
        self.assertAlmostEqual(mutual_information(transition_model(expose_mask=True)), 1)
