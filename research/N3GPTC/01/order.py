"""Exploratory local swaps. Print exhaustive CSV to stdout, without file I/O."""
# SPDX-License-Identifier: Apache-2.0
from collections import Counter
import csv
from functools import cache
from itertools import combinations, product
import sys

N, D = 8, 64  # At most six binary choices in one ordered pair of pulses
RING = tuple(range(N))
TEAMS = tuple(combinations(RING, 3))
PAIRS = tuple((a, b) for a in TEAMS for b in TEAMS if set(a).isdisjoint(b))
UNITS = N * D


def walk(team, start, sign):
    return tuple(team[(start + sign * j) % 3] for j in range(3))


@cache
def scores(edges):
    # rows[y][x] = 64 P(final slot y | origin x, schedule).
    rows = [[D * (x == y) for x in RING] for y in RING]
    for i in edges:
        j = (i + 1) % N
        rows[i] = rows[j] = [(u + v) // 2 for u, v in zip(rows[i], rows[j])]
    assert all(sum(r) == D for r in rows)
    assert all(sum(c) == D for c in zip(*rows))
    h = sum(v * (7 - v.bit_length()) for row in rows for v in row if v)
    assert all(v & (v - 1) == 0 for row in rows for v in row)
    mi = 3 * UNITS - h
    assert mi == 3 * UNITS - 2 * D * len(edges)
    tv = N * sum(abs(row[0] - row[1]) for row in rows) // 2
    guess = sum(max(row) for row in rows)
    return mi, tv, guess


def study(group):
    @cache
    def active(team, start, sign):
        return tuple(i for i in walk(team, start, sign) if i not in group)

    single, same, opposite = [0]*3, [0]*3, [0]*3
    signs = [Counter() for _ in range(3)]
    for a, s, d in product(TEAMS, range(3), (1, -1)):
        for j, u in enumerate(scores(active(a, s, d))):
            single[j] += u
    for (a, b), s, t, d in product(PAIRS, range(3), range(3), (1, -1)):
        first = active(a, s, d)
        x = scores(first + active(b, t, d))
        y = scores(first + active(b, t, -d))
        for j in range(3):
            same[j] += x[j]
            opposite[j] += y[j]
            signs[j][(y[j] > x[j]) - (y[j] < x[j])] += 1
    n1, n2 = len(TEAMS) * 6, len(PAIRS) * 18
    assert (n1, n2) == (336, 10080)
    assert signs[0][0] == n2
    assert same == opposite  # exact averages, including TV and guess
    row = dict(visible=''.join(map(str, group)) or '-')
    for i, name in enumerate(('mi', 'tv', 'guess')):
        for a, label, n in ((single, 'single', n1), (same, 'same', n2),
                            (opposite, 'opposite', n2)):
            row[f'{name}_{label}'] = f'{a[i] / (n * UNITS):.10f}'
        if i:
            row[f'{name}_lower'] = signs[i][-1]
            row[f'{name}_higher'] = signs[i][1]
    return row


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run without optimization for checks.')
    assert scores(()) == (3 * UNITS, UNITS, UNITS)
    assert scores((0, 1))[1] == 0
    assert scores((1, 0))[1] == UNITS // 2
    rows = [study(g) for g in ((), *combinations(RING, 4))]
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
