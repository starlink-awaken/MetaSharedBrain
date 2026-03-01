---
Type: RFC
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Created: '2026-02-27'
Updated: '2026-02-27'
Layer: L2
Maturity: 100
Authority: 04-governance/INDEX.md
---

# RFC-012: Phase 1 — Core Intelligence Activation

## 1. Meta
- **RFC ID**: RFC-012
- **Title**: Core Intelligence Activation — LLM Wiring, ReActLoop Cleanup, GENE Pack SQLite
- **Author**: Copilot / Architecture Audit
- **Status**: Implemented
- **Target Layer**: L4 (Infrastructure)
- **Target Realm**: System

## 2. Context & Motivation

Following Phase 0 security fixes (RFC-011), Phase 1 activates the system's core intelligence
capabilities that were implemented structurally but not yet connected.

- **Current State**:
  - `ask()` command assembled a prompt but returned "Query injected" without calling any LLM
  - `governance/agentic/react_loop.py` (underscore) was a pure `NotImplementedError` stub,
    duplicating `react-loop.py` (hyphen) which has the real implementation
  - `GeneRegistry._ensure_capability_metadata()` used an in-memory dict; comment said
    "可存储在独立的 capability_packs 表中" but never did
- **Problem**: System lacked the "last mile" LLM call despite having 9+ provider adapters ready
- **Proposed Solution**: Wire the three missing connections atomically

## 3. Architecture & Design

### Changes Made

| File | Change |
|------|--------|
| `10-support/03-bridge/sharedbrain-interface.py` | Added LLM call in `ask()` after EventBus publish: imports `LLMRouter` from `10-support/02-tools/llm_router/`, calls `router.chat(full_prompt)`, returns `result["content"]` with graceful fallback |
| `08-infrastructure/02-systems/governance/agentic/react_loop.py` | **DELETED** — underscore stub with all `NotImplementedError` methods; `react-loop.py` (hyphen) is the canonical implementation |
| `08-infrastructure/02-systems/cortex/gene_master.py` | Migrated `capability_packs` from in-memory dict to SQLite table. `_ensure_capability_metadata()` creates the table and seeds defaults. `get_pack_genes()` queries the DB. |

### LLM Call Flow

```
./brain ask "query"
  → sharedbrain-interface.py:ask()
    → PromptAssembler.assemble()         # builds context-rich prompt
    → EventBus.publish()                 # RFC-011 signed task injection
    → pulse_engine.trigger_now()         # pulse cycle
    → LLMRouter(10-support/02-tools/llm_router/)
      → route to available provider      # LongCat / SiliconFlow / Nvidia / etc.
      → return {"content": str, "model": str, "tokens_used": int, "latency": float}
    → return response_text               # ← actual LLM answer
```

### DB Consolidation Inventory (p1-04)

Active SQLite DBs identified (Phase 2 consolidation target):

| DB | Location | Purpose | Action |
|----|----------|---------|--------|
| `hive_memory.db` | `07-memory/04-sqlite/` | Primary memory store | KEEP (canonical) |
| `hive_memory.db` | `07-memory/02-state/` | Duplicate | MERGE → canonical |
| `event_log.db` | `07-memory/02-state/` | Event history | KEEP |
| `energy_ledger.db` | `07-memory/02-state/` | EU economy | KEEP |
| `omniscient-chain.db` | `07-memory/02-state/` | Chain audit | KEEP |
| `consensus.db` | `07-memory/04-sqlite/` | Hive consensus | KEEP |
| `hive-nodes.db` | `07-memory/04-sqlite/` | Node registry | KEEP |
| `memory.db` | `07-memory/04-sqlite/` | Generic memory | REVIEW (may be legacy) |
| `neural-bus.db` / `neural_bus.db` | `07-memory/04-sqlite/` | Neural bus (hyphen+underscore!) | MERGE (same DB) |
| `system-state.db` / `system_state.db` | `07-memory/04-sqlite/` | System state (duplicate naming!) | MERGE |
| `task-pool.db` | `07-memory/04-sqlite/` | Task queue | KEEP |
| `l0_audit.db` | `08-infrastructure/02-systems/governance/` | L0 audit log | KEEP |
| `l0_audit.db` | repo root | Stray root copy | REVIEW (may be stale) |
| `matrix_graph.db` | `08-infrastructure/02-systems/matrix/db/` | QMD knowledge graph | KEEP |
| `logic_signatures.db` | `08-infrastructure/02-systems/matrix/db/` | Logic signatures | KEEP |
| `11-backups/sqlite-snapshots-20260219/` | `07-memory/` | 150+ snapshot files | ARCHIVE or GIT-IGNORE |
| `11-backups/vaults/` | `07-memory/` | 7 soul snapshots | KEEP (backup vaults) |

## 4. Implementation Plan

- [x] Wire `ask()` to `LLMRouter` with graceful `except` fallback
- [x] Delete `react_loop.py` underscore stub
- [x] Migrate GENE Pack to `capability_packs` SQLite table
- [x] Create DB consolidation inventory (documented above)

## 5. Verification & Metrics

- **Acceptance Criteria**:
  - `./brain ask "test"` returns actual LLM content, not "Query injected" message
  - `find . -name react_loop.py` → no results (underscore version gone)
  - `GeneRegistry._ensure_capability_metadata()` runs without error and table exists in DB
  - All existing tests continue to pass

## 6. Rollback Strategy

- **Trigger Condition**: LLM provider APIs unavailable
- **Behavior**: `ask()` falls back gracefully with `⚠️ LLM call failed: {e}` + original event bus message

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
