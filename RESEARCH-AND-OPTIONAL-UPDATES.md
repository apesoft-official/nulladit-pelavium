# Research Agents, Scientific Review, and Founding Protocol Standards

**Status: engineering policy and research plan. This document does not claim that a research result or reward gate is already deployed.**

## Research while the project lead is at work

NULLADIT uses scheduled research agents to investigate post-quantum resistance and related privacy questions while the project lead is at work. Their role is to find and cite primary sources, examine assumptions, develop threat models, propose experiments, run reproducible isolated tests where authorized, and report limitations and negative results.

Founder-developed theories are treated as research hypotheses until their assumptions and evidence have been examined. Agent output is a research aid, not proof, independent peer review, a security certification, or authority to release software. The project lead decides what to implement and when. Agents do not autonomously approve a protocol change, compel a node update, activate mining, or authorize a deployment.

## Evidence and implementation path

Research reports should distinguish:

1. **Hypothesis or design proposal** — a question or model to evaluate.
2. **Source-backed analysis** — primary literature and standards cited, with assumptions stated.
3. **Formal result** — a proof or argument that states exactly which model and assumptions it covers.
4. **Reproducible experiment** — code, synthetic data, methods, baselines, uncertainty and negative results recorded.
5. **Implementation evidence** — tests against the actual candidate implementation, including adversarial and interoperability cases.
6. **Independent review and governance** — review of the exact immutable candidate and its risks, costs and migration plan.
7. **Verified release evidence** — source, artifact and release identifiers reconciled in NODSEL.

These stages are not interchangeable. A simulation is not a proof; passing tests do not establish general security; independent review does not itself deploy a change. Quantum-resistant claims must identify the algorithms, parameters, key lifecycle, threat model, implementation and release actually covered.

## Founding lattice standard and operator release autonomy

Hybrid classical and lattice-based post-quantum key establishment is a founding NULLADIT messaging protocol requirement, not an optional feature. Once the approved suite is implemented and enforcement is activated, network-conforming messaging clients and nodes must reject classical-only downgrade. The exact suite, wire format, key lifecycle, cross-client interoperability, independent review, and immutable release evidence remain required before anyone may claim this standard is active or deployed.

This protocol requirement does not silently update operator systems. Node operators control which software they install and when. A node that has not adopted the required suite may continue operating under its chosen software, but it is not conforming for protected messaging once enforcement begins. Clients should disclose that status accurately and route protected conversations only through nodes meeting the required protocol. Users retain choice among trusted, conforming nodes.

Governance and release processes still apply to implementation and activation. Setting the founding standard does not make a research fixture, code review, or documentation change equivalent to a verified network deployment.

## Proof of Service and genuine human messaging

The intended Proof-of-Service reward design requires reviewable evidence of eligible network service. Delivery and storage rewards should be grounded in verifiable service supporting genuine, eligible human-originated messages under privacy-preserving, governance-approved rules. Synthetic cover traffic, node-generated decoys, agent-generated test traffic and unverifiable claims must not be counted as genuine human-message service.

Availability challenges can establish reachability, but alone do not prove service to genuine human messages. Any separately rewarded availability work requires a bounded, verifiable rule and an approved cap so availability alone cannot become the primary basis for substantial NULL22 rewards without eligible human-message service. A node that cannot prove eligible service should receive no reward for that claimed work. Reward rules must not require disclosure of message plaintext or publish a user's identity or communication graph.

**Implementation boundary:** These are design and governance requirements. They do not prove that node selection, update controls, human-message eligibility checks, or the Proof-of-Service reward gate are currently enforced in production contracts or clients. Production activation requires implementation, negative testing, independent review, applicable approvals and verifiable release evidence.
