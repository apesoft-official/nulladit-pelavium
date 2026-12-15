# Nulladit's 3Gold Pelavium Traffic Standard (N3GPTC)

**Apesoft Canada · 3Gold research specification · 15 December 2026**

**RESEARCH ONLY — NOT DEPLOYED.** N3GPTC is a candidate for the experimental PELAVIUM shielded-pool programme, not a production networking profile. See [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) for the separate deployed-encryption transparency project. No production changes, reward activation or governance authorization are implied by this publication.

## Scientific studies

[Study 01 · When does a second pulse protect a communication relationship?](01/PAPER.md) · [PDF](01/N3GPTC-Study-01.pdf) · [Data and reproduction](01/README.md)

In an eight-origin synthetic model with hidden mixing and a final-only observer, a disjoint pair reduced expected leakage from 0.653 to 0.090 bits per target. The gain disappeared when the intermediate order was visible. In a separate persistent-target model, repeated batches reversed the comparison with a fixed team. Direction reversal alone gave no mean improvement under either tested mixing law. This working paper awaits external replication and review.

## Objective

Reduce information about communication relationships by considering encrypted pooled traffic at the level of a logical circle, rather than treating a particular visible carrier as the origin of a human message. The central source is a conceptual aggregation point, not a requirement for a centralized physical server. Rim positions represent candidate carrier or operator roles, not geographical locations. A carrier may return traffic to itself, and an account may send to itself; neither case is excluded.

The hypothesis builds on [PELAVIUM v1](../../PELAVIUM-V1-SHIELDED-POOL.md), retaining the separation between genuine human-message service and synthetic cover activity. Observing a circle, a rotating team or a returned cell does not, by itself, establish anonymity.

## Requirements under study

* **Three gold operators per pulse.** A logical pulse has a three-member operator team. Consecutive teams must be disjoint and reverse their processing direction around the circle. At least six distinct eligible operator identities are needed; the studied pool had eight. Distinct keys do not establish independent controllers.
* **Two pulses per batch.** One team begins a batch and a different team finishes it on the following pulse. Intermediate state is not recipient delivery. Self-addressed cells follow the same logical requirement as other cells.
* **Authenticated continuity.** The candidate calls for fresh authenticated per-pulse key material, phase separation, binding of the two pulse contexts, and recipient confirmation only after both stages. Duplicate, stale, incomplete or inconsistent state must not be treated as a successful delivery.
* **Proportionate access.** Wallet authentication establishes account control only. It does not authorize unrelated pool inspection. Recipient access must be scoped to the appropriate capability; no identity disclosure or account-level traffic enumeration is required. Verified node privileges are separate and subject to least privilege.
* **Aggregate service accounting.** The synthetic study used a 75% ordinary / 25% cover mix per direction. It is an experimental pool-wide ratio; the existing PELAVIUM cover budget is a ceiling, not proof of human demand. Synthetic activity does not qualify as genuine-message Proof-of-Service. Any separately rewarded cover service requires bounded authorization and evidence, governance approval and voluntary operator acceptance. Neither a message nor an eligible service receipt independently proves a human's identity or intent. No rewards were issued in the reported study.

These are proposed research requirements, not a public wire-format specification or a deployable implementation. The implementation must not be promoted on the strength of this document alone.

## Mathematical result: disjoint team membership

Model eight distinct operators. Sample a uniform three-element set A and then a uniform three-element set B from its complement. For a fixed group F of f operators, the probability that F contains all selected operators is

* one pulse: C(f,3) / C(8,3);
* a two-pulse batch: C(f,6) / C(8,6),

with C(f,k) = 0 for f < k.

There are C(8,3) × C(5,3) = 560 ordered disjoint team pairs. Their six-element unions are uniform because each union has the same number of ordered splits. Thus five fixed operators cannot contain the entire six-member pair under these assumptions. The result concerns **membership only**, not resistance to actual traffic correlation, cryptanalysis, key compromise or collusion that changes over time. Reversing direction does not change the set-theoretic result; disjoint membership is responsible for that difference.

| Fixed participants | Entire single team | Entire paired team |
| ---: | ---: | ---: |
| 3 | 1/56 | 0 |
| 5 | 10/56 | 0 |
| 6 | 20/56 | 1/28 |
| 7 | 35/56 | 1/4 |
| 8 | 1 | 1 |

The [standalone open-source verifier](verify_membership.py) exhaustively enumerates the mathematical model and tests these identities. It contains no transport, actual account records, network operations, credentials or reward mechanism. It is not the private paired-pulse implementation.

## Previously reported isolated research measurements

The private synthetic research checkpoint reported the following matched results on a single host. These are project-generated historical results, not independently reproduced by the public verifier or measured on live NULLADIT traffic.

| Measurement | Single-pulse control | Paired-pulse N3GPTC |
| --- | ---: | ---: |
| Synthetic device confirmations | 1,024 / 1,024 | 1,024 / 1,024 |
| Self-addressed synthetic jobs | 128 | 128 |
| Logical schedule positions | 128 | 129 |
| Application bytes per cell, including board copies | 60,004 | 82,472 |
| Rewards issued | 0 | 0 |

The paired-pulse run reported zero premature confirmations, 128 disjoint team changes and 128 direction reversals. The reported application-byte increase is approximately 37.4%; transport overhead, bootstrap, key distribution, retries and real-world latency were not included. The private checkpoint reported 523 passing Python tests and a separate passing JavaScript reconciliation check. Those implementation tests are not included or rerun here.

## Limits and review gates

* Logical pulses do not establish real-world timing indistinguishability or a decentralized physical topology.
* Independent uniform selection, independent controllers and complete well-defined records are assumptions of the membership model. Private observations, known routes, correlated accounts, compromised endpoints, timing, malicious operators, active interference, and cross-pulse collusion can invalidate inference about relationship privacy.
* The original implementation experiment used classical cryptography and did not establish post-quantum security, independent operator control, distributed crash recovery, rollback safety, actual service eligibility, or production compatibility.
* Full delivery, availability, privacy, bandwidth economics, storage retention, retries, and interoperability need separately designed and reviewed field tests. Failure to finish both pulses must not be represented as confirmed service.
* Use only synthetic accounts, keys and traffic for public research. Treat any prospective traffic metadata, enrollment records, receipts, logs and combined records as potentially identifying. Require a documented purpose, least-privilege access, minimization, retention/deletion review and appropriate counsel review before actual collection. Follow the [Canadian-law research baseline](../../docs/legal/weekly-2026-11-29.md) and the [engineering constitution](../../CONSTITUTION.md). This is not a legal conclusion or a deployment authorization.

## Public reproducibility

From the repository root:

```sh
python3 research/N3GPTC/verify_membership.py
```

The verifier requires only the Python standard library. It checks all 560 ordered team pairs, all 256 fixed subgroups, uniform union multiplicity and the exact combinatorial probabilities. It does not claim to verify encryption or an operational anonymity guarantee.

The public research specification and standalone verifier are provided under the repository's [Apache License 2.0](../../LICENSE). The full proprietary implementation, production configurations, operational records and private research history are intentionally outside this publication.
