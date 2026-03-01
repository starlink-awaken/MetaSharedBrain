---
Type: Governance-Metrics
Status: DRAFT
Version: "0.1"
Owner: "@Board"
Authority: 03-vision/INDEX.md
Created: "2026-02-21"
Updated: "2026-02-21"
Layer: L1
Depends-On:
  - 04-governance/02-protocols/ecu-whitepaper-v0.md
  - 04-governance/02-protocols/delegated-autonomy-raci.md
  - 04-governance/02-protocols/decision-authorization-protocol.md
  - 03-vision/02-strategy/phase3-symbiosis-blueprint.md
---

# Phase 1 Acceptance Metrics (v0.1)

## 0. Abstract
This document defines Phase 1 success criteria for the Autonomous Digital Enterprise using two metric classes: P0 hard gates (sprint-blocking) and P1 optimization metrics (non-blocking, improvement-oriented). P0 metrics enforce fail-closed governance and financial safety; P1 metrics drive throughput, quality, and process efficiency. Economic and governance controls are normatively anchored to the ECU Whitepaper and Delegated Autonomy RACI protocol.

## 1. Scope and Normative References
- ECU economics baseline: `04-governance/02-protocols/ecu-whitepaper-v0.md`
- Governance/RACI baseline: `04-governance/02-protocols/delegated-autonomy-raci.md`
- Authority/escalation hierarchy: `04-governance/02-protocols/decision-authorization-protocol.md`
- OKR and evidence-gate alignment: `03-vision/02-strategy/phase3-symbiosis-blueprint.md`

## 2. Metric Summary Table (Single View)

| ID | Name | Tier | Owner | Threshold |
| --- | --- | --- | --- | --- |
| P0-01 | ECU Ledger Accuracy | P0 | @GM | Ledger deviation <= 10% (per sprint reconciliation) |
| P0-02 | Auto-Approval False Positive Rate | P0 | @Board | False positive rate <= 2% (per sprint) |
| P0-03 | Separation of Duties Compliance | P0 | @GM | 100% compliance (zero violations, continuous) |
| P0-04 | Task Completion Rate | P0 | @Keeper | >= 70% sprint tasks completed |
| P0-05 | Circuit Breaker Effectiveness | P0 | @GM | Breaker activates < 5 minutes of 90% SprintCap spend |
| P1-01 | Agent ECU Efficiency | P1 | @Keeper | Earned ECU / Spent ECU >= 1.5 target |
| P1-02 | Proposal Processing Time | P1 | @Board | Standard < 24h; Elevated < 48h; Strategic < 72h |
| P1-03 | Quality Multiplier Distribution | P1 | @Keeper | Mean quality multiplier >= 0.9 |
| P1-04 | Sprint Planning Overhead | P1 | @Board | Planning overhead <= 20% of SprintCap |
| P1-05 | Escalation Frequency | P1 | @GM | <= 10% of proposals require escalation |

## 3. P0 Hard Gates (Must Pass)

### P0-01 ECU Ledger Accuracy
- Owner: `@GM`
- Sampling Window: Per-sprint reconciliation plus rolling 24h variance monitor
- Threshold: Ledger deviation <= 10%
- Alert Action: If deviation > 10% at sprint midpoint, auto-escalate to `@Prime` and freeze non-critical budget expansion
- Fail-Fast Trigger: If deviation > 15% in any 24h window, trigger emergency pause, notify `@Prime`, and run incident reconciliation
- Normative Reference: ECU guardrails, SprintCap accounting, circuit-breaker discipline (`ecu-whitepaper-v0.md`)

### P0-02 Auto-Approval False Positive Rate
- Owner: `@Board`
- Sampling Window: Per-sprint, full post-hoc review of all auto-approved proposals
- Threshold: False positive rate <= 2%
- Alert Action: Flag any single auto-approval exceeding approved ECU budget by > 10%, with immediate Board review ticket
- Fail-Fast Trigger: If false positive rate > 5%, suspend auto-approval lane and revert to manual approval workflow
- Normative Reference: Proposal classification and approval lanes (`delegated-autonomy-raci.md`)

### P0-03 Separation of Duties Compliance
- Owner: `@GM`
- Sampling Window: Continuous, every decision event at submission and pre-write validation
- Threshold: 100% compliance (zero SoD violations)
- Alert Action: Real-time violation alert to governance channel and immutable audit event with SoD error code
- Fail-Fast Trigger: Any single SoD violation halts decision pipeline and notifies `@Prime`
- Normative Reference: `approver != budget_owner != executor` invariant and SoD error codes (`delegated-autonomy-raci.md` §3, §8)

### P0-04 Task Completion Rate
- Owner: `@Keeper`
- Sampling Window: Per-sprint with daily burn tracking
- Threshold: >= 70% of sprint tasks completed by sprint close
- Alert Action: Daily burndown anomaly detection raises operational risk alert to `@GM` and `@Board`
- Fail-Fast Trigger: If projected completion < 50% at sprint midpoint, trigger mandatory sprint replanning
- Normative Reference: Sprint execution rhythm and KPI-stability expectations (`phase3-symbiosis-blueprint.md`)

### P0-05 Circuit Breaker Effectiveness
- Owner: `@GM`
- Sampling Window: Per trigger event, event-by-event verification
- Threshold: Circuit breaker activates < 5 minutes when TotalSpend reaches 90% of SprintCap
- Alert Action: Every breaker activation is logged, reviewed, and attached to incident note within the same sprint day
- Fail-Fast Trigger: If response > 10 min OR breaker fails to activate, perform immediate manual intervention and pause all non-critical operations
- Normative Reference: 90% spend breaker and fail-closed control logic (`ecu-whitepaper-v0.md`)

## 4. P0 Fail-Fast Decision Tree

```text
Start P0 Check
  |
  +-- P0-03 SoD violation detected?
  |      +-- Yes -> Halt decision pipeline immediately -> Notify @Prime -> Governance incident workflow
  |      +-- No  -> Continue
  |
  +-- P0-05 breaker failed when spend >= 90% SprintCap?
  |      +-- Yes -> Manual intervention now -> Pause non-critical ops -> Incident review
  |      +-- No  -> Continue
  |
  +-- P0-01 deviation > 15% in rolling 24h?
  |      +-- Yes -> Emergency pause -> Notify @Prime -> Reconciliation
  |      +-- No  -> Continue
  |
  +-- P0-02 false positive rate > 5%?
  |      +-- Yes -> Suspend auto-approval -> Revert to manual
  |      +-- No  -> Continue
  |
  +-- P0-04 midpoint projected completion < 50%?
         +-- Yes -> Trigger sprint replanning
         +-- No  -> Continue sprint under normal control
```

## 5. P1 Optimization Metrics (Track, Optimize, Do Not Block)

### P1-01 Agent ECU Efficiency
- Owner: `@Keeper`
- Sampling Window: Per-sprint per-agent
- Threshold: Earned ECU / Spent ECU >= 1.5 (target)
- Alert Action: Any agent below 1.0 is flagged for performance review and task mix recalibration
- Optimization Intent: Increase net value output per ECU while respecting per-agent spend and speed guardrails
- Normative Reference: Earning/spending equations and operational cost catalog (`ecu-whitepaper-v0.md`)

### P1-02 Proposal Processing Time
- Owner: `@Board`
- Sampling Window: Per-proposal, clock starts at valid submission timestamp
- Threshold: Standard < 24h; Elevated < 48h; Strategic < 72h
- Alert Action: Any proposal exceeding 2x timeout is flagged for routing/audit review
- Optimization Intent: Reduce approval-cycle latency without degrading governance quality
- Normative Reference: SLA windows and escalation paths (`delegated-autonomy-raci.md`, `decision-authorization-protocol.md`)

### P1-03 Quality Multiplier Distribution
- Owner: `@Keeper`
- Sampling Window: Per-sprint aggregate across completed tasks
- Threshold: Mean quality multiplier >= 0.9
- Alert Action: If mean < 0.8, trigger quality rubric calibration review in same sprint retrospective
- Optimization Intent: Sustain accepted-or-better output quality while minimizing rework
- Normative Reference: Quality multiplier ladder (`ecu-whitepaper-v0.md`)

### P1-04 Sprint Planning Overhead
- Owner: `@Board`
- Sampling Window: Per-sprint
- Threshold: Planning overhead <= 20% of SprintCap
- Alert Action: If overhead > 25%, run process efficiency review and planning-scope correction
- Optimization Intent: Preserve execution bandwidth by constraining governance/planning drag
- Normative Reference: Sprint planning cost line and SprintCap economics (`ecu-whitepaper-v0.md`)

### P1-05 Escalation Frequency
- Owner: `@GM`
- Sampling Window: Per-sprint
- Threshold: <= 10% of proposals require escalation
- Alert Action: If > 20%, review proposal classification thresholds and submission quality controls
- Optimization Intent: Improve first-pass routing precision and reduce avoidable governance load
- Normative Reference: Classification tie-break and escalation triggers (`delegated-autonomy-raci.md`)

## 6. Data Collection Requirements (Instrumentation)

### 6.1 Event Schemas
- Decision events must include: `decision_id`, `proposal_type`, `risk_level`, `ecu_amount`, `approver`, `budget_owner`, `executor`, `routing_path`, `created_at`, `resolved_at`.
- Spend events must include: `task_id`, `agent_id`, `operation_type`, `ecu_spend`, `sprint_id`, `timestamp`.
- Task events must include: `task_id`, `owner`, `status`, `complexity`, `quality_multiplier`, `planned_end`, `actual_end`.

### 6.2 Computation Jobs
- Ledger reconciliation job: at least daily plus end-of-sprint hard close.
- Mid-sprint health job: fixed at 50% sprint elapsed time to evaluate P0-01 and P0-04 fail-fast conditions.
- Auto-approval audit job: run continuously; produce sprint-level false-positive report.

### 6.3 Alerting Channels and SLAs
- P0 alerts: real-time push to governance incident channel and direct `@Prime` notification when fail-fast criteria are met.
- P1 alerts: daily digest plus sprint retrospective packet.
- Alert acknowledgment SLA: P0 <= 15 minutes, P1 <= 24 hours.

### 6.4 Evidence Retention
- Retain hot operational evidence for 90 days; archive immutable records per governance retention baseline.
- Every metric computation must store formula version, source data version, and run timestamp for reproducibility.

## 7. Governance Notes
- P0 failure in any metric marks sprint acceptance as failed regardless of P1 performance.
- P1 does not block sprint acceptance but feeds continuous calibration and process tuning.
- Any manual override must follow DAP emergency override record requirements.

## 8. Version History

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| v0.1 | 2026-02-21 | @Worker | Initial Phase 1 acceptance metrics baseline with P0 fail-fast gates and P1 optimization targets |

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
