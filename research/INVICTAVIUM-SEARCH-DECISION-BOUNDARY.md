# Invictavium note: when P = NP turns decision into search

**Status: conditional theorem and scope note. P = NP remains unproved.**

## Question

If P = NP, does that make search and optimization polynomial-time solvable, and does it justify the broader claim that every problem is polynomial-time solvable?

## Definitions and assumptions

Let R(x,y) be a polynomial-time decidable relation, where every valid witness y has length at most p(|x|) for some polynomial p. Define its decision language:

    L_R = { (x, prefix) : there exists a completion z such that R(x, prefix || z) }

This language is in NP because a completion z is a polynomial-size certificate checked by R. Assume P = NP, a hypothesis, so L_R has a deterministic polynomial-time decision algorithm.

For optimization, additionally assume feasible witnesses have polynomial length, the objective is polynomial-time computable, and the objective value has polynomially many bits (or a polynomially bounded integer range).

## Conditional search-to-decision construction

Given an instance x known to have a witness, query L_R with the empty prefix. Then extend the prefix one bit at a time: ask whether any valid witness begins with the current prefix followed by 0. If yes, keep 0; otherwise keep 1. After at most p(|x|) queries, the prefix is a valid witness. Each query has polynomial input length and the number of queries is polynomial, so the total time is polynomial.

This argument requires a polynomial witness bound, a polynomial verifier, and the ability to formulate each prefix-completion query as an NP decision problem. It solves the relation’s search task under those conditions; it does not find an arbitrary object whose validity is not polynomially verifiable.

For optimization, binary-search the objective threshold using an NP decision predicate “is there a feasible witness with objective at least t?” and then recover a witness using the prefix method. This requires a polynomial-bit threshold range and polynomially checkable feasibility/objective. P = NP alone does not imply those extra conditions for every optimization formulation.

## Counterexamples to the unqualified slogan

1. **Output length:** A machine needs at least time proportional to the number of bits it prints. For input 1^n, the task “print 2^n zeroes” has an exponentially long output relative to input length n; it cannot run in time polynomial in n. It can be described as polynomial in output length, but that is a different complexity measure and provides no claim of efficient end-to-end computation.
2. **Unverifiable search:** P = NP applies to NP decision languages. It does not imply efficient solution of tasks whose proposed solutions lack polynomial-length, polynomial-time-verifiable certificates.
3. **Undecidable tasks:** No time bound makes a noncomputable decision problem algorithmically decidable. Turing’s undecidability results are independent of P versus NP.
4. **Hierarchy:** The deterministic time hierarchy gives decidable languages outside P (for example, EXP contains languages not in P). Thus “every problem is polynomial-time solvable” is false under standard Turing-machine models even if P = NP.

The phrase “polynomial time in output length” can describe output-sensitive algorithms, but it does not imply polynomial time in the original input length when output may be exponentially larger than input.

## Decision, worst-case, and practical cryptology

P and NP are normally worst-case classes for decision problems. The conditional search construction above is worst-case polynomial time for the specified relation. It says nothing by itself about average-case runtime, heuristic success on a real input distribution, constants, or implementation quality.

If P = NP, standard asymptotic one-way functions would fail under the usual polynomial-verifiability assumptions: preimage candidates have polynomial length and can be checked, so a decision procedure can guide witness recovery. This is a theoretical implication, not a practical cryptanalysis of a NULLADIT key exchange or implementation. Conversely, P ≠ NP by itself does not provide the distributional hardness required by cryptography.

## Finding

The precise statement is: **If P = NP, every NP search relation with polynomially bounded, polynomially verifiable witnesses can be solved in polynomial time, using a polynomial number of NP decision queries.** The theorem does not extend to arbitrary problems, arbitrary output sizes, undecidable problems, or all optimization encodings.

This formalizes an Invictavium boundary: a solver can recover a witness to a well-specified, verifiable question. It cannot establish that the modeled input corresponds to the intended envelope or real-world event.

## Open questions and next step

- Formalize the exact witness relation for real-versus-decoy trace classification, including what labels and side information the attacker receives.
- Bound the size and verification cost of witness traces in the experiment; ensure output/report size is not hidden by input-length notation.
- Continue the accumulated-budget model with epoch churn, offline registrations, and posterior-based traffic inference.
- Keep worst-case theorem claims separate from average-case security assumptions and measured adversarial performance.

## Primary sources

- Stephen A. Cook, [“The Complexity of Theorem-Proving Procedures” (STOC 1971)](https://doi.org/10.1145/800157.805047). Establishes polynomial reducibility of every NP recognition problem to a complete decision problem; it does not prove P = NP.
- Oded Goldreich, [Computational Complexity: A Conceptual Perspective, Chapter 2](https://www.wisdom.weizmann.ac.il/~oded/CC/bc-1.pdf). Defines search/decision reductions and gives the witness-prefix search-to-decision construction for NP relations.
- J. Hartmanis and R. E. Stearns, [“On the Computational Complexity of Algorithms” (1965)](https://doi.org/10.1090/S0002-9947-1965-0170805-7). Foundational time-hierarchy results establishing proper deterministic time complexity classes.
- A. M. Turing, [“On Computable Numbers, with an Application to the Entscheidungsproblem” (1936)](https://doi.org/10.1112/plms/s2-42.1.230). Establishes limits on algorithmic decidability.
- Leonid A. Levin, [“One-Way Functions and Pseudorandom Generators” (1985)](https://doi.org/10.1145/22145.22185). Studies one-wayness and pseudorandom generation; it supplies cryptographic context, not a practical attack result.
- Russell Impagliazzo, [“A Personal View of Average-Case Complexity” (1995)](https://doi.org/10.1109/SFCS.1995.492584). Explains why average-case hardness and input distributions matter for cryptographic applications.
