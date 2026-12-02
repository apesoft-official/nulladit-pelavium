# VORTICAVIUM — Experiment 007: primitive costs and risk-prior sensitivity
December 1, 2026 Pacific. Isolated research only.

## Sources and hypothesis
Matt Visser, Sayan Kar and Naresh Dadhich, Traversable Wormholes with Arbitrarily Small Energy Condition Violations, published 21 May 2003, DOI https://doi.org/10.1103/PhysRevLett.90.201102 : distinguishes existence requirements from quantitative resource requirements. Patrick Hayden and John Preskill, Black holes as mirrors: quantum information in random subsystems, published 26 September 2007, DOI https://doi.org/10.1088/1126-6708/2007/09/120 : under specific unitary mixing and radiation access assumptions, information can become recoverable; an event horizon analogy is not proof of erasure. Richard Barnes, Karthikeyan Bhargavan, Benjamin Lipp and Christopher A. Wood, RFC 9180, February 2022, https://www.rfc-editor.org/rfc/rfc9180.html section 9.7: loss, downgrade, replay and forward-secrecy limitations require application design. RFC HPKE hybrid terminology does not imply PQ hybrid. These motivate separate cost measurement, transcript authentication, and explicit replay/retirement tests, not a physical security theorem.

## Executed local primitive cost benchmark
Python 3.13 / cryptography 46.0.4 / OpenSSL 3.5.5. The combined X25519MLKEM768 provider algorithm was listed, but genpkey could not serialize its key (no encoder); no silent classical fallback. Instead an isolated cost-only fixture measured separate actual ML-KEM-768 encapsulation/decapsulation, X25519, HKDF-SHA256, Ed25519 transcript signatures and AES-GCM with disposable data. The combiner and transcript are experimental, not reviewed protocol; no production implementation or security certification. Fresh key material per epoch, old key deliberately retained for rejection tests, temp files not securely erased. Fixture reinitializes key rather than implementing a ratchet. No wire network, real device liveness, schedule-clock, entropy consumption or peak memory measured.

Each policy 5 repetitions in seeded shuffled order, 8 refreshes and 64 512-byte payloads per repetition. Fixed gaps 8; accelerating [10,10,9,9,7,7,6,6]; nonuniform example [6,10,6,10,6,10,6,10] (named adaptive_example in code, NOT an adaptive algorithm). CPU includes subprocess overhead; wire count is serialized public materials, signatures, ciphertext and nonces, excludes transport, identities/context, manifest and cover traffic. Not end-to-end throughput or resource equivalence.

| Policy | Median wall ms | Median CPU ms | CPU min-max ms | Counted bytes per transfer | Checks |
|---|---:|---:|---:|---:|---:|
| Fixed |154.341|154.864|147.105-208.603|54448|715|
| Accelerating |155.767|156.291|149.873-164.902|54448|715|
| Nonuniform example |146.985|147.656|146.143-205.252|54448|715|

All 2145 explicitly counted checks passed (960 plaintext round trips, 960 changed-AAD rejections, 120 altered-transcript signature rejections, 105 old-key rejections); separate agreement assertions also executed. Payload 32768 bytes per repetition. 120 KEM refreshes; each uses 1088-byte ML-KEM ciphertext and fresh keys. CPU distributions overlap; no performance superiority. Tested source Git blob c203e289ba88c913331b5075be2b4017cf7c1eab verified after commit e68fe712fb645265d58a80b39e97afe4bd276d76.

## Scheduling sensitivity (secondary metric, not changed primary)
Assume known coarse early/late risk class before transfer, uniform synthetic payload, risk weight 1+s*t or 1+s*(1-t), s uniform 1-4; no future compromise time access. Fixed and accelerating gaps as above; stochastic shuffles acceleration; prior-adaptive chooses acceleration for late risk and reverse for early risk. All use 8 events and 64 slots; assumed fresh independent authenticated refresh before payload, all 64 release positions enumerated. Separate seeds 0x7007007 and 0x7007008, 2048 trials each, no fitting. Common 2% loss per refresh; abort before payload on missed event. Loss-free exposure metrics reported separately from completion and delivered fraction; no dropped sessions counted as zero exposure successes. Same controls for all. No timing-observing adaptive adversary or real network tested; worst is full-schedule-aware maximum.

| Policy | Held-out risk-weighted slots | Uniform slots | Worst slots | Completion | Delivered fraction |
|---|---:|---:|---:|---:|---:|
| Fixed |3.5000|3.5000|7|85.205%|93.275%|
| Accelerating |3.6562|3.6563|9|85.205%|94.067%|
| Stochastic |3.6554|3.6563|9|85.205%|93.307%|
| Prior-adaptive |3.4250|3.6563|9|85.205%|93.287%|

13 assertions passed in isolated JS; 131072 release positions per policy per seed. Prior-adaptive risk-weighted delta -0.07690 (approx paired 95% CI [-0.07873,-0.07508]) first seed, -0.07504 [-0.07682,-0.07325] second seed. About 2.14% lower under assumed risk labels on second seed, but 4.46% higher uniform mean and 28.57% higher worst. No winner under primary and strict worst-case gate; risk label validity unestablished. Not independent reproduction. Fixed + identical compression/cover controls remain required; no new compression effect claimed. Exact private simulation commit fb3a51cee531c2aea8e0fc99ad650cd9c0845a06.

## Boundaries and next steps
Private draft PR #58 reviewed; public founder document located at research/VORTICAVIUM.md (requested nested path returned 404). No PR-triggered CI returned for the two new implementation commits. V1 remains fixed evenly spaced, both independently authenticated devices online, no persistent archives. No production or NODSEL deployment changes. NOMC/NODSEL interoperability notices unchanged: no interface or deployed protocol change. Public report is allowlisted aggregate evidence only; no fixture secrets, credentials, private source or live data. Next: replace CLI temporary key files with reviewed in-memory provider integration, authenticated online liveness and durable manifest-bound retirement; measure real resource use, scheduler timing, memory and loss on isolated transport. Add an independently anchored rollback defense before treating ledger tombstones as irrevocable. Compare fixed/adaptive with identical observation padding and a causal risk predictor with independently validated labels; keep negative outcomes.
