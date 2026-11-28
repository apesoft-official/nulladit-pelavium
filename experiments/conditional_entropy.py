"""RESEARCH ONLY — NOT DEPLOYED. Finite classical probability model; not an RNG."""
from collections import defaultdict
from fractions import Fraction
from math import log2

def guessing_probability(rows, transform):
    """Rows are (x, y, public_side_information, probability).
    Return exact optimal classical guessing probability of transform(x,y)|side.
    """
    masses = defaultdict(Fraction)
    total = Fraction(0)
    for x, y, side, weight in rows:
        weight = Fraction(weight)
        if x not in (0, 1) or y not in (0, 1) or weight < 0:
            raise ValueError("invalid distribution")
        masses[side, transform(x, y)] += weight
        total += weight
    if total != 1:
        raise ValueError("distribution must sum to one")
    best = defaultdict(Fraction)
    for (side, value), mass in masses.items():
        best[side] = max(best[side], mass)
    return sum(best.values(), Fraction(0))

def correlated_bits(equal_probability, reveal_x=False):
    """Fair marginals with controlled dependence, optionally reveal x."""
    p = Fraction(equal_probability)
    if not 0 <= p <= 1:
        raise ValueError("invalid correlation")
    return [(x, y, x if reveal_x else None,
             (p if x == y else 1-p)/2)
            for x in (0,1) for y in (0,1)]

def min_entropy(p_guess):
    if not 0 < p_guess <= 1:
        raise ValueError("invalid guessing probability")
    return -log2(p_guess)
