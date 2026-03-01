---
Type: Protocol
Status: DRAFT
Version: 1.0.0
Owner: "@Builder"
Created: 2026-02-20
Layer: L2
Tags: [context-bus, phase3, symbiosis, messaging]
Authority: 04-governance/INDEX.md
---

# Context Bus Action Contract

## Preamble

### Purpose
Define the Context Bus as Phase 3 Symbiosis's unified messaging backbone for the 10-pillar architecture, ensuring message correctness, deterministic routing, and auditable evidence production.

### Scope
- Cross-layer message routing across L-2 to L4.
- State propagation for canonical message lifecycle control.
- Event logging and telemetry for governance, execution, and audit.

### Normative References
- Control Plane SSOT: `.sisyphus/plans/phase3-control-plane.yaml`
- Existing message protocol baseline: `04-governance/02-protocols/hive-protocol.md`
- Existing RFC process and state baseline: `06-context/30-areas/rfc/active/rfc-protocol.md`

### Contract Positioning
This contract is governance-level protocol text only. Runtime implementations must conform to this document and to the fail-closed constraints defined in `.sisyphus/plans/phase3-control-plane.yaml`.

## L2 — Governance Layer (Message Protocol & State)

### Canonical Message Envelope

```yaml
message:
  event_id: "EVT-{YYYYMMDD}-{seq}"
  intent_id: "INT-{YYYYMMDD}-{seq}" # links to strategic intent
  type: enum [TASK_COMPLETED, TASK_ASSIGNED, TASK_BLOCKED, RFC_SUBMITTED, RFC_REVIEW_REQUEST, RFC_STATUS, STANDARD_PUBLISHED, STATUS_UPDATE, HELP_NEEDED, CHANGE_PROPAGATION, SYSTEM_RELOAD, SESSION_END, RETRO_COMPLETE, SESSION_START, INTERRUPT]
  source: string # originating agent/role
  target: string | "*" # destination (* = broadcast)
  payload: object
  timestamp: ISO8601
  ttl_seconds: integer
  priority: enum [critical, high, normal, low]
```

### Unified ID Contract
- `event_id` must follow `EVT-{YYYYMMDD}-{seq}` exactly, aligned with `.sisyphus/plans/phase3-control-plane.yaml` unified IDs.
- `intent_id` must follow `INT-{YYYYMMDD}-{seq}` exactly and bind each message to strategic intent.
- IDs that fail schema or pattern checks are rejected before enqueue, and the gate evaluation remains fail-closed.

### Message Type Contract
- Allowed message types are the 15 canonical types from `04-governance/02-protocols/hive-protocol.md` only.
- No extension of message types is valid without governance revision and explicit cross-reference update.

### State Governance
- Canonical state machine: `PENDING -> READ -> ACKNOWLEDGED -> ARCHIVED`.
- Initial state is `PENDING`; terminal state is `ARCHIVED`.
- Valid transitions and transition evidence follow `.sisyphus/plans/phase3-control-plane.yaml` message state machine.
- Invalid or skipped transitions are hard-fail events and must be logged with audit metadata.

### Routing Rules
- L0-L1 constitutional messages: highest governance priority; route through constitutional checks first.
- L2-L3 operational messages: route by role ownership and RACI accountability.
- L4 telemetry/control signals: route to event-log, observability, and KPI pipelines.
- `target: "*"` means broadcast; specific role target means directed delivery.

### No Silent Override Policy
- No routing override, waiver, or mutation is allowed without explicit justification and board-approved audit trace.
- Any attempted silent override triggers fail-closed behavior and marks the message as policy-violating.
- Override artifacts must include: justification, approver identity, and linked audit event.

## L3 — Actor Layer (Pub/Sub & ACK Patterns)

### Publication Channels
- `rfc.*`: RFC submission, review request, and RFC state transitions.
- `task.*`: assignment, completion, and blocked execution flow.
- `squad.*`: squad coordination and cross-squad execution notices.
- `gate.*`: gate evidence readiness and gate outcome updates.
- `kpi.*`: KPI baseline, trend, and metric health signals.

### Subscription Rules (RACI-Aligned)
- `prime`: informed on constitutional and strategic events; receives high-impact summaries.
- `governor`: subscribed to constitutional alignment and policy violations.
- `board`: subscribed to governance decisions, waivers, and escalations.
- `architect`: subscribed to schema and cross-layer integrity topics.
- `squad_lead`: subscribed to operational flow and integration status.
- `worker`: subscribed to execution directives and evidence-delivery requests.

### ACK Protocol
- Priority `critical` and `high` messages require mandatory ACK.
- ACK timeout uses gate timeout baseline from `.sisyphus/plans/phase3-control-plane.yaml` (default governance baseline: 300 seconds unless stricter gate policy applies).
- Retry policy: exponential backoff, maximum 3 retries.
- Undeliverable or unacknowledged messages after retry budget are moved to dead letter queue with reason code.
- ACK transitions must preserve canonical order: `READ` before `ACKNOWLEDGED`.

### Agent-to-Agent Communication Pattern
- Direct message pattern (Inbox): deterministic 1:1 delivery for action-required requests.
- Broadcast pattern (Bulletin): 1:N visibility for system-wide awareness and global state propagation.
- These patterns inherit baseline semantics from `04-governance/02-protocols/hive-protocol.md`.

### Cross-Squad Messaging
- Cross-squad messages must include intent linkage (`intent_id`) and receiving squad ownership metadata.
- Squad handoff must preserve state continuity and evidence references.
- Escalations follow control-plane RACI arbitration paths before final board decision.

## L4 — Infrastructure Layer (Event Log & Telemetry)

### Event Log Schema
- Every accepted message emits a log event into `07-memory/01-event-log/`.
- Minimum event fields: `event_id`, `intent_id`, `message_type`, `source`, `target`, `state_before`, `state_after`, `timestamp`, `evidence_refs`.
- Log entries are append-only and immutable after write.

### 3PC Sync Contract
- Event Log is synchronized to three persistence surfaces:
  - SQLite (hot path)
  - Git (audit trail)
  - Vector (semantic retrieval)
- Sync failure in any leg is a fail-closed condition for gate evidence freshness.

### Telemetry
- Throughput: messages processed per time window.
- Latency: publish-to-delivery and delivery-to-ack elapsed time.
- Delivery rate: delivered and acknowledged ratio per channel.
- Telemetry outputs are evidence inputs for gate and KPI evaluation.

### Retention Policy
- Hot operational index: short TTL for live processing.
- Audit store: long retention for compliance and forensic replay.
- Semantic store: retention aligned with retrieval quality and governance constraints.
- Retention windows must be versioned in policy and auditable by timestamp.

### Audit Trail
- Every message mutation, including state transition and routing decision, must log before/after state.
- Audit linkage must include operator/agent identity and corresponding evidence contract reference.
- Missing audit lineage invalidates gate evidence bundle.

## Gate Evidence Requirements

### Context Bus Evidence Output
- `constitutional_alignment`: produced for constitutional-fit checks and routing conformity.
- `schema_validation`: produced from envelope, IDs, and message-state validation.
- `cross_ref_check`: produced from required protocol and control-plane reference integrity.
- Optional downstream evidence (runtime/integration/KPI) must preserve source and freshness constraints from `.sisyphus/plans/phase3-control-plane.yaml`.

### Gate Mapping
- G0 (Constitutional Fit): Context Bus must provide constitutional alignment evidence before constitutional or strategic messages are considered routable.
- G1 (Contract Ready): Context Bus must provide schema validation and cross-reference evidence before contract compliance is considered passed.
- Gate DSL semantics are fail-closed; missing, stale, or low-quality evidence causes gate failure.

## KPI Metrics

### North Star Mapping
- Primary: message delivery success rate -> `Prime_Satisfaction` (`KPI-primary-prime_satisfaction`).
- Secondary: channel coverage and role subscription completeness -> `Capability_Growth` (`KPI-secondary-capability_growth`).
- Tertiary: throughput and latency stability -> `System_Health` (`KPI-tertiary-system_health`).

### Measurement Notes
- KPI metrics must be computed from auditable event logs, not ad-hoc counters.
- KPI snapshots must remain traceable to specific event windows and evidence bundles.

## Cross-References

- Unified IDs and state machines: `.sisyphus/plans/phase3-control-plane.yaml`
- Message type and Bulletin/Inbox baseline: `04-governance/02-protocols/hive-protocol.md`
- RFC lifecycle baseline and states: `06-context/30-areas/rfc/active/rfc-protocol.md`
- Gate DSL references: `G0` Constitutional Fit, `G1` Contract Ready (as defined in control-plane schema)

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
