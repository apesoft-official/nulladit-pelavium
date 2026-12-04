# Strict regression completeness — 4 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** See [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) for deployed-evidence policy.

The preceding runner accepted partially skipped suites and expected failures if unittest reported success. This pass requires a nonempty suite, equal discovered/executed counts, zero skips, zero expected failures, and successful unittest status. An optional `--expected-tests N` checks a separately reviewed expected count before invoking test methods (discovery imports modules). A count alone does not prove identity or coverage of individual cases. The complete 36-file Python-only inventory is pinned at [497c718](research-python-snapshot-497c718.json); it is not a complete checkout or independently approved trust root.

Local Python 3.13.5: `python -B -m unittest discover -s tests -v` in a disposable four-file directory, 12/12 passed in 1.346 s (7 existing runner tests, 5 new completeness tests). No skips. Tested runner blob b3f227a28907842d3a92a26b38f93fc7dbb69857, new test blob c27813e4b386a28432dd6cc3f74efff9d26765d5, verifier blob 5167aaa05475b80e2e8417682d9f6ecff8d0979e and existing runner-test blob 7cd022161440ae0b1045150fe799644f3f9cd10c. Not full scheduler verification; direct clone failed DNS and prior hosted run 47269811030 returned failure with no steps/log URL. No new dependencies.

The original NULLADIT tests use synthetic fixtures. The Python Software Foundation documents discovery, countTestCases, skips and expected failures [1]; the strict policy and fixtures are original project work, not a guarantee supplied by Python. The Git blob identifier usage is inherited from the existing repository verifier, not a cryptographic security claim.

AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md reviewed. No live data, telemetry, identity information, content capture or retention changes. Counsel still needs to assess actual production metadata custody, purposes and retention across independent nodes and hosting; this pass gives no legal approval. No changes to cover allocation, cryptography, financial mechanisms, recipient authorization or deployment.

## Reference
1. Python Software Foundation (institutional author), *unittest — Unit testing framework*, Python 3.12 documentation (3.12 release series, 2023; continuously maintained), official Python documentation, https://docs.python.org/3.12/library/unittest.html (accessed 4 December 2026). See TestSuite.countTestCases, TestResult and skipping/expected failures.
