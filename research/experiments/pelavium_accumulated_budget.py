#!/usr/bin/env python3
"""Synthetic accumulated PELAVIUM cover-budget allocation baseline."""
import random
import statistics

WALLETS = 20
EPOCHS = 12
TRIALS = 1000
SEED = 20261202


def trial(seed):
    rng = random.Random(seed)
    real = [0] * WALLETS
    cover = [0] * WALLETS
    allocated = 0
    for _epoch in range(EPOCHS):
        # Persistent heavy wallet plus skewed, bursty low-volume registrations.
        for wallet in range(WALLETS):
            if wallet == 0:
                real[wallet] += rng.randint(30, 70)
            else:
                real[wallet] += (
                    rng.randint(0, 4) if rng.random() < 0.35
                    else rng.randint(1, 12)
                )
        # Cumulative hard ceiling: S <= R/3, so S/(R+S) <= 25%.
        target = sum(real) // 3
        credits = target - allocated
        # Give one initial cover cell to every as-yet-uncovered registration
        # as shared credits accrue. Random order avoids a fixed identifier bias.
        order = list(range(WALLETS))
        rng.shuffle(order)
        for wallet in order:
            if credits == 0:
                break
            if cover[wallet] == 0:
                cover[wallet] += 1
                allocated += 1
                credits -= 1
        # Spend remaining accumulated authorization by cumulative max-min.
        while allocated < target:
            least = min(real[i] + cover[i] for i in range(WALLETS))
            tied = [i for i in range(WALLETS) if real[i] + cover[i] == least]
            cover[rng.choice(tied)] += 1
            allocated += 1

    observed = [real[i] + cover[i] for i in range(WALLETS)]
    mean_r = sum(real) / WALLETS
    mean_o = sum(observed) / WALLETS
    denominator = (
        sum((x - mean_r) ** 2 for x in real)
        * sum((y - mean_o) ** 2 for y in observed)
    ) ** 0.5
    corr = (
        sum((x - mean_r) * (y - mean_o) for x, y in zip(real, observed))
        / denominator if denominator else 0.0
    )
    return (
        allocated / sum(real),
        sum(x > 0 for x in cover) / WALLETS,
        sum(x == 0 for x in cover),
        corr,
        real[0] / sum(real),
        observed[0] / sum(observed),
    )


def main():
    rows = [trial(SEED + i) for i in range(TRIALS)]
    names = (
        "synthetic_to_real_ratio",
        "registrations_ever_covered",
        "registrations_uncovered_after_12_epochs",
        "real_vs_observed_count_correlation",
        "heavy_wallet_real_share",
        "heavy_wallet_observed_share",
    )
    print("measure,mean")
    for i, name in enumerate(names):
        print(f"{name},{statistics.mean(row[i] for row in rows):.4f}")
    print(
        f"seed={SEED}; trials={TRIALS}; registrations={WALLETS}; epochs={EPOCHS}; "
        "cumulative cap S<=floor(R/3); synthetic share<=25%"
    )


if __name__ == "__main__":
    main()
