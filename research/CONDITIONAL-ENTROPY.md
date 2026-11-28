# Correlated entropy sources and side information

**RESEARCH ONLY — NOT DEPLOYED.** Production provenance: https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic

## Model and falsifiable hypothesis

Two individually fair bits X and Y need not provide independent entropy. Let P(X=Y)=p, with each equal pair having probability p/2 and each unequal pair having probability (1-p)/2. A classical observer knows the distribution and optionally X. For any deterministic transform Z, guessing probability conditional on public side information E is sum_e max_z P(Z=z,E=e); conditional min-entropy is -log2 of that probability.

XOR has guessing probability max(p,1-p), so at p=0.9 the output contains approximately 0.152 bits of min-entropy; at p=1 it contains zero. Concatenation at p=1 contains one bit rather than two. If X is known to the observer, it contributes zero private entropy. This is an exact counterexample to naive addition of entropy or treating individually balanced sources as independent. It is not a novel cryptographic theorem or a quantum security proof.

## Candidate defensive policy

Retain the platform cryptographic RNG and vetted conditioning; credit no supplementary timing, environmental, or quantum source with additional entropy until its conditional entropy, dependence, health tests and implementation are independently validated. Never substitute experimental source output for the platform RNG. Never publish raw entropy or device traces. For VESTIGIUM this applies to confidential commitment randomness and challenge generation; a low-entropy public value cannot substitute for secret blinding randomness. No change to deployed code, contracts, governance or user data.

## Reproduction

From repository root: python -m unittest discover -s tests -p test_conditional_entropy.py -v

Eight test methods include 101 exact correlation parameters, fair marginal checks, guessing with side information and invalid distributions. CI determines execution status. This finite classical model does not estimate entropy of actual hardware, certify an extractor, demonstrate quantum resistance, or test operational NULLADIT.

## Research references

- NIST SP 800-90B, entropy source validation: https://csrc.nist.gov/pubs/sp/800/90/b/final
- Genzini et al., PRX Quantum 7, 033022 (2026-08-04), integrated photonic contextuality experiment: https://doi.org/10.1103/62lv-gmsz
- Tebyanian et al., semiconductor spin-noise randomness certification (2026-09-09 preprint): https://arxiv.org/abs/2609.10037 — reported quantum-side-information entropy bounds depend on their characterized setup; not transferable to software timing sources.
