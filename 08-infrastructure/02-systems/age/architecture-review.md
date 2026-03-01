---
Type: Knowledge
Status: DRAFT
Version: '0.1'
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L4
---

# AGE Architecture Review

## Overview

This document evaluates the Autonomous Governance Engine (AGE) implementation
against the goals defined in RFC-036, identifies gaps between the promised
design and the current delivery, and proposes next steps for Phase 2.

---

## 1. RFC-036 Promises vs. What Was Implemented

### 1.1 What RFC-036 Promised

RFC-036 defined AGE as a self-governing infrastructure layer capable of:

1. **MAPE-K loop** (Monitor → Analyse → Plan → Execute + Knowledge base) for
   autonomous, *learning* governance — policies adapt based on observed outcomes.
2. **Event-driven policy execution** — policies react to system pulses and
   file-system events in real time.
3. **Layered governance** (L0 / L2 / L4) with strict separation of immutable
   rules, governance rules, and optimisation suggestions.
4. **Capability plug-in architecture** — arbitrary autonomous actions registered
   as hot-swappable plug-ins.
5. **Distributed execution** — policies should be schedulable across multiple
   nodes to avoid single-point bottlenecks.
6. **Async-first execution pipeline** — all execution paths non-blocking to
   keep the governance layer from stalling the host system.

### 1.2 What Was Implemented (Phase 1)

| RFC-036 Goal | Implemented? | Notes |
|---|---|---|
| Event-driven policy triggers (pulse + file) | ✅ Yes | `AGEEngine._on_pulse` / `_on_file_event` wired to bus |
| Capability plug-in architecture | ✅ Yes | `CapabilityManager` with `Capability` ABC |
| Layered governance (L0 / L2 / L4) | ✅ Yes | `Layer` enum, `PolicyEngine` layer index |
| Policy conflict resolution | ✅ Yes | `ConflictResolver` with SKIP / QUEUE / OVERRIDE / MERGE |
| Priority-based scheduling | ✅ Yes | `PriorityQueue` using a min-heap |
| Resource tracking | ✅ Yes | `ResourceTracker` enforces CPU / memory / concurrency caps |
| MAPE-K learning / adaptation | ❌ No | `Feedback` dataclass exists but is never consumed |
| True async execution API | ❌ Partial | `ThreadPoolExecutor` provides concurrency but no `async/await` |
| Distributed execution | ❌ No | Single-node only; no cluster coordination |
| Knowledge-base persistence | ❌ No | No historical outcome storage or replay |

---

## 2. Gap Analysis

### 2.1 MAPE-K Loop — Learning and Adaptation

**Gap**: The `Feedback` dataclass (`models.py`) captures `learn_from`, `adapt`,
and `metrics` fields, but no component reads or writes these at runtime.
The *Knowledge* phase of MAPE-K (feeding execution outcomes back to improve
future policy decisions) is entirely absent.

**Impact**: Policies cannot self-tune.  A policy that consistently times out
will be scheduled again and again at the same parameters.

**Mitigation path**:
- Persist `ExecutionResult.metrics` in a time-series store (SQLite or
  InfluxDB).
- Add an `Analyser` component that reads historical results and proposes
  `Constraints` adjustments.
- Wire `Feedback.metrics` into the `PolicyEngine` so matched policies carry
  runtime-adapted constraints.

### 2.2 True Async Execution

**Gap**: `ExecutionEngine` uses `ThreadPoolExecutor` — concurrency without
cooperative scheduling.  There is no `asyncio` integration; callers cannot
`await` an execution.

**Impact**:
- Blocking I/O inside capabilities blocks a thread, wasting the pool.
- Cannot compose with `async` frameworks (e.g., FastAPI, Trio, Hive's own
  async event loop) without bridging boilerplate.

**Mitigation path**:
- Add an `AsyncExecutionEngine` that wraps `asyncio.get_event_loop().run_in_executor`
  and exposes `async def execute(...)`.
- Adopt `anyio` for the scheduler loop so it can run in either thread-based or
  async contexts.

### 2.3 Distributed Execution

**Gap**: All scheduling and execution happen in a single Python process.
There is no task-queue backend (Celery, Ray, Temporal) or cluster-aware
`Scheduler`.

**Impact**: A single node failure halts all governance activity; horizontal
scaling is impossible.

**Mitigation path**:
- Introduce a `DistributedScheduler` that publishes execution requests to a
  message broker (e.g., Redis Streams or NATS).
- Remote worker nodes consume from the queue, execute capabilities, and
  publish results back.
- `ResourceTracker` becomes a shared-state component (Redis counters).

### 2.4 Knowledge-Base Persistence

**Gap**: No component stores past executions, results, or policy-match
statistics across restarts.

**Impact**: Every restart begins with zero context; the engine cannot reason
about historical trends.

**Mitigation path**:
- Persist `Execution` objects to the project's existing `HIVE_CORE.db`
  (SQLite) after each run.
- Expose a `PolicyInsights` query API for the MAPE-K Analyser.

---

## 3. Current Architecture Diagram

```
AGEEngine
├── PolicyEngine        — loads & matches YAML-defined policies
│   ├── PolicyIndex     — fast O(1) lookup by trigger type
│   └── PolicyValidator — structural validation
├── CapabilityManager   — registers / health-checks plug-ins
│   └── Capability (ABC) — execute / validate / get_metadata
├── Scheduler           — priority queue + conflict resolution
│   ├── PriorityQueue
│   ├── ResourceTracker
│   └── ConflictResolver
└── ExecutionEngine     — ThreadPoolExecutor, timeout, callbacks
```

Event path (Phase 1):

```
ExternalBus
  ├─ system_pulse  ──► _on_pulse(event)   ──► trigger_pulse(level)
  └─ file.edited   ──► _on_file_event(event) ──► trigger_event("file.edited:<path>")
```

---

## 4. Next Steps for Phase 2

### Priority 1 — MAPE-K Learning Loop
- [ ] Implement `ExecutionRepository` (SQLite) to persist outcomes.
- [ ] Implement `Analyser` component that reads execution history.
- [ ] Wire `Feedback` fields into post-execution adaptation logic.
- [ ] Add integration tests for adapt-and-re-run cycles.

### Priority 2 — Async Execution API
- [ ] Introduce `AsyncExecutionEngine` with `asyncio` integration.
- [ ] Add `async def execute_async(execution) -> ExecutionResult`.
- [ ] Benchmark latency improvement over thread-pool approach.

### Priority 3 — Distributed Scheduling
- [ ] Design `DistributedScheduler` interface (publish / consume / ack).
- [ ] Implement Redis Streams adapter as first backend.
- [ ] Update `ResourceTracker` to use atomic Redis counters.
- [ ] Add chaos/failure tests for partial cluster failure.

### Priority 4 — Observability
- [ ] Emit structured OpenTelemetry spans per execution.
- [ ] Expose `/metrics` Prometheus endpoint from `AGEEngine`.
- [ ] Dashboard: queue depth, execution latency p99, failure rate.

---

## 5. Conclusion

Phase 1 delivered a working, well-tested synchronous governance engine that
correctly implements event-driven policy matching, prioritised scheduling,
and a plug-in capability system.  The core structural promises of RFC-036
are met.

The critical gaps — MAPE-K adaptation, async execution, and distributed
coordination — are Phase 2 deliverables.  The architecture is intentionally
extensible: `ExecutionEngine`, `Scheduler`, and `PolicyEngine` are all
injected dependencies in `AGEEngine.__init__`, making them straightforward
to swap for async or distributed variants without changing callers.
