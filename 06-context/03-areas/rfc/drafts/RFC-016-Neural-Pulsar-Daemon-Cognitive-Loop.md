---
Type: Protocol
Status: DRAFT
Version: '0.1'
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L2
---

# RFC-016: Neural Pulsar Daemon & Cognitive Loop Closure

## Status

**DRAFT** — Pending RFC-015 (Governor real implementation) completion

## Summary

This RFC implements the Neural Pulsar Daemon — the autonomous heartbeat of SharedBrain's 5D cognitive loop (SENSE → ALIGN → ACT → EVAL → EVOLVE). The daemon runs as a persistent background process executing a 300-second cycle that maintains the system's self-awareness and evolutionary capacity.

## Prerequisite — HARD BLOCK

**RFC-016 CANNOT be implemented until RFC-015 §3-A (Governor real implementation) is COMPLETE.**

The Pulsar executes ACT-phase operations autonomously. Without a real Governor enforcing safety boundaries, enabling the Pulsar would allow unconstrained file/system modifications.

## Architecture

```
Neural Pulsar Daemon (300s cycle)
├── SENSE    — collect system signals: governance violations, memory state, performance metrics
├── ALIGN    — run GeneMaster query against Synapse-Matrix; produce candidate insights
├── ACT      — submit policy proposals to Governor; Governor decides ALLOW/SOFT_MODE/REJECT
├── EVAL     — score outcomes; write to OmniscientChain
└── EVOLVE   — PatternAnalyzer produces RFC draft proposals; enqueue for review
```

## Startup Mode: SOFT_MODE First

For the first 30 days of Pulsar operation:
- **SENSE + ALIGN + EVAL**: always active
- **ACT**: observation only — generate proposals but do NOT submit to Governor
- **EVOLVE**: generate RFC draft stubs but do NOT auto-commit

After 30-day observation period, @Prime must explicitly authorize FULL_MODE.

## Scope

| ID | Task | Priority |
|----|------|----------|
| 4-A | Create `neural-pulsar-daemon.py` with 5-phase 300s loop | P0 |
| 4-B | Wire Synapse-Matrix — GeneMaster default to real synapse instance | P1 |
| 4-C | Evo-Loop auto-patch — PatternAnalyzer output → RFC draft proposals | P1 |
| 4-D | Pulsar auto-register on `./brain` startup | P2 |

## Implementation Checklist

- [ ] 4-A: `neural-pulsar-daemon.py` implementing SENSE-ALIGN-ACT-EVAL-EVOLVE loop
- [ ] 4-A: Pulsar writes heartbeat to `pao/logs/pulsar.log`
- [ ] 4-A: Starts in SOFT_MODE; ACT phase is observation-only
- [ ] 4-B: `GeneMaster.synapse_engine` defaults to real `SynapseEngine` instance (not None)
- [ ] 4-C: `PatternAnalyzer` outputs feed RFC draft proposal generator
- [ ] 4-D: `./brain status` shows Pulsar health
- [ ] Full test coverage for SENSE and EVAL phases
- [ ] Integration test: Pulsar runs one cycle in SOFT_MODE, produces heartbeat log

## Success Criteria

```
brain start --daemon pulsar    # starts Pulsar
brain status                    # shows: Pulsar: SOFT_MODE, last_beat: <timestamp>
cat pao/logs/pulsar.log         # shows: SENSE→ALIGN→ACT[SOFT]→EVAL→EVOLVE cycle entries
```

## Decision Required from @Prime

1. **SOFT_MODE observation period** — 30 days recommended; confirm duration
2. **Pulsar cycle interval** — 300 seconds (5 min) recommended; adjust?
3. **FULL_MODE authorization mechanism** — explicit CLI flag? config change? RFC approval?

## Dependencies

- **Prerequisite**: RFC-015 §3-A (Governor) — HARD BLOCK, see above
- **Prerequisite**: RFC-014 §2.5-A (pyproject.toml) — needed for clean imports
- **Enables**: RFC-017 (Phase 3 Runtime Integration)
- **Enables**: RFC-018 (Economy-RL Fusion) — requires Pulsar EVAL phase data
## Meta-Mechanism

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
