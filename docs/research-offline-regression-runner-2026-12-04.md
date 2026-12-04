# Offline regression execution — 2026-12-03 Pacific / 2026-12-04 UTC

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) is the separate deployed-source evidence boundary.

Parent: `943d27e2bd0047d769a292012be163d2ae6ce18c`. The new manifest lists all 33 Python file paths, Git blob identifiers and lengths from that exact parent tree (not the new commit). It supersedes the 29-file recovery inventory for this parent only; it does not assert that all 33 blobs have been recovered locally. Hosted run 47263169731 ended in failure with no diagnostic steps or log URL exposed. The local clone attempt again failed DNS resolution.

## Reproducible procedure

In a disposable credential-free environment with OS-enforced isolation and no external network access, place only the reviewed files named by the manifest in a separate snapshot directory. Review the exact pinned commit and test code first; never use the runner on unreviewed sources. From the reviewed tooling checkout, run:

```sh
python -B run_research_snapshot.py /path/to/disposable-snapshot docs/research-python-snapshot-943d27e.json
```

The wrapper verifies exact file membership, byte length and Git blob identifiers before and after copying to a temporary directory. It runs standard-library unittest discovery in an isolated-mode child Python interpreter with site initialization and bytecode writes disabled, without inheriting ordinary environment variables. Empty or entirely skipped suites and nonzero child status are not passes; timeout exits 124. Partial skips are reported. The suite count is discovered tests started, inclusive of skipped tests. A trusted manifest and a reviewed source tree remain necessary. This is **not** a security sandbox, network isolation mechanism, signature verification, or proof of dependency provenance. The child can access resources allowed by its OS environment; captured output and timeout are not comprehensive resource controls. No production configuration or secrets are required.

## Original NULLADIT test evidence

CPython 3.13.5, Linux local disposable fixture: 13/13 tooling tests passed in 1.272 seconds (7 new runner tests plus 6 existing verifier tests). Separately, the runner executed 10/10 tests (0 skipped) in 0.012 seconds against a five-file subset from the exact parent, byte-for-byte reconciled using Git blob identifiers: experiments/bsca_accounting.py, experiments/bsca_delivery_cost.py, tests/test_bsca_delivery_cost.py, verify_research_snapshot.py, tests/test_verify_research_snapshot.py. Six verifier tests overlap the first result. These are not 23 independent tests and are not the complete repository suite. The two new code files tested locally had Git blob IDs 1561a7cb892e9518ffd294b07c90c9de7fcbe17c and 7cd022161440ae0b1045150fe799644f3f9cd10c. No Python 3.12 execution, encrypted transport, cryptography integration, classifier experiment, new privacy result or release approval is claimed.

## Data and legal boundary

Reviewed AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md. Only disposable synthetic test data, paths, test outcomes and source identifiers were handled. No live messages, wallet identities, traffic captures, or production telemetry. No changes to collection, retention, disclosure or interception practices. For qualified Canadian counsel: actual production metadata custody/control, retention and cross-border processing remain questions requiring review before any new data flow. The repository note is not legal approval.

No changes to the existing 25% cover ceiling, authorization, encryption, reward mechanisms, financial or chain components, or release gates.

## References and provenance

The runner and fixtures are original NULLADIT work, not copied third-party code. The existing repository verifier is reused unchanged. The following institutional sources document the standard library methods, not the experimental results; no endorsement is implied. Versioned Python 3.12 documentation series first released 2 October 2023 (https://www.python.org/downloads/release/python-3120/); rolling documentation pages do not provide individual publication dates. Retrieved 3 December 2026 Pacific.

1. Python Software Foundation. *unittest — Unit testing framework*. Python 3.12 Library Reference, 2023 series. https://docs.python.org/3.12/library/unittest.html — discovery, runner results and fixture assertions.
2. Python Software Foundation. *subprocess — Subprocess management*. Python 3.12 Library Reference, 2023 series. https://docs.python.org/3.12/library/subprocess.html — subprocess invocation, environment, timeout and result semantics.
3. Python Software Foundation. *1. Command line and environment*. Python 3.12 documentation, 2023 series. https://docs.python.org/3.12/using/cmdline.html — interpreter isolation and bytecode flags.
4. Git project contributors (institutional attribution). *git-hash-object Documentation*. Git Reference Manual, rolling web edition, undated; accessed 3 December 2026 Pacific. https://git-scm.com/docs/git-hash-object — Git object identifier comparison, not cryptographic authentication.

No DOI assigned to these software manuals; stable primary URLs supplied. No additional dependencies or licenses introduced.
