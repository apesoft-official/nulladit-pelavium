# PELAVIUM temporal cover-allocation baseline

**Status: exploratory synthetic simulation only. Not deployed, not a privacy proof, and not an evaluation of live NULLADIT traffic.**

## Question

Across repeated bursty activity periods, does allocating a fixed pool-wide cover budget make each wallet’s cumulative observed message count less informative about its real activity? How do equal, proportional, random-pool, and per-epoch max-min allocation compare?

## Definitions and assumptions

The denominator is synthetic share of combined emitted traffic: S/(R+S) <= 25%, equivalent to S <= R/3. Each simulated epoch uses S=floor(R/3); therefore this is a per-epoch cap, not the requested accumulated carry-forward budget. Wallets are represented by internal integer labels only. Real activity uses Pareto-distributed wallet baselines (alpha 1.45), burst/on-off multipliers, 20 epochs, 80 registrations, and 10% attrition after epoch 12. Eight wallets remain higher-volume throughout.

Compared allocation policies:

- Equal allocation: distribute the epoch budget evenly over active registrations, randomizing the remainder.
- Proportional allocation: divide cover cells in proportion to current real-message counts.
- Random pool: assign each cover cell independently to a uniformly selected active registration.
- Max-min: greedily assign each cover cell to a currently least-observed registration, randomizing ties.

Metrics aggregate each wallet’s counts over all epochs: Pearson correlation between real and observed totals; AUC for ranking the top 20% real-volume wallets using observed count; Gini coefficient of cumulative cover allocation; and fraction of all registrations that receive at least one cover cell.

## Reproduction

Run with Python 3 and no third-party packages:

    python research/experiments/pelavium_temporal_counts.py

The fixed seed is 20261202; 50 independent seeded trials use seeds 20261202 through 20261251.

## Results

| Policy | Real/observed correlation | AUC: top 20% activity | Cover-allocation Gini | Registrations receiving cover |
| --- | ---: | ---: | ---: | ---: |
| Equal | 0.9994 | 0.9991 | 0.0569 | 1.000 |
| Proportional | 0.9999 | 0.9997 | 0.4981 | 1.000 |
| Random pool | 0.9986 | 0.9979 | 0.1062 | 1.000 |
| Per-epoch max-min | 0.9937 | 0.9923 | 0.2595 | 0.943 |

In this workload, max-min produced the lowest count correlation and AUC, but both remained near 1.0. Equal allocation had the lowest cover Gini, but did almost nothing to hide cumulative activity. Proportional allocation nearly tracked real activity and had the highest cover inequality. Thus, on/off bursts and time aggregation did not remove heavy-user inference under any tested policy. Max-min’s per-epoch allocation did not guarantee that every registration received any cover over the full run.

## Bound and interpretation

With S<=R/3, if one wallet emits fraction q of real traffic, allocating all synthetic cells elsewhere still leaves that wallet with at least q/(1+1/3)=0.75q of combined observed volume. If q=0.9, its observed share is at least 67.5%. This lower bound prevents a fixed 25%-of-total budget from guaranteeing concealment of arbitrarily skewed heavy users.

The experiment observes only counts. It does not model packet timing/size, message relationships, routing, adaptive global classification, active injection/drop, collusion, endpoint compromise, rotating capability linkage, fairness across long-lived registrations, initial coverage guarantees, rewards, or privacy per byte. It also does not implement accumulated cross-epoch credits. Results do not establish PELAVIUM behavior or security.

A differential-privacy traffic shaper would need a formal adjacency definition, privacy budget/composition rule, and measured latency/bandwidth trade-off. NetShaper is a primary example of traffic shaping with configurable differential-privacy guarantees and workload/congestion adaptation; it is a comparison point, not a ready-made PELAVIUM design. Loopix uses cover traffic and Poisson mixing with delay to reason about traffic analysis against a global observer; its results likewise depend on its architecture and assumptions.

## Open questions and next step

Next, implement the specified *accumulated* pool budget with non-clawback cover credits, initial allocation to every registration as the budget accrues, and max-min allocation with randomized ties. Then test new/idle/offline accounts, joins/leaves, colluding recipients, compromised-but-still-eligible accounts, and adaptive global classifiers. Measure posterior calibration, cover-set entropy, fairness over epochs, delay, bandwidth, compute, and reward-cap invariants. Separately test expiry cohorts: the real opaque token plus exactly four non-traffic synthetic identities, hidden membership list, published domain-separated commitment/size/time, and no reward or cover budget for retirement identities.

## Primary references

- Amir Sabzi et al., [NetShaper: A Differentially Private Network Side-Channel Mitigation System](https://arxiv.org/abs/2310.06293), USENIX Security 2024. The paper studies traffic shaping that provides differential-privacy guarantees with a tunable privacy/bandwidth/latency trade-off.
- Ania Piotrowska et al., [The Loopix Anonymity System](https://arxiv.org/abs/1703.00536), USENIX Security 2017. The paper combines cover traffic and Poisson mixing and analyzes its anonymity properties under stated system and adversary assumptions.
