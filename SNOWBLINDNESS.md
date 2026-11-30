# Snowblindness: Pooled Envelopes and Cover Traffic

**Status: research concept only. The PELAVIUM envelope pool is deferred and is not deployed.**

## Summary

Encryption can protect a message's contents while leaving network observers able to infer traffic patterns. Visible envelope timing, size, routing, and stable identifiers may help an observer estimate which accounts communicate.

Snowblindness is a PELAVIUM research concept for reducing that inference. It proposes mixing real, encrypted messages with decoy envelopes in a shared pool, so an observer has less confidence that a given envelope represents a human conversation between particular accounts. The snowstorm is a metaphor for ambiguity in a busy stream; it is not a security proof or a guarantee of anonymity.

The design described here is a hypothesis and set of engineering requirements. It is not a description of an implemented or live service.

## Problem: encryption does not hide every relationship

An encrypted payload can remain unreadable while transport metadata remains observable. Depending on the protocol and deployment, an observer may see when an envelope appears, how large it is, which relay handles it, where it is routed, and whether activity repeats between the same network identities.

Repeated observations can support timing correlation or relationship analysis even when message contents are protected. Snowblindness targets this traffic-analysis layer. It is complementary to content encryption, not a replacement for it.

## Proposed envelope-pool model

The concept uses a shared stream or pool of encrypted envelopes that are available for recipient retrieval. The pool would contain a mixture of:

1. **Real message envelopes** created by messaging accounts.
2. **Node-generated cover envelopes** that add traffic unrelated to a human message.
3. **Wallet-generated decoy envelopes** addressed to randomized recipients.
4. **Recipient-side decoys** mixed into retrieval results so that an observer cannot infer that every retrieved envelope was a human-to-human exchange.

The intended observer sees a stream of envelopes whose origin and purpose are difficult to classify. A real envelope should not carry an easily observable marker that distinguishes it from a decoy. Clients may recognize and discard decoys locally, but that local handling must not create a network-visible signal that identifies them.

"Waiting to be read" means waiting for authorized recipient retrieval. It does not mean that ordinary accounts or untrusted nodes may enumerate or read the pool. Pool access must remain recipient-scoped, consistent with the access boundaries in the [PELAVIUM constitution](CONSTITUTION.md).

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

## Scholarly context and attribution

Cover traffic and delayed mixing have been studied in anonymous communication systems, notably Loopix [1]. That work motivates evaluating timing, volume, active manipulation and offline retrieval rather than treating encrypted content as sufficient to protect communication relationships. Snowblindness is a distinct PELAVIUM research concept: its proposed envelope model and classifier-based evaluation are project-specific design choices, not a reproduction of Loopix. No Loopix code, security proof, or performance result is incorporated or claimed here. A comparison to prior work does not imply endorsement.

The project-specific cover fraction and fixed-size envelope hypotheses require independent measurement; frame size equality does not address timing, routing or repeated-retrieval linkage. This document remains a proposal, not a report of a deployed system.

### References

1. Ania M. Piotrowska, Jamie Hayes, Tariq Elahi, Sebastian Meiser, and George Danezis. *The Loopix Anonymity System*. Proceedings of the 26th USENIX Security Symposium (USENIX Security 17), Vancouver, BC, August 2017, pp. 1199–1216. USENIX Association. https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/piotrowska
