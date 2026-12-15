"""Independent finite-population check of Study 01. Python 3.10+, no network."""
# SPDX-License-Identifier: Apache-2.0
import csv
import unittest
from fractions import Fraction as Q
from math import comb, fsum, log2
from pathlib import Path


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def composition(n, f):
    """Counts by number of visible identities in a uniform triple."""
    return [choose(f, i) * choose(n-f, 3-i) for i in range(4)]


def reveal(n, f, batches):
    """At least one adjacent fully visible pair, sharing the middle pulse."""
    if n < 6 or not 0 <= f <= n or batches < 0:
        raise ValueError("invalid model")
    paths = composition(n, f)
    degree = comb(n-3, 3)
    total = comb(n, 3)
    for _ in range(batches):
        survivors = [0] * 4
        for i, count in enumerate(paths):
            if count:
                row = composition(n-3, f-i)
                if sum(row) != degree:
                    raise ArithmeticError("wrong transition count")
                for j, ways in enumerate(row):
                    if i != 3 or j != 3:
                        survivors[j] += count * ways
        paths, total = survivors, total * degree
    return 1 - Q(sum(paths), total)


def channel(slots, f, q):
    """Uniform target, eight origins, public schedule, final output only."""
    info, guess = [], Q(0)
    for hidden in range(slots+1):
        weight = Q(choose(8-f, hidden)*choose(f, slots-hidden), comb(8, slots))
        no_shuffle = (1-q)**hidden
        low = (1-no_shuffle)/8
        high = low + no_shuffle
        guess += weight*high
        info.extend(float(weight*p)*log2(8*p) for p in [high] + [low]*7 if p)
    return fsum(info), guess


def records(name):
    with (Path(__file__).parent / '01' / 'data' / name).open(encoding='utf-8') as data:
        yield from csv.DictReader(data)


class Continuity(unittest.TestCase):
    def test_one_batch_and_boundary_populations(self):
        for n in range(6, 65):
            for f in range(n+1):
                self.assertEqual(reveal(n, f, 1), Q(choose(f, 6), comb(n, 6)))
                self.assertEqual(reveal(n, f, 0), 0)
                self.assertLessEqual(reveal(n, f, 1), reveal(n, f, 2))
        self.assertEqual(reveal(6, 5, 100), 0)
        self.assertEqual(reveal(6, 6, 100), 1)

    def test_shared_pulse_is_not_an_independent_redraw(self):
        self.assertEqual(reveal(8, 6, 2), Q(19, 280))
        self.assertNotEqual(reveal(8, 6, 2), 1-Q(27, 28)**2)
        for f, first in [(6, 13), (7, 4)]:
            fixed = Q(comb(f, 3), 56)
            self.assertLess(reveal(8, f, first-1), fixed)
            self.assertGreater(reveal(8, f, first), fixed)

    def test_persistent_target_table(self):
        count = 0
        for r in records('repeated.csv'):
            if r['model'] == 'full':
                p = reveal(8, int(r['visible']), int(r['batches']))
                self.assertAlmostEqual(float(p), float(r['reveal']), delta=1e-12)
                self.assertAlmostEqual(float(3*p), float(r['mi']), delta=1e-12)
                count += 1
        self.assertEqual(count, 24)

    def test_hidden_shuffle_grid(self):
        count = 0
        for r in records('results.csv'):
            if r['scenario'] == 'grid' and r['model'] in ('static', 'full'):
                info, guess = channel(6 if r['model'] == 'full' else 3, int(r['f']), Q(r['q']))
                self.assertAlmostEqual(info, float(r['mi']), delta=1e-12)
                self.assertAlmostEqual(float(guess), float(r['guess']), delta=1e-12)
                count += 1
        self.assertEqual(count, 90)

    def test_intermediate_disclosure_control(self):
        # A public first order makes the second shuffle uninformative about
        # the input conditional on the first. The one-pass answer must remain.
        single, paired = (channel(k, 4, Q(1, 2))[0] for k in (3, 6))
        self.assertGreater(single, paired)
        seen = 0
        for r in records('results.csv'):
            if r['model'] == 'full' and r['intermediate'] == '1' and \
                    r['skew'] == '0' and Q(r['marker']) == 0 and \
                    int(r['f']) == 4 and Q(r['q']) == Q(1, 2):
                self.assertAlmostEqual(single, float(r['mi']), delta=1e-12)
                seen += 1
        self.assertGreater(seen, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
