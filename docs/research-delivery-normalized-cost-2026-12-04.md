# Synthetic delivery-normalized cost — 2026-12-04 UTC

**RESEARCH ONLY — NOT DEPLOYED.** See [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic). Original NULLADIT research; no transport, cryptography, policy or reward changes.

## Method and results

The existing BSCA Counts model accounts for genuine and synthetic submission/discovery envelopes. New DeliveryCost normalizes the total and cover costs by the number of completed unique messages, not attempts. This deliberately simplified model assumes each completion needs at least one genuine submission and discovery. Counts are synthetic aggregate inputs, not observations of users or actual delivery receipts. The matched conditions retain one cover envelope per three genuine envelopes in each direction, subject to integer rounding. Sizes assume 4096 application bytes per envelope, excluding crypto expansion and transport overhead.

| 24 completed messages | Genuine submission/discovery | Cover submission/discovery | Total application bytes | Bytes per completion |
|---|---|---|---:|---:|
| Single frame per direction | 24/24 | 8/8 | 262144 | 10922.67 |
| Extra attempts | 36/30 | 12/10 | 360448 | 15018.67 |
| Two frames per direction | 48/48 | 16/16 | 524288 | 21845.33 |

The same three cases at 12x scale (288 completed messages) reproduce the exact per-completion fractions. An offline-pending model with 24 genuine and 8 synthetic submissions consumes 131072 bytes with zero completions: cost per completion is undefined, not zero. A separately labeled unequal-direction abstract example (3+1 submissions of 4096 bytes and 2+0 discoveries of 8192 bytes) yields 32768 bytes, cover byte share 12.5% and cover count share 1/6; it is not a proposed wire format. The new model does not infer retry causes or distinguish unique frames from retransmission. The results are deterministic arithmetic, not measured bandwidth, latency, CPU or privacy improvements. Prior size experiments are not replicated here. No evidence of added privacy from byte averaging.

## Local evidence

Python 3.13.5, disposable partial checkout; `python -B -m unittest discover -s tests -v` ran only the recovered BSCA test module and the new delivery-cost test module. 10/10 passed (6 existing, 4 new), 0.035 s. Existing file Git blobs independently reproduced using git hash-object: experiments/bsca_accounting.py efc646cfa3532a4bf4a882c8716c19e3939b24f7; tests/test_bsca_accounting.py ae491e39707ffeb9b34a1bdd56f15bd61a95094a. New locally tested blobs: experiments/bsca_delivery_cost.py 4d2963ae78f4cfa73a8461f82fd347c9f490b5b6; tests/test_bsca_delivery_cost.py cecdaf6c4134e481b8f8de16d5c98b697138ff66. The 29-entry earlier Python snapshot manifest was reconciled against the recursive, nontruncated Git tree at 27649aa44a54f781808f922d5bca4c45c3ef5ff9, and connector reads returned matching blob IDs for all 29 paths; this is not independent byte verification or full local execution. Hosted CI 47254762136 failed with null steps/log URL. Direct clone failed DNS. Full suite, 3.12, hybrid integration, wire measurement, migration and independent review remain outstanding.

## Legal and provenance

AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md reviewed. Only disposable synthetic aggregate counts are used. No live traffic, identifiers, interception, telemetry, retained user records or production disclosure. Counsel must separately review future real operational metadata, custody, retention and cross-border flows; this note does not authorize them.

[1] Python Software Foundation (institutional author). *fractions — Rational numbers*. Python 3.13 standard library documentation, living documentation, version 3.13 released 2024, accessed 2026-12-04 UTC. https://docs.python.org/3.13/library/fractions.html — exact rational arithmetic only.
[2] Python Software Foundation (institutional author). *unittest — Unit testing framework*. Python 3.12 standard library documentation, living documentation, version 3.12 released 2023, accessed 2026-12-04 UTC. https://docs.python.org/3.12/library/unittest.html — test discovery and assertions only.
[3] Git project (institutional author). *git-hash-object — Compute object ID and optionally create an object from a file*. Git reference manual, living documentation (page last updated for 2.43.0, 2023), accessed 2026-12-04 UTC. https://git-scm.com/docs/git-hash-object — repository object identification only.
[4] GitHub (institutional author). *REST API endpoints for Git trees*. GitHub Docs, living documentation, publication date not stated, accessed 2026-12-04 UTC. https://docs.github.com/en/rest/git/trees — tree inventory and truncation semantics only.

The new module and tests are original contributions under the existing repository license; no third-party code copied or dependencies added. Python library calls follow the Python Software Foundation license; no endorsement implied.
