---
Type: Protocol
Status: DRAFT
Version: 1.0.0
Owner: "@Devil"
Created: 2026-02-20
Layer: L2
Tags: [phase-gate, kpi, phase3, symbiosis, governance]
Authority: 04-governance/INDEX.md
---

# Phase-Gate & KPI Governance Contract

## Preamble

### Purpose
Define the Phase Gate evaluation process and KPI governance framework for Phase 3 Symbiosis, with machine-verifiable checks only.

### Scope
This contract governs gate definitions (G0-G4), approval workflows, evidence collection, KPI tracking, and alerting across the 10-pillar architecture (L-2 to L4).

### Source of Truth References
- Control Plane schema: `.sisyphus/plans/phase3-control-plane.yaml`
- North Star KPI baseline: `00-origin/06-blueprint/north-star.md`

### Contractual Constraints
- All gate decisions are script-verifiable.
- All gates operate in fail-closed mode.
- No Silent Override applies to all waivers.

## L2 — Governance Layer (Gate Definitions & Approvals)

### Gate Overview

| Gate ID | Name | Eval Order | Fail Mode | Timeout | Evidence Required (Summary) | RACI (Summary) |
| :------ | :--- | :--------- | :-------- | :------ | :-------------------------- | :------------- |
| G0 | Constitutional Fit | 0 | fail-closed | 300s | constitutional_alignment | A: board; C: governor |
| G1 | Contract Ready | 1 | fail-closed | 300s | schema_validation, cross_ref_check | A: architect |
| G2 | Runtime Ready | 2 | fail-closed | 600s | test_coverage, dependency_check | A: squad_lead; C: architect |
| G3 | Cross-Layer Ready | 3 | fail-closed | 600s | layer_matrix_coverage, integration_check | A: board; C: architect, governor |
| G4 | KPI Stable | 4 | fail-closed | 600s | kpi_baseline, trend_stability | A: board; I: prime |

### Gate Definitions

#### G0 — Constitutional Fit
- Checks alignment with SEALED constitutional laws under `02-heaven/`.
- Evidence: `constitutional_alignment` (auto-scanned).
- Approval: board accountable; governor consulted.
- Fail behavior: fail-closed; no progression until resolved.

#### G1 — Contract Ready
- Checks required sections, cross-references, and schema validity.
- Evidence: `schema_validation` + `cross_ref_check`.
- Approval: architect accountable.
- Fail behavior: fail-closed.

#### G2 — Runtime Ready
- Checks implementation readiness: tests, CI readiness, dependencies.
- Evidence: `test_coverage` + `dependency_check`.
- Approval: squad_lead accountable; architect consulted.
- Fail behavior: fail-closed.

#### G3 — Cross-Layer Ready
- Checks L-2 to L4 integration completeness.
- Evidence: `layer_matrix_coverage` + `integration_check`.
- Approval: board accountable; architect and governor consulted.
- Fail behavior: fail-closed.

#### G4 — KPI Stable
- Checks KPI baselines are established and trend stability is maintained.
- Evidence: `kpi_baseline` + `trend_stability`.
- Approval: board accountable; prime informed.
- Fail behavior: fail-closed.

### Approval Workflow
1. Responsible role submits evidence bundle for the gate.
2. Accountable role evaluates script outputs against threshold conditions.
3. Consulted roles provide deterministic review signals where required by gate policy.
4. Gate result is finalized as pass/fail/waive with audit record.

### Waiver Process
- Waiver requires `board_vote` + explicit justification.
- Audit trail is mandatory and linked to `event_id`.
- No Silent Override policy is always enforced.
- Missing waiver fields cause automatic gate failure.

### Conflict Arbitration
- For conflicting gate evidence, escalation path is:
  `step_1: responsible_role_resolution -> step_2: accountable_role_decision -> step_3: board_vote`
- Arbitration decision must be logged and tied to evidence bundle version.

## L3 — Actor Layer (Self-Review, Red-Team & Evidence Collection)

### Gate State Machine
`pending -> evaluating -> passed -> failed -> waived`

| From State | To State | Trigger | Condition |
| --- | --- | --- | --- |
| pending | evaluating | gate_evaluate | Gate evaluation is triggered and prerequisite artifacts are present. |
| evaluating | passed | evidence_check | All evidence thresholds are met. |
| evaluating | failed | evidence_check | Any evidence threshold is not met. |
| pending | waived | board_waiver | Board approves waiver with explicit justification. |
| failed | evaluating | re_evaluate | Fix is applied and re-evaluation is requested. |
| failed | waived | board_waiver | Board approves waiver despite prior failure, with justification. |

The state model follows Control Plane definitions, with `passed`, `failed`, and `waived` treated as terminal outcomes.

### Self-Review Protocol
- Author must run automated checks before gate submission.
- Required checklist:
  - schema valid
  - cross-references resolve
  - no TODO/FIXME in deliverables
- Evidence output: `self_review_report` (auto-generated).

### Red-Team Protocol
- Independent agent performs adversarial review before final gate decision.
- Required checks:
  - edge cases
  - missing requirements
  - security considerations
- Evidence output: `red_team_report`.
- Role assignment:
  - Primary red-team: `@Devil`
  - Secondary red-team: `@Sage`

### Evidence Collection Workflow
1. Gate is triggered by task completion or manual request.
2. Evidence collector runs automated scripts per gate contract.
3. Evidence is validated against `quality_threshold`.
4. Evidence is stored in `.sisyphus/evidence/`.
5. Gate evaluator issues pass/fail decision.
6. Decision and artifacts are logged with `event_id`.

### Evidence Quality Assurance
- TTL enforcement is mandatory; stale evidence fails the gate.
- Quality thresholds:

| Evidence Type | Threshold |
| --- | --- |
| constitutional_alignment | 0.80 |
| schema_validation | 1.00 |
| cross_ref_check | 1.00 |
| test_coverage | 0.80 |
| dependency_check | 0.95 |
| layer_matrix_coverage | 1.00 |
| integration_check | 0.95 |
| kpi_baseline | 0.95 |
| trend_stability | 0.90 |

- Refresh policy:
  - `on_demand` for volatile data
  - `periodic` for stable metrics

### Unified Identifier Binding
- Every gate execution must include `gate_id` compliant with the Control Plane pattern registry.
- Every KPI assertion must include `kpi_id` compliant with the tiered KPI registry.

## L4 — Infrastructure Layer (Automated Scripts & Alerts)

### Automated Gate Scripts (Specification Only)

#### G0 Script Spec
Scan all deliverables against constitutional checklist and output deterministic alignment score.

#### G1 Script Spec
Run YAML schema validation and cross-reference link checking over declared artifacts.

#### G2 Script Spec
Run test suite parser and dependency auditor; export coverage and dependency integrity status.

#### G3 Script Spec
Compute layer matrix coverage across L-2 to L4 and run cross-layer integration validation.

#### G4 Script Spec
Run KPI baseline comparator and trend analyzer over observation windows.

### Alert Framework
- Alert levels: `INFO`, `WARN`, `ERROR`, `CRITICAL`.
- Trigger conditions by KPI tier:
  - Primary KPI < 70% -> `CRITICAL` (red alert)
  - Secondary KPI < 50% -> `WARN` (yellow alert)
  - Tertiary KPI < 90% -> `INFO` (orange alert)
- Notification channels:
  - Bulletin broadcast
  - Inbox to responsible parties
- Escalation rule:
  - Auto-escalate when `WARN -> ERROR` remains unresolved for 24h.

### KPI Dashboard Spec
- Real-time dashboard: Primary KPIs (`Prime_Satisfaction`).
- Weekly dashboard: Secondary KPIs (`Capability_Growth`).
- Daily dashboard: Tertiary KPIs (`System_Health`).
- Storage target (spec only): `09-output/03-dashboards/`.

### Audit & Compliance
- All gate evaluations are logged to `07-memory/01-event-log/`.
- 3PC sync is mandatory:
  - SQLite (hot)
  - Git (audit)
  - Vector (semantic)
- Evidence retention minimum: 90 days.

## North Star KPI Mapping (Detailed)

### Primary Tier — Prime_Satisfaction
- `task_completion_rate`: target >= 0.90, alert <70%
- `response_quality_score`: target >= 8.0

### Secondary Tier — Capability_Growth
- `feature_coverage`: target >= 0.60, alert <50%
- `learning_efficiency`: target >= 0.20

### Tertiary Tier — System_Health
- `availability`: target >= 0.995, alert <90%
- `response_latency_seconds`: target <= 2.0
- `error_rate`: target <= 0.01

## Appendix — Control Plane Coupling Rules

- This contract consumes gate metadata, evidence schema, RACI mapping, and KPI mapping from `.sisyphus/plans/phase3-control-plane.yaml`.
- Any schema evolution in Control Plane requires synchronized contract review before next gate cycle.
- If contract content and Control Plane disagree, Control Plane remains the schema authority and gate evaluation fails closed until reconciled.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
