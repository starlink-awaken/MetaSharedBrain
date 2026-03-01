---
Type: RFC Draft
Status: IMPLEMENTED
Version: 1.0.0
Owner: '@Prime'
Created: 2026-02-23
Updated: 2026-02-23
Layer: L2
Maturity: 10
Authority: 04-governance/INDEX.md
Implementation-Note: "memory/hive_memory.py"
---

# RFC-010: Unified Persistence Layer (HiveMemory)

## 1. Meta
- **RFC ID**: RFC-010
- **Title**: Unified Persistence Layer (HiveMemory)
- **Author**: Sisyphus
- **Status**: Draft
- **Target Layer**: L4 (Memory)
- **Target Realm**: System Realm

## 2. Context & Motivation
- **Current State**: The system's memory is fragmented. `EconomyLedger` uses SQLite for EU and Reputation. `qmd` uses the file system. Vector embeddings are handled separately.
- **Problem**: This fragmentation makes "Cognitive Rollbacks" (RFC-009) extremely difficult, as we cannot easily snapshot the entire state of an agent across three different storage mediums. It also leads to duplicated connection logic and inconsistent ACID guarantees.
- **Proposed Solution**: Introduce `HiveMemory`, a unified persistence interface. It acts as a facade over SQLite (for structured data like EU/Tokens), Git (for file-based state), and Vector DBs (for semantic search). 

## 3. Architecture & Design
- **Mechanism Design**:
  - **Facade Pattern**: `HiveMemory` provides high-level methods like `save_agent_state()`, `load_agent_state()`, and `create_snapshot()`.
  - **SQLite Backend**: The primary backend for MVP, handling `agents` (EU, Reputation), `resonance_buckets`, and `role_residuals`.
  - **Transaction Boundary**: `HiveMemory` manages the SQLite connection and provides a context manager `with memory.transaction():` to ensure atomic updates across multiple tables.
- **Data Flow**:
  1. `NectarLedger` or `CRG` requests a state update.
  2. They call `HiveMemory.execute_write(query, params)`.
  3. `HiveMemory` handles the connection pool, executes the query, and commits.
- **Security / Sovereignty Impact**: Centralizes data access, making it easier for the `L0Auditor` to monitor state changes and perform clean rollbacks.

## 4. Implementation Plan
- [ ] Step 1: Create `08-infrastructure/02-systems/memory/hive_memory.py`.
- [ ] Step 2: Implement the `HiveMemory` class with SQLite connection pooling and transaction management.
- [ ] Step 3: Implement table initialization logic (`init_db()`) for all required schemas (agents, residuals).
- [ ] Step 4: Refactor `EconomyLedger` (if it exists) or create it to inherit from/use `HiveMemory`.

## 5. Verification & Metrics
- **Acceptance Criteria**: 
  - `HiveMemory` can successfully create tables, insert data, and rollback a failed transaction.
  - Concurrent writes do not lock the database indefinitely.
- **Metrics Impact**: 
  - **Sovereignty Integrity**: Positive (enables reliable cognitive rollbacks).

## 6. Rollback Strategy
- **Trigger Condition**: SQLite locking issues cause severe performance degradation.
- **Rollback Steps**: Revert to individual, un-pooled SQLite connections per module.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
