# Retirement record integrity — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL boundary](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT work, Apesoft Canada. Base a9cb25c9cc81a806a7b47d357e09ab1b2744a7a6. Implementation 7f6fc0ca23cdcf8b2ad89e7f30ca030901851084; synthetic regression 671c8296147a13312fc6990095d3586c4a5b353c; early-return refactor b27116a1e3aa1eb2b36df9f968bd11e4165347c3.

## Change and verification status

The earlier batch uniqueness check considered current participant identities and the pending retirement batch, but not previously recorded retirement members. The candidate rejects a duplicate historical member before committing a later batch, using existing in-memory records and ordinary Python set membership [1]. No new persistent data fields, cryptography, rewards, traffic policy, or production behavior. When no retirement is due, no historical set is constructed. The new synthetic unittest [2] exercises four prior-member collisions, unchanged prior records and participant state after rejection, and a valid subsequent retry. These are intended assertions, not verified passes.

[CI 47231394656](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47231394656) failed on its initial attempt and retry; both job log downloads returned HTTP 404 BlobNotFound. [CI 47231542227](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47231542227) for the refactor also failed and its job log download returned the same error. Failure cause is unknown. Do not merge or deploy. Reproduce with python -m unittest discover -s tests -v in a clean isolated checkout; verify both the new and prior tests before promotion. The previous 63-test checkpoint does not establish this candidate's correctness.

The scan requires temporary memory and work proportional to the existing historical records when retirement is due. Not benchmarked. This does not address enrollment collisions, durable identity uniqueness, cryptographic authorization, or anonymity.

## Scope and legal input

AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md reviewed. The fixture uses disposable numeric tokens and local synthetic records. No live data or new retention is introduced. Existing historical record retention and access must be independently reviewed for necessity, legal authority and custody before any integration. No legal conclusion or approval is made.

Private interface findings were reviewed separately. Existing history and ordinary-message interfaces remain distinct; compatible integration is unverified. No private implementation details are published here. NIST FIPS 203 [3] specifies ML-KEM, not an entire authenticated hybrid messaging system.

## References

1. Python Software Foundation. *Built-in Types*, Set Types — set, frozenset. Python 3.12 documentation, living reference, consulted 3 December 2026. https://docs.python.org/3.12/library/stdtypes.html#set-types-set-frozenset — ordinary set membership.
2. Python Software Foundation. *unittest — Unit testing framework*. Python 3.12 documentation, living reference, consulted 3 December 2026. https://docs.python.org/3.12/library/unittest.html — subtest and exception assertions.
3. National Institute of Standards and Technology. *Module-Lattice-Based Key-Encapsulation Mechanism Standard*. FIPS 203, 13 August 2024. https://doi.org/10.6028/NIST.FIPS.203 — ML-KEM standard; publication page lists potential errata dated 17 November 2025.

The changes and fixture are original NULLADIT work using existing project code and the Python standard library. No external code or endorsement is implied.
