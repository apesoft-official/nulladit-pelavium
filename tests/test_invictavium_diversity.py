import itertools
import unittest

# Boolean capabilities: EVM, lattice, hash-based, common verifier.
# True means the adversary can defeat the modeled component.
def unauthorized(required, failures, verifier=False):
    return verifier or all(failures[i] for i in required)


class DiversityModel(unittest.TestCase):
    def test_all_failure_sets(self):
        cases = list(itertools.product((False, True), repeat=4))
        counts = [sum(unauthorized(pair, c[:3], c[3]) for c in cases)
                  for pair in ((0,), (0, 1), (1, 2))]
        self.assertEqual(counts, [12, 10, 10])

    def test_evm_failure_with_trusted_verifier(self):
        cases = [(True, l, h) for l, h in itertools.product((False, True), repeat=2)]
        self.assertEqual([sum(unauthorized(pair, c) for c in cases)
                          for pair in ((0,), (0, 1), (1, 2))], [4, 2, 1])

    def test_common_failure_and_downgrade(self):
        self.assertTrue(unauthorized((1, 2), (False, False, False), True))
        self.assertFalse(unauthorized((1, 2), (True, True, False)))
        self.assertTrue(unauthorized((1,), (True, True, False)))

if __name__ == '__main__':
    unittest.main()
