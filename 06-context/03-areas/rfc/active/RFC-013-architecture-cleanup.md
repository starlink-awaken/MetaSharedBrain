---
Type: RFC
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Created: '2026-02-27'
Updated: '2026-02-27'
Layer: L2
Maturity: 80
Authority: 04-governance/INDEX.md
---

# RFC-013: Phase 2 — Architecture Cleanup

## 1. Meta
- **RFC ID**: RFC-013
- **Title**: Architecture Cleanup — Legacy Deprecation, DB Consolidation, Module Splitting
- **Author**: Copilot / Architecture Audit
- **Status**: Partially-Implemented
- **Target Layer**: L4 (Infrastructure)
- **Target Realm**: System

## 2. Context & Motivation

Following Phase 1 (RFC-012: LLM wiring + GENE Pack SQLite), Phase 2 targets structural
architecture issues identified during the architecture audit:

- Duplicate/legacy subsystems consuming namespace and creating confusion
- SQLite databases with naming inconsistencies (hyphen vs underscore duplicates)
- Single-file monoliths that hinder navigation and testing (synapse.py = 1974 lines)
- sys.path.append() patterns (386 occurrences) that obscure dependency structure
- Command dispatch in sharedbrain-interface.py using a 35+ elif chain

## 3. Changes — Implemented in This RFC

| # | Task | File(s) | Status |
|---|------|---------|--------|
| P2-01 | Deprecation notice for old event bus | `hive/event_bus.py`, `hive/secure_event_bus.py` | ✅ Done |
| P2-02 | Deprecation notice for legacy cortex dirs | `genesis-cortex/DEPRECATED.md`, `hybrid-cortex/DEPRECATED.md` | ✅ Done |
| P2-03 | pyproject.toml packages discovery setup | `pyproject.toml` | ✅ Done |

## 4. Deferred Items (P2 Technical Debt Backlog)

### P2-04: Split synapse.py (1974 lines) — DEFERRED

**Rationale for deferral:** High inter-function dependency graph; no dedicated test file;
wrong split would silently break `from synapse import build_graph_data` callers.

**Proposed implementation:**
```
08-infrastructure/02-systems/cortex/synapse/
  __init__.py          # re-exports __all__ for backward compat
  _scanner.py          # lines 148-613: parse_layermap, scan_all_files, etc.
  _graph.py            # lines 614-841: classify_edge_type, find_islands, etc.
  _generators.py       # lines 843-1147: generate_graph_json, generate_health_md, etc.
  _search.py           # lines 1148-1427: hybrid_retrieve, retrieve_for_task, etc.
  _cli.py              # lines 1428-1974: build_graph_data, cmd_*, main()
```

**Prerequisite:** Add `tests/test_synapse.py` covering `build_graph_data`, `search_knowledge`,
`query_knowledge_graph` before splitting. Then split = safe refactor.

### P2-05: Convert 35-elif command dispatch to dict table — DEFERRED

**Rationale for deferral:** Current elif chain is readable and correct; dict dispatch
requires wrapper lambdas for arg parsing; risk > benefit at this time.

**Proposed implementation:**
```python
# 10-support/03-bridge/commands/
#   __init__.py  (COMMAND_MAP: dict[str, Callable])
#   session_cmds.py   (ask, status, whoami, context, recall, learn, recap)
#   system_cmds.py    (sync, heal, check, audit, immune, health, hygiene)
#   analysis_cmds.py  (think, synapse, find, visualize, capability, qmd)
#   agentic_cmds.py   (dream, bus, evolve, code, flow, gcpp, memrl, offline)
```

**Prerequisite:** Add integration tests covering `./brain status`, `./brain ask`, `./brain help`
before extracting. Then dispatch table = safe refactor.

### P2-06: DB Consolidation (hyphen/underscore duplicates) — DEFERRED

**Duplicates to merge (from RFC-012 inventory):**
- `neural-bus.db` + `neural_bus.db` → canonical: `neural_bus.db`
- `system-state.db` + `system_state.db` → canonical: `system_state.db`
- `hive_memory.db` (07-memory/04-sqlite/) + `hive_memory.db` (07-memory/02-state/) → keep 04-sqlite/ version

**Prerequisite:** Verify no code still opens the hyphen-named versions exclusively before removing.

### P2-07: Archive 07-memory/11-backups/sqlite-snapshots-20260219/ — DEFERRED

**Action**: Add to `.gitignore`. 150+ snapshot files, git-tracked unnecessarily.
**Prerequisite**: Confirm no automated code reads these snapshots.

### P2-08: Archive 07-memory/11-backups/vaults/ — NOT DEFERRED (keep)

Soul snapshot vaults are intentionally tracked — they are the disaster-recovery backups.

## 5. Migration Strategy for sys.path.append() (P2-03 follow-on)

- **New code**: Use `pip install -e .` + normal imports (no sys.path needed)
- **Existing code**: DO NOT change existing sys.path.append() calls en-masse — too risky
- **Boundary**: All files written after RFC-013 MUST use relative imports or editable install
- **Cleanup**: Replace sys.path hacks file-by-file as those files are touched for other reasons

## 6. Operator Actions Required

1. Run `pip install -e .` in the repo root to activate editable install
2. Rotate 7 API keys still in git history (documented in RFC-011)
3. Decide on P2-06 DB merge timing (requires brief system downtime for file move)

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
