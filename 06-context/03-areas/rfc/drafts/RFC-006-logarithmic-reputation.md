---
Type: RFC Draft
ID: RFC-006
Status: DONE
Strategy: Sovereignty
Pack: CORE-PRIMITIVES
Version: 1.0.0
Owner: '@Prime'
Created: 2026-02-23
Updated: '2026-02-28'
Layer: L2
Maturity: 10
Authority: 04-governance/INDEX.md
---

# RFC-006: Logarithmic Reputation System

## 1. Meta
- **RFC ID**: RFC-006
- **Title**: Logarithmic Reputation System for Sybil Resistance
- **Author**: Sisyphus
- **Status**: Draft
- **Target Layer**: L2 (Governance)
- **Target Realm**: System Realm

## 2. Context & Motivation
- **Current State**: The Sovereign Handshake (Appendix E) and Nectar Economy (Appendix D) rely on "Reputation" to assign trust levels and EU multipliers.
- **Problem**: A linear reputation system suffers from the "Matthew Effect" (the rich get richer). Early agents accumulate massive reputation, making them untouchable, while new agents can never catch up. Furthermore, linear systems are vulnerable to Sybil attacks (creating many fake agents to farm reputation).
- **Proposed Solution**: Implement a Logarithmic Reputation System with time-based decay. Reputation growth slows down as it gets higher, and idle reputation decays over time.

## 3. Architecture & Design
- **Mechanism Design**:
  - **Logarithmic Growth**: Reputation score $R$ increases based on successful tasks $T$. Formula: $R_{new} = R_{old} + \frac{k}{\log(R_{old} + 2)}$, where $k$ is a task difficulty constant.
  - **Time-based Decay**: Reputation decays daily if no successful tasks are completed. Formula: $R_{new} = R_{old} \times (1 - d)$, where $d$ is the decay rate (e.g., 0.01 for 1% daily decay).
  - **Sybil Resistance**: New agents start at $R=0$. The logarithmic curve makes it computationally expensive to farm high reputation across multiple fake identities, as the marginal cost of reputation increases.
- **Data Flow**:
  1. Agent completes a task successfully.
  2. `ReputationManager` calculates the delta using the logarithmic formula.
  3. `ReputationManager` updates the agent's score in the ledger.
  4. A daily cron job applies the decay formula to all agents.
- **Security / Sovereignty Impact**: Ensures a meritocratic ecosystem where trust must be continuously earned and cannot be easily gamed by malicious actors.

## 4. Implementation Plan
- [ ] Step 1: Define the `ReputationManager` class in `08-infrastructure/02-systems/governance/`.
- [ ] Step 2: Implement the `add_score(agent_id, task_difficulty)` method using the log formula.
- [ ] Step 3: Implement the `apply_daily_decay()` method.
- [ ] Step 4: Integrate the reputation score into the `ZKPoAMock` handshake (as a secondary trust metric) and the `NectarLedger` (as an EU multiplier).

## 5. Verification & Metrics
- **Acceptance Criteria**: 
  - Completing 10 tasks at $R=100$ yields significantly less reputation gain than completing 10 tasks at $R=10$.
  - An agent inactive for 30 days loses a measurable percentage of its reputation.
- **Metrics Impact**: 
  - **Sovereignty Integrity**: Positive (mitigates Sybil attack vectors).

## 6. Rollback Strategy
- **Trigger Condition**: The logarithmic curve is too steep, making it impossible for agents to reach high trust tiers, or the decay rate causes active agents to lose rank unfairly.
- **Rollback Steps**: Adjust the constants $k$ and $d$. If still problematic, revert to a linear reputation model with a hard cap.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
