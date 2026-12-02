# PELAVIUM retirement-cohort side-channel baseline

**Status: synthetic Bayesian model only. Not a privacy proof, protocol implementation, or evaluation of live NULLADIT/PELAVIUM traffic.**

## Question

If a real opaque registration token retires with four fresh synthetic opaque identities, does publishing only cohort size, retirement time, and a domain-separated commitment prevent an observer from retrospectively identifying the real token?

This contribution isolates candidate classification from the earlier temporal count-allocation model. It asks how the answer changes when an observer has a visible candidate roster, history signals, or a timing-link signal.

## Definitions and assumptions

The hypothetical retirement cohort contains exactly five members: one real opaque registration token and four fresh synthetic identities. The four synthetic identities produce no traffic and receive no cover-budget allocation or rewards. Public metadata is assumed to contain a domain-separated commitment, cohort size (=5), and retirement time, but no member list or real/synthetic label.

The classifier prior is exactly one real member uniformly distributed among five candidates. “History positive” is a synthetic side signal with likelihoods P(+|real)=0.98 and P(+|decoy)=0.01. “Timing linked” is a separate synthetic signal with P(+|real)=0.90 and P(+|decoy)=0.10. For the combined case, these signals are assumed conditionally independent given each candidate’s status. These illustrative likelihoods are deliberately chosen model parameters, not estimates from a network or empirical attacker study.

For each candidate, the Bayesian score multiplies the likelihood ratios of observed signals. Reported metrics are top-1 classification accuracy, mean posterior probability assigned to the true member, mean maximum posterior, and mean Shannon entropy of the five-member posterior. Entropy is measured in bits; the uniform-prior maximum is log2(5) ≈ 2.3219 bits.

## Reproduction

Run with Python 3 and no third-party packages:

    python research/experiments/pelavium_retirement_cohorts.py

Seed: 20261202. The side-channel cases each simulate 100,000 independent cohorts.

## Results

| Scenario | Top-1 accuracy | Mean posterior on true member | Mean maximum posterior | Mean posterior entropy (bits) |
| --- | ---: | ---: | ---: | ---: |
| Roster and all member-specific linkage hidden; no side signal | 0.2000* | 0.2000 | 0.2000 | 2.3219 |
| Roster visible; history signal | 0.9639 | 0.9631 | 0.9639 | 0.0955 |
| Roster visible; history and timing signals | 0.9905 | 0.9890 | 0.9907 | 0.0310 |
| Roster visible; timing signal only | 0.7510 | 0.7211 | 0.7520 | 0.7616 |

*The hidden-roster row is the exact symmetric-prior baseline: if no member-specific observation is available and all five candidates are exchangeable, no classifier can do better than 1/5. It is not an empirical result. In real settings, prior token knowledge, known traffic, or timing can break exchangeability even if a published roster is absent.

The modeled history signal nearly collapses uncertainty once the roster is visible; combining it with timing increases the simulated hit rate further. This is a falsifiable illustration of the threat-model issue: hiding the list does not erase an observer’s prior knowledge or timing correlations. The numeric values do not imply that real traffic has these likelihoods.

## Commitment and metadata analysis

A commitment can bind a publisher to a cohort value without publishing that value, depending on the construction and assumptions. Pedersen’s commitment construction is perfectly hiding and computationally binding under its discrete-log setup; those are properties of that construction, not of an arbitrary domain-separated hash. A deterministic or unsalted hash of a low-entropy/enumerable member list can permit dictionary checking. Domain separation prevents cross-protocol confusion but by itself does not supply hiding. Even a properly hiding commitment does not hide separately published retirement time, issuance patterns, or externally known token history.

The four synthetic retirement identities are stipulated to be inert: they create no traffic, spend no 25% synthetic budget, and earn no compensation. This simulation does not implement or verify those invariants, nor does it test unlinkable rotating registration-epoch capabilities, the two-year minimum eligibility period, budget runway extensions, non-clawback of granted coverage, reactivation, collusion, or receipt-gated node compensation. Those remain separate design and state-machine checks.

## Findings and limits

- A hidden five-member cohort gives at most a 1-in-5 guess only under a uniform prior and no distinguishing side information.
- A publicly enumerable roster plus distinctive prior history can make the cohort’s nominal anonymity set misleading. The model’s classifier identifies the real member in 96.39% of trials with the assumed history signal.
- Timing metadata alone can also shrink uncertainty (75.10% top-1 accuracy in this parameterization).
- Public cohort size and retirement time remain potential side channels even when member identities are withheld. If an observer already knows the expiring token and can link the retirement event, the one-real/four-fresh structure can disclose classification.
- Results depend entirely on the explicit likelihood parameters. They are not a live attack, security guarantee, or claim about deployed behavior.

This evidence is epistemic: an observation changes posterior belief according to the observer’s model and evidence. It does not invoke quantum measurement or imply that network observation physically changes packet paths.

## Complexity-theory connection

This side-channel inference is a finite, probabilistic classification task over five candidates; it is not an instance of P versus NP. Its exact posterior can be computed by constant-size enumeration. Even assuming P=NP would not remove missing ground truth, a misspecified likelihood model, or an observer’s absent/present auxiliary information. Cook’s NP-completeness result concerns polynomial-time reductions among formal decision problems, not whether an input’s real-world interpretation is correct. Hartmanis and Stearns establish hierarchy results showing that standard deterministic time classes do not all collapse into polynomial time; thus the stronger “every problem is polynomial-time solvable” claim fails under standard models, independently of this finite cohort calculation.

For cryptographic context, this simulation does not assess key recovery, cryptanalysis, or implementation security. The broader conditional implication remains: P=NP would undermine standard asymptotic one-way-function assumptions, but practical consequences require algorithms, constants, relevant input distributions, and concrete target analysis.

## Open questions and next step

1. Extend the simulator with an accumulated pool-wide budget and registration epochs while preserving the user's 25% ceiling, initial coverage-as-budget-accrues, max-min allocation with randomized ties, and non-clawback rule.
2. Add adversary knowledge states: hidden roster, partial roster, known prior candidate token, time-only correlation, linkage after reactivation, and compromised endpoint.
3. Define a commitment interface precisely (encoding, domain string, nonce generation, cohort sorting, disclosure policy, and verification) and test whether public outputs enable candidate enumeration.
4. Add invariant checks that retirement decoys never emit, consume budget, or receive rewards, and model reward caps separately from genuine-message Proof-of-Service.
5. Report posterior calibration, top-1 accuracy, entropy, false positives, and cost across independently varied likelihoods rather than treating this one parameterization as representative.

## Primary references

- Torben P. Pedersen, [“Non-Interactive and Information-Theoretic Secure Verifiable Secret Sharing” (CRYPTO 1991)](https://doi.org/10.1007/3-540-46766-1_9). Introduces the commitment construction used in the paper’s verifiable secret-sharing protocol; its hiding/binding properties are construction-specific.
- Stephen A. Cook, [“The Complexity of Theorem-Proving Procedures” (STOC 1971)](https://doi.org/10.1145/800157.805047). Proves NP-completeness for a formal decision problem under polynomial reductions; it does not prove P=NP.
- J. Hartmanis and R. E. Stearns, [“On the Computational Complexity of Algorithms” (1965)](https://doi.org/10.1090/S0002-9947-1965-0170805-7). Establishes foundational time-hierarchy results for standard machine models.
- Alan M. Turing, [“On Computable Numbers, with an Application to the Entscheidungsproblem” (1936)](https://doi.org/10.1112/plms/s2-42.1.230). Establishes an undecidability result central to distinguishing computability from polynomial-time complexity.
