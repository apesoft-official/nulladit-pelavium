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

## Status

Experimental research hypothesis. No scientific novelty, independent audit, deployed protection or security guarantee is claimed. Promotion requires independently reviewed evidence, NOMC compatibility, NODSEL deployed-source provenance and applicable constitutional approvals. No production changes are authorized by this document.
