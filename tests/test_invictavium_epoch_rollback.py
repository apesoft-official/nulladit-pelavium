"""Research only: abstract authorization, no cryptographic implementation."""
import unittest
from itertools import product


def accepts(domain, epoch, suite, endpoint_ok, wallet_ok, floor):
    # Boolean endpoint_ok stands for an independently verified authorization.
    # Wallet authority is deliberately not sufficient for identity changes.
    return domain == 'messaging' and epoch == floor + 1 and suite == 'hybrid' and endpoint_ok


class EpochRollbackTests(unittest.TestCase):
    def test_wallet_takeover(self):
        for domain, epoch, suite in product(('messaging','other'), range(4), ('hybrid','legacy')):
            self.assertFalse(accepts(domain, epoch, suite, False, True, 1))

    def test_context_and_downgrade(self):
        accepted = [(d,e,s) for d,e,s in product(('messaging','other'),range(4),('hybrid','legacy'))
                    if accepts(d,e,s,True,True,1)]
        self.assertEqual(accepted, [('messaging',2,'hybrid')])

    def test_replay_after_rotation(self):
        self.assertTrue(accepts('messaging',2,'hybrid',True,True,1))
        self.assertFalse(accepts('messaging',2,'hybrid',True,True,2))

    def test_rollback_counterexample(self):
        self.assertFalse(accepts('messaging',2,'hybrid',True,True,2))
        # A reverted verifier floor makes a previously valid request valid again.
        self.assertTrue(accepts('messaging',2,'hybrid',True,True,1))


if __name__ == '__main__':
    unittest.main()
