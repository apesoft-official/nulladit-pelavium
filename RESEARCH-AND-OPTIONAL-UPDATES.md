# Research Agents, Scientific Review, and Optional Updates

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

## Voluntary node updates and user choice

A proposed or approved cryptographic update is offered for adoption; it does not authorize a central forced update. Node operators control whether and when to install compatible releases. NULLADIT's design objective is to let messaging users choose nodes according to the versions, evidence and behavior they are willing to trust. A client must present accurate, reviewable node information before claiming to support that choice.

Voluntary updates can result in different nodes running different versions. Compatibility, security status and service behavior must therefore be communicated clearly. Governance approval authorizes a candidate under the applicable rules; it does not compel installation or certify that every operator has adopted it.

## Proof of Service and genuine human messaging

The intended Proof-of-Service reward design requires reviewable evidence of eligible network service. Delivery and storage rewards should be grounded in verifiable service supporting genuine, eligible human-originated messages under privacy-preserving, governance-approved rules. Synthetic cover traffic, node-generated decoys, agent-generated test traffic and unverifiable claims must not be counted as genuine human-message service.

Availability challenges can establish reachability, but alone do not prove service to genuine human messages. Any separately rewarded availability work requires a bounded, verifiable rule and an approved cap so availability alone cannot become the primary basis for substantial NULL22 rewards without eligible human-message service. A node that cannot prove eligible service should receive no reward for that claimed work. Reward rules must not require disclosure of message plaintext or publish a user's identity or communication graph.

**Implementation boundary:** These are design and governance requirements. They do not prove that node selection, update controls, human-message eligibility checks, or the Proof-of-Service reward gate are currently enforced in production contracts or clients. Production activation requires implementation, negative testing, independent review, applicable approvals and verifiable release evidence.
