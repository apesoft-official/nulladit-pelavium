# Expiry boundary checkpoint — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL boundary](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT engineering, Apesoft Canada. Base d0ae6cb253621510fefc7ed73c51d4e20e98d1c4; correction 195de7983555405b78332ce9fe199fc39421219a; tests 9886ac883bfe4b714cb09d0dd2ea6f7575e909fc. [CI run 47222234253](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47222234253), job 144667204720: decoded logs report both new tests passed, 63 tests in 0.396 seconds, OK.

## Method and evidence

The existing pool specification requires returning activity after expiry to rotate to a new opaque epoch token. Previously, an expired token could be renewed if the retirement sweep had not yet marked it retired. The corrected research scheduler rejects at or beyond the deadline before reserving capacity or extending either directional lease, and shares the same validation across admission, renewal and repeat enrollment. First enrollment remains distinct. Tests use Python unittest [1]: four expiry/direction combinations, three rejected operations each, and assertions that directional deadlines, admission events, cover credits, reward records and retirement state remain unchanged. A before-deadline renewal and fresh-token fixture checks continued messaging and 25% cover in the inbound direction. Reproduce using python -m unittest discover -s tests -v. The existing local stream fixture again reported 96 genuine-labelled cells, 32 synthetic cells and 524288 bytes recovered.

The decision treats the deadline as inclusive, consistent with the existing retirement comparison. It does not implement cryptographic proof of token rotation or fix a production account flow. No new privacy result, transport overhead measurement or encryption test is inferred. This is not an authenticated recipient-capability expiry implementation. Independent durable state, clock semantics, enrollment authorization, token rotation and integration review remain necessary.

## Release boundary and legal input

AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md reviewed. Tests use only disposable synthetic tokens, zero-filled fixture cells and aggregate results, without live identifiers, production telemetry or new retention. No added collection, monitoring, disclosure, financial functionality, dependencies or deployment. Qualified counsel must review real token issuance, metadata custody, retention and hosting before integration. This is not legal approval.

Private candidate interfaces and the public NOMC/NODSEL boundary were reviewed separately. Candidate history and ordinary-message interfaces are distinct; future compatible integration remains unproven. ML-KEM is standardized in FIPS 203 [2], which does not establish an authenticated hybrid protocol or deployment parity. No private source or candidate revision is copied here. Do not deploy.

## References

1. Python Software Foundation. *unittest — Unit testing framework*. Python 3.12 documentation, living reference, consulted 3 December 2026. https://docs.python.org/3.12/library/unittest.html — test case, subtest and exception assertions.
2. National Institute of Standards and Technology. *Module-Lattice-Based Key-Encapsulation Mechanism Standard*. FIPS 203, 13 August 2024. https://doi.org/10.6028/NIST.FIPS.203 — ML-KEM standard; the publication page lists potential errata dated 17 November 2025.

The correction and tests are original NULLADIT work using existing repository code and the Python standard library; no external code or endorsement is implied.
