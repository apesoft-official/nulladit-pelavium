# PELAVIUM v1 Shielded Pool

**RESEARCH ONLY — ISOLATED SYNTHETIC STAGING CANDIDATE — NOT PRODUCTION.**

## Accumulated pool rule

PELAVIUM v1 uses one hard cover budget per direction across the whole registered pool. It does not give every wallet the same immediate padding and does not make cover proportional to a wallet's current activity.

- Outbound and inbound budgets are independent.
- Every three genuine cells accrue one synthetic-cell authorization, keeping synthetic traffic at or below 25% of the combined emitted total.
- Unused capacity accumulates and may be spent during a later quiet interval.
- Every registered wallet is represented by a short-lived opaque registration token. A wallet inside its rolling coverage period remains eligible, including a wallet that may be compromised. Compromise suspicion is not an exclusion signal.
- Authenticated account activity rolls the deadline forward. The period is never shorter than two years. Available cover-budget runway may extend a newly granted period, up to the research maximum, but a later budget decline never shortens time already granted.
- An abandoned wallet silently ages out only after that deadline. This does not block its ordinary messaging account or publicly label it abandoned; returning activity must rotate to a new opaque epoch token.
- As budget becomes available, every currently covered token receives initial cover. Later cover goes to the covered token with the lowest cumulative observed-cell count; ties use independent random state per direction.
- The model accepts opaque 32-byte tokens, not raw wallet addresses.

This is bounded max-min mitigation. It spends scarce cover where it reduces pool skew instead of automatically spending more on an already-busy account. It does **not** prove that all activity becomes uncorrelated. A fixed 25% budget cannot erase arbitrary differences in genuine volume. Eliminating those differences may require a larger or adaptive budget, constant-rate sending, added delay, or a combination of them.

## Private retirement cohorts

When a rolling period finally expires, the scheduler retires the real opaque token with exactly four newly generated synthetic opaque identities. The five members are shuffled into one retirement cohort. Only a domain-separated commitment, cohort size and retirement time are exposed by the research interface; the member list and the real/synthetic classification are not serialized.

The four retirement identities do not create cover cells, consume the 25% traffic budget, establish registered accounts or earn node rewards. Their only role is to prevent an individual public retirement record from identifying which retired identity represented a human-controlled wallet. Creating four publicly distinguishable identities at the moment of retirement would not provide that protection, so the model does not publish them. This commitment design is a hypothesis until unlinkability, commitment lifecycle, later reactivation and external-observer attacks are independently evaluated.

## Node cover-delivery rewards

Nodes may receive a separately classified reward for delivering authorized synthetic cells, but never beyond the synthetic-cell budget:

1. The scheduler issues one unique, expiring opaque authorization for each budgeted cover cell.
2. A reward requires a privacy-preserving recipient retrieval receipt bound to the direction, node identity, authorization and opaque participant token. Merely storing or forwarding cover to an abandoned wallet is not rewardable.
3. The authorization is consumed atomically and cannot be replayed.
4. The rewarded-cell count is constrained to be no greater than the scheduler's emitted cover-cell count.
5. A separately configurable per-token, per-epoch cap prevents one registration from consuming an unsustainable share of cover rewards.
6. Node-created, duplicate, expired, unauthenticated, unretrieved or unscheduled decoys earn nothing.

The executable model uses a two-year minimum rolling coverage period, a ten-year research maximum, one extra day per whole accumulated cover credit per covered registration, one-hour reward-authorization expiry and a default four rewarded cover cells per opaque token per epoch. These are conservative research parameters, not an approved production rate. Granted time never shrinks. The model enforces expiry, authorization, retrieval-receipt, replay, global-budget and per-token caps through a pluggable receipt verifier. It does not define the production signature format, NULL22 rate, epoch length, witness rule or governance authority. Those must be bound in the release manifest and approved before activation. This proposed cover-service category changes the current no-reward research rule; code alone does not amend governance or existing node terms.

## Cell and privacy boundary

The candidate uses 4,096-byte opaque cells. Genuine ciphertext must be padded to that size. Synthetic cells use the same outer byte length. The genuine/synthetic label, opaque participant token, reward authorization and fairness counters are local accounting metadata and are not serialized into the cell.

An opaque token is not automatically anonymous. Production requires unlinkable issuance, bounded epoch rotation, Sybil controls that do not expose legal identity, and evidence that redemption cannot be correlated back to wallet registration, source address or earlier epochs. The node must not receive plaintext, ratchet keys, an outer synthetic marker, a public sender-recipient relationship, or ordinary pool-wide enumeration authority. Retrieval remains recipient-scoped.

Equal length and fair allocation are not anonymity proofs. Timing, routes, TLS records, source addresses, eligibility changes, errors, retransmission, endpoint behavior, compromised relays and low-traffic periods may still classify cells. Production claims require adversarial classifier tests against complete wire captures and independent review.

## Data minimization and retention assumptions

The isolated experiment processes only synthetic 32-byte participant tokens, per-direction aggregate counters, 32-byte cover authorizations, synthetic node identifiers and test delivery receipts. Their purposes are limited to fair scheduling, budget enforcement, replay rejection and capped reward accounting. It does not process message content, real wallet addresses, IP addresses, contacts, device identifiers or locations.

A production design must make rolling renewal and token rotation unlinkable across epochs, expire participant tokens and fairness counters at a documented boundary, retain retirement and consumed-authorization commitments only for their defined audit, reward-dispute and replay windows, and delete raw receipts when settlement and any valid preservation duty end. Coverage expiry and retirement cohorts must not become public inactivity signals. Access must be purpose-limited and auditable. Whether production receipt processing or traffic measurement engages Canadian privacy, interception, record-retention, tax or payment obligations requires qualified Canadian legal review; this research model is not that approval.

## Resource and staging boundary

- Maximum 240 emitted cells per direction in a 60-second isolated research window.
- Cover never consumes or discards a queued genuine cell.
- Unknown directions, raw wallet identifiers, unpadded cells, invalid cover output, unenrolled or retired tokens, repeated retirement identities, invalid or missing retrieval receipts, expired authorizations, replays, per-token caps and exhausted budgets fail closed.
- The experiment uses synthetic accounts and messages only and records no IP address, wallet, contact, device identifier or message content.

The executable model proves accumulated credits, a 25%-of-total hard cap, current-registration inclusion without compromise filtering, a non-shrinking two-year minimum rolling limit, budget-based extension, five-member committed retirement cohorts, least-observed allocation, random tie-breaking, fixed-size serialization, retrieval-before-reward, authorization expiry, per-token reward caps and replay bounds. It does not prove traffic-analysis resistance, unlinkable renewal/retirement or production integration.

The model is not yet integrated into the NULLADIT client composer, gateway, Frankfurt node, NODSEL, mining or production contracts. Promotion requires a canonical encrypted cell format, unlinkable registration tickets, recipient-scoped selectors, receipt signatures and expiry, replay protection, retention/deletion enforcement, browser and node interoperability, classifier testing, source-to-artifact provenance, governance approval, independent security review and separate deployment approval.
