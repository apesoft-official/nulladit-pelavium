#!/usr/bin/env python3
"""Synthetic Bayesian stress test for hidden five-member retirement cohorts.

No wallet, identity, or network data is used. This isolates candidate
classification under explicit side-channel likelihood assumptions; it is not
a protocol simulation, privacy proof, or PELAVIUM deployment evaluation.
"""
import math
import random
import statistics

SEED = 20261202
COHORTS = 100_000
SIZE = 5


def entropy_bits(probabilities):
    return -sum(p * math.log2(p) for p in probabilities if p > 0)


def posterior(scores):
    total = sum(scores)
    return [score / total for score in scores]


def trial(rng, history=False, timing=False):
    real = rng.randrange(SIZE)
    likelihoods = [1.0] * SIZE
    for candidate in range(SIZE):
        is_real = candidate == real
        if history:
            positive = rng.random() < (0.98 if is_real else 0.01)
            # Candidate score is P(observation|real) / P(observation|decoy).
            likelihoods[candidate] *= (
                (0.98 / 0.01) if positive else (0.02 / 0.99)
            )
        if timing:
            linked = rng.random() < (0.90 if is_real else 0.10)
            likelihoods[candidate] *= (
                (0.90 / 0.10) if linked else (0.10 / 0.90)
            )
    probs = posterior(likelihoods)
    guess = max(range(SIZE), key=lambda i: probs[i])
    return guess == real, probs[real], max(probs), entropy_bits(probs)


def summarize(rng, name, history=False, timing=False):
    outcomes = [trial(rng, history, timing) for _ in range(COHORTS)]
    fields = list(zip(*outcomes))
    print(
        f"{name},{statistics.mean(fields[0]):.4f},"
        f"{statistics.mean(fields[1]):.4f},{statistics.mean(fields[2]):.4f},"
        f"{statistics.mean(fields[3]):.4f}"
    )


def main():
    rng = random.Random(SEED)
    print("scenario,top1_accuracy,mean_true_posterior,mean_max_posterior,mean_entropy_bits")
    # With no member-specific observation and a uniform prior, symmetry gives 1/5.
    print("hidden_roster_no_linkage,0.2000,0.2000,0.2000,2.3219")
    summarize(rng, "roster_visible_history_only", history=True)
    summarize(rng, "roster_visible_history_and_timing", history=True, timing=True)
    summarize(rng, "roster_visible_timing_only", timing=True)
    print(
        f"seed={SEED}; cohorts={COHORTS}; members={SIZE}; one real and four fresh decoys; "
        "equal prior; history likelihood P(+|real)=0.98, P(+|decoy)=0.01; "
        "timing-link likelihood P(+|real)=0.90, P(+|decoy)=0.10; independent channels"
    )


if __name__ == "__main__":
    main()
