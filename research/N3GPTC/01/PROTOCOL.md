# Study 01 • Analytic and synthetic test plan

15 December 2026 · Apesoft Canada · Founder Chad Dallas McDonald

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) tracks the separate deployed encryption reference.

This is a model study of Nulladit's 3Gold Pelavium Traffic Standard (N3GPTC). This plan fixes the primary simulator and sensitivity grid. Analytic predictions and exploratory cost work preceded it. There was no third-party preregistration. All settings are hypothetical. Retain every arm and sign, including a tie or reversal.

## Decision and unit

The variable of interest is X, the origin of the ordinary cell to recipient 0 in a random bijection of eight synthetic senders to eight recipients. Each sends and receives once, including possible self-addressing. Recipients 0–5 label ordinary service and 6–7 cover in this fixture only. This makes ordinary or cover status independent of X. Fix these counts and compare relationships under exactly the same traffic. Use mutual information in bits per target as primary outcome. Report residual entropy, posterior best-guess probability and total variation between X=0 and X=1. The latter compares self with an external origin at identical margins.

A strict improvement requires lower expected leakage for full than **both** static and circle. Also compare rotating. Treat equality as no strict gain. Use complete finite integration for the decision. Validate implementation separately with 32,768 independent matched episodes, seed 331560, using the mean true log likelihood ratio and simultaneous 95% Hoeffding intervals for seven paired differences from full. The simulation tests numerical agreement. Its intervals do not cover model error. No selection based on effect size or a cost threshold.

## Architecture and observation law

Use eight distinct eligible operators, three per stage, and a fixed visible subset of four chosen before uniform draws. Distinguish positions from operators. A known direct mapping, a fixed pool, a fixed logical circle, a rotating single triple, a fixed triple repeated twice, two independent triples, adjacent disjoint triples and the complete disjoint alternating design form the eight arms. In the static arms choose the fixed team uniformly at episode start. In the full arm reverse the traversal around the logical circle on the following pulse. Neither a physical central server nor an observed origin label for pooled traffic is assumed.

For each occurrence outside the visible subset, independently apply an unobserved uniform permutation with probability 1/2 and otherwise preserve order. Visible steps preserve order in observer coordinates. Observe the public schedule and final ordered vector of recipient labels, with no intermediate matching. Direct preserves the input order. This deliberately simplified law tests an assumption about mixing. It assigns no measured probability to an actual operator. Compare a non-mixing pool and ideal mixing as boundary cases.

Vary visible count from 0 to 8, hidden shuffle probability over 0, 1/4, 1/2, 3/4, 1, a prior with probability 1/2 on self, a revealed intermediate vector, and a separate perfect relationship indicator independently present per stage with probability 0, 1/10, 1/4, 1/2 or 1. Evaluate repeated observations separately from one-target episode averages. Cost and failure tests have separate synthetic units. Historical counts of 60,004 and 82,472 application bytes per cell are reference points only.

All data are simulated locally. No participant records, service rewards, network transport, contracts or operational actions.
