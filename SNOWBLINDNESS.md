# Snowblindness: Pooled Envelopes and Cover Traffic

**Status: research concept only. The PELAVIUM envelope pool is deferred and is not deployed.**

## Summary

Encryption can protect a message's contents while leaving network observers able to infer traffic patterns. Visible envelope timing, size, routing, and stable identifiers may help an observer estimate which accounts communicate.

Snowblindness is a PELAVIUM research concept for reducing that inference. It proposes mixing real, encrypted messages with decoy envelopes in a shared pool, so an observer has less confidence that a given envelope represents a human conversation between particular accounts. The snowstorm is a metaphor for ambiguity in a busy stream; it is not a security proof or a guarantee of anonymity.

The design described here is a hypothesis and set of engineering requirements. It is not a description of an implemented or live service.

## Problem: encryption does not hide every relationship

An encrypted payload can remain unreadable while transport metadata remains observable. Depending on the protocol and deployment, an observer may see when an envelope appears, how large it is, which relay handles it, where it is routed, and whether activity repeats between the same network identities.

Repeated observations can support timing correlation or relationship analysis even when message contents are protected. Snowblindness targets this traffic-analysis layer. It is complementary to content encryption, not a replacement for it. As related prior work, Loopix [1] studies cover traffic and randomized message delays against network observers. Its results are specific to its own architecture and threat model and do not transfer automatically to PELAVIUM.

## Proposed envelope-pool model

The concept uses a shared stream or pool of encrypted envelopes that are available for recipient retrieval. The pool would contain a mixture of:

1. **Real message envelopes** created by messaging accounts.
2. **Node-generated cover envelopes** that add traffic unrelated to a human message.
3. **Wallet-generated decoy envelopes** addressed to randomized recipients.
4. **Recipient-side decoys** mixed into retrieval results so that an observer cannot infer that every retrieved envelope was a human-to-human exchange.

The intended observer sees a stream of envelopes whose origin and purpose are difficult to classify. A real envelope should not carry an easily observable marker that distinguishes it from a decoy. Clients may recognize and discard decoys locally, but that local handling must not create a network-visible signal that identifies them.

"Waiting to be read" means waiting for authorized recipient retrieval. It does not mean that ordinary accounts or untrusted nodes may enumerate or read the pool. Pool access must remain recipient-scoped, consistent with the access boundaries in the [PELAVIUM constitution](CONSTITUTION.md).


## PELAVIUM v1 accumulated 25% pool-cover candidate

The revised v1 research candidate uses a pool-wide budget instead of making cover proportional to a wallet's current activity. Every three genuine cells accrue one synthetic authorization, keeping synthetic cells at or below 25% of combined emitted traffic. Unspent capacity carries into later quiet periods.

All registered wallets remain in the allocation set through opaque registration-epoch tokens, including accounts that may be compromised. As budget accrues, every token receives initial cover; later cover targets the least-observed token with randomized tie-breaking. This reduces avoidable skew but cannot make arbitrarily different genuine rates identical under a fixed 25% budget.

Each scheduled cover cell receives a unique expiring reward authorization. A node reward requires a verified, replay-resistant recipient retrieval receipt and rewarded cover can never exceed scheduled cover or the per-token epoch cap. Merely storing cover for an abandoned wallet earns nothing. The production receipt signature, expiry, witness policy, NULL22 rate and governance authority remain undefined and unapproved. This is a proposed separate cover-service category, not genuine-message Proof-of-Service.\n\nCoverage uses a non-shrinking rolling limitation period of at least two years. Current budget runway may extend a newly granted period, but cannot claw back granted time. On expiry, the real opaque token is retired inside a commitment with exactly four synthetic opaque identities. Only the commitment, cohort size and time are exposed; the four retirement identities generate no traffic and no rewards. This construction is meant to avoid publishing which retired token represented a person, but remains a research hypothesis pending linkability attacks and independent review.

The executable model uses fixed 4,096-byte opaque cells, separate per-direction state, a 240-cell per-direction 60-second research cap, no serialized classification marker, and fail-closed reward authorization consumption. See [PELAVIUM v1 Shielded Pool](PELAVIUM-V1-SHIELDED-POOL.md) and [the tests](tests/test_pelavium_v1.py).

Equal size, fair allocation and bounded rewards are not anonymity proofs. Timing, routes, source addresses, TLS records, failures, retransmission and endpoint behavior remain classifier inputs. The model is isolated synthetic research and is not Frankfurt, NODSEL, mining or production integration.

## Bidirectional 50/50 amount-randomization hypothesis

For every synthetic outgoing submission and every synthetic incoming discovery in the offline research model, make a fresh independent fair-coin decision: with probability 1/2, replace the event's abstract amount with a random draw from the configured valid domain; otherwise retain its synthetic baseline amount. Use the same rule in both directions. Do not serialize or expose the randomization decision. This is a per-event probability, not a claim that precisely half of each finite batch or half of all network traffic will be synthetic.

The amount is an abstract research variable. This proposal does not alter genuine message contents, actual payload length, or the network wire format. The simulation uses seeded pseudorandomness for repeatability and is not suitable as production randomness.

The intended question is whether this makes the amount less useful to an observer as a signal. A 50/50 coin alone does not answer that question: if the randomized values, event timing, direction, byte sizes, or volumes differ from genuine activity, classifiers may still infer which amounts carry meaning. Measure amount-only and combined-metadata inference separately for outgoing submission and incoming discovery; compare each result with a prior-only baseline and publish uncertainty and negative results. Do not claim that the feature prevents reliable inference without evidence under a defined adversary model.

## Encryption and envelope consistency

The research direction is hybrid elliptic-curve and lattice-based cryptography. A future implementation would need to select exact algorithms, parameters, key lifecycle, authentication, padding, versioning, and migration behavior before making a post-quantum security claim.

Hybrid encryption and cover traffic solve different problems:

- **Hybrid encryption** aims to protect envelope contents under the selected cryptographic assumptions.
- **Cover traffic and pooling** aim to make the sender, recipient, or human purpose of a visible envelope less inferable.

For the pool to help, real and decoy envelopes need comparable visible structure, size, timing patterns, and routing behavior. Stable sender fields, signatures, error responses, or client behavior could otherwise reveal which envelopes are genuine. Authentication must be designed without exposing a stable identity to every observer of the pool.

## Intended privacy effect

If real and decoy envelopes are sufficiently similar from the attacker's viewpoint, seeing an envelope should provide weaker evidence that two humans communicated. Wallet-generated decoys can be sent to randomized recipients; node-generated traffic can increase background activity; and recipients can retrieve a mixture of real and decoy envelopes.

This provides **probabilistic ambiguity**, not proof that an observed message came from a bot or a human. A capable observer may still make inferences from timing, traffic volume, network topology, endpoint behavior, or information obtained outside the pool. If an attacker can inspect the decrypted contents or compromise an endpoint, cover traffic cannot conceal what that endpoint reveals.

## Threat model and limitations

The initial evaluation should consider:

- A passive observer monitoring one relay or several network links.
- A global passive observer correlating timing and volume across the network.
- Colluding or compromised nodes that share their observations.
- Active attackers who delay, drop, replay, tag, or inject envelopes.
- Low-traffic periods where the anonymity set is small.
- Compromised clients, device keys, or recipient accounts.
- Distinguishability caused by envelope size, padding, retrieval timing, signatures, errors, or decoy-generation patterns.

Snowblindness does not by itself prevent endpoint compromise, traffic-volume analysis, global timing correlation, node collusion, censorship, denial of service, or inference from information shared outside NULLADIT. Cover traffic can also consume bandwidth, storage, power, and user attention. These costs must be measured and bounded.

## Engineering and evaluation requirements

Before a pool implementation can be considered for integration, research should define and test:

- A precise adversary model and the metadata visible at each node and network boundary.
- A canonical envelope format with padding and no stable public sender-recipient identifiers.
- Recipient-scoped retrieval that does not reveal whether unrelated accounts or messages exist.
- Decoy generation and selection rules that resist classification and abuse.
- Replay protection, integrity checks, rate limits, storage bounds, and failure behavior.
- Batching, delay, and retrieval policies, including the privacy-latency tradeoff.
- Bandwidth and storage overhead under quiet and busy traffic conditions.
- Distinguishability testing against classifiers and correlation attacks.
- Reproducible simulations and adversarial tests, with negative results published.
- An explicit key-management and migration plan for the selected hybrid cryptography.

A larger pool does not automatically create a stronger anonymity set. The work must measure whether an observer can distinguish genuine and decoy envelopes under stated assumptions, and report where the model fails.

## Status boundary

The PELAVIUM pool remains **deferred, experimental, and not deployed**. The separate NULLADIT temporary-wallet hybrid messaging integration test passed in an isolated research fixture, but it did not exercise this pool, relationship envelopes, or synthetic cover traffic. See the [hybrid messaging integration update](HYBRID-MESSAGING-INTEGRATION-UPDATE-2026-11-29.md).

No post-quantum deployment, anonymity guarantee, or production privacy feature should be inferred from this concept document. Any future adoption requires a functional implementation, independent review, reproducible attack evaluation, source-to-release provenance, and the applicable NULLADIT approval process.

## Research attribution and provenance

[1] establishes a prior peer-reviewed example of cover traffic and Poisson mixing, including self-injected loops and empirical evaluation. PELAVIUM's proposed shared envelope pool, four envelope classes, recipient-scoped access rules and the Snowblindness metaphor are project-specific design proposals, not results reproduced from Loopix. This document does not claim to implement Loopix or inherit its security analysis. No third-party code is imported by this documentation change. Any future reuse must identify the exact upstream version and applicable license.

## References

[1] Ania M. Piotrowska, Jamie Hayes, Tariq Elahi, Sebastian Meiser, and George Danezis. (August 2017). *The Loopix Anonymity System*. 26th USENIX Security Symposium (USENIX Security 17), USENIX Association, Vancouver, BC, pp. 1199–1216. ISBN 978-1-931971-40-9. [Publisher record and bibliography](https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/piotrowska).
