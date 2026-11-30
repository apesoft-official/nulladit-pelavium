"""Synthetic state/entropy tests; not a cryptographic construction."""
from collections import Counter
from itertools import product
from math import log2
import unittest

class IndependentIdentityModel(unittest.TestCase):
    def test_joint_entropy(self):
        for mode, expected in [('shared', 4), ('independent', 8), ('one_fixed', 4)]:
            pairs = [(a, a if mode == 'shared' else b if mode == 'independent' else 0)
                     for a, b in product(range(16), repeat=2)]
            counts = Counter(pairs)
            self.assertEqual(-log2(max(counts.values()) / len(pairs)), expected)
            self.assertEqual(len(counts), 2**expected)

    def test_rollback(self):
        for anchored in (False, True):
            counts = Counter()
            for msg_sig, wallet_sig, domain, suite, epoch, restored in product((False, True), repeat=6):
                local_epoch = 0 if restored else 1
                required_epoch = 1 if anchored else local_epoch
                ok = msg_sig and domain and suite and int(epoch) == required_epoch
                if ok:
                    counts['total'] += 1
                    counts['wallet_only'] += not msg_sig
                    counts['old_epoch_after_restore'] += restored and not epoch
                    counts['cross_domain'] += not domain
                    counts['downgrade'] += not suite
            self.assertEqual(counts['total'], 4)
            self.assertEqual(counts['old_epoch_after_restore'], 0 if anchored else 2)
            for key in ('wallet_only', 'cross_domain', 'downgrade'):
                self.assertEqual(counts[key], 0)

if __name__ == '__main__':
    unittest.main()
