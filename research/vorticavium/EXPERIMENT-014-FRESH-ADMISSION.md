# VORTICAVIUM — Experiment 014: Fresh independent device approval after rollback
December 2, 2026 — research only; not deployed.

## Hypothesis and threat model
Following Experiment 013, a recorded authorization must not reopen a passage after restoration of a pre-admission database snapshot. A new in-memory challenge with independently authenticated endpoint responses should prevent this specific recorded-transcript replay, assuming fresh OS randomness, pinned device identities, a restarted verifier with fresh volatile state and no current access to either signing key. This is not arbitrary rollback resistance or a formal proof. Compare against a single-use SQLite ledger alone.

## Scientific foundations
- Hisa-aki Shinkai and Sean A. Hayward, Fate of the first traversible wormhole: Black-hole collapse or inflationary expansion, 16 August 2002, https://doi.org/10.1103/PhysRevD.66.044005 . Their numerical physical model exhibits instability and collapse under perturbations. Software analogy: a passage should not reopen from stale state merely because persistent state has been restored.
- Eric Rescorla, TLS 1.3, August 2018, RFC 8446, section 8, https://www.rfc-editor.org/rfc/rfc8446.html#section-8 . Replay risks when freshness and shared state are absent inspire challenge-bound admission; this fixture is not TLS.
- Stephen Hawking, Particle Creation by Black Holes, August 1975, https://doi.org/10.1007/BF02345020 . Physical inspiration for Cryptothermal Radiation, not evidence of software observational independence or secrecy.

## Executed isolated regression
Python cryptography 46.0.4, SQLite, actual Ed25519 signatures, synthetic history digest only. Ten unittest cases passed in 0.096 seconds. Two negative controls intentionally demonstrate limitations. No production credentials or history.

| Case | Observed outcome |
|---|---|
| Ledger-only admission after restoring earlier snapshot | Duplicate accepted (negative control) |
| Fresh challenge, two valid device signatures | Accepted; replay rejected |
| Restore pre-admission snapshot, recreate verifier, replay recorded message | Rejected |
| Substitute old signatures onto fresh challenge | Rejected |
| Both devices generate new signatures for same ID after restore | Accepted (negative control: not global exactly-once) |
| Missing independent device signature | Rejected; challenge consumed |
| Challenge expiry | Rejected |
| Logical clock rollback before issue time | Rejected |
| Manifest substitution | Rejected |
| Fresh approvals with duplicate ID and intact ledger | Rejected |

Private tested source blob SHA-1 7077b8a730b1bb88d38bdcc5ef54c4e5186085da matches the committed source. Public allowlist: this aggregate report only; no private code, keys, signatures, device IDs, history, or environment secrets included. This run did not execute a dedicated secret scanner or independent review.

## Boundaries and next experiment
This fixture uses injected logical time and local test signers; no network liveness, hybrid key establishment, durable external freshness anchor, concurrent challenge handling, memory erasure, transport or integrated atomic import. A restored running process or automated fresh signing after rollback is outside the successful replay test. Both devices need independently enforced consent and fresh ephemeral keys; signatures alone are not decryption authority. Next test actual authenticated online endpoint liveness and bind the fresh challenge to the hybrid key-confirmation and Exact Transit transcript. The standalone fixture is not an authorization implementation for release.

No new hidden-throat measurements or matched-resource acceleration comparison; prior experiments 001–003 found no general advantage. V1 remains fixed-rate, online-only, with no node-held history keys or persistent relay archive; research on acceleration and Cryptothermal Singularities remains separate. No deployment, on-chain changes, NODSEL promotion or independent audit.
