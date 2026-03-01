---
Type: Protocol
Status: DRAFT
Version: '0.1'
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L2
---

# RFC-018: Economy-RL Fusion & Active-Zero

## Status

**DRAFT** — Pending RFC-016 (Neural Pulsar) completion

## Summary

This RFC connects the economy subsystem (EU token lifecycle) to the reinforcement learning subsystem (SkillDistiller + Active-Zero), forming a real reward loop where task success increases EU balance which drives RL policy updates.

## Current State: Disconnected Axes

```
Economy Axis (EU tokens):   Task → [???] → EU mint → NectarLedger
RL Axis (skill learning):   [???] → SkillDistiller → policy update
```

There is no connection between task outcomes and RL reward signals. `Active-Zero` uses threshold pruning instead of ε-greedy exploration.

## Scope

| ID | Task | Priority | Risk |
|----|------|----------|------|
| 6-A | Economy ↔ SkillRL wiring — task success → EU mint → RL reward signal | P1 | Medium |
| 6-B | Active-Zero ε-greedy — replace threshold pruning with real RL | P2 | High |
| 6-C | Bio-SkillForge pipeline — IEU Triplets → policy distillation → GENE publish | P2 | High |

## Architecture: Reward Loop

```
Task execution result
        │
        ▼
EU mint (NectarLedger)          # 6-A: wire this
        │
        ▼
SkillDistiller.on_reward()      # 6-A: add this callback
        │
        ▼
Active-Zero ε-greedy update     # 6-B: replace threshold pruning
        │
        ▼
Updated policy stored in GENE   # 6-C: (future, not this RFC)
```

## Decision Required from @Prime

1. **Reward signal source**: EU token delta, or task score (0.0–1.0), or both?
2. **ε-greedy parameters**: initial epsilon? decay schedule? minimum epsilon floor?
3. **Bio-SkillForge**: implement in this RFC or defer to RFC-019?

## Implementation Checklist

- [ ] 6-A: `SkillDistiller.on_reward(task_id, eu_delta, outcome_score)` callback
- [ ] 6-A: Economy subscriber hooks into task completion events
- [ ] 6-A: EU mint triggers SkillDistiller update
- [ ] 6-B: `active_zero.py` ε-greedy policy class (sandboxed, replay-buffer-limited)
- [ ] 6-B: Sandbox validation before production deployment
- [ ] 6-C: IEU Triplets → distillation pipeline (deferred pending MEMRL ↔ Sovereign Relay)

## RedTeam Warning: 6-C is a P2 OPEN ITEM

**Bio-SkillForge (6-C) must NOT be implemented until MEMRL ↔ Sovereign Relay is operational.** Premature implementation builds P2 on an incomplete P1 foundation.

## Dependencies

- **Prerequisite**: RFC-016 (Neural Pulsar) — EVAL phase provides outcome signals
- **Prerequisite**: RFC-017 §5-B (Dynamic Squads) — squad performance needed for task scoring
## Meta-Mechanism

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
