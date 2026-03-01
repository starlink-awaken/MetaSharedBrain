---
Type: ImplementationBlueprint
Status: ACTIVE
Version: '2.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/03-standards/usgs-specification.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L2
Constraint: REQUIRED
Title: "USGS v2.0 Implementation Blueprint \u2014 From Fragmentation to Singularity"
---
## 0. 形式化摘要 ≝

```
Usgs implementation blueprint ≝ { ... }
```



# USGS v2.0 Implementation Blueprint

## 0. Objective

Refactor SharedBrain from fragmented governance components into a single **ILS control plane** where workers use one interface:

`ILS.verify(action)`

This blueprint is implementation-first: explicit steps, adapters, migration gates, rollback points, and verification criteria.

---

## 1. Current-State Baseline (must freeze before refactor)

### 1.1 Baseline Components

- `08-infrastructure/02-systems/governance/in-situ-governor.py`
- `08-infrastructure/02-systems/governance/health-manager.py`
- `08-infrastructure/02-systems/governance/evolution-engine.py`
- `08-infrastructure/02-systems/memory/event-log.py`
- `08-infrastructure/02-systems/memory/processor.py`
- `07-memory/02-state/event_log.db`

### 1.2 Baseline Risks

1. Policy logic is split across modules and standards.
2. Risk control and authorization can diverge.
3. Event evidence is not exposed by a single API contract.
4. Encryption policy is not uniformly enforced before 3PC propagation.

### 1.3 Freeze Criteria

- Record current behavior contracts for each component.
- Snapshot event schema from `event_log.db`.
- Capture representative mutation actions for replay testing.

---

## 2. Migration Strategy

## 2.1 Design Principle

Use **Adapter-First, Replace-Later** strategy:

- keep existing modules running
- wrap them behind ILS
- gradually move callers to `ILS.verify(action)`
- retire direct calls only after parity checks pass

## 2.2 Recommended Effort

- **Recommendation**: staged adapter migration (not big-bang rewrite)
- **Estimated effort**: **Medium** (4-6 weeks)

---

## 3. Phase Plan

## Phase 0 — Readiness and Guardrails (Week 0)

### Actions

1. Lock the ILS contract in `usgs-specification.md`.
2. Define canonical `ActionEnvelope` and `VerifyResult` types.
3. Add temporary telemetry to detect any mutating path not using ILS.

### Exit Gate

- contract approved
- non-ILS mutation detector active

### Rollback Point

- no runtime changes yet, pure governance artifact phase

---

## Phase 1 — ILS Facade and Adapters (Week 1)

### Actions

1. Keep `04-governance/03-standards/ils-core.py` as facade root.
2. Add adapter bindings:
   - `GovernorAdapter` -> In-situ Governor
   - `HealthAdapter` -> SystemHealthManager
   - `WitnessAdapter` -> EventLogManager + HybridMemoryProcessor
3. Route existing API methods through adapters without changing behavior.

### Deliverables

- `ils-core.py` with explicit adapter wiring
- adapter-level parity tests

### Exit Gate

- existing behavior reproduced via ILS facade
- no regression on current unit tests

---

## Phase 2 — LAW Singularity (Authorization + Governance + Validation + Risk) (Week 2)

### Actions

1. Implement canonical `ILS.verify(action)` orchestration.
2. Inside `verify`, run this fixed order:
   - schema/target validation
   - S1-S5 governance checks
   - R/T/I risk decision
3. Normalize all decisions to `PERMIT | DEGRADED | DENY`.
4. Return structured `VerifyResult` with `rule_hits`.

### Downstream Risk Derivation

Implement `LAW.assess_risk` with weighted factors:

- layer crossing risk
- reversibility risk
- runtime load risk
- actor priority / interrupt class
- payload classification risk

Risk score drives degraded mode profile:

- reduced privileges
- write throttling
- mandatory witness flush

### Exit Gate

- all mutating entry points can call `ILS.verify(action)`
- risk decisions deterministic under replay inputs

---

## Phase 3 — SHIELD Derivation (Encryption/Decryption Unification) (Week 3)

### Actions

1. Implement SHIELD as internal module under ILS facade.
2. Define `EncryptedEnvelope` schema.
3. Bind key policy to classification (`public/internal/secret/top_secret`).
4. Enforce encryption before any 3PC-bound payload leaves verify pipeline.

### 3PC Integration Rules

For each event accepted by `ILS.verify`:

1. classify payload sensitivity
2. encrypt sensitive fields
3. persist encrypted representation in SQLite
4. propagate safe artifact to Git
5. propagate vector-safe projection to semantic backend

### Exit Gate

- sensitive data never reaches 3PC in raw unclassified form
- decrypt path audited with caller reason and event link

---

## Phase 4 — WITNESS Singularity (Logging + Audit + Event Sourcing + 3PC Sync) (Week 4)

### Actions

1. Collapse event write/read/query APIs into `WITNESS` domain methods.
2. Standardize event lifecycle states:
   - `pending`
   - `synced`
   - `frozen`
   - `failed`
3. Expose unified audit query (`audit_trail`) and replay (`replay_events`).
4. Integrate 3PC status visibility per `event_id`.

### Event Sourcing Guarantees

- deterministic replay order
- immutable event identity
- per-backend sync status trace

### Exit Gate

- any governance decision can be traced to an event chain
- replay reproduces identical governance verdict for same stream

---

## Phase 5 — Worker Migration (Week 5)

### Actions

1. Replace direct calls to governor/health/event modules in worker paths.
2. Enforce one mutation ingress:
   - pre-execution: `ILS.verify(action)`
   - execution: use sanitized payload from result
3. Remove sidecar validation from workers after parity confirmation.

### Exit Gate

- 100% mutating worker actions use `ILS.verify(action)`
- direct legacy calls produce warning or hard failure

---

## Phase 6 — Hardening and Decommission (Week 6)

### Actions

1. Keep legacy modules as internal dependencies only.
2. Mark old direct APIs deprecated.
3. Add drift monitors for:
   - L0 rule violation attempts
   - non-ILS mutation attempts
   - witness completeness failures
4. Publish final governance hardening report.

### Exit Gate

- singular control plane operational
- no critical drift events open

---

## 4. File-Level Refactor Blueprint

| File | Refactor Action | Phase |
|:---|:---|:---|
| `04-governance/03-standards/ils-core.py` | add canonical `verify(action)` orchestration and internal domain routing | 1-3 |
| `08-infrastructure/02-systems/governance/in-situ-governor.py` | wrap as LAW adapter source, then reduce direct external coupling | 1-2 |
| `08-infrastructure/02-systems/governance/health-manager.py` | expose health/risk signals through LAW adapter | 1-2 |
| `08-infrastructure/02-systems/memory/event-log.py` | become WITNESS persistence backend | 1-4 |
| `08-infrastructure/02-systems/memory/processor.py` | become WITNESS 3PC propagation backend | 1-4 |
| `08-infrastructure/02-systems/governance/evolution-engine.py` | consume witness replay/audit outputs for policy learning | 4-6 |

---

## 5. Verification Gates (mandatory)

## 5.1 Contract Gates

1. `ILS.verify(action)` is the only worker mutation entry.
2. `VerifyResult` always includes decision, stage, rule hits, and event linkage.

## 5.2 Security Gates

1. sensitive payloads are encrypted before 3PC propagation.
2. decrypt attempts are fully audited.

## 5.3 Governance Gates

1. S1-S5 checks enforced on every mutating action.
2. R/T/I risk logic can downgrade or deny execution.

## 5.4 Witness Gates

1. every decision emits event evidence.
2. replay is deterministic.

---

## 6. Rollback Strategy

Rollback is phase-scoped:

1. Keep each phase in separate commit range.
2. Maintain adapter compatibility until final hardening.
3. On gate failure:
   - revert current phase only
   - keep prior validated phase active

Critical rollback trigger conditions:

- unauthorized mutation bypass detected
- witness chain break (missing event for accepted mutation)
- encryption policy bypass on sensitive classification

---

## 7. Operational Risks and Mitigations

| Risk | Impact | Mitigation |
|:---|:---|:---|
| Latency increase from unified gate | medium | stage-wise profiling; cache read-only policy artifacts |
| Legacy path bypass | high | runtime detector + hard fail after migration window |
| 3PC backlog growth | medium | priority queue by risk level and event criticality |
| Encryption rollout incompatibility | high | dual-read strategy during transition period |
| Policy drift during evolution | high | L0 supremacy checks + approval thresholds |

---

## 8. Acceptance Criteria for Singularity State

USGS is considered complete only when all conditions hold:

1. Mutating worker paths exclusively call `ILS.verify(action)`.
2. LAW/SHIELD/WITNESS decisions are observable through one audit chain.
3. 3PC sync status is queryable by event ID.
4. L0 constraints remain non-overridable under adaptive policy updates.
5. Ten-pillar consistency check reports zero unresolved critical drift.

---

_Migration doctrine: preserve continuity, converge control, enforce one truth path._
