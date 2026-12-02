# Shielded message pool experiment 004 — lattice integration and release gate

**RESEARCH ONLY — NOT DEPLOYED.** This is a static integration review of the shielded-pool research branch, not a cryptographic audit, test result, or deployment authorization.

## Current implementation boundary

The pool experiments on `research/shielded-messages` implement an isolated single-node fixture with synthetic opaque slots, local one-use grants, bounded in-memory storage, an optional SQLite fixture, replay tombstones, and fixed-width local socket-pair experiments. The existing endpoint fixture uses AES-GCM with generated fixture keys. The pool does not yet consume the authenticated hybrid message format from an independently reviewed, source-matched release.

The fixture is useful for checking local admission, padding, bounded storage, retry/replay behavior, and some negative metadata findings. It is not a network service, private-information-retrieval protocol, verified-node system, wallet-authenticated API, distributed replay system, or user messaging implementation. A node still learns its local recipient-scope groups, occupancy, request timing, and stable envelope bytes. Experiments 002 and 003 already demonstrate that fixed frame lengths do not hide repeated-envelope linkability or deterministic cover-count leakage.

## Hybrid cryptography boundary

NIST FIPS 203 standardizes ML-KEM, including ML-KEM-768, as a key-encapsulation mechanism. It establishes shared keying material; it is not itself message encryption or traffic-analysis protection. NIST SP 800-227 provides recommendations for implementing and using KEMs. A production hybrid profile must name an exact, interoperable algorithm and version, specify how classical and lattice-derived secrets are combined, bind all relevant protocol and identity context, and identify the concrete implementation/provider and its provenance.

The isolated private hybrid fixture is separate from this public pool branch. Its existence does not establish that the pool uses that cryptography, that a particular browser runtime supports the intended suite, or that a production artifact corresponds to reviewed source. Do not copy private crypto source into this public repository. Before public integration, either use an explicitly approved public implementation or publish a sanitized, licensed implementation through the established review path, with source and artifact identifiers.

## Message-size compatibility gate

The pool currently accepts only fixed 1 KiB or 16 KiB slots. Hybrid envelopes add key-encapsulation ciphertext, authenticated context, message identifiers, padding, and potentially large signatures. The separate private hybrid candidate permits larger padded plaintext buckets than either pool slot can hold once encoding and envelope overhead are included. Therefore the pool's current slot profiles cannot be assumed to carry the full hybrid envelope.

Before integration, choose and document a bounded wire format and versioned size profile. Specify the maximum application message size, padding bucket, KEM and signature fields, serialization overhead, fragmentation/chunking rules, and reassembly limits. A test must measure complete serialized frames, not only ciphertext bytes or local application payloads. Reject oversize, malformed, mixed-profile, truncated, replayed, and reordered fragments without leaking recipient existence or plaintext.

## Release gates

1. **Freeze the crypto profile.** Record exact algorithm identifiers and versions, key lifecycle, authentication/binding rules, downgrade behavior, KDF/combiner, AEAD, nonce policy, and test vectors. Confirm consistency with applicable NIST guidance and obtain independent cryptographic review.
2. **Establish source provenance.** Identify the publicly reviewable source revision, dependency lock, supported runtimes, build process, source digest, artifact digest, and release signature. Preserve the private/public boundary.
3. **Define the pool protocol.** Specify recipient-scoped retrieval, authorization, replay/idempotence, expiry, key/selector rotation, storage limits, uniform failures, and behavior across independent nodes. Do not expose enumeration or the fixture's trusted grant issuer as a public endpoint.
4. **Integrate actual hybrid envelopes.** Use only the approved source-matched hybrid implementation; do not treat the current AES-GCM endpoint fixture as lattice coverage. Test real serialized envelopes and recipient-side authenticated decryption/decoy rejection with synthetic identities.
5. **Evaluate privacy and operations.** Measure complete request and response frames, timing, repeated polls, scope/linkability, sparse traffic, multiple nodes, collusion, active injection, retries, restart, rollback, capacity, expiry, bandwidth, latency, and storage. Report negative findings and uncertainty; do not infer anonymity from fixed size or cover percentage.
6. **Pass independent review and approval.** Record code review, threat-model review, test evidence, governance decision, and exact approved source/artifact/version. Passing CI or merging a research PR is not deployment approval.
7. **Meet NODSEL publication requirements.** Publish the actual reviewed encryption implementation and versioned parameters, dependencies, test vectors, assumptions, limits, release identifiers, signed manifest and source-to-artifact mapping. NODSEL currently states that parity is unverified; do not describe this pool or lattice candidate as deployed until the mapping is established.
8. **Stage deployment separately.** Verify the signed artifact and approved release at each node, operator update control, rollback and revocation, compatibility, client handling, and telemetry/retention behavior. Start in an isolated staging network; production rollout requires its separate approval.

## Immediate next work

The next valid milestone is a public/private-safe, source-provenance review of the hybrid implementation and a frozen complete-envelope size profile. Then integrate the hybrid envelope into an isolated pool fixture and run the release-gate tests on the exact candidate commit. No user traffic, production messages, real wallet keys, live nodes, contract changes, mining, or production rollout belong in this research phase.

## Primary references

- NIST, [FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard](https://csrc.nist.gov/pubs/fips/203/final), published 13 August 2024; consult the current errata.
- NIST, [SP 800-227: Recommendations for Key-Encapsulation Mechanisms](https://csrc.nist.gov/pubs/sp/800/227/final), final publication 18 September 2025.
- [NODSEL publication boundary](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic/blob/main/README.md).

This note records research requirements only. It does not assert that the criteria are met, authorize promotion to NODSEL, approve a release, or authorize deployment.
