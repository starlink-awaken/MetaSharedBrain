---
Type: Registry
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: 2026-02-27
Updated: 2026-02-27T08:40:00Z
Layer: L2
Maturity: 100
---

# RFC Registry — Canonical Implementation Record

> **SSOT**: This registry lists all canonical RFCs that have been **implemented or actively in progress**.
> Working drafts live in `04-governance/01-rfc/drafts/` and `06-context/30-areas/rfc/active/`.
> This file is maintained by `10-support/01-scripts/rfc_audit.py`.

## Legend

| Status | Meaning |
|--------|---------|
| `IMPLEMENTED` | RFC fully implemented, tests passing |
| `ACTIVE` | RFC approved, implementation in progress |
| `PARTIALLY-IMPLEMENTED` | Some phases complete |
| `DRAFT` | Under authoring, not yet reviewed |
| `WIP` | Being actively drafted |
| `SUPERSEDED` | Replaced by a newer RFC |
| `REJECTED` | Reviewed and rejected |
| `CLOSED` | Work complete, file closed |

## Canonical RFC Index

| RFC ID | Title | File | Status | Layer | Date |
|--------|-------|------|--------|-------|------|
| RFC-011 | Security Remediation | `04-governance/01-rfc/RFC-011-security-remediation.md` | IMPLEMENTED | L0 | 2026-02-27 |
| RFC-012 | Core Intelligence Activation | `04-governance/01-rfc/RFC-012-core-intelligence-activation.md` | IMPLEMENTED | L4 | 2026-02-27 |
| RFC-013 | Architecture Cleanup | `04-governance/01-rfc/RFC-013-architecture-cleanup.md` | PARTIALLY-IMPLEMENTED | L4 | 2026-02-27 |
| RFC-014 | Phase 2 Closure & Infrastructure Hardening | `04-governance/01-rfc/RFC-014-phase2-closure-infrastructure-hardening.md` | IMPLEMENTED | L4 | 2026-02-27 |
| RFC-015 | Governance Integrity & Memory Atomicity | `04-governance/01-rfc/RFC-015-governance-integrity-memory-atomicity.md` | IMPLEMENTED | L4 | 2026-02-27 |
| RFC-016 | Neural Pulsar Daemon | `04-governance/01-rfc/RFC-016-neural-pulsar-daemon.md` | IMPLEMENTED | L4 | 2026-02-27 |
| RFC-016-B | Synapse-Matrix Wiring + Phase Gate Runtime | `04-governance/01-rfc/RFC-016-B-synapse-matrix-gate-runtime.md` | IMPLEMENTED | L4 | 2026-02-27 |
| RFC-017 | Phase 3 Runtime Integration | `04-governance/01-rfc/RFC-017-phase3-runtime-integration.md` | IMPLEMENTED | L4 | 2026-02-27 |
| RFC-018 | Economy-RL Fusion & Active-Zero ε-greedy | `04-governance/01-rfc/RFC-018-economy-rl-fusion.md` | IMPLEMENTED | L4 | 2026-02-27 |
| RFC-019 | Distributed SkillForge (MEMRL→Relay) | `08-infrastructure/02-systems/skillforge/distributed.py` | IMPLEMENTED | L4 | 2026-02-27 |
| RFC-020 | PDD Engine: 提案-任务-复盘统一工作流体系 | `06-context/30-areas/rfc/active/rfc-020-pdd-engine-20260226.md` | IMPLEMENTED | L2 | 2026-02-27 |
| RFC-XXX | EventLog DLQ Fix | `09-output/01-reports/RFC-XXX-eventlog-dlq-hive-fix.md` | CLOSED | L4 | 2026-02-27 |

## Draft/WIP Index (04-governance/01-rfc/drafts/)

> Last triaged: 2026-02-27. Status reflects actual code implementation reality.

| RFC ID | Title | Status | Implementation Evidence |
|--------|-------|--------|------------------------|
| RFC-001 | TraceID Event Bus | **IMPLEMENTED** | `hive/event_bus.py` + `secure_event_bus.py` |
| RFC-002 | Hybrid Incubation | **IMPLEMENTED** | `cortex/gene_master.py` + `cortex/residual_extractor.py` — `load_residuals()`, `store_residuals()`, `on_agent_death()` |
| RFC-003 | ZK-PoA Handshake Mock | **IMPLEMENTED** | `sovereign/zk_poa_v2.py` (535 lines) + Schnorr ZKP tests |
| RFC-004 | EU Staking Economy | **SUPERSEDED** | Merged into RFC-034 (Agent Economy Protocol v1) |
| RFC-005 | Resonance Budget | **SUPERSEDED** | Merged into RFC-034 |
| RFC-006 | Logarithmic Reputation | **SUPERSEDED** | Merged into RFC-034 |
| RFC-007 | Emotional Residuals | **IMPLEMENTED** | `cortex/residual_extractor.py` — `role_residuals` table, birth→death→rebirth pipeline |
| RFC-008 | Visual Metaphors | **IMPLEMENTED** | `ui-1/web/src/components/3DCoherenceGraph.tsx` |
| RFC-009 | L0 Audit Circuit | **IMPLEMENTED** | `governance/l0_auditor.py` + `l0_auditor_v2.py` |
| RFC-010 | Unified Persistence | **IMPLEMENTED** | `memory/hive_memory.py` |

## Active Working RFCs (06-context/30-areas/rfc/active/)

> Registered in canonical DB. Source files remain in working area.

| RFC ID | Title | Status | Notes |
|--------|-------|--------|-------|
| RFC-025 | ACEA — Autonomous Cognitive Engine Activation | CLOSED | Lazy Proxy pattern absorbed into RFC-026 ServiceGuard |
| RFC-026 | Architecture De-loading & Pulse Modernization | **IMPLEMENTED** | `hive/pulse_engine.py` — HivePulseEngine live via ModuleLoaders |
| RFC-027 | Semantic Vector Caching & Incremental Indexing | **IMPLEMENTED** | Fixed `use_cache=False` bug in `cortex/synapse.py:1251` |
| RFC-028 | Hive Memory v2 | **IMPLEMENTED** | `memory/hive_memory.py` |
| RFC-029 | AMP De-noising Protocol | **IMPLEMENTED** | AMP adaptive metabolism system |
| RFC-030 | Cross-Terminal Sync (CRDT) | PLANNED | Phase 4 Epic — blocked on multi-node deployment |
| RFC-031 | Hologram Consensus (Multi-Agent voting) | PLANNED | Blocked on RFC-030 + RFC-034 |
| RFC-032 | Visual Gravity v2 — Immune Response | **IMPLEMENTED** | `hive/subscribers/immune_subscriber.py` — Ring 4, threat_overlay.json |
| RFC-033 | Subconscious Dreaming — Knowledge Consolidation | **IMPLEMENTED** | `hive/subscribers/dreaming_subscriber.py` — Ring 5, dream_reports/ |
| RFC-034 | Agent Economy Protocol v1 | PLANNED | Merges RFC-004/005/006, blocked on multi-agent scenario |

## Future RFC Pipeline

> Proposals with confirmed triggers — not yet implemented.

| RFC ID | Title | Priority | Status | Trigger |
|--------|-------|----------|--------|---------|
| RFC-030 | Cross-Terminal Sync (CRDT) | P0 | PLANNED | 2+ machines running SharedBrain simultaneously |
| RFC-031 | Hologram Consensus (Multi-Agent voting) | P1 | PLANNED | RFC-030 + RFC-034 complete |
| RFC-034 | Agent Economy Protocol v1 | P1 | PLANNED | 2+ persistent agents with task routing |

## Archive (09-output/02-archive/)

> Moved 2026-02-27 during governance triage.

| Directory | Count | Notes |
|-----------|-------|-------|
| `rfc-archive/` | 40 files | `06-context/30-areas/rfc/sealed/` — Epoch-1/2 historical RFCs |
| `rfc-reviews/` | 29 files | `06-context/30-areas/rfc/reviews/` — historical review documents |

## Working Area (06-context/30-areas/rfc/)

> Source for active development. After triage, remaining canonical-adjacent files:
> - `active/` (37): active working proposals
> - `archive/` (52): already archived historical context
> - `drafts/` (9): lightweight drafts pending evaluation
> - `packs/` (33): EGMP protocol packs
> **Not canonical** — use `10-support/01-scripts/rfc_audit.py --scan-working-area` to audit.
