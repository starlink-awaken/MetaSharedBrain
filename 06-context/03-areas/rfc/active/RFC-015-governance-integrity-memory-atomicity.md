---
Type: RFC
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 02-heaven/05-fabrication/architecture.md
Created: '2026-02-27'
Updated: '2026-02-27'
Layer: L2
Maturity: 90
Constraint: REQUIRED
---

# RFC-015: Governance Integrity & Memory Atomicity

## Summary

Phase 3 of the SharedBrain deep refactoring roadmap. Fixes the two P0 blockers
for RFC-016 (Neural Pulsar): Governor stub replacement and 3PC atomic commits.
Also adds synapse backward-compat aliases to fix broken cli.py imports.

## Changes

### 3-A: Governor Stub Replacement (P0 BLOCKER)

**File**: `08-infrastructure/02-systems/governance/in_situ_governor.py`

`_load_health_manager()` was returning the `SystemHealthManager` **class** (not an
instance) because `ModuleLoaders.load_health_manager()` returns the class, and the
governor did not instantiate it. Fixed by adding `isinstance(manager, type)` check
(mirroring the existing pattern in `_load_interrupt_manager()`).

Before: `health_manager type: type` (broken — class used as instance)  
After: `health_manager type: SystemHealthManager` (real instance, `fallback=False`)

Real health check now returns actual metrics, e.g.:
```json
{"status": "healthy", "load": 0.34, "fallback": false,
 "metrics": {"db_size_ratio": 0.197, "pending_ratio": 0.514, "total_events": 37832}}
```

### 3-B: 3PC Atomic Commit (P1)

**File**: `08-infrastructure/02-systems/memory/event_log.py`

The batch worker previously executed git sync → vector sync → DB update sequentially
with no crash recovery. A crash between steps left events in inconsistent state.

Added:
- `_dlq_path`: DLQ file at `{audit_dir}/.dlq_pending.json`
- `_dlq_save(batch)`: Persists batch to DLQ before any sync attempt
- `_dlq_remove(batch)`: Removes successfully-synced items from DLQ
- `_recover_dlq()`: Called on `__init__`, re-queues any crash-survivor events
- `_sync_batch_atomic(batch)`: Wraps the 3-phase sync with up to 3 retries +
  exponential backoff; leaves unresolvable batches in DLQ

Worker now calls `_dlq_save()` → `_sync_batch_atomic()` instead of bare sync calls.

### 3-C: Synapse Backward-Compat Aliases (P1)

**File**: `08-infrastructure/02-systems/cortex/synapse.py`

`10-support/01-scripts/cli.py` imported `build_graph`, `query_graph`, `health_report`
from `synapse`, but none of these names existed (the functions were renamed).
Added aliases at module end and in `__all__`:
- `build_graph = build_graph_data`
- `query_graph = query_knowledge_graph`
- `health_report = get_health_data`

Note: The full synapse.py split into 5 modules (originally planned as 3-C) is deferred
to RFC-017 to avoid scope creep; these aliases unblock cli.py immediately.

## Test Results

- `tests/test_zk_poa.py`, `test_logging_config.py`, `test_telemetry.py`: 16 passed
- `tests/test_amp_autopoietic.py`: 1 passed
- Pre-existing failure: `tests/test_engine_v5.py` (missing `agentic.react_loop` — unrelated)

## Unblocks

- RFC-016 (Neural Pulsar): The hard prerequisite (3-A real Governor) is now satisfied.
- `brain` CLI `synapse` commands: Previously broken at import time.

## RFC Series

| RFC | Title | Status |
|-----|-------|--------|
| RFC-014 | Phase 2 Closure & Infrastructure Hardening | ✅ DONE |
| RFC-015 | Governance Integrity & Memory Atomicity | ✅ DONE |
| RFC-016 | Neural Pulsar Daemon & Cognitive Loop Closure | 🔜 NEXT |
| RFC-017 | Phase 3 Runtime Integration | ⏳ pending |
| RFC-018 | Economy-RL Fusion & Active-Zero | ⏳ pending |
| RFC-019 | Sovereignty Protocol Hardening | ⏳ pending |

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
