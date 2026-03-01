---
Type: StandardSpecification
Status: ACTIVE
Version: '2.0'
Owner: '@Worker-Antigravity'
Authority: SOUL.md, METAX.md, 04-governance/03-standards/in-situ-governor-spec.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L2
Constraint: REQUIRED
Title: "USGS v2.0 \u2014 Unified Security & Governance Singularity (Immune & Law System)"
---
## 0. 形式化摘要 ≝

```
Usgs specification ≝ { ... }
```



# USGS v2.0: Unified Security & Governance Singularity
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. Purpose and Scope

This specification defines a single upper-level abstraction for SharedBrain security and governance:

- **Name**: Immune & Law System (**ILS**)
- **Location**: **L2 Governance** (`04-governance`)
- **Enforcement Reach**: all ten pillars (00-10)
- **Ultimate Law Source**: **L0 Meta-Rules** in `02-heaven` and `SOUL.md`

USGS unifies the following fragmented domains into one coherent control plane:

1. Authorization
2. Encryption / Decryption
3. Security Posture
4. Risk Control
5. Logging
6. Validation
7. Audit
8. Event Sourcing
9. Governance

---

## 1. Upper-Level Abstraction: ILS at L2

### 1.1 Definition

**ILS is the only legal gate for state-changing actions**.

Any action that can mutate state across pillars must pass:

`ILS.verify(action)`

No bypass, no sidecar policy, no parallel governance channel.

### 1.2 Position in Ten-Pillar Matrix

ILS is anchored in **L2 Governance**, but enforcement is cross-layer:

- **Upward binding**: constrained by L0 Meta-Rules (hard laws)
- **Downward execution**: controls L3/L4 runtime behavior
- **Lateral consistency**: ensures all pillars share one policy truth

### 1.3 Control Logic

ILS is modeled as three internal domains under one facade:

- **LAW**: authorization, governance, validation
- **SHIELD**: encryption, key policy, confidentiality boundaries
- **WITNESS**: logging, audit, event sourcing, evidence chain

---

## 2. Unified Domain Map (Current → USGS)

| Unified Domain | Current Component | Current Location | USGS Target Role |
|:---|:---|:---|:---|
| Authorization | `InSituGovernor.pre_action_intercept()` | `08-infrastructure/02-systems/governance/in-situ-governor.py` | `LAW.authorize()` |
| Governance S1-S5 | In-situ Governor checks + standards | `04-governance/03-standards/`, `08-infrastructure/02-systems/governance/` | `LAW.apply_governance()` |
| Risk Control | `SystemHealthManager` | `08-infrastructure/02-systems/governance/health-manager.py` | `LAW.assess_risk()` |
| Logging | `EventLogManager` | `08-infrastructure/02-systems/memory/event-log.py` | `WITNESS.log_event()` |
| Event Sourcing | Event table + replay semantics | `07-memory/02-state/event_log.db` | `WITNESS.source_event()/replay_events()` |
| Audit | SQLite + Git commit history | `07-memory/02-state/`, `.git/` | `WITNESS.audit_trail()` |
| 3PC Sync | `HybridMemoryProcessor.process_pending()` | `08-infrastructure/02-systems/memory/processor.py` | `WITNESS.sync_3pc()` |
| Security Posture | scattered checks + standards | `04-governance/03-standards/`, `08-infrastructure/03-core/` | `LAW.verify_security_posture()` |
| Encryption/Decryption | fragmented / placeholder logic | multiple modules | `SHIELD.encrypt()/decrypt()` |
| Policy Learning | `EvolutionEngine` | `08-infrastructure/02-systems/governance/evolution-engine.py` | `WITNESS -> EVOLVE feedback` |

### 2.1 Component Consolidation Principle

All existing components are preserved as **adapters** first, then incrementally internalized.

- Phase A: wrap existing components under ILS
- Phase B: converge duplicated logic into ILS core modules
- Phase C: remove direct caller dependencies on legacy modules

---

## 3. Unified Runtime Semantics

Every worker action follows one deterministic path:

1. `ILS.verify(action)` receives an `ActionEnvelope`
2. LAW validates schema, actor, target, layer alignment
3. LAW performs governance S1-S5 + risk evaluation (R/T/I)
4. SHIELD applies classification-based crypto policy
5. Business action executes only if decision is `PERMIT` or `DEGRADED`
6. WITNESS writes evidence + triggers 3PC propagation
7. EVOLVE loop consumes witness data for policy refinement

Decision outputs are only:

- `PERMIT`
- `DEGRADED`
- `DENY`

---

## 4. Downstream Derivation: SHIELD and Risk Control

## 4.1 SHIELD Module (Unified Encryption/Decryption)

### Objective

Guarantee that data crossing storage or trust boundaries follows one encryption contract.

### Contract

`SHIELD.encrypt(data, classification, context) -> EncryptedEnvelope`

`SHIELD.decrypt(envelope, context) -> data`

### Mandatory Fields in `EncryptedEnvelope`

- `ciphertext`
- `algorithm`
- `key_id`
- `iv_or_nonce`
- `classification`
- `issued_at`
- `integrity_tag`

### Policy

- `public`: optional encryption, integrity required
- `internal`: encrypted by default
- `secret` / `top_secret`: mandatory encryption + strict key rotation

### 3PC Integration Rule

Before event payload is persisted/synced:

1. classify payload
2. encrypt sensitive fields through SHIELD
3. persist encrypted payload + metadata in SQLite
4. sync to Git with redacted plaintext exposure
5. sync vector representation using safe projection

No backend may store unclassified sensitive plaintext.

## 4.2 LAW Risk Control Module

### Objective

Unify Rule-R/Rule-T/Rule-I with runtime health and action criticality.

### Contract

`LAW.assess_risk(action, runtime_state) -> RiskDecision`

### Risk Inputs

- load ratio / queue pressure (`SystemHealthManager`)
- action reversibility (`InSituGovernor` semantics)
- target layer sensitivity
- actor priority and interrupt class
- data classification and blast radius estimate

### Risk Outputs

- `SAFE` → `PERMIT`
- `RISKY` → `DEGRADED` (limited execution)
- `CRITICAL` → `DENY` or `DEFER`

### 3PC Coupling

When risk is `RISKY` or above:

- force synchronous SQLite write before async propagation
- elevate witness priority for Git/Vector sync
- attach risk markers to event for forensic replay

---

## 5. Unified Interface Design (Worker View)

Workers use one call only:

`ILS.verify(action)`

## 5.1 Interface Contract

```python
class ActionEnvelope(TypedDict):
    action_id: str
    actor_id: str
    actor_layer: int
    operation: str
    target_path: str
    target_layer: int
    reversible: bool
    priority: int
    payload: dict
    classification: str  # public|internal|secret|top_secret
    reason: str


class VerifyResult(TypedDict):
    decision: str        # PERMIT|DEGRADED|DENY
    stage: str           # validation|governance|risk|shield|witness
    rule_hits: list[str]
    risk_level: str
    event_id: str | None
    sanitized_payload: dict | None
    encrypted_payload: dict | None
    message: str


class ILS:
    def verify(self, action: ActionEnvelope) -> VerifyResult:
        ...
```

## 5.2 Worker Usage

```python
result = ils.verify(action)
if result["decision"] == "DENY":
    raise PermissionError(result["message"])

if result["decision"] == "DEGRADED":
    execute_in_degraded_mode(result["sanitized_payload"])
else:
    execute_normally(result["sanitized_payload"])
```

This keeps worker code governance-agnostic and policy-consistent.

---

## 6. Ten-Pillar and Digital Lifeform Consistency

## 6.1 Ten-Pillar Alignment Matrix

| Pillar Range | System Meaning | ILS Responsibility |
|:---|:---|:---|
| 00-01 | Origin / Philosophy | enforce non-drift from first principles via S1 axiom trace |
| 02 | Heaven (Meta-Rules) | treat as hard constraints, never override |
| 03-04 | Vision / Governance | host policy definitions and protocol authority |
| 05-06 | Actors / Context | enforce actor-action-context legality |
| 07 | Memory | preserve immutable witness chain + replayability |
| 08 | Infrastructure | execute adapters and runtime controls |
| 09-10 | Output / Support | guarantee auditable delivery artifacts and tooling compliance |

## 6.2 Digital Lifeform Mapping

| Biological Analogy | ILS Function |
|:---|:---|
| Immune recognition | authorization + validation |
| Inflammatory response | risk escalation and degraded mode |
| Antibody protection | encryption and key policy |
| Memory cells | event sourcing + audit trail |
| Homeostasis | health-aware governance tuning |
| Evolution | evidence-driven policy adaptation |

No philosophical drift means every adaptation remains bounded by L0 laws.

---

## 7. Non-Bypass Invariants

The following invariants are mandatory:

1. **Single Gate Invariant**: mutating actions must enter through `ILS.verify(action)`.
2. **L0 Supremacy Invariant**: no policy may conflict with L0 Meta-Rules.
3. **Witness Completeness Invariant**: every decision emits an auditable event.
4. **3PC Consistency Invariant**: SQLite/Git/Vector status is traceable per event.
5. **Deterministic Replay Invariant**: same event stream yields same governance reconstruction.

---

## 8. Success Criteria

| Metric | Target |
|:---|:---|
| Worker integration on `ILS.verify(action)` | 100% of mutating paths |
| Governance coverage (S1-S5 + R/T/I) | 100% |
| Sensitive payload encryption coverage | 100% |
| Witness record completeness | 100% decision-level logging |
| 3PC sync observability | per-event status visible |
| Ten-pillar drift violations | 0 unresolved critical violations |

---

## 9. Relationship to Blueprint

This document defines the target architecture.

Execution order, migration phases, rollback strategy, and testing gates are defined in:

`04-governance/03-standards/usgs-implementation-blueprint.md`

---

_One gate. One law. One witness. From fragmented controls to governance singularity._

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
