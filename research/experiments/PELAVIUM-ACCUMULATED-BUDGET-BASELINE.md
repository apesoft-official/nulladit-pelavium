# PELAVIUM accumulated registered-pool budget baseline

**Status: exploratory synthetic simulation. No live traffic, wallet data, node rewards, or deployed allocator was evaluated.**

## Question

Under the registered-pool requirement, how does an accumulated shared synthetic budget behave when it accrues against a cumulative 25% synthetic share ceiling, first seeks to cover every registration, then allocates remaining authorizations by max-min observed counts?

## Definitions and assumptions

The 25% denominator is synthetic share of combined traffic: S/(R+S) <= 0.25. This is equivalent to S <= R/3, where R is cumulative genuine emitted cells and S cumulative synthetic cells. Each epoch, the synthetic authorization target is floor(R/3); the newly accrued balance is target minus previous authorizations. No authorization may exceed that cumulative target.

Twenty internal numeric labels represent registrations. Wallet 0 is persistently high-volume; the others have lower, bursty counts. Every registration is eligible; there is no compromise-status exclusion. Each epoch, newly accrued authorizations first give one cover cell to each registration with zero prior cover, in randomized order, until credits run out. Remaining budget is allocated one cell at a time to the least cumulative observed count (real + cover), with randomized tie-breaking. This is a synthetic model of an allocation rule, not a production design.

## Reproduction

    python research/experiments/pelavium_accumulated_budget.py

Python 3, no third-party packages. Fixed seed 20261202; 1,000 trials with seeds 20261202 through 20262201.

## Results

| Metric | Mean |
| --- | ---: |
| Synthetic / real ratio | 0.3331 |
| Registrations receiving at least one cover cell | 1.0000 |
| Registrations still uncovered after 12 epochs | 0.0000 |
| Pearson correlation: cumulative real vs observed counts | 0.9954 |
| Heavy wallet share of real traffic | 0.3483 |
| Heavy wallet share of observed traffic | 0.2617 |

The measured synthetic/real ratio is consistent with the ceiling S/R <= 1/3, corresponding to 25% of combined traffic. In this workload, accumulated credits eventually covered every registration, and max-min allocation reduced the heavy wallet’s observed share. Still, the overall count correlation remained 0.9954: the allocation did not make traffic counts independent of activity.

This result is workload-specific and does not prove fairness or privacy. The high-volume wallet emitted about 34.83% of real cells and remained about 26.17% of combined observed cells. A finite fixed cover budget cannot promise zero correlation under skew.

## Limits and protocol invariants not tested

- The model assumes registrations stay active and eligible for all 12 epochs. Joins, leaves, offline accounts, collusion, compromised devices, and rotating unlinkable epoch capabilities are not modeled.
- It measures cumulative counts only; no packet timing, size, route, interaction relationships, classifier posterior, entropy, delay, bandwidth, latency, compute, or privacy-per-byte measures are included.
- The one-cell initial sweep is not an all-wallet simultaneous guarantee: if accrued credits are fewer than uncovered registrations, some remain uncovered until later epochs.
- No retirement cohort or reactivation lifecycle is modeled.
- No reward accounting is implemented. Any future compensation model must separately enforce coordinator-authorized cells, authenticated replay-resistant expiring delivery receipts, operator assent, governance-approved rates/witness rules, and a cumulative reward ceiling no greater than the authorized synthetic budget. It must not conflate cover delivery with genuine-human Proof-of-Service.
- No mining is activated, and no deployment or security conclusion follows from these results.

## Findings and next step

Accumulating a shared budget allows coverage to accrue over time while respecting the 25% ceiling. The immediate fairness limitation is budget scarcity: when the pool has many registrations but little accrued budget, “cover every registration” cannot happen at once. Randomized first coverage avoids deterministic identifier preference but creates waiting-time disparities. Max-min by cumulative observed count did not erase the high-volume user’s signal.

Next, vary registrations and activity skew; add joins/leaves/offline periods, compromised-but-eligible members, and rotating epoch capabilities; report per-wallet wait time and cumulative fairness. Then compose the allocator with the abandoned-token two-year minimum, runway extensions that never claw back granted time, hidden five-member retirement cohorts, and explicit reward-cap invariants.

## Related primary research

- Amir Sabzi et al., [NetShaper: A Differentially Private Network Side-Channel Mitigation System](https://arxiv.org/abs/2310.06293), USENIX Security 2024. Studies traffic shaping with formal differential-privacy guarantees and bandwidth/latency trade-offs; it does not validate this allocation model.
- Ania Piotrowska et al., [The Loopix Anonymity System](https://arxiv.org/abs/1703.00536), USENIX Security 2017. Analyzes cover traffic and Poisson mixing under its specified architecture and adversary model; those guarantees do not transfer automatically to PELAVIUM.
- Torben P. Pedersen, [Non-Interactive and Information-Theoretic Secure Verifiable Secret Sharing](https://doi.org/10.1007/3-540-46766-1_9), CRYPTO 1991. Relevant to the separate retirement-cohort commitment question, not to traffic allocation.
