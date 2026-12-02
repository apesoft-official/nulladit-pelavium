# PELAVIUM v1 Shielded Pool

**RESEARCH ONLY — ISOLATED SYNTHETIC STAGING CANDIDATE — NOT PRODUCTION.**

## Fixed v1 rule

PELAVIUM v1 makes an independent cover decision for every active transmission opportunity in each direction:

- outbound submission: synthetic with probability `0.25`;
- inbound discovery: synthetic with probability `0.25`;
- decisions use independent random-source state;
- 25% is an expected probability, not exactly one quarter of every finite batch;
- quiet periods are not filled to a constant rate by this candidate.

The candidate uses 4,096-byte opaque cells. Genuine ciphertext must be padded to that size before entering the pool. Synthetic cells use the same outer byte length. The local genuine/synthetic label exists only for tests and client-side accounting and is not serialized.

## Privacy boundary

The node must not receive plaintext, ratchet keys, an outer synthetic marker, a public sender-recipient relationship, or pool-wide enumeration authority. Retrieval remains recipient-scoped. Genuine and cover cells must receive the same observable status, expiry, rate-limit class, and deletion behavior.

This design does not prove anonymity. Equal length alone does not make traffic indistinguishable: timing, route selection, TLS records, request direction, errors, retransmission, endpoint behavior, and low-traffic periods may still classify cells. A production claim requires adversarial classifier tests against complete wire captures and independent review.

## Resource and abuse boundary

- Maximum 240 emitted cells per direction per client in a 60-second research window.
- Cover selection never consumes or discards a queued genuine cell.
- Unknown directions, unpadded genuine cells, invalid cover output, and exhausted budgets fail closed.
- Synthetic cells, test traffic, and decoys are never eligible Proof-of-Service delivery or mining evidence.
- The experiment uses synthetic accounts and messages only and records no IP address, wallet, contact, device identifier, or message content.

## Staging boundary

The current model is suitable for an isolated reproducible experiment. It is not yet integrated into the NULLADIT client composer, gateway, Frankfurt node, NODSEL, mining, or production contracts. Promotion requires a canonical encrypted cell format, recipient-scoped selector design, replay protection, retention/deletion enforcement, browser and node interoperability, complete traffic-capture distinguishability testing, source-to-artifact provenance, independent security review, and separate deployment approval.
