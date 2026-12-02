# PELAVIUM pool-wide cover budget and user credits

**RESEARCH ONLY — DESIGN PROPOSAL — NOT IMPLEMENTED OR DEPLOYED.**

## Founder-directed hypothesis

Allocate the nominal 25% synthetic-traffic budget across the eligible wallet population over time. The design goal is to reduce the correlation between a wallet's genuine message activity and the activity visible to an external observer. A policy that gives every wallet the same number of cover cells, or that makes cover strictly proportional to each wallet's current genuine-message count, may leave high-activity wallets distinguishable.

“Credit everyone accordingly” is provisionally interpreted here as giving each eligible wallet a non-transferable, non-cash cover-budget credit balance that accrues by epoch. It is not NULL22, a service reward, proof-of-service evidence, a payment, or a gate on legitimate recipient claims. The PELAVIUM constitution excludes synthetic traffic from Proof-of-Service rewards and prohibits node-imposed fees for legitimate claims. A token reward or a change to that policy would need a separate governance and legal review.

## Define the budget before measuring it

The 25% target must state its denominator. This proposal uses the provisional pool-wide target:

`synthetic cells / (genuine cells + synthetic cells) = 0.25`

in expectation over a declared epoch and direction. That corresponds to synthetic cells equal to one third of genuine cells. Report realized ratios and uncertainty for finite epochs; do not promise exactly 25% in every batch.

Keep outbound and inbound budgets separate unless a tested model justifies sharing them. A per-client probability is not the same as a pool-wide allocation policy. The current isolated v1 scheduler makes independent cover decisions at each active transmission opportunity, has per-client resource caps, and does not fill quiet periods. It therefore does not implement the cross-wallet activity-hiding hypothesis.

## Candidate allocation to evaluate

1. Accrue the same base cover-credit allowance to every eligible wallet at each epoch, independently of its current message count. Include quiet and low-volume wallets in synthetic-slot assignment when they are online and opted in.
2. Allocate the finite shared cover-slot budget using a randomized, capped scheduler that considers each wallet's accumulated *cover allocation deficit* across prior epochs, rather than its current genuine-message count. Specify expiry, rollover, joins, leaves, and offline behavior before simulation.
3. Do not let an operator or server learn plaintext, contacts, message content, private keys, or a public real-versus-synthetic label. Keep accounting content-blind and minimize retained per-wallet state. Analyze whether even the eligibility or credit state leaks activity.
4. Keep real delivery reliable: cover scheduling may not consume, delay beyond the approved bound, or discard a queued genuine message. Synthetic cells never count as genuine delivery, human activity, mining evidence, or rewards.
5. Compare equal-per-wallet cover, cover proportional to real volume, independent random pool allocation, the cumulative-deficit credit scheduler, and a no-cover baseline.

This is an experiment plan, not an approved protocol or economic mechanism.

## Falsifiable evaluation

Use generated synthetic wallets only. Include uniform, Zipf-like/heavy-tailed, bursty, quiet, new, departing, and intermittently offline users; repeat under passive, global, and adaptive observers with timing, size, direction, and endpoint observations. Evaluate single epochs and long histories.

Report at least:
- correlation between each wallet's genuine count and visible count;
- attacker classification accuracy for wallet activity and envelope type, compared with a prior-only baseline;
- posterior uncertainty or an explicitly defined anonymity metric;
- allocation fairness and cumulative credit balances;
- synthetic share by direction and epoch;
- missed/delayed genuine deliveries;
- bandwidth, latency, queue, storage, and client resource costs;
- confidence intervals and negative results.

Test joint transcripts, not only marginal size or timing. A random allocation may average out in long histories and reveal per-wallet rates. A fixed global 25% budget cannot guarantee equal visible activity for an arbitrarily skewed population: if the budget is insufficient to pad the high-volume tail, report which users and workloads remain distinguishable instead of claiming zero correlation. Increasing cover, batching or shaping has measurable cost and may require a separately approved budget.

## Prior work

- Nelson and Askarov, “With a Little Help from My Friends: Transport Deniability for Instant Messaging,” arXiv:2202.02043 (2022), https://arxiv.org/abs/2202.02043. Its trace model uses padded, indistinguishable transport cells and explicit trusted-contact/behavior assumptions.
- Nelson, Pagnin and Askarov, “Metadata Privacy Beyond Tunneling for Instant Messaging,” arXiv:2210.12776 (revised 2024), https://arxiv.org/abs/2210.12776. It formalizes metadata privacy for deniable traffic and evaluates a proof of concept.
- Piotrowska et al., “The Loopix Anonymity System,” arXiv:1703.00536 (2017), https://arxiv.org/abs/1703.00536. It combines cover traffic and delay, and analyzes global network observation.
- Sabzi et al., “NetShaper: A Differentially Private Network Side-Channel Mitigation System,” arXiv:2310.06293 (2023), https://arxiv.org/abs/2310.06293. It studies traffic shaping with a configurable privacy/overhead tradeoff.

These systems motivate comparisons; none establishes this allocation policy or PELAVIUM security.

## Release boundary

No change to production wire format, client, gateway, Frankfurt node, NODSEL, contracts, mining, rewards, or governance is proposed here. Any future integration requires reproducible experiments, threat-model review, client/node interoperability, source-to-artifact provenance, independent security review, and separate deployment approval.