# SPDX-License-Identifier: MIT
# Copyright (c) 2026 NULLADIT (Apesoft Canada)
"""Exact distributions for a synthetic degraded binary observation channel."""

from collections import defaultdict
from fractions import Fraction
from math import isclose, log2


def joint_observations(endpoint_error, observer_error):
    distribution = defaultdict(Fraction)
    for signal in (0, 1):
        for endpoint_flip, endpoint_probability in (
            (0, 1 - endpoint_error), (1, endpoint_error),
        ):
            receiver = signal ^ endpoint_flip
            for observer_flip, observer_probability in (
                (0, 1 - observer_error), (1, observer_error),
            ):
                recorder = receiver ^ observer_flip
                distribution[signal, receiver, recorder] += (
                    Fraction(1, 2) * endpoint_probability * observer_probability
                )
    assert sum(distribution.values()) == 1
    return distribution


def conditional_entropy(distribution, observation):
    marginal = defaultdict(Fraction)
    paired = defaultdict(Fraction)
    for outcomes, probability in distribution.items():
        marginal[outcomes[observation]] += probability
        paired[outcomes[0], outcomes[observation]] += probability
    return -sum(
        float(probability) * log2(float(probability / marginal[value]))
        for (_, value), probability in paired.items() if probability
    )


def main():
    endpoint_error = Fraction(1, 16)
    def binary_entropy(error):
        return -float(error) * log2(float(error)) - float(1 - error) * log2(float(1 - error))

    for observer_error in (Fraction(0), Fraction(1, 8), Fraction(1, 2)):
        distribution = joint_observations(endpoint_error, observer_error)
        receiver_uncertainty = conditional_entropy(distribution, observation=1)
        recorder_uncertainty = conditional_entropy(distribution, observation=2)
        gap = recorder_uncertainty - receiver_uncertainty
        cascade_error = endpoint_error + observer_error - 2 * endpoint_error * observer_error
        target = binary_entropy(cascade_error) - binary_entropy(endpoint_error)
        print(f"observer_flip={observer_error!s:<3} conditional_entropy_gap={gap:.12f}")
        assert isclose(gap, target, abs_tol=1e-12)
    print("Synthetic controls passed. No physical entropy measured.")


if __name__ == "__main__":
    main()
