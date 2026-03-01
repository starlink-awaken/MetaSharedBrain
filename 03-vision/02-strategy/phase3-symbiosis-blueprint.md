---
Type: Blueprint
Status: DRAFT
Version: 1.0.0
Owner: @Board
Created: 2026-02-20
Layer: L1
Depends-On:
  - 04-governance/02-protocols/context-bus-contract.md
  - 04-governance/02-protocols/dynamic-squads-contract.md
  - 04-governance/02-protocols/phase-gate-contract.md
  - .sisyphus/plans/phase3-control-plane.yaml
Authority: 03-vision/INDEX.md
---

# Phase 3: Symbiosis — Strategic Blueprint

## 1. Charter

Phase 3 (Symbiosis) defines the Q3-Q4 2026 operating model for deep Human-AI collaboration
through Neural Link, Shared Context, Co-Creation, and Dynamic Squads.
It extends Phase 1 (Genesis) ✅ by preserving origin traceability and constitutional intent,
and it matures Phase 2 (Autopoiesis) 🔄 by turning self-maintenance into cross-layer,
evidence-driven collaboration.
The North Star alignment is explicit: Primary metrics validate user-visible value,
Secondary metrics validate capability growth, and Tertiary metrics validate system health
under governance constraints.
This blueprint is the synthesis layer that binds Action A, Action B, Action C, and the
control plane into one execution contract for L-2 through L4.

## 2. OKR Framework

### O1: Achieve seamless cross-layer context flow (Primary KPI aligned)
- KR1: Context Bus delivery rate > 99% (`KPI-primary-prime_satisfaction`)
- KR2: Message latency < 500ms P95 (`KPI-tertiary-system_health`)
- KR3: Zero silent message drops under `no_silent_override` policy

### O2: Enable dynamic team formation (Secondary KPI aligned)
- KR1: Squad formation time < 5 minutes (`KPI-tertiary-system_health`)
- KR2: CCI match score > 0.8 mean (`KPI-secondary-capability_growth`)
- KR3: Cross-squad coordination overhead < 10% (`KPI-tertiary-system_health`)

### O3: Establish evidence-based phase gates (Primary + Secondary + Tertiary aligned)
- KR1: Gate pass rate > 80% on first attempt
- KR2: Zero manual overrides without Board approval
- KR3: KPI dashboard operational with real-time tracking

## 3. 10-Layer Fusion Matrix

The matrix below maps all seven layer labels (L-2, L-1, L0, L1, L2, L3, L4) across the three Phase 3 actions, while preserving 10-pillar architecture coherence.

| Layer | Context Bus (Action A) | Dynamic Squads (Action B) | Phase-Gate/KPI (Action C) | Control Plane Binding |
| --- | --- | --- | --- | --- |
| L-2 Origin | Message integrity aligned with Genesis identity; all messages are traceable to @Prime's intent. | Squad purpose must align with Blueprint prime directive; no squad can contradict origin intent. | Constitutional alignment score must be >= 0.80 in G0 before progression. | `INT-{YYYYMMDD}-{seq}` traceability binds every action to origin intent lineage. |
| L-1 Philosophy | 12-Dimension coverage is carried as message metadata for holistic routing decisions. | CCI dimensions map to the 12-Dim framework so competence remains multi-dimensional. | Gate evidence must be dimensionally complete; single-axis evaluation is rejected. | `CAP-{layer}-{domain}-{seq}` encodes layer and philosophical capability domain. |
| L0 Heaven | SEALED law compliance is enforced on every message path by Governor checks. | Squad composition cannot override SEALED rules; Governor can veto formation. | G0 is a constitutional fail-closed gate and no waiver is valid without Board approval, explicit justification, and audit trail. | `no_silent_override` guarantees that every state change is explicit and auditable. |
| L1 Vision | Message channels are prioritized by strategic roadmap directives for Phase 3 goals. | Squad formation is triggered by roadmap priorities and strategic directives. | G4 KPI Stable validates strategic target attainment against North Star. | `KPI-{tier}-{name}` binds strategy execution to measurable North Star metrics. |
| L2 Governance | Message envelope schema, routing rules, state governance, and subscriptions are RACI-aligned. | Squad schema, CCI rules, formation governance, and formation-time RACI are formalized. | G0-G4 gate definitions, approval workflow, waiver rules, and arbitration are standardized. | Unified IDs, state machines, RACI matrix, and evidence catalog are canonicalized. |
| L3 Actor | Pub/sub channels, ACK protocol, cross-squad messaging, and dead letter handling are operationalized. | Task-capability matching, lifecycle events, and cross-squad coordination run through the bus. | Self-review, red-team review (`@Devil` and `@Sage`), and evidence collection are executed here. | State transitions for task, message, rfc, gate, and squad are enforced by workflow logic. |
| L4 Infrastructure | Event logs persist to `07-memory/` with 3PC sync (SQLite, Git, Vector), telemetry, and retention controls. | Scheduler, telemetry persistence, and hot/audit data split support squad runtime reliability. | Automated gate scripts (G0-G4), alerting, KPI dashboarding, and 90-day retention provide verification backbone. | Evidence storage, audit trails, and 3PC consistency checks enforce machine-verifiable governance. |

## 4. Capability Overlay

CCI policy baseline: `CCI >= 0.6` is required for a capability to count toward minimum squad composition.

| Action | Key capability_ids (sample set) | Layer span | CCI rule |
| --- | --- | --- | --- |
| Action A: Context Bus | `CAP-L2-messaging_schema-001`, `CAP-L3-pubsub_ack-002`, `CAP-L3-routing_arbitration-003`, `CAP-L4-telemetry_pipeline-004`, `CAP-L4-eventlog_3pc-005` | L2-L4 | Candidate capability must satisfy `CCI >= 0.6`; critical channels target `CCI >= 0.8`. |
| Action B: Dynamic Squads | `CAP-L2-squad_governance-011`, `CAP-L3-capability_matching-012`, `CAP-L3-lifecycle_orchestration-013`, `CAP-L4-scheduler_preemption-014`, `CAP-L1-strategy_alignment-015` | L1-L4 | Formation gate blocks active transition when any mandatory capability is below `CCI 0.6`. |
| Action C: Phase-Gate/KPI | `CAP-L2-gate_policy_engine-021`, `CAP-L2-evidence_contracting-022`, `CAP-L3-redteam_validation-023`, `CAP-L4-kpi_dashboard_ops-024`, `CAP-L0-constitutional_guard-025` | L0-L4 | Gate evidence ownership requires role-capability fitness at `CCI >= 0.6`, with accountable roles typically >= 0.75. |

## 5. Control Plane Summary

Control plane schema authority: `.sisyphus/plans/phase3-control-plane.yaml`.

- Unified IDs (7):
  - `intent_id`: `^INT-[0-9]{8}-[0-9]{3,}$`
  - `task_id`: `^TASK-[0-9]{8}-[0-9]{3,}$`
  - `squad_id`: `^SQD-[a-f0-9]{6,16}-[0-9]{3,}$`
  - `gate_id`: `^G[0-4]-[a-z0-9_]+-[0-9]{3,}$`
  - `event_id`: `^EVT-[0-9]{8}-[0-9]{3,}$`
  - `capability_id`: `^CAP-(L-2|L-1|L0|L1|L2|L3|L4)-[a-z0-9_]+-[0-9]{3,}$`
  - `kpi_id`: `^KPI-(primary|secondary|tertiary)-[a-z0-9_]+$`
- State machines (5): `task_states`, `message_states`, `rfc_states`, `gate_states`, `squad_states`.
- Gates (5): G0 Constitutional Fit, G1 Contract Ready, G2 Runtime Ready, G3 Cross-Layer Ready, G4 KPI Stable; all are fail-closed.
- Evidence types (9): `constitutional_alignment`, `schema_validation`, `cross_ref_check`, `test_coverage`, `dependency_check`, `layer_matrix_coverage`, `integration_check`, `kpi_baseline`, `trend_stability`.
- RACI roles (6): `@Prime`, `@Governor`, `@Board`, `@Architect`, `@SquadLead`, `@Worker`.
- Policy keys: `no_silent_override`, `fail_closed_on_missing_evidence`.

## 6. Action A: Context Bus

Action A establishes a unified messaging backbone with 15 canonical message types,
dual-channel semantics inherited from Hive (broadcast bulletin and directed inbox), and
RACI-aligned pub/sub accountability. The contract standardizes envelope schema, lifecycle
states, ACK behavior, and auditable 3PC logging so cross-layer context flow is deterministic
and traceable. Contract reference: `04-governance/02-protocols/context-bus-contract.md`.
Gate dependencies: G0 (constitutional) and G1 (schema/cross-reference).

## 7. Action B: Dynamic Squads

Action B defines intent-driven squad formation, CCI-based capability matching, and strict lifecycle control from forming to dissolved, including cross-squad coordination through bus channels. It formalizes how squads are composed, governed, and paused/escalated under fail-closed rules when evidence, approvals, or capability thresholds are missing. Contract reference: `04-governance/02-protocols/dynamic-squads-contract.md`. Gate dependencies: G2 (runtime readiness) and G3 (cross-layer readiness).

## 8. Action C: Phase-Gate & KPI

Action C introduces the evidence-first governance loop across five fail-closed gates (G0-G4), binding every decision to script-verifiable evidence and North Star KPIs. It codifies approval workflows, waiver constraints, alerting thresholds, and KPI dashboard operations so progression quality is measurable and auditable end to end. Contract reference: `04-governance/02-protocols/phase-gate-contract.md`. Gate dependency emphasis: G4 (KPI Stable) is the final quality gate.

## 9. Roadmap

| Phase | Timeline | Deliverables | Gates to pass | KPIs to track |
| --- | --- | --- | --- | --- |
| Phase 3.1 | Q3 2026 | Control Plane baseline adoption, Context Bus foundation rollout, ID/state conformance checks | G0, G1 | Delivery rate `{kpi_id: KPI-primary-prime_satisfaction, evidence_type: [constitutional_alignment, schema_validation]}`; schema pass rate `{kpi_id: KPI-tertiary-system_health, evidence_type: [schema_validation, cross_ref_check]}`; constitutional alignment score `{kpi_id: KPI-tertiary-system_health, evidence_type: [constitutional_alignment]}` |
| Phase 3.2 | Q3-Q4 2026 | Dynamic Squad runtime, CCI matching workflow, gate automation for runtime and integration | G2, G3 | Squad formation time `{kpi_id: KPI-tertiary-system_health, evidence_type: [dependency_check, integration_check]}`; CCI mean score `{kpi_id: KPI-secondary-capability_growth, evidence_type: [dependency_check, layer_matrix_coverage]}`; cross-squad overhead `{kpi_id: KPI-tertiary-system_health, evidence_type: [cross_ref_check, dependency_check, integration_check]}` |
| Phase 3.3 | Q4 2026 | Full Action A/B/C integration, KPI dashboard activation, stable operations evidence bundle | G4 | task_completion_rate, response_quality_score `(KPI-primary-prime_satisfaction)`; feature_coverage, learning_efficiency `(KPI-secondary-capability_growth)`; availability, response_latency_seconds, error_rate `(KPI-tertiary-system_health)` — evidence_type: kpi_baseline, trend_stability |

## 10. Risk Register

| Risk ID | Risk | Impact | Mitigation |
| --- | --- | --- | --- |
| R1 | Control Plane schema drift across contracts | Contract inconsistency causes false gate failures or hidden incompatibilities. | Enforce G1 schema validation and cross-reference integrity checks on each revision cycle. |
| R2 | Squad formation bottleneck under load | Formation delays degrade execution responsiveness and strategic throughput. | Enable preemption only with Board approval and maintain capacity-aware scheduling telemetry. |
| R3 | Gate fatigue from excessive false failures | Teams bypass process intent or spend excessive time in rework loops. | Calibrate gate thresholds quarterly using evidence quality trends and false-fail analysis. |
| R4 | 3PC sync latency affects real-time decisions | Slow persistence paths can delay operational signals and KPI freshness. | Keep SQLite as hot path and run Git/Vector sync asynchronously with freshness monitoring. |
| R5 | Cross-layer coordination overhead exceeds 10% | Collaboration friction reduces net output across squads and layers. | Use dedicated cross-squad channels and telemetry alerts for early routing and staffing correction. |

## 11. Appendix: Cross-Reference Index

| Document | References | Purpose |
| --- | --- | --- |
| `03-vision/02-strategy/phase3-symbiosis-blueprint.md` | `.sisyphus/plans/phase3-control-plane.yaml` (frontmatter `Depends-On`, `## 5`), `04-governance/02-protocols/context-bus-contract.md` (`## 6`), `04-governance/02-protocols/dynamic-squads-contract.md` (`## 7`), `04-governance/02-protocols/phase-gate-contract.md` (`## 8`) | Phase 3 strategic synthesis that binds Action A/B/C to the Control Plane and gate flow. |
| `04-governance/02-protocols/context-bus-contract.md` | `.sisyphus/plans/phase3-control-plane.yaml` (`## Preamble` Normative References), `04-governance/02-protocols/hive-protocol.md` (`## Preamble` Normative References), `06-context/30-areas/rfc/active/rfc-protocol.md` (`## Preamble` Normative References) | Context Bus governance contract for deterministic routing, message lifecycle, and G0/G1 evidence output. |
| `04-governance/02-protocols/dynamic-squads-contract.md` | `.sisyphus/plans/phase3-control-plane.yaml` (`## Preamble` Control Plane Reference), `05-actors/` (`## Preamble` Actor Hierarchy Reference), `04-governance/02-protocols/hive-protocol.md` (`## L3` Cross-Squad Coordination) | Dynamic Squad governance contract for CCI-based formation, lifecycle control, and G2/G3 evidence production. |
| `04-governance/02-protocols/phase-gate-contract.md` | `.sisyphus/plans/phase3-control-plane.yaml` (`## Preamble` Source of Truth References), `00-origin/06-blueprint/north-star.md` (`## Preamble` Source of Truth References), `02-heaven/` (`## L2` G0 constitutional checks) | Gate and KPI governance contract for fail-closed approvals, evidence thresholds, and North Star KPI enforcement. |
