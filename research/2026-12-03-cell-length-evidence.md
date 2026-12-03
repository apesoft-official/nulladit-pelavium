# Held-out application-cell length evidence — 3 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL publication boundary](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic).

Original NULLADIT experiment, Apesoft Canada. Base 7ca5925dd263115d66d056877ec8a6767154ca1a; test commit 2c94ecb5b1edee7b3f4e7a01d2a6c425e4414570. Reproduce with `python -m unittest discover -s tests -v`. [Hosted run 47167639440](https://github.com/apesoft-official/nulladit-pelavium/actions/runs/47167639440), job 144472003248, completed successfully: 52 tests in 0.389s. The two added tests printed the results below.

Independent seeded scheduler instances (training seed 20261203, held-out seed 20261204), eight synthetic opaque tokens, both directions, 192 genuine-labeled and 64 cover-labeled already-fixed application cells per split. No actual plaintext, hybrid KEM, AEAD, fragmentation, browser or transport used; deterministic fixture bytes are NOT cryptographic randomness. The sole feature is length of ScheduledCell.serialized(). A histogram likelihood rule with equal priors is fitted on training and frozen for held-out evaluation; ties predict genuine. Counter [1] is the tally mechanism. TV is half the sum of absolute differences in normalized histograms; balanced accuracy is mean per-class recall.

| Observation | Train n | Held-out n | TV | Held-out balanced accuracy | Raw accuracy |
|---|---:|---:|---:|---:|---:|
| Existing fixed application cells | 256 | 256 | 0 | 0.50 | 0.75 |
| Constructed grouping positive control | 128 | 128 | 1 | 1.00 | 1.00 |

Both actual scheduler histograms have one bin at 4096 bytes, so equality holds exactly in this fixture, not merely within a statistical confidence interval. Raw accuracy equals the 75% majority prior. The positive control groups two cells per genuine-labeled observation and one per cover-labeled observation by construction, not by running a real fragmenter. It falsifies the inference that equal individual cell lengths alone imply equal lengths of observable grouped messages. Neither result estimates population performance, operational anonymity or confidence bounds for real traffic. Seeds are independently generated fixtures, not independent users.

Held-out application count totals: 786432 genuine-labeled bytes + 262144 cover bytes = 1048576 bytes. Cover share 25%; overhead relative to genuine-only cell bytes 33.33%. No transport overhead, latency, energy, resource contention or hosting cost measured. CI runtime is suite duration, not message latency. Accounting that leaves observable transcripts unchanged cannot by itself establish additional concealment. No separate cryptothermal implementation or privacy gain tested. Future full-wire experiment requires an independently approved authenticated hybrid composition, frame serializer and fragmenter, and real isolated transport measurements. FIPS 203 [2] specifies ML-KEM, not the complete authenticated hybrid construction, and is not evidence of implementation parity.

Reviewed AGENTS.md, CONSTITUTION.md and docs/legal/weekly-2026-11-29.md. No new data flow, telemetry, real identifiers, content inspection or retention change; only aggregate synthetic test output. Counsel must separately evaluate actual custody/control, retention and cross-border processing. Existing research reward scaffolding is not activated, tested for compensation, or authorized for release by this experiment. No deployment authorization.

## References
1. Python Software Foundation. *collections — Container datatypes*. Python 3.12 standard library documentation (3.12 series, 2023), Counter section, https://docs.python.org/3.12/library/collections.html#collections.Counter (accessed 3 December 2026). Histogram implementation uses standard-library API; experiment and rule are original, no external source copied.
2. National Institute of Standards and Technology. *Module-Lattice-Based Key-Encapsulation Mechanism Standard*. FIPS 203, 13 August 2024, https://doi.org/10.6028/NIST.FIPS.203. Standard scope only; no cryptographic implementation or compliance claim in this experiment.
