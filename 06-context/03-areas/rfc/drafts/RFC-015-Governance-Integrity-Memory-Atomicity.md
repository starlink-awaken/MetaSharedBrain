---
Type: Protocol
Status: DRAFT
Version: '0.1'
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L2
---

# RFC-015: Governance Integrity & Memory Atomicity

## Status

**DRAFT** — Pending @Prime review and approval

## Summary

This RFC replaces stub governance implementations with real safety-boundary logic and hardens the 3-Phase Commit (3PC) memory write protocol to be truly atomic. It establishes the Governor as a trusted enforcement layer that all autonomous operations must pass through.

## Motivation

Two structural weaknesses undermine the system's safety guarantees:

1. **In-Situ Governor uses stub** — `_StubHealthManager` and `_StubInterruptManager` return safe defaults unconditionally, meaning governance constraints are never enforced
2. **3PC protocol is not atomic** — three separate SQLite writes with no dead-letter queue; a crash between writes leaves the system in an inconsistent state

Both issues must be resolved before Phase 4 (Neural Pulsar) can be enabled, as the Pulsar performs autonomous ACT-phase operations that require real governance enforcement.

## Scope

| ID | Task | Priority | Risk |
|----|------|----------|------|
| 3-A | Governor real implementation — enforce L0/L1 sealed layers, SOFT_MODE degradation | P0 | High |
| 3-B | 3PC atomic commit — dead-letter queue, retry limits, consistency verification | P1 | Medium |
| 3-C | synapse.py decomposition — split 1974-line monolith into bounded modules | P1 | Low |
| 3-D | Command dispatch refactor — 49 elif → commands/ directory | P1 | Low |
| 3-E | Coverage expansion — Governor, 3PC, synapse modules | P2 | Low |

## Governor Safety Boundary Specification (3-A)

The Governor must enforce the following constraints:

### Hard Rejections (REJECT — operation blocked)
- Any policy targeting `02-heaven/` or `01-philosophy/` (L0 SEALED layers)
- Any policy that would modify `SOUL.md`, `METAX.md`, or `AGENTS.md` directly
- Policies with `trust_level < WORKER` attempting WRITE operations

### Soft Degradation (SOFT_MODE — observe only, no execution)
- Policies from new/unknown agents (first 48 hours of registration)
- Any policy that modifies >5 files in a single operation
- Policies operating outside their declared scope layer

### Allowed (ALLOW — execute normally)
- All read/observe operations from any trust level
- Writes within declared layer from trusted agents
- Operations explicitly approved by @Prime

## 3PC Atomicity Design (3-B)

Extend the existing 3PC protocol with:
1. **WAL checkpointing** before each write phase
2. **Dead-letter queue** — failed writes enqueued in `event_log.db#dlq` table
3. **Recovery daemon** — on startup, drain DLQ and re-attempt writes
4. **Cross-store consistency hash** — after commit, verify hash(event_log + energy_ledger + omniscient_chain) matches

## Implementation Checklist

- [x] Governor skeleton exists in `age_engine.py`
- [ ] 3-A: Replace stub with `PolicyGovernor` (ALLOW/REJECT/SOFT_MODE decisions)
- [ ] 3-A: Governor audit log to SQLite
- [ ] 3-B: DLQ table schema in `event_log.db`
- [ ] 3-B: Recovery daemon module
- [ ] 3-B: Consistency hash verification
- [ ] 3-C: synapse.py split (requires RFC-014 pyproject fix first)
- [ ] 3-D: Command dispatch refactor
- [ ] 3-E: Coverage target: 80% for governance modules

## Decision Required from @Prime

1. **Governor safety boundary** — are the hard/soft rules above correct?
2. **SOFT_MODE duration** for new agents — 48 hours recommended, confirm?
3. **synapse.py split** — acceptable to break into `synapse_config/scanner/analysis/retrieval/api.py`?

## Risk: synapse.py split

`cli.py` references `build_graph` which is not in `__all__`. The shim layer **must** explicitly export `build_graph` from the new `synapse_api.py`. Integration tests must cover this symbol.

## Dependencies

- **Prerequisite**: RFC-014 (Phase 2 Closure) must complete 2.5-A before 3-C
- **Blocks**: RFC-016 (Neural Pulsar) — Pulsar cannot start until 3-A is complete
## Meta-Mechanism

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
