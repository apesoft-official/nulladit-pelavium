# VORTICAVIUM — The Expanding Cryptographic Wormhole Hypothesis

**Ephemeral Cryptographic Transit Architecture**  
Apesoft Canada · NULLADIT — Inviolable Conversations  
Research initiated December 1, 2026 (Pacific time)

*The passage expands faster than its past can be pursued. When the journey ends, the passage ceases to exist.*

## Abstract

VORTICAVIUM investigates whether a temporary authenticated cryptographic passage can migrate historical conversations between independently authorized devices while dynamically lengthening through successive cryptographic states, retiring prior states and consuming its own authorization. The founder's wormhole analogy is the central research hypothesis, not a claim about physical spacetime or established cryptographic security.

## The problem

A user signing into another device needs historical continuity without granting an intermediary permanent decryption authority. Wallet ownership alone cannot authorize recovery of plaintext. A source device or separately protected recovery mechanism must possess the history. Nodes, including founding and verified operators, are untrusted for confidentiality.

## Expanding passage

Formation binds the source, destination, account, purpose, protocol, nonce, expiry and transfer manifest into an authenticated transcript. Strengthening requires independently authenticated classical and lattice-based key establishment, without classical-only fallback. Expansion advances authenticated encryption epochs while historical data moves. Contraction consumes segment-specific permissions; collapse permanently invalidates the session and erases ephemeral secrets where the platform permits.

The proposed cumulative state-count model is L(t)=L0 exp(kt). This is a hypothesis to compare against fixed-rate and bounded adaptive schedules, not a required implementation or proven advantage. A practical implementation must cap rate, memory, CPU, outstanding data and session lifetime. State count is not a measure of cryptographic bits of security. A fast one-way ratchet alone cannot heal compromise of its current state; fresh independent authenticated secrets are needed for post-compromise recovery.

## Temporal asymmetry and falsifiability

Investigate whether accelerating state evolution reduces the exposure window for transient endpoint compromise relative to an equal-resource conventional ratchet. Compare compromised bytes, time to recovery after adversarial access ends, throughput, latency, energy, synchronization failures and memory. Evaluate passive capture separately: an adversary can retain all ciphertext indefinitely, so confidentiality cannot depend on a race. Continuous endpoint compromise defeats the proposed recovery property. The hypothesis is weakened if acceleration gives no meaningful improvement at matched computational cost, or worsens reliability.

## Device authorization and blockchain independence

A narrowly scoped wallet signature can initiate a transfer request; an existing trusted device must independently authorize the destination and authenticate fresh key material. A gasless signature is the initial research default, not an on-chain transaction. The receiving endpoint must verify an authenticated manifest and import only its own authorized history. Never transfer long-term identity keys or live conversation ratchet states merely to migrate history. New-device enrollment for future messaging is a separate protocol. Consistent with INVICTAVIUM, a broken Ethereum signature scheme must not suffice to recover history.

## Relay and collapse

Relays receive ciphertext only, with bounded recipient-scoped capabilities. They may delay, reorder, drop, replay or retain traffic. Completion requires authenticated endpoint confirmation and durable session invalidation; interruption or expiry must not revive old authorization. Erasing local secrets cannot guarantee deletion from backups, swap, crash dumps or hostile relays. Metadata and availability are separate research problems. If all authorized devices and recovery secrets are lost, recovery is impossible by design.

## Experimental program

First model lifecycle, bounded accelerating epochs, authorization consumption and fail-closed transitions using synthetic data. Then develop an isolated authenticated hybrid transfer implementation with reviewed cryptographic libraries, transcript binding, authenticated chunks, persistent replay protection, endpoint recovery semantics and interoperability tests. Benchmark fixed versus accelerating schedules at matched resource budgets. No live data, contracts, mining rewards or production endpoints are authorized.

## Technical foundations (reading list, not proof of novelty)

- NIST FIPS 203, ML-KEM: https://doi.org/10.6028/NIST.FIPS.203
- NIST FIPS 204, ML-DSA: https://doi.org/10.6028/NIST.FIPS.204
- RFC 5869, HKDF: https://www.rfc-editor.org/rfc/rfc5869
- Signal Double Ratchet specification: https://signal.org/docs/specifications/doubleratchet/
- Signal Sesame multi-device session management: https://signal.org/docs/specifications/sesame/

## Founder-directed research extension — December 2, 2026

NULLADIT's founder developed the following project-specific terminology and hypotheses during the December 1–2 research session. Attribution records the origin within this project; it does not assert priority over established cryptography, traffic-analysis research or physics.

- **Cryptothermal Singularities:** individual cryptographic refresh states surrounded by their own uniform Cryptothermal Radiation, with independent authenticated fresh-secret input, domain-separated protection and retirement boundaries.
- **Cryptothermal Radiation:** a synthetic radiation layer designed to conceal the wormhole's internal cryptographic activity from external observers. The inspiration is Stephen Hawking, *Particle Creation by Black Holes* (1975), https://doi.org/10.1007/BF02345020 ; encrypted padding and traffic analysis have existing cryptographic precedent, including RFC 8446 section 5.4.
- **Exact Transit Principle:** only the exact manifest-bound bytes sent by the authorized source and expected by the independently authenticated receiver are eligible for import. Verify authenticated commitments, lengths, sequence, destination and completeness; reject substitution, insertion, truncation and replay.
- **Concealed Throat Principle:** the endpoints privately agree on genuine transfer capacity and the internal authorization bottleneck. An external observer should not know for sure how many genuine bytes may pass through the wormhole or which singularity is narrowest before collapse; the stronger goal is for recorded observations to remain uninformative even afterward. The public capacity class and total traffic budget may remain visible.
- **Stochastic Singularity Principle:** investigate a cryptographically randomly selected count with maximum minus minimum at least four (initial research range 8–12). This is a founder-selected experimental parameter, not a proven security threshold. The count, refresh boundaries, true completion and throat position should be concealed within the external cover envelope.
- **Dual event horizon:** internally consume authorization and retire history-transfer secrets; externally continue bounded harmless cover emissions without history payload after internal collapse. Never retain the history secret simply to sustain cover traffic.

The aspiration is observational independence: I(S;R | P)=0 for protected internal state S, explicitly specified external radiation observations R and public capacity class P. This would prevent inference beyond the observer's prior within that model, regardless of computational power. It does not establish information-theoretic secrecy of actual ciphertext, protection against endpoint compromise, or security against every quantum algorithm. A malicious relay's own private observations require a separate threat model. Uniform frame lengths alone are insufficient: timing, count, direction, retries, errors and termination must also be investigated.

### Evidence and limitations

[Experiment 010](https://github.com/apesoft-official/nulladit-pelavium/blob/bf68d89220a4e37601f0371594f84825ed77318f/research/vorticavium/EXPERIMENT-010-STOCHASTIC-SINGULARITIES.md) records 18 passing simulation assertions over 10,000 synthetic passages. Under deliberately identical external observation tuples, majority classification accuracies were 20% for count, 10.50% for throat index, and 6.71% each for length class and internal completion. These are empirical prior-guessing baselines in a constructed model, not independent real-network or cryptographic validation. Visible termination revealed length in the modeled workload. Modeled uniform traffic used approximately 2.61 times early-stop traffic. At equal average refresh count, variable scheduling did not outperform balanced fixed-rate on mean exposure. This is a useful research milestone, not an established scientific breakthrough.

### Research commitment

No inability to prove security against every conceivable attacker excuses abandoning rigorous testing. Assume public protocol knowledge, recorded emissions, hostile nodes, repeated statistical observations and powerful future computation. Seek explicit security definitions, formal analysis where feasible, reviewed primitives and increasingly demanding isolated adversarial tests. Publish negative findings and measurable resource costs alongside positive results. Do not promise invulnerability or treat failure to break a fixture as proof of security.

V1 remains evenly spaced fixed-rate and both devices must be online; no offline archives or node-held history keys. Additional bounded bandwidth is acceptable for occasional history transfers. Cryptothermal Radiation, stochastic singularities and concealed-throat experiments are research candidates only. No production promotion or deployed NODSEL changes are authorized.

## Status

Experimental research hypothesis. No scientific novelty, independent audit, deployed protection or security guarantee is claimed. Promotion requires independently reviewed evidence, NOMC compatibility, NODSEL deployed-source provenance and applicable constitutional approvals. No production changes are authorized by this document.
