---
Type: RFC
Status: DONE
Version: 1.0.0
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: 2026-02-27
Updated: 2026-02-27
Layer: L4
Maturity: 100
---

# RFC-017 — Phase 3 Runtime Integration

**Status**: In Progress  
**Phase**: 5-A complete (RFC-017-A merged)  
**Author**: @Prime + Copilot  
**Created**: 2026-01-01  
**Updated**: RFC-017-A  

---

## Summary

Wire the pre-built `phase3/bus` as the unified messaging backbone for
SharedBrain, replacing the deprecated `hive/event_bus.py` EventBus across
all active callers through a three-phase migration (5-A → 5-C).

---

## Bus Topology

```
┌──────────────────────────────────────────────────────────────────────┐
│                        SharedBrain Runtime                           │
│                                                                      │
│  ┌─────────────────────┐     publish/emit      ┌──────────────────┐ │
│  │  Legacy Caller       │──────────────────────▶│  EventBusBridge  │ │
│  │  (telemetry_api.py  │                        │  (bridge.py)     │ │
│  │   sharedbrain-iface │◀──  HiveEvent callback │                  │ │
│  │   brain_core_mixin) │                        └────────┬─────────┘ │
│  └─────────────────────┘                                 │           │
│                                                          │  route()  │
│                                                          ▼           │
│  ┌──────────────────────────────────────────────────────────────────┐│
│  │                   phase3 MessageRouter                           ││
│  │   ┌────────────────────────────────────────────────────────┐    ││
│  │   │   Channel Pattern Subscriptions (fnmatch)              │    ││
│  │   │                                                        │    ││
│  │   │   "task.*"  ──▶  squad_lead, worker                   │    ││
│  │   │   "rfc.*"   ──▶  governor, architect                  │    ││
│  │   │   "gate.*"  ──▶  gate_engine                          │    ││
│  │   │   "kpi.*"   ──▶  kpi_dashboard                        │    ││
│  │   │   "*"       ──▶  bridge-registered legacy receivers   │    ││
│  │   └────────────────────────────────────────────────────────┘    ││
│  │                        │ DeliveryReceipts                        ││
│  └──────────────────────────────────────────────────────────────────┘│
│                           │                                          │
│                           ▼                                          │
│  ┌──────────────────────────────────────────────────────────────────┐│
│  │              ContextBusDaemon (bus_daemon.py)                    ││
│  │   TCP :8001 — async network socket for out-of-process agents     ││
│  │   ILS pre-action intercept (S4)                                  ││
│  │   Real-time observer broadcast (telemetry pipeline)              ││
│  └──────────────────────────────────────────────────────────────────┘│
└──────────────────────────────────────────────────────────────────────┘
```

### Key Layers

| Layer | Component | Role |
|-------|-----------|------|
| **Compatibility** | `phase3/bus/bridge.py` | Drop-in EventBus shim; zero caller changes |
| **In-process routing** | `phase3/bus/router.py` | Subscription registry + fnmatch channel dispatch |
| **Message schema** | `phase3/bus/models.py` | `MessageEnvelope`, 15 canonical `MessageType` values |
| **Network daemon** | `phase3/bus/bus_daemon.py` | TCP async pub/sub + ILS intercept |
| **Canonical types** | `phase3/core/constants.py` | `CANONICAL_MESSAGE_TYPES` frozenset |

---

## Canonical Message Types

Defined in `phase3/core/constants.py` (`MessageType` enum):

| Value | Channel | Description |
|-------|---------|-------------|
| `TASK_COMPLETED` | `task.*` | Worker finished assigned task |
| `TASK_ASSIGNED` | `task.*` | Task dispatched to worker |
| `TASK_BLOCKED` | `task.*` | Task cannot proceed |
| `RFC_SUBMITTED` | `rfc.*` | New RFC entered the pipeline |
| `RFC_REVIEW_REQUEST` | `rfc.*` | Peer review requested |
| `RFC_STATUS` | `rfc.*` | RFC state machine transition |
| `STANDARD_PUBLISHED` | `rfc.*` | Standard ratified and published |
| `STATUS_UPDATE` | `status.*` | Generic status / telemetry signal |
| `HELP_NEEDED` | `status.*` | Actor requests assistance |
| `CHANGE_PROPAGATION` | `status.*` | Cross-layer change notification |
| `SYSTEM_RELOAD` | `status.*` | Reload configuration/modules |
| `SESSION_END` | `status.*` | Session teardown |
| `SESSION_START` | `status.*` | Session initialised |
| `RETRO_COMPLETE` | `status.*` | Retrospective concluded |
| `INTERRUPT` | `status.*` | Hard interrupt signal |

---

## Intent → MessageType Mapping (Bridge)

The bridge translates legacy `intent` strings to canonical `MessageType`
values.  The full table lives in `bridge.py::_INTENT_TO_MESSAGE_TYPE`.
Unknown intents fall back to `STATUS_UPDATE`.

```python
# Example mapping
"ui_mass_adjustment"  → STATUS_UPDATE
"task_completed"      → TASK_COMPLETED
"rfc_submitted"       → RFC_SUBMITTED
"session_end"         → SESSION_END
```

---

## Migration Guide

### Step 1 — Import swap (one line)

```python
# BEFORE
from event_bus import EventBus
bus = EventBus()

# AFTER (RFC-017-A)
from phase3.bus.bridge import EventBusBridge as EventBus
bus = EventBus()
```

All `subscribe()` / `publish()` / `emit()` call-sites below are
**unchanged**.  The bridge preserves the full `EventBus` API contract.

### Step 2 — Verify no DeprecationWarning

After migration, `import event_bus` should no longer appear in the
module's import chain.  Run:

```bash
python3 -W error::DeprecationWarning -c "import <your_module>"
```

### Step 3 — Register canonical subscribers (optional)

Once the legacy path is stable, register phase3-native subscribers
directly on the router:

```python
from phase3.bus.router import _router as router

router.subscribe(
    subscriber_id="my_service",
    channel_pattern="task.*",   # or "rfc.*", "gate.*", "kpi.*", "*"
    raci_type="R",              # R / A / C / I
)
```

---

## Phase Plan

### RFC-017-A — Context Bus Bridge + Telemetry Migration ✅ DONE

**Files changed:**
- `phase3/bus/bridge.py` — new EventBusBridge compatibility shim
- `hive/telemetry_api.py` — migrated from `EventBus` → `EventBusBridge`
- `tests/test_bus_bridge.py` — 22 tests covering all bridge behaviours
- `04-governance/01-rfc/RFC-017-phase3-runtime-integration.md` — this file

**What it does:**
- Provides a drop-in `EventBusBridge` singleton with identical
  `subscribe()` / `publish()` / `emit()` API
- Routes all events through the phase3 `MessageRouter` (observability,
  RACI accounting, DeliveryReceipts)
- Preserves legacy callback delivery for zero-breakage migration
- Auto-generates `trace_id` if absent (mirrors legacy behaviour)
- Dead-letter queue (`bus.dlq`) mirrors legacy `EventBus.dlq`

### RFC-017-B — sharedbrain-interface + brain_core_mixin Migration

**Target files:**
- `10-support/03-bridge/sharedbrain-interface.py`
- `10-support/03-bridge/brain_core_mixin.py`

**Approach:**  Same import swap as 5-A.  Both files use `EventBus` only
for `subscribe()` and `publish()`, making the migration mechanical.

**Prerequisites:** RFC-017-A merged and stable in production.

### RFC-017-C — secure_event_bus Migration + EventBus Tombstone

**Target files:**
- `hive/secure_event_bus.py` — token-auth wrapper; replace internal
  `EventBus` with `EventBusBridge`; retain `SecureEventBus` wrapper API
- `hive/event_bus.py` — delete the module body, leave only a
  `raise ImportError` pointing to `phase3.bus.bridge`

**Prerequisites:** RFC-017-B merged and tested end-to-end.

---

## Non-Breaking Guarantee

- All callers that have **not yet migrated** continue to import
  `hive/event_bus.py` directly — the `DeprecationWarning` is emitted
  but no breakage occurs.
- `EventBusBridge` is a singleton just like `EventBus`; creating it
  multiple times returns the same instance.
- `bus.dlq` is preserved with the same semantics (list of undelivered
  `HiveEvent` objects).

---

## Test Coverage

```
tests/test_bus_bridge.py — 22 passed, 1 skipped (FastAPI not in test env)

TestSingleton            — singleton contract, reset isolation
TestSubscribe            — subscribe, multi-callback, unsubscribe
TestPublishTargeted      — delivery, HiveEvent fields, trace_id, DLQ
TestBroadcast            — broadcast to all, empty registry
TestEmit                 — emit alias
TestIntentResolution     — known/unknown/None/case/hyphen intents
TestPhase3RouterIntegration — router registration, routing no-error
TestTelemetryAPIMigration — bridge import in telemetry_api (skipped)
```

---

## References

- RFC-014 — Phase 2 Closure / Infrastructure Hardening (deprecation of EventBus)
- RFC-016 — Neural Pulsar Daemon
- `phase3/bus/bus_daemon.py` — ContextBusDaemon
- `phase3/bus/models.py` — MessageEnvelope, CHANNELS, CANONICAL_MESSAGE_TYPE_VALUES
- `phase3/bus/router.py` — MessageRouter
- `phase3/core/constants.py` — MessageType, CANONICAL_MESSAGE_TYPES

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
