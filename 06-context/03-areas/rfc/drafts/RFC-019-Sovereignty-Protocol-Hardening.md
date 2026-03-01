---
Type: Protocol
Status: DRAFT
Version: '0.1'
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L2
---

# RFC-019: Sovereignty Protocol Hardening

## Status

**DRAFT** — Pending RFC-018 (Economy-RL Fusion) completion

## Summary

This RFC addresses the gap between SharedBrain's sovereignty claims and its actual implementation. Three areas need resolution: ZK-PoA authenticity documentation, Sovereign Relay WebSocket interface, and multi-device CRDT synchronization.

## Current State: Claims vs Reality

| Claim | Reality | Gap |
|-------|---------|-----|
| ZK-PoA zero-knowledge proofs | HMAC-SHA256 signatures | ZK library not integrated |
| Sovereign Relay (mobile control) | No WebSocket interface exists | Full implementation needed |
| Multi-device CRDT sync | Single-device only | CRDT library not integrated |

## Scope

| ID | Task | Priority | Risk |
|----|------|----------|------|
| 7-A | ZK-PoA honest scope — document "current = HMAC-PoA" OR integrate real ZK library | P2 | Low/XL |
| 7-B | Sovereign Relay WebSocket — mobile control interface | P2 | Medium |
| 7-C | Cross-node CRDT sync — multi-device state synchronization | P3 | High |

## Decision Required from @Prime

1. **ZK-PoA direction**:
   - **Option A** (recommended): Document that current implementation is HMAC-PoA (not ZK), add clear comments. Workload: S.
   - **Option B**: Integrate real ZK library (e.g., `snarkjs`). Workload: XL. Provides actual zero-knowledge proofs.

2. **Sovereign Relay**: implement as WebSocket server in `08-infrastructure/02-systems/sovereign/`? Authentication method?

3. **CRDT sync**: which CRDT library? `pycrdt` (Python), or build custom? Single-writer or multi-writer?

## Implementation Checklist

### 7-A (ZK-PoA documentation)
- [ ] Add docstring clarification to `zk_poa.py`: "current implementation uses HMAC-SHA256, not zero-knowledge proofs"
- [ ] Update `SOUL.md` §proof-of-authenticity with accurate description
- [ ] (Optional, XL effort) Integrate snarkjs-based ZK proof

### 7-B (Sovereign Relay)
- [ ] `sovereign/relay_server.py` — WebSocket server
- [ ] Authentication via existing key_manager.py
- [ ] `brain relay start/stop/status` CLI commands
- [ ] Integration test: connect + authenticate + execute simple command

### 7-C (CRDT sync) — RFC-030 scope
- [ ] Deferred to RFC-030 (cross-node synchronization)

## Risk Assessment

| Risk | Mitigation |
|------|------------|
| ZK-PoA rewrite breaks existing proof validation | Keep HMAC-PoA as default, ZK as opt-in |
| Sovereign Relay exposes control plane | Require SHAREDBRAIN_SOVEREIGN_KEY authentication for all relay connections |
| CRDT merge conflicts | Operational transform + last-write-wins for non-conflicting fields |

## Dependencies

- **Prerequisite**: RFC-018 (Economy-RL) — sovereign operations require stable economy accounting
- **Prerequisite**: RFC-015 §3-A (Governor) — relay commands must pass Governor
## Meta-Mechanism

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
