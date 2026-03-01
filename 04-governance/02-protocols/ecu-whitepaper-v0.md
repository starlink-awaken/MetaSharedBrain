---
Type: Protocol
Status: DRAFT
Version: '0.1'
Owner: '@GM'
Authority: 04-governance/02-protocols/INDEX.md
Created: '2026-02-21'
Updated: '2026-02-21'
Layer: L2
Depends-On:
  - 04-governance/02-protocols/finops-protocol.md
  - 04-governance/02-protocols/decision-authorization-protocol.md
  - 03-vision/02-strategy/phase3-symbiosis-blueprint.md
---

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. Formal Abstract ≝

```
ECUeconomicmodel ≝ {
  issuance: SprintCap,
  earning: task_based,
  spending: operation_catalog,
  recovery: clawback_policy,
  risk_control: guardrail_set
}
```

# ECU Whitepaper v0: Execution Compute Unit Internal Economy

## 1. Overview and Scope
The Execution Compute Unit (ECU) is an internal accounting unit for SharedBrain operations. ECU is not a fiat proxy, not a tokenized asset, and not a cryptocurrency integration target. This whitepaper defines sprint-level issuance, task-level earning, operation-level spending, recovery clawbacks, and risk controls for 1-week and 2-week sprint cycles.

## 2. Governance Alignment (Normative References)
- **FinOps baseline**: `04-governance/02-protocols/finops-protocol.md` (cost awareness, budgeting, rate limiting).
- **Authority baseline**: `04-governance/02-protocols/decision-authorization-protocol.md` (role authority matrix and escalation chain).
- **Phase context**: `03-vision/02-strategy/phase3-symbiosis-blueprint.md` (Phase 3 operating model, control plane, fail-closed governance).
- **Separation of duties invariant**: approver != budget_owner != executor.

## 3. Issuance (SprintCap)

### 3.1 Issuance Formula
Sprint budget per sprint cycle is minted as:

`SprintCap = BaseCap x TeamSizeMultiplier x SprintDurationFactor`

Where:
- `BaseCap = 1000 ECU` (default baseline for 1-week sprint).
- `TeamSizeMultiplier`:
  - `1.0` for `1-3` agents.
  - `1.5` for `4-6` agents.
  - `2.0` for `7+` agents.
- `SprintDurationFactor`:
  - `1.0` for `1 week`.
  - `1.8` for `2 weeks`.

### 3.2 Issuance Authorization
- **Authorized approvers only**: `@Prime` or `@Board`.
- `@GM` may prepare issuance proposal; `@Keeper` may execute allocation after approval.
- Issuance request must include: `team_size`, `sprint_duration`, computed `SprintCap`, and budget owner.

## 4. Earning (Task Completion)

### 4.1 Earning Formula
Task earning is computed as:

`Base earning = Task complexity weight x Quality multiplier x Time bonus`

Operationally:

`EarnedECU(task) = ComplexityWeight x QualityMultiplier x TimeBonus`

### 4.2 Complexity Weights
- `Trivial = 5`
- `Low = 10`
- `Medium = 25`
- `High = 50`
- `Critical = 100`

### 4.3 Quality Multiplier
- `0.5` = rejected
- `0.8` = accepted with revision
- `1.0` = accepted
- `1.2` = exceptional

### 4.4 Time Bonus
- `1.0` = on-time
- `1.1` = early by more than `20%`
- `0.9` = late by more than `20%`

## 5. Spending (Operation Cost Catalog)

### 5.1 Canonical Cost Table
| Operation | ECU Cost |
| :--- | ---: |
| Agent instantiation | 5 |
| Tool invocation (simple) | 1 |
| Tool invocation (complex/external API) | 3 |
| File creation | 2 |
| File modification | 1 |
| Review/audit cycle | 10 |
| Sprint planning overhead | 15 |

### 5.2 Spending Rules
- Every spend event must bind to a `task_id` and owning role.
- Cost events are booked against active sprint budget first; emergency fund requires separate authorization.
- Non-catalog operations are disallowed until explicitly ratified by governance update.

## 6. Recovery (Clawback)

### 6.1 Clawback Formulae
- Failed task clawback: `Clawback = 0.80 x EarnedECU(task)` returned to sprint pool.
- Abandoned task clawback: `Clawback = 1.00 x EarnedECU(task)` returned to sprint pool.

### 6.2 Quality Degradation Ladder
Progressive enforcement for repeated quality degradation:
1. **Warning**: first degraded-quality event in sprint (quality result <= accepted with revision).
2. **Level 1 Reduction**: `20%` earning reduction on next assigned task after second degraded-quality event.
3. **Level 2 Reduction**: `50%` earning reduction on next assigned task after third degraded-quality event.
4. **Suspension**: assignment freeze for `1 sprint cycle` after fourth degraded-quality event.

### 6.3 Recovery Grace Period
- Grace period is exactly `1 sprint cycle`.
- If quality is restored to accepted or exceptional for the entire grace sprint, degradation level resets.

## 7. Risk Control

### 7.1 Hard Guardrails
- Per-agent spending cap: `AgentSpendCap = 0.30 x SprintCap`.
- Speed limit: no single agent may spend more than `50 ECU` in any rolling `1-hour` window.
- Debt limit: agent minimum balance is `-0.10 x EarnedECU(agent)` (max negative exposure = `10%` of earned ECU).
- Circuit breaker: when `TotalSpend >= 0.90 x SprintCap`, all non-critical operations pause.
- Emergency fund: `EmergencyFund = 0.05 x SprintCap`, allocatable by `@Prime` only.

### 7.2 Control Logic
- Breach of any hard guardrail triggers fail-closed behavior and escalation per DAP.
- Circuit breaker release requires explicit approval from `@Board` or `@Prime` and incident note.
- Debt-limit breach blocks further non-critical spend until balance is recovered.

## 8. Glossary
- **ECU**: Execution Compute Unit; internal accounting unit only.
- **SprintCap**: total ECU minted for one sprint cycle.
- **BaseCap**: baseline issuance amount before multipliers (`1000 ECU`).
- **TeamSizeMultiplier**: issuance multiplier by active agent count.
- **SprintDurationFactor**: issuance multiplier by sprint length.
- **ComplexityWeight**: base weight for task difficulty class.
- **QualityMultiplier**: earning multiplier based on acceptance quality.
- **TimeBonus**: earning multiplier based on delivery timing.
- **Clawback**: returned ECU from failed/abandoned work.
- **Debt Limit**: maximum permitted negative balance (`10%` of earned ECU).
- **Circuit Breaker**: automatic pause when spend pressure exceeds threshold.
- **Emergency Fund**: reserved ECU pool (`5%` of SprintCap) for Prime-only allocation.

## 9. Version History
| Version | Date | Change | Author |
| :--- | :--- | :--- | :--- |
| v0.1 | 2026-02-21 | Initial draft of ECU internal economic model | @GM |

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
