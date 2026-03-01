---
Type: RFC Draft
ID: RFC-004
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

# RFC-004: EU Staking & Slashing Economy Model

## 1. Meta
- **RFC ID**: RFC-004
- **Title**: EU Staking & Slashing Economy Model
- **Author**: Sisyphus
- **Status**: Draft
- **Target Layer**: L2 (Governance) / L4 (Infrastructure)
- **Target Realm**: System Realm

## 2. Context & Motivation
- **Current State**: The Nectar Economy Model (Appendix D) defines EU (Energy Unit) as compute/storage quota, with a simple "burn on failure, mint on success" mechanism.
- **Problem**: Direct burning for low-efficiency tasks makes agents extremely conservative, stifling innovation. Furthermore, unchecked minting leads to hyperinflation, while total depletion leads to agent "death" (bankruptcy) without a recovery path.
- **Proposed Solution**: Implement a "Staking & Slashing" model. Agents must stake EU to execute high-risk/exploratory tasks. Introduce a dynamic inflation control mechanism and a "welfare" baseline to prevent permanent bankruptcy.

## 3. Architecture & Design
- **Mechanism Design**:
  - **Staking (质押)**: Before executing a non-deterministic task (e.g., L3 Partner Mode suggestions), the agent stakes $X$ EU.
  - **Slashing (没收)**: If the task is rejected or causes errors, the staked $X$ EU is slashed (burned).
  - **Minting (铸造)**: If the task is highly rated by `@Prime` or the user, the agent receives $X + Y$ EU (stake returned + reward).
  - **Welfare Baseline (低保)**: Every agent receives a daily minimum EU drip (e.g., 10 EU) to ensure they can perform basic L1 (Tool Mode) tasks, preventing permanent death.
  - **Inflation Control**: The reward $Y$ is dynamically adjusted based on the total EU supply in the Hive. If total supply exceeds a threshold, $Y$ decreases (difficulty bomb).
- **Data Flow**:
  1. Agent proposes task -> Calculates required stake.
  2. `NectarLedger` locks the staked EU.
  3. Task executes -> Feedback received.
  4. `NectarLedger` processes Slash or Mint based on feedback.
- **Security / Sovereignty Impact**: Encourages calculated risk-taking while maintaining strict resource constraints. Prevents runaway compute costs.

## 4. Implementation Plan
- [ ] Step 1: Define the `NectarLedger` class in `08-infrastructure/02-systems/governance/`.
- [ ] Step 2: Implement `stake(agent_id, amount)`, `slash(agent_id, amount)`, and `mint(agent_id, amount)` methods.
- [ ] Step 3: Implement the daily welfare drip cron job.
- [ ] Step 4: Integrate the ledger check into the `AgenticWorkflowEngine` pre-execution hook.

## 5. Verification & Metrics
- **Acceptance Criteria**: 
  - An agent cannot execute a high-risk task if its EU balance is below the required stake.
  - Total EU supply remains within 20% of the target equilibrium over a 7-day simulated period.
- **Metrics Impact**: 
  - **Metabolic Activity**: Positive (creates a healthy cycle of resource consumption and generation).

## 6. Rollback Strategy
- **Trigger Condition**: Agents become paralyzed due to lack of EU, or hyperinflation breaks the API budget.
- **Rollback Steps**: Disable the staking requirement. Revert to a flat, infinite EU model for all authorized agents.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
