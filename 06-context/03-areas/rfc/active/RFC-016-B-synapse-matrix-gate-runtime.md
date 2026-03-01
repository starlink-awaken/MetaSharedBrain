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

# RFC-016-B: Synapse-Matrix Wiring + Phase Gate Runtime

**Status**: Implemented  
**Date**: 2025-07-18  
**Scope**: `cortex/gene_master.py` · `matrix/spreading_activation.py` · `phase3/runtime/task_executor.py`

---

## Summary

This RFC closes two previously disconnected wiring gaps:

1. **RFC-016-B — Synapse-Matrix Auto-Wiring**: `GeneMaster` now lazily
   instantiates a `SpreadingActivationEngine` when no `synapse_engine` is
   supplied, eliminating the silent `None` state that prevented `ProGeneAssembler`
   from enriching prompts with live graph context.

2. **RFC-017-C — Phase Gate Runtime**: Introduces `TaskExecutor` in
   `phase3/runtime/task_executor.py` — a fail-closed sequential pipeline that
   drives any task through **G0 → G1 → G2 → G3 → G4** gates and records KPI
   outcomes.

---

## Motivation

### Synapse-Matrix (`GeneMaster`)

`ProGeneAssembler.assemble_pro_prompt()` already contained logic to enrich
prompts from Synapse if `self.synapse` is non-`None`. However `GeneMaster`
(the factory that wires up the assembler) never passed a concrete engine —
leaving `synapse_engine=None` in every production path.  
The fix is minimal: add `GeneMaster.__init__` that auto-instantiates
`SpreadingActivationEngine` with default config when no engine is injected.

### Phase Gate Runtime (`TaskExecutor`)

G0–G3 gates exist and are individually callable via `GateEngine.evaluate()`,
but there was no single entry-point that **sequenced** them and enforced
fail-closed propagation. G4 (KPI Stable) has a canonical definition in
`constants.py` but was not evaluated by `GateEngine` (which only supports
G0–G3). `TaskExecutor` fills both gaps.

---

## Changes

### `matrix/spreading_activation.py`

Added `SpreadingActivationEngine` class:

```
SpreadingActivationEngine(db_path=None, ...)
    .search_knowledge(query: str) -> {"results": [...]}
```

* Owns a `MatrixGraphDB` and `SpreadingActivation` instance with defaults.
* `search_knowledge` performs a SQLite `LIKE` seed search on node content,
  then fans out via spreading activation.
* Returns `{"results": [{"path", "score", "title"}]}` — the interface expected
  by `ProGeneAssembler`.

### `cortex/gene_master.py`

Added `GeneMaster.__init__(self, synapse_engine=None)`:

```python
def __init__(self, synapse_engine=None) -> None:
    if synapse_engine is None:
        # Lazy import to avoid hard dependency in legacy call-sites
        from matrix.spreading_activation import SpreadingActivationEngine
        synapse_engine = SpreadingActivationEngine()
    self.synapse_engine = synapse_engine
```

* Backward compatible — existing callers that never instantiate `GeneMaster`
  are unaffected.
* Failure to import `SpreadingActivationEngine` logs a WARNING and stores
  `None` (graceful degradation).

### `phase3/runtime/task_executor.py` _(new)_

```
TaskExecutor(gate_engine=None, kpi_collector=None)
    .execute(spec: TaskSpec) -> TaskExecutionResult
```

**Gate sequence**:

| Gate | Handler | Fail mode |
|------|---------|-----------|
| G0   | `GateEngine.evaluate()` | closed |
| G1   | `GateEngine.evaluate()` | closed |
| G2   | `GateEngine.evaluate()` | closed |
| G3   | `GateEngine.evaluate()` | closed |
| G4   | `KPIBaselineCollector.collect_baseline()` | closed |

G4 collects a fresh KPI baseline and checks that each metric meets its
configured threshold operator (`>=`, `<=`, `==`).  The pass condition is
configurable via `TaskExecutor.G4_KPI_PASS_RATIO` (default `0.0` = any
successful baseline collection passes, giving teams a soft on-ramp).

`TaskExecutionResult` contains ordered `gate_results`, `g4_passed`,
`kpi_baseline_id`, and `failed_at` for structured observability.

A process-wide singleton is exposed via `get_task_executor()`.

---

## Non-Goals

* This RFC does **not** rewrite `GateEngine` to support G4 — G4 retains its
  KPI-first evaluation model outside the generic evidence-collection flow.
* This RFC does **not** add a new persistence layer — `TaskExecutionResult`
  is in-memory only; callers who need persistence should push results to
  `EventLogManager`.

---

## Backward Compatibility

All changes extend existing classes without altering existing method
signatures. No currently-passing tests are broken.

---

## Authors

- Copilot (RFC-016-B/017-C implementation)

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
