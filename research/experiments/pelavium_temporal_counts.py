#!/usr/bin/env python3
"""Synthetic temporal count-leakage baseline for PELAVIUM cover allocation.

No network traffic or user data is used. This is an exploratory count-only
simulation, not a privacy proof or model of deployed PELAVIUM.
"""
import math
import random
import statistics

SEED = 20261202
REPETITIONS = 50
WALLETS = 80
EPOCHS = 20
PARETO_ALPHA = 1.45
POLICIES = ("equal", "proportional", "random", "max_min")


def pearson(xs, ys):
    x_bar = sum(xs) / len(xs)
    y_bar = sum(ys) / len(ys)
    numerator = sum((x - x_bar) * (y - y_bar) for x, y in zip(xs, ys))
    denominator = math.sqrt(
        sum((x - x_bar) ** 2 for x in xs)
        * sum((y - y_bar) ** 2 for y in ys)
    )
    return numerator / denominator if denominator else 0.0


def rank_auc(labels, scores):
    positives = [score for label, score in zip(labels, scores) if label]
    negatives = [score for label, score in zip(labels, scores) if not label]
    wins = sum(
        (positive > negative) + 0.5 * (positive == negative)
        for positive in positives
        for negative in negatives
    )
    return wins / (len(positives) * len(negatives))


def largest_remainder(weights, total):
    if total == 0:
        return [0] * len(weights)
    weight_sum = sum(weights)
    raw = [total * weight / weight_sum for weight in weights]
    result = [int(value) for value in raw]
    order = sorted(
        range(len(weights)),
        key=lambda i: raw[i] - result[i],
        reverse=True,
    )
    for i in order[: total - sum(result)]:
        result[i] += 1
    return result


def gini(values):
    total = sum(values)
    count = len(values)
    if total == 0:
        return 0.0
    ordered = sorted(values)
    weighted = sum((i + 1) * value for i, value in enumerate(ordered))
    return 2 * weighted / (count * total) - (count + 1) / count


def one_trial(seed):
    rng = random.Random(seed)
    baseline = [rng.paretovariate(PARETO_ALPHA) for _ in range(WALLETS)]
    real = [[0] * WALLETS for _ in range(EPOCHS)]
    active = [[True] * WALLETS for _ in range(EPOCHS)]

    # Bursty on/off message counts. Last eight wallets leave after epoch 12.
    for epoch in range(EPOCHS):
        for wallet in range(WALLETS):
            if wallet >= 72 and epoch >= 12:
                active[epoch][wallet] = False
                continue
            burst = rng.choice([0.15, 0.4, 1, 1, 1, 2.2, 4.0])
            if rng.random() < 0.78:
                real[epoch][wallet] = int(round(baseline[wallet] * burst * 2))
        # Keep eight persistent higher-volume wallets in the workload.
        for wallet in range(8):
            real[epoch][wallet] = max(
                real[epoch][wallet], int(round(baseline[wallet] * 4))
            )

    observed = {policy: [0] * WALLETS for policy in POLICIES}
    cover = {policy: [0] * WALLETS for policy in POLICIES}

    for epoch in range(EPOCHS):
        eligible = [i for i in range(WALLETS) if active[epoch][i]]
        counts = [real[epoch][i] for i in eligible]
        real_total = sum(counts)
        # S/(R+S) <= 25% is equivalent to S <= R/3.
        synthetic_budget = real_total // 3
        allocations = {policy: [0] * WALLETS for policy in POLICIES}

        if eligible:
            equal = [synthetic_budget // len(eligible)] * len(eligible)
            remainder = synthetic_budget % len(eligible)
            for position in rng.sample(range(len(eligible)), remainder):
                equal[position] += 1
            for wallet, amount in zip(eligible, equal):
                allocations["equal"][wallet] = amount

            proportional = largest_remainder(counts, synthetic_budget)
            for wallet, amount in zip(eligible, proportional):
                allocations["proportional"][wallet] = amount

            for _ in range(synthetic_budget):
                allocations["random"][rng.choice(eligible)] += 1

            # Greedy max-min by current epoch observed count; randomized ties.
            for _ in range(synthetic_budget):
                minimum = min(
                    real[epoch][wallet] + allocations["max_min"][wallet]
                    for wallet in eligible
                )
                tied = [
                    wallet for wallet in eligible
                    if real[epoch][wallet] + allocations["max_min"][wallet]
                    == minimum
                ]
                allocations["max_min"][rng.choice(tied)] += 1

        for policy in POLICIES:
            for wallet in eligible:
                observed[policy][wallet] += (
                    real[epoch][wallet] + allocations[policy][wallet]
                )
                cover[policy][wallet] += allocations[policy][wallet]

    cumulative_real = [
        sum(real[epoch][wallet] for epoch in range(EPOCHS))
        for wallet in range(WALLETS)
    ]
    top_wallets = set(
        sorted(range(WALLETS), key=lambda i: cumulative_real[i], reverse=True)[:16]
    )
    labels = [wallet in top_wallets for wallet in range(WALLETS)]

    return {
        policy: (
            pearson(cumulative_real, observed[policy]),
            rank_auc(labels, observed[policy]),
            gini(cover[policy]),
            sum(amount > 0 for amount in cover[policy]) / WALLETS,
        )
        for policy in POLICIES
    }


def main():
    trials = [one_trial(SEED + index) for index in range(REPETITIONS)]
    print("policy,corr_real_observed,auc_top20,gini_cover,coverage_fraction")
    for policy in POLICIES:
        means = [
            statistics.mean(trial[policy][metric] for trial in trials)
            for metric in range(4)
        ]
        print(policy + "," + ",".join(f"{value:.4f}" for value in means))
    print(
        f"seed={SEED}; repetitions={REPETITIONS}; wallets={WALLETS}; "
        f"epochs={EPOCHS}; Pareto alpha={PARETO_ALPHA}; "
        "per-epoch synthetic cap=floor(real/3); synthetic share <=25%; "
        "10% leave after epoch 12; count-only"
    )


if __name__ == "__main__":
    main()
