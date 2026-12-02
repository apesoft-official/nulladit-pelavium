# INVICTAVIUM: Cryptology If P ≠ NP Is False

**What if every problem in NP had a polynomial-time solution—and would that tell us we were watching the right envelope?**

**Research status: hypothesis analysis only.** This document is a research thesis and editorial synthesis. It is not a proof of P = NP, a security assessment of a deployed NULLADIT release, or authorization to deploy experimental traffic shaping.

## The question behind the question

In quantum experiments, a particle’s “path” is not always like a route recorded by a hidden camera. In a two-path experiment, obtaining which-path information involves correlating the particle with a detector; that interaction changes the interference available in the experiment. Scully and Walther analyzed this detector correlation, and Englert later quantified the trade-off between which-path information and interference visibility. This does not prove that a particle secretly followed one classical path that observers can never know. It shows that what can be inferred depends on the measurement arrangement and the evidence it produces. ([Scully and Walther, 1989](https://doi.org/10.1103/PhysRevA.39.5229); [Englert, 1996](https://doi.org/10.1103/PhysRevLett.77.2154))

That distinction motivates Invictavium’s question for cryptology: if we could solve every problem in polynomial time, would we know that we had identified the right sender, message, or observed envelope?

No. An algorithm can solve a formal problem correctly while the problem itself omits the uncertainty that matters. Computation answers the question encoded in its input. It does not establish that the input describes the intended real-world event.

## What does “P ≠ NP is false” mean?

The standard open question is whether P equals NP. P consists of decision problems solvable in deterministic polynomial time, measured against input length. NP consists of decision problems whose “yes” answers have certificates verifiable in polynomial time.

Cook’s theorem established SAT as NP-complete: every problem in NP can be reduced to SAT with polynomial overhead. If P = NP, then every NP decision problem has a polynomial-time algorithm. The theorem did not establish P = NP; the equality remains a hypothesis. ([Cook, “The Complexity of Theorem-Proving Procedures,” 1971](https://doi.org/10.1145/800157.805047))

So if “P ≠ NP is false” means anything precise, it means **P = NP**. That hypothetical would be revolutionary, but it would not mean every conceivable problem is polynomial-time solvable.

Three distinctions matter:

- **Decision** asks yes or no. **Search** asks for a witness. **Optimization** asks for the best feasible witness. For many standard NP search and optimization problems, a polynomial-time decision procedure can be used to recover a witness or optimum, provided the witness and objective have polynomial-size encodings. That is not a blanket result for all tasks.
- Polynomial time is measured against **input length**. An algorithm cannot print an exponentially long output in polynomial time in a much shorter input.
- Complexity classes normally describe **worst-case asymptotic** performance. They do not guarantee a useful runtime at real key sizes, nor do they say how an algorithm performs on a particular distribution of inputs.

The stronger claim that “any problem” is polynomial-time solvable is false under standard models. Some problems are undecidable, including the general halting problem; no algorithm decides them on every input. Among decidable problems, time-hierarchy theorems show that there are problems outside polynomial time, including languages in exponential time that are not in P. The hierarchy is compatible with P = NP: it does not settle that equality. ([Turing, “On Computable Numbers,” 1936](https://doi.org/10.1112/plms/s2-42.1.230); [Hartmanis and Stearns, 1965](https://doi.org/10.1090/S0002-9947-1965-0170805-7))

An idealized computer with “infinite quantum power” is not a standard computational model. Ordinary quantum computation changes the landscape of efficiently solvable problems; it does not provide an algorithm for undecidable problems. And even a hypothetical universal polynomial-time solver would still need a correctly specified problem.

## What would P = NP imply for cryptology?

Modern cryptography depends on computational tasks that are easy in one direction and believed hard to reverse or distinguish. A one-way function, for example, is easy to compute but infeasible to invert on typical inputs.

Under standard definitions, if P = NP then one-way functions would not exist asymptotically: finding a preimage can be posed as a search problem with polynomially verifiable candidates, and a decision algorithm can guide the search. This is a conditional theoretical consequence, not a practical attack report. It does not give the constants, hardware requirements, or time needed to break a particular deployed key. ([Levin, “One-Way Functions and Pseudorandom Generators,” 1985](https://doi.org/10.1145/22145.22185))

The converse is not known: assuming P ≠ NP does **not** by itself establish usable cryptographic hardness. Cryptography needs average-case hardness over relevant inputs, while P versus NP is a worst-case decision-class question. A problem may be hard on rare instances and easy on almost every instance generated by a real protocol. Impagliazzo’s account of average-case complexity explains why worst-case hardness and cryptographic usefulness are different questions. ([Impagliazzo, “A Personal View of Average-Case Complexity,” 1995](https://doi.org/10.1109/SFCS.1995.492584))

Lattice cryptography shows what a more specific argument looks like. Regev’s Learning With Errors work gives a quantum reduction connecting average-case LWE instances to worst-case lattice problems, under defined parameter conditions. That supports a particular assumption chain; it does not prove every implementation secure or guarantee safety against all future algorithms. ([Regev, “On Lattices, Learning with Errors, Random Linear Codes, and Cryptography,” 2005](https://doi.org/10.1145/1060590.1060603))

## The envelope problem: uncertainty must be measured

For encrypted messaging, an observer may see timestamps, packet sizes, routes, and repeated traffic patterns while not seeing message contents. Invictavium’s decoy-envelope hypothesis is that real and synthetic traces could be made sufficiently similar that an attacker spends time pursuing incorrect candidates.

The research claim should be framed in measurable terms:

> Given a defined observer, prior information, and set of traces, how accurately can that observer distinguish a real interaction from a decoy?

Let the real and decoy trace generators produce two probability distributions. If an attacker’s classifier reliably distinguishes them, the decoys are weak under that model. If the distributions are closer, the attacker may have less information—but the result only applies to the modeled observer and tested conditions.

Experiments should vary the adversary: local passive observation, global passive observation, and active injection, delay, or dropping. They should measure classifier accuracy, false positives, posterior uncertainty, time to identify a real interaction, bandwidth, latency, and compute cost. Endpoint compromise must be treated separately: an attacker controlling a participant’s device may learn the interaction directly.

Traffic-analysis research makes this caution concrete. Studies of encrypted messaging have shown that metadata can support inference even when content remains encrypted. Cover traffic may help, but its value depends on workload, timing, observer access, and resource limits. Deniable messaging is related but distinct: deniability concerns whether a transcript can prove a conversation to a third party; traffic-analysis resistance concerns what can be inferred from observed communication patterns. ([Bahramali et al., “Practical Traffic Analysis Attacks on Secure Messaging Applications,” 2020](https://arxiv.org/abs/2005.00508); [Nelson and Askarov, “With a Little Help from My Friends: Transport Deniability for Instant Messaging,” 2022](https://arxiv.org/abs/2202.02043); [Loopix, 2017](https://arxiv.org/abs/1703.00536))

The quantum analogy is therefore a prompt to examine evidence, not a claim that watching a network packet changes its path like a measurement interaction in quantum physics. A packet capture proves that packets were observed. By itself, it may not prove that a particular envelope carried a human message. But timing, size, endpoint compromise, relay collusion, or prior activity can make the distinction much easier.

## Invictavium’s thesis

Invictavium does not claim that observation can never reveal truth. It asks which conclusions follow from a particular observation, which require assumptions, and which remain uncertain.

A perfect solver can return the correct answer to the wrong question. A cryptographic proof can establish a property of a model without proving the model matches a live network. A decoy can create ambiguity only against observers for whom its trace is hard to distinguish.

The research path is practical and falsifiable: define the attacker, build isolated simulations with synthetic traffic, measure distinguishability and costs, then publish failures as carefully as successes. Keep P = NP, P ≠ NP, quantum-computation scenarios, and deployment claims in their proper categories: hypotheses, formal results, model-dependent implications, and evidence.

That discipline is the point. Before asking whether an attacker solved the puzzle, ask whether the puzzle was the right one.

## References

- Alan M. Turing, [“On Computable Numbers, with an Application to the Entscheidungsproblem” (1936)](https://doi.org/10.1112/plms/s2-42.1.230).
- Stephen A. Cook, [“The Complexity of Theorem-Proving Procedures” (1971)](https://doi.org/10.1145/800157.805047).
- J. Hartmanis and R. E. Stearns, [“On the Computational Complexity of Algorithms” (1965)](https://doi.org/10.1090/S0002-9947-1965-0170805-7).
- Leonid A. Levin, [“One-Way Functions and Pseudorandom Generators” (1985)](https://doi.org/10.1145/22145.22185).
- Russell Impagliazzo, [“A Personal View of Average-Case Complexity” (1995)](https://doi.org/10.1109/SFCS.1995.492584).
- Oded Regev, [“On Lattices, Learning with Errors, Random Linear Codes, and Cryptography” (2005)](https://doi.org/10.1145/1060590.1060603).
- Marlan O. Scully and Herbert Walther, [“Quantum Optical Test of Observation and Complementarity in Quantum Mechanics” (1989)](https://doi.org/10.1103/PhysRevA.39.5229).
- Berthold-Georg Englert, [“Fringe Visibility and Which-Way Information: An Inequality” (1996)](https://doi.org/10.1103/PhysRevLett.77.2154).
- Alireza Bahramali et al., [“Practical Traffic Analysis Attacks on Secure Messaging Applications” (2020)](https://arxiv.org/abs/2005.00508).
- Boel Nelson and Aslan Askarov, [“With a Little Help from My Friends: Transport Deniability for Instant Messaging” (2022)](https://arxiv.org/abs/2202.02043).
- Piotrowska et al., [“The Loopix Anonymity System” (2017)](https://arxiv.org/abs/1703.00536).

**Research boundary:** This thesis is conceptual and literature-based. It reports no new cryptanalysis, live-network experiment, deployment, or security certification. Any future traffic study must use synthetic data in an isolated fixture, minimize retained metadata, and receive appropriate privacy and legal review.

## Incremental research note — retirement-cohort side channels (2026-12-02)

A synthetic Bayesian baseline tested the proposed five-member retirement cohort: one real opaque token plus four fresh, inert synthetic identities. Under a symmetric prior with no member-specific observation, the posterior is exactly 1/5 for each candidate (2.3219 bits). With a visible candidate roster and illustrative history likelihoods, the simulated top-1 classifier reached 96.39%; adding a separate illustrative timing-link signal raised it to 99.05%. Timing alone reached 75.10%. These are outputs of chosen likelihood parameters, not measurements of a live network.

The result sharpens the thesis: hiding the roster gives a 1-in-5 baseline only when candidates remain exchangeable to the observer. A known token history or retirement-time linkage can defeat that symmetry. Commitment metadata is not automatically hiding: domain separation scopes a commitment, while hiding depends on the commitment construction and randomness. See the experiment’s assumptions, posterior metrics, limitations, and next steps in [PELAVIUM-RETIREMENT-COHORT-BASELINE.md](experiments/PELAVIUM-RETIREMENT-COHORT-BASELINE.md); reproduce with [pelavium_retirement_cohorts.py](experiments/pelavium_retirement_cohorts.py).

This is a finite Bayesian classification experiment, not a P-versus-NP result, cryptanalysis, privacy proof, or deployment evaluation. P = NP would not supply missing ground truth or repair a wrong likelihood model. The earlier complexity conclusion remains: P = NP would cover NP decision problems, not every problem; hierarchy theorems and undecidability rule out universal polynomial-time solvability under standard models.


## Incremental research note — decision, search, and output size (2026-12-02)

Under the hypothesis P = NP, search is polynomial-time solvable for an NP relation with a polynomial-size witness and a polynomial-time verifier: use decision queries to extend a candidate witness one bit at a time. Optimization follows only when the feasible witness is polynomially bounded and objective thresholds can be represented and checked in polynomial time. This does not cover arbitrary problems or outputs exponentially longer than their inputs. See [INVICTAVIUM-SEARCH-DECISION-BOUNDARY.md](INVICTAVIUM-SEARCH-DECISION-BOUNDARY.md) for the construction, prerequisites, counterexamples, and primary references.
