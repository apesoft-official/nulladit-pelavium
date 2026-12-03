# Local stream integrity checkpoint — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL boundary](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT experiment, Apesoft Canada. Base 0c4fc5d9b6ebb238c37a2236cf12a4031f026d49; test revision dd4736197b350da9f146ef084d5bd63880b2f933. [CI run 47210867338](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47210867338), job 144627583598, decoded logs: 61 tests in 0.744 seconds, OK. Reproduce with `python -m unittest discover -s tests -p test_local_stream_integrity.py -v`.

## Method and evidence

The existing messaging-only scheduler supplies 96 genuine-labelled and 32 cover cells across both directions. The isolated connected local socket fixture uses split and joined application writes, bounded reads and timeouts [1]. The fixture verifies byte-for-byte recovery, clean EOF and rejection of incomplete trailing cells (1, 137 and 4095 bytes). Both new tests passed. 524288 bytes sent, 524288 bytes recovered; genuine 393216 bytes, cover 131072 bytes, 25% of total, or 33.33% above the genuine-only application-byte baseline. No reward authorization records. These are exact local socket payload bytes, not TCP, TLS, IP, network headers, KEM overhead or a measured network rate. The fixture's receiver is test code, not a product parser; this tests stream read boundaries, not authenticated message fragmentation or retry/restart safety. No new size classifier, cryptographic or privacy result. The prior scheduler timing results are not end-to-end measurements.

## Release and architecture

The public scheduler still accepts opaque fixed-size test cells, and the proposed deployment module denies activation. The private candidate was inspected separately; independent approval, compatible endpoint integration and exact release evidence remain missing. No private source, paths, revisions or operational details are copied into this public note. The public client and NODSEL publication boundary were also checked. FIPS 203 standardizes ML-KEM [2], not an entire authenticated hybrid composition; candidate pins alone are insufficient. No production source, configuration, policy, dependencies, contracts or reward mechanism changed. Do not deploy.

## Legal and privacy input

AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md read at the base revision. Only deterministic synthetic bytes and aggregate byte counts are used in disposable local sockets; no live network listener, identifiers, packet capture, message contents or production telemetry. CI logs retain only synthetic counts and test results. Before a real transport integration, counsel must assess metadata custody, hosting logs, retention, cross-border handling and interception assumptions. No legal approval is inferred.

## References

1. Python Software Foundation. *socket — Low-level networking interface*. Python 3.12 documentation, living technical reference, consulted 3 December 2026. https://docs.python.org/3.12/library/socket.html — connected socket pairs, sendall, recv and EOF semantics.
2. National Institute of Standards and Technology. *Module-Lattice-Based Key-Encapsulation Mechanism Standard*. FIPS 203, 13 August 2024. https://doi.org/10.6028/NIST.FIPS.203 — ML-KEM standard; NIST's publication page notes potential errata (17 November 2025).

The fixture and measurements are original NULLADIT research using existing repository code and the Python standard library; no third-party endorsement or new cryptographic construction is implied.
