# When does a second pulse protect a communication relationship?

**Nulladit's 3Gold Pelavium Traffic Standard (N3GPTC)**

Apesoft Canada · Programme founder Chad Dallas McDonald · 15 December 2026

**RESEARCH ONLY — NOT DEPLOYED.** Working paper 01 for independent review. [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) tracks deployed encryption separately.

## Abstract

Does an observer who knows everyone was active also know who contacted whom? We hold the sending and receiving counts fixed and vary the pairing. In a finite model with eight candidate origins, four visible operators and independent partial mixing, the information about the sender to one recipient falls from **0.653 bits** with one pooled pulse to **0.090 bits** with two disjoint pulses. Exact averaging over schedules and 32,768 matched simulations agree. Reusing the same three operators twice already reduces leakage to 0.320 bits. Reversing direction adds no mean improvement in either of two tested mixing laws.

The conclusion changes with the observation. Revealing the intermediate ordering removes the gain. Introducing an independent chance of perfect disclosure at each stage reverses the ranking above 19.34% per stage and below certainty. Reusing the relationship across batches can also reverse the ranking. These are results for explicit probability laws. Whether those laws describe a working communications system remains open.

## 1   Motivation and claim

Consider two devices, each sending and receiving one message. Either each device contacted itself or the two contacted each other. Traffic counts alone distinguish neither case. A public ordering that preserves the original correspondence distinguishes them immediately. This gap between activity and knowledge of a relationship motivates the experiment.

N3GPTC places the apparent source of recurring outward traffic at the centre of a logical circle. A rotating trio starts a batch. A disjoint trio completes it on the next pulse in the opposite direction. A batch never completes halfway. This description imposes no central physical server. The experiment asks which operations actually change the observer's probability distribution.

**Falsifier.** With the same inputs, prior, observer rules and offered load, full N3GPTC must have strictly less mutual information than both a fixed nonrotating pool and a circular single pulse. A tie fails the strict claim. We also compare a rotating single pulse and three paired controls. The definition of success does not include delivery, membership counts or a particular bandwidth figure.

---

## 2   Prior work and experimental population

**What is hidden?** Observing who was active and learning which sender contacted which recipient are distinct inferences. Kuhn et al. [1] formalize several such distinctions through pairs of admissible communication scenarios. A useful control for N3GPTC holds sender and recipient counts fixed and changes only their pairing. For example, two people each sending to themselves and the same two sending to each other yield identical marginal counts. A difference in the probability laws of the observable transcripts would reveal something about the pairing. Passing this one test leaves other scenarios open.

**What does a count establish?** Serjantov and Danezis [2] use the observer's posterior distribution to measure anonymity. Even before any observations, eight eligible origins give three bits of uncertainty only under a uniform prior. A prior assigning half the mass to one origin and splitting the rest equally gives only 1 + (log₂ 7)/2 ≈ 2.404 bits. Both admit eight origins. The number of possible operator teams answers a different question again. Translating an operator event into a privacy result requires a model of what the observer learns in that event and in its complement.

**What mechanism changes the observation?** Chaum [3] uses batch processing and uniform item sizes to obscure the correspondence between inputs and outputs. Loopix [4] combines randomized delays with cover traffic, including loops. XRD [5] uses parallel mix chains and sends messages to a user's own mailbox on chains outside the selected exchange. These precedents motivate separate tests of pooling, timing and self-addressing. In N3GPTC the specific question is whether disjoint teams or a change of traversal direction alters the distribution of observations after those other factors are held fixed. A shared visual origin alone supplies no evidence of that change.

**What does privacy cost?** Das et al. [6] derive constraints relating anonymity, bandwidth and latency for specified traffic and observation models. Kuhn, Kitzing and Strufe [7] show how assumptions about users, privacy goals and observers affect the interpretation of such bounds. An application-byte ratio is consequently meaningful only with its denominator, workload and delay budget. Comparisons should also count the cost of unsuccessful attempts and report how much ordinary traffic actually arrived. None of these earlier systems supplies a validation result for N3GPTC.

### The protected variable

An episode starts with a uniform random bijection M from eight input slots to eight recipients, each indexed 0 through 7. Each origin sends once. Each recipient receives once. M(x) is the recipient of origin x. The target X is the unique origin with M(X) = 0. Thus P(X = x) = 1/8, H(X) = 3 bits and P(self) = 1/8. A self-addressed cell follows exactly the same path. A carrier may also be an entry point. There is no rule excluding return traffic.

Recipients 0–5 label ordinary service and 6–7 label cover for the synthetic fixture. This fixes 75% ordinary volume and 25% cover in both directions, without requiring a per-origin quota. All labels are artificial. A cover recipient in this fixture is a workload convention, never a proposed public account label. The study measures privacy for one ordinary recipient. It does not estimate the causal benefit of the cover fraction, hide activity, or guarantee secrecy of the full communication graph.

The skewed variant draws X first with P(X = 0) = 1/2 and probability 1/14 for each other origin. The seven remaining labels are uniformly permuted. Uniformity of those remaining labels is important to the reduction in Section 3.

---

## 3   Formal specification and membership proof

### Operators and pulse sequence

Let E contain n eligible operators, n ≥ 6. Their rim positions are a cyclic ordering. Operators, carrier slots and account labels play distinct roles. Let F be a public subset of f visible operators fixed before the draws. Visible means that the operator’s permutation is known to be the identity. The observer does not receive that operator’s input or output records. A team T₀ is a uniformly random three-element subset of E. Given Tₜ, draw Tₜ₊₁ uniformly from the three-element subsets of its complement. Direction alternates at every transition. The schedule is independent of relationships. All results concerning independent controllers require that identities really have separate control.

**Theorem 1.** Write C(n,k) for a binomial coefficient, defined as zero if n < k. At any stationary pulse the probability that F includes the team is C(f,3)/C(n,3). For both adjacent teams it is C(f,6)/C(n,6).

**Proof.** The transition matrix is symmetric with C(n−3,3) equal nonzero entries per row. The uniform initial law is stationary. Every ordered disjoint pair has equal probability. Each possible six-set has C(6,3) = 20 ordered splits. Its union is therefore uniform among six-sets, proving both formulas by counting. With n = 8 there are 56 × 10 = 560 ordered pairs, 28 unions and 256 fixed subsets F. The existing verifier checks each subset. No conclusion about an observation follows from membership alone.

### A specific observation channel

Use n = 8. A schedule S gives team identities, order and direction. The pool publishes a common centre, fixed counts, and the final vector of recipient labels in output slots. The input slots correspond to known origins. The observer sees S and the final vector, never the initial assignment, hidden coins or intermediate ordering in the primary model. No time, size or other relationship indicators are present. The conventional direct control exposes the correspondence even though contents are treated as encrypted.

Each occurrence of an operator in F preserves order in this model. Each of the other k occurrences independently applies a uniform random permutation with probability q, otherwise the identity. Repeated operators receive fresh coins. Set f = 4 and q = 1/2 in the primary comparison. These parameters are assumptions selected for a nondegenerate test. In particular q is unrelated to a measured failure rate.

**Theorem 2.** Let Y be the output slot of recipient 0. Given S, Y is sufficient for X. Set a = (1−q)ᵏ, including a = 1 when k = 0. The channel is

**W(y | x,S) = a · 1{x = y} + (1−a)/8.**

**Proof.** With probability a there is no random permutation. Otherwise one independent uniform permutation makes the composition uniform. Conditional on X, any applied permutation and Y, the remaining labels are uniform over the other slots. Marginalizing the permutation preserves that law. They give no additional information about X. The stated channel follows.

---

## 4   From the observation to leakage

For prior probabilities π(x), the posterior mass of x given y and S is π(x) W(y | x,S) divided by the sum of that expression over all origins. Write O for the full observation. Entropy H is the negative sum of p log₂ p, with zero terms omitted. Conditional entropy averages the entropy of the posterior over O. We measure leakage by I(X; O) = H(X) − H(X | O) in bits.

The optimal guess succeeds with the expected largest posterior mass. Total variation (TV) is half the sum over observations of the absolute difference between their probabilities under X = 0 and X = 1. With equal prior odds for these two hypotheses, optimal binary decision accuracy is (1 + TV)/2. This is a different task from guessing among eight origins.

### Closed form and why disjointness can help

For uniform X and fixed S the posterior has one mass p = (1 + 7a)/8 and seven masses b = (1 − a)/8. The best guess succeeds with probability p, and TV equals a. Since S is public and independent of X, average each metric over schedules after evaluating it for that schedule. Mixing the channels first would hide the schedule and change the question.

**g(k) = 3 + p log₂ p + 7b log₂ b.**

**Theorem 3.** In this model, for eight eligible operators, every fixed f, uniform X and 0 ≤ q ≤ 1, expected leakage with two disjoint teams is at most that with two independent teams. Two independent teams leak at most as much as a single team repeated twice with fresh randomness. A second stage cannot increase leakage when only the final vector is seen. Reversal leaves all three primary measures unchanged.

**Proof.** As a function of a, leakage has derivative (7/8) log₂(p/b) ≥ 0 on the interior and nonnegative second derivative. Composing this increasing convex function with (1 − q)ᵏ gives a decreasing convex function of k. The endpoints follow by continuity. A second stage adds nonnegative k. Reversal preserves k.

For the remaining comparison let K count hidden occurrences. The disjoint law is sampling six without replacement, the independent law sums two independent three-draw counts, and the repeated law doubles one such count. Their means are all 6(8−f)/8. For each integer t from 1 to 5 evaluate the expectation of max(K−t,0). It is ordered disjoint ≤ independent ≤ repeated. The finite certificate in verify.py tests all 45 inequalities with exact fractions over the schedules, with additional checks at t = 0 and 6.

Every convex function on integers 0 through 6 is its initial affine part plus those five functions weighted by its nonnegative second differences. Taking expectations proves the claim. This computer-assisted result concerns the specified eight-operator population. It gives no dominance theorem for arbitrary observer models.

---

## 5   Matched controls and statistical results

One episode starts at a fresh random first team. The static pool and fixed circular pool keep it. The rotating single arm would resample on the next pulse. Their one-batch laws must therefore match. The repeated arm keeps that team for two stages. The independent pair permits overlap. The last two arms use disjoint teams, with only the last reversing direction. Direct, fixed, independent paired and disjoint arms respectively integrate 1, 56, 3,136 and 560 schedules. Directions and entry points are immaterial under Theorem 2.

| Model | I, bits | H given O | TV | Best guess |
|---|---:|---:|---:|---:|
| Direct correspondence | 3.0000 | 0.0000 | 1.0000 | 100.00% |
| Static pool | 0.6528 | 2.3472 | 0.4018 | 47.66% |
| Circular single | 0.6528 | 2.3472 | 0.4018 | 47.66% |
| Rotating single | 0.6528 | 2.3472 | 0.4018 | 47.66% |
| Same team twice | 0.3202 | 2.6798 | 0.2065 | 30.57% |
| Independent pair | 0.1486 | 2.8514 | 0.1614 | 26.63% |
| Disjoint, same direction | 0.0901 | 2.9099 | 0.1384 | 24.61% |
| Full N3GPTC | 0.0901 | 2.9099 | 0.1384 | 24.61% |

**Table 1.** Schedule averages under the primary law. Exact finite integration with floating-point logarithms. Best prior guess is 12.5%. The full model still permits almost twice that success rate.

The 0.5627-bit difference from a static pool decomposes along these controls into 0.3326 from a second pass with fresh coins, 0.1716 from independently changing teams and 0.0585 from requiring disjoint teams. Reversal adds zero. These are sequential contrasts. The assignment of credit depends on the order of the controls. Pooling together with hidden mixing accounts for the direct-to-pool gain. With q = 0, pooling alone gives zero gain.

### Simulation check

We generated 32,768 matched episodes with seed 331560. Each episode shares a permutation of recipients, the first team and common operator-by-stage random tapes across arms. Each applied shuffle permutes all eight cells. The mean of log₂[8W(Y | X,S)] estimates I under the known law. This checks the simulator against the theory without fitting a channel from sparse observations.

Static minus full was 0.5549 bits, with simultaneous 95% interval [0.4807, 0.6291]. Independent pair minus full was 0.0521 [−0.0221, 0.1263]. Same-direction disjoint minus full was −0.0003 [−0.0745, 0.0739]. The last two intervals include zero. For q = 1/2, possible scores lie in [−1,3]. Paired differences lie in [−4,4]. Hoeffding's bound [8] and a union bound over seven contrasts give half-width 8√(ln(280)/(2 × 32768)). The intervals quantify simulation noise only.

---

## 6   Where the primary result fails

### Varying mixing and the observer

Across 45 combinations of f = 0 through 8 and q in {0, 1/4, 1/2, 3/4, 1}, the full model improves on the fixed pool in 29 and ties in 16. These grid counts are a sensitivity check. They supply no estimate of how often a condition occurs in practice. With the skewed prior, leakage falls from 0.514 to 0.071 bits. The best guess for the full design still succeeds half the time, exactly the prior maximum.

**Intermediate visibility.** Once the observer sees the first output vector, the second is a randomized function of an already known vector and the schedule. It is conditionally independent of X given the first vector and S. Both designs then leak 0.6528 bits. A private second shuffle cannot erase a previously recorded observation.

**An extra opportunity for disclosure.** Suppose an independent flag at each stage reveals X perfectly with probability r. The observer knows when the flag fires. No such flag is asserted to exist. For s stages the probability of no flag is (1−r)ˢ. Residual entropy is exactly that probability times its value without flags. The same factor multiplies one minus guess success and one minus TV.

| Flag probability per stage | Single I | Full I | Single TV | Full TV |
|---|---:|---:|---:|---:|
| 0% | 0.6528 | 0.0901 | 0.4018 | 0.1384 |
| 10% | 0.8875 | 0.6430 | 0.4616 | 0.3021 |
| 25% | 1.2396 | 1.3632 | 0.5513 | 0.5153 |
| 50% | 1.8264 | 2.2725 | 0.7009 | 0.7846 |
| 100% | 3.0000 | 3.0000 | 1.0000 | 1.0000 |

**Table 2.** Solving (1−r)² × 2.909893 = (1−r) × 2.347184 gives the interior crossover r = 0.193378. The TV and guess crossover is 0.305699. At 25% the full design loses on information and wins on the two decision metrics. The primary endpoint stays fixed.

### One known pairing can matter

A shared uniform cyclic shift gives the same single-target channel as a uniform shuffle under exchangeable background labels. If one unrelated pairing is already known, its shifted position identifies the shift and thus every pairing. A uniform random permutation need not do so. A separate four-slot check enumerates 24 assignments and four shifts and verifies this distinction for the cyclic case. A target metric alone cannot establish graph privacy.

---

## 7   Repetition and processing order

### A persistent relationship can reverse the ranking

Consider an explicitly different law with ideal shuffling, q = 1. Draw the target origin once and keep it for B batches. In each batch independently permute the other seven labels, with fresh hidden shuffles even when two batches share a pulse. The public schedule tells the observer when every selected operator belongs to F. Any such batch determines X. Otherwise the output is uniform and independent of X. Leakage over all B batches is therefore three bits times the probability of at least one completely visible batch.

To compute that probability, assign mass 1/56 to each initial team. At every step distribute surviving mass uniformly to permitted successors. Discard mass when the current batch is fully visible. The sum left after B steps is the probability of no disclosure. This recurrence respects the shared pulse between successive batches. Treating their outcomes as independent would give a different answer.

| Batches | Fixed pool | Rotating single | Independent pair | Full N3GPTC |
|---|---:|---:|---:|---:|
| 1 | 35.71% | 35.71% | 12.76% | 3.57% |
| 4 | 35.71% | 82.92% | 36.31% | 13.02% |
| 8 | 35.71% | 97.08% | 58.51% | 24.24% |
| 12 | 35.71% | 99.50% | 72.97% | 34.01% |
| 13 | 35.71% | 99.68% | 75.72% | 36.24% |
| 16 | 35.71% | 99.91% | 82.39% | 42.51% |

**Table 3.** Probability of ever revealing X with six visible operators. The fixed pool draws its team once. The full design crosses the fixed pool between batches 12 and 13. For seven visible operators the crossing is between batches 3 and 4. These are comparisons across random deployments. A particular fully visible fixed pool always reveals the relationship.

### Does reversal matter if processing order changes outcomes?

In a separate exploratory model operator i secretly swaps slots i and i+1 modulo eight with probability 1/2 if hidden. A visible operator does nothing. Distinct edges in a disjoint two-pulse schedule form a forest. Each new edge joins two components with disjoint origin supports. Averaging the two affected posterior rows adds two bits to their summed entropy. Dividing by eight gives a gain of 1/4 bit per hidden edge, whatever the order.

Across 10,080 matched schedules per visible group, mean information, TV and guess success were unchanged by reversal for the empty group and all 70 four-member groups. With none visible, reversal lowered guess success on 768 schedules and raised it on 768. With four visible, every group averaged 2.25 bits of leakage, yet TV for origins 0 and 1 ranged from 0.25 to 1. An average improvement can leave a particular pair perfectly distinguishable.

---

## 8   Cost, delivery and service accounting

The historical project benchmark reported 60,004 versus 82,472 application bytes per cell including board copies, an increase of 37.444%. The public study does not rerun that implementation. Instead a separate offline workload counts a 256-byte frame once at ingress, three times per stage and once at egress. Direct traffic uses a single copy. The extra stage raises the pooled total from 1,280 to 2,048 bytes per cell, or 60%. This is sensitivity to a different copying rule. It neither confirms nor contradicts the historical measurement.

### Measured work and simulated failures

| Measure | Rotating single | Full N3GPTC |
|---|---:|---:|
| Logical positions for 128 batches | 128 | 129 |
| Completed cells at width 8, no faults | 1,024/1,024 | 1,024/1,024 |
| Median CPU µs per cell at width 8 | 0.915 | 1.371 |
| Median CPU µs per cell at width 64 | 0.544 | 0.792 |
| Median CPU µs per cell at width 512 | 0.417 | 0.655 |
| 1% transient outage, exact success | 97.03% | 94.15% |
| One fixed outage, exact success | 62.50% | 25.00% |

**Table 4.** Nine timed runs per model and width on one host, with warmup and randomized order. At width 512 the median CPU ratio is 1.57. Raw values overlap. The loop measures copying, scheduling and counting. It excludes encryption, transport, queueing, authentication and storage. Completion means reaching the final stage. There is no inference about end-to-end delivery or large networks.

All selected operators must be available. Independent 1% unavailability per operator and pulse implies success 0.99³ versus 0.99⁶. With one fixed operator unavailable, three of eight or six of eight distinct operators must avoid it. Separate 20,000-trial simulations give marginal 95% Wilson intervals [9] of 96.74–97.22% versus 93.82–94.47% for transient faults and 62.16–63.50% versus 24.42–25.62% for the fixed outage. No retries or replacements are modeled.

### Economic interpretation

At width 8 each arm completes 768 ordinary and 256 synthetic cover cells, including 128 self-addressed cells overall. The fault-free cost including cover rises from 1,707 to 2,731 application bytes per ordinary completion. If each attempt consumes its entire scheduled volume, the cost ratio rises to 1.65 for transient outages and 4 for one fixed outage. These figures are workload ratios, with no assumed monetary price.

Only aggregate workload counts enter the service comparison. Cover cannot certify human service. No actual service entitlement is inferred or rewarded. A separate verifiable accounting mechanism must demonstrate that its evidence discloses no additional pairing information. The near-term case for deployment is unproven. Under intermediate visibility the measured extra work buys no improvement on the primary metric.

---

## 9   Limitations and independent reproduction

### What the evidence supports

**Conditionally supported.** With an independent schedule, fresh composition of hidden permutations, exchangeable background labels and a final-only observer, disjoint pairing improves average single-target privacy in the primary case. The logical centre and reversal alone do not explain the improvement. With additional observations, repeated relationships or different mixing rules, the conclusion can weaken, vanish or reverse.

The strongest unverified premise is the observation law. The study assumes a balanced permutation workload and no relationship-dependent team choice. It does not measure an operational transcript, real-time delays, correlated failures, adaptive control, private side information, endpoint behaviour or the cost of verifying service. It establishes no cryptographic security level. Reducing average leakage about a random target leaves worst-case guarantees and the joint communication graph open.

### Reproduction protocol

Use the [public study directory](https://github.com/apesoft-official/nulladit-pelavium/tree/main/research/N3GPTC/01) at a recorded commit. From that directory run **python3 -B verify.py** using unoptimized CPython 3.12.16 and the standard library. The command regenerates all deterministic tables in temporary storage, compares them with the release and checks timing arithmetic. The adjacent membership verifier runs when present. Use **python3 cost.py > fresh.csv** for new machine-dependent times. The README gives artifact checks and review instructions.

An independently written internal calculation convolves discrete noise for the target and integrates hypergeometric counts. It agrees on all four primary endpoints. This is computational cross-checking within the project. Independent external replication, peer review, certification and standards recognition remain outstanding.

### Questions for reviewers

**First,** can the same advantage survive when a persistent target is only partially shuffled and adjacent batches share a team? The ideal-shuffle shortcut in Section 7 no longer applies. Compare a finite posterior calculation with matched synthetic histories, including a fixed-team control.

**Second,** which synthetic transcript fields can be justified by a separately specified protocol? Evaluate the public schedule, intermediate and final views, and aggregate service evidence separately. Preserve the same sender and receiver margins and include worst-case pairs.

**Third,** can a cost-matched single stage with more hidden mixing achieve the same leakage at greater availability? Define application bytes, failed attempts, CPU, latency and an acceptable failure rate before that comparison. Cost-effectiveness cannot be settled by selecting the 37.4% figure as a target after the fact.

### Research status and disclosures

This project-generated draft and its code were prepared with AI assistance for Apesoft Canada. The experimental design and the organization proposing it are connected. No outside endorsement, human-subject data, reward issuance or changes to live systems are involved. Human authorship review and venue-specific disclosures remain necessary before submission.

---

## References

1. Christiane Kuhn, Martin Beck, Stefan Schiffner, Eduard Jorswieck and Thorsten Strufe. [On Privacy Notions in Anonymous Communication](https://petsymposium.org/popets/2019/popets-2019-0022.php). *Proceedings on Privacy Enhancing Technologies* 2019(2), 105–125, 2019. [DOI](https://doi.org/10.2478/popets-2019-0022).

2. Andrei Serjantov and George Danezis. [Towards an Information Theoretic Metric for Anonymity](https://bib.mixnetworks.org/pdf/serjantov2002towards.pdf). *Privacy Enhancing Technologies*, PET 2002, Lecture Notes in Computer Science 2482, Springer, 41–53, 2003.

3. David Chaum. [Untraceable Electronic Mail, Return Addresses, and Digital Pseudonyms](https://users.ece.cmu.edu/~adrian/731-sp04/readings/Chaum81.pdf). *Communications of the ACM* 24(2), 84–88, 1981.

4. Ania M. Piotrowska, Jamie Hayes, Tariq Elahi, Sebastian Meiser and George Danezis. [The Loopix Anonymity System](https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/piotrowska). *26th USENIX Security Symposium*, 1199–1216, 2017.

5. Albert Kwon, David Lu and Srinivas Devadas. [XRD: Scalable Messaging System with Cryptographic Privacy](https://www.usenix.org/conference/nsdi20/presentation/kwon). *17th USENIX Symposium on Networked Systems Design and Implementation*, 759–776, 2020.

6. Debajyoti Das, Sebastian Meiser, Esfandiar Mohammadi and Aniket Kate. [Anonymity Trilemma: Strong Anonymity, Low Bandwidth Overhead, Low Latency – Choose Two](https://doi.org/10.1109/SP.2018.00011). *IEEE Symposium on Security and Privacy*, 108–126, 2018. [Authors' overview](https://freedom.cs.purdue.edu/projects/trilemma.html).

7. Christiane Kuhn, Friederike Kitzing and Thorsten Strufe. [SoK on Performance Bounds in Anonymous Communication](https://ps.tm.kit.edu/downloads/publications/kuhn20sok.pdf). *19th Workshop on Privacy in the Electronic Society*, ACM, 21–39, 2020. [DOI](https://doi.org/10.1145/3411497.3420218).

8. Wassily Hoeffding. [Probability Inequalities for Sums of Bounded Random Variables](https://doi.org/10.1080/01621459.1963.10500830). *Journal of the American Statistical Association* 58(301), 13–30, 1963.

9. Edwin B. Wilson. [Probable Inference, the Law of Succession, and Statistical Inference](https://doi.org/10.2307/2276774). *Journal of the American Statistical Association* 22(158), 209–212, 1927.

### Project sources and supplements

The [original public specification](https://github.com/apesoft-official/nulladit-pelavium/blob/b13dfc0af714b5a2998c67e3ced3110ab252ec9d/research/N3GPTC/README.md) documents the previous application-byte measurements. Its [membership verifier](https://github.com/apesoft-official/nulladit-pelavium/blob/b13dfc0af714b5a2998c67e3ced3110ab252ec9d/research/N3GPTC/verify_membership.py) supplies the initial finite-set check. Both are project records.

The [protocol](PROTOCOL.md), [order sensitivity supplement](order.md), [cost supplement](cost.md) and [reproduction guide](README.md) accompany this paper. The protocol fixed the primary simulation before execution. Preliminary mathematical calculations and exploratory timing preceded it. It was not independently preregistered.
