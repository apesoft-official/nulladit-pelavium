# Invictavium bound: a fixed cover share cannot hide arbitrary skew

**Status: mathematical lower bound under a count-only observer model. Not a privacy proof or live-traffic result.**

## Question

Can a pool-wide synthetic-traffic budget capped at 25% of combined traffic guarantee that every wallet’s observed count is uncorrelated with its genuine activity, even when genuine activity is heavily skewed?

## Definitions and assumptions

For one direction and observation window, let R be total genuine cells, S total synthetic cells, and let a heavy wallet send qR genuine cells, where 0 <= q <= 1. The attacker observes wallet-level counts and synthetic cells cannot erase genuine cells. To give the allocator its best chance to hide this wallet, assume it assigns no synthetic cells to that wallet and may assign every synthetic cell to other wallets.

Interpret “25% synthetic” as share of combined emitted traffic:

    alpha = S/(R+S) <= 0.25.

Then S <= alpha/(1-alpha) R, and the heavy wallet's observed share is at least:

    qR/(R+S) >= q(1-alpha).

At alpha=0.25, the observed share is therefore at least 0.75q. A user responsible for 90% of genuine traffic must remain at least 67.5% of combined observed traffic in this best case.

If instead “25%” means synthetic-to-real ratio S/R <= 0.25, then total traffic share is only 20%, and the corresponding lower bound is q/(1+0.25)=0.8q; for q=0.9 this is 72%.

More generally, to push this wallet’s observed share to at most threshold tau, even under the favorable assumption of zero synthetic cells assigned to it, the combined-traffic synthetic fraction must satisfy alpha >= 1 - tau/q (when q>tau). For q=0.9 and tau=0.5, at least 44.44% combined synthetic traffic is required. If initial coverage assigns synthetic cells to the heavy wallet, its observed count grows and may make identification easier under this count-only model.

## Result and scope

This is an algebraic lower bound, not a simulation result. It disproves the universal claim that a fixed 25%-of-combined budget can guarantee an arbitrary heavy-tailed wallet is hidden from a count observer. It does not show that every attacker can identify every sender: hidden identities, timing, mixing, noise, and attacker priors require a richer trace-distribution model. It also does not quantify differential privacy, cover-set entropy, or correlation under an actual allocation policy.

The denominator matters. S/(R+S)=25% is equivalent to S/R=1/3, not S/R=1/4. Reports and budget code must state which definition they use and apply the cap separately per direction as required.

## Research context

Loopix studies cover traffic with Poisson mixing, tunable latency and cover volume, and a defined global-passive-adversary model; its guarantees are architecture-specific, not inherited by this simple count bound. NetShaper gives configurable differential-privacy traffic-shaping guarantees with bandwidth and latency trade-offs; a nominal 25% traffic cap is not itself a differential-privacy guarantee. These primary systems show why a useful comparison needs an explicit observer, workload, privacy definition, and cost metric.

## Open questions and next step

- Re-run allocation experiments with the adversary ranking wallet activity and estimating posterior probabilities, rather than treating correlation as the only privacy metric.
- Sweep q, budget denominator, initial coverage policy, and cumulative max-min policy; report the bound alongside empirical results.
- Add timing and packet-size visibility, active injection/drop, collusion, and endpoint compromise in isolated synthetic traces.
- Define a DP adjacency relation and composition budget before calling any traffic shaping differentially private.
- Keep offline registrations, rotating epoch capabilities, minimum two-year cover eligibility, non-clawback time grants, retirement cohorts, and compensation accounting as separate state-machine invariants.

## Primary sources

- Ania Piotrowska et al., [The Loopix Anonymity System (USENIX Security 2017)](https://www.usenix.org/system/files/conference/usenixsecurity17/sec17-piotrowska.pdf). Analyzes a particular mix-network using cover traffic and Poisson mixing against stated adversaries; it does not prove this pool allocator secure.
- Amir Sabzi et al., [NetShaper: A Differentially Private Network Side-Channel Mitigation System (USENIX Security 2024)](https://www.usenix.org/system/files/sec24summer-prepub-168-sabzi.pdf). Provides a traffic-shaping mechanism with differential-privacy guarantees and configurable bandwidth/latency trade-offs; a fixed cover percentage alone does not imply DP.
- Stephen A. Cook, [The Complexity of Theorem-Proving Procedures (STOC 1971)](https://doi.org/10.1145/800157.805047). NP-completeness concerns formal decision problems and polynomial reductions, not the truth of this traffic model.
