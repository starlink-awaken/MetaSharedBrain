---
Type: Protocol
Status: DRAFT
Version: '0.1'
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L2
---

# RFC-017: Phase 3 Runtime Integration

## Status

**DRAFT** — Pending RFC-014 §2.5-D (EventBus migration) completion

## Summary

SharedBrain's Phase 3 infrastructure (`phase3/bus/`, `phase3/squads/`, `phase3/gate/`, `phase3/kpi/`) is architecturally complete but **not wired into the production runtime**. This RFC connects all four subsystems to live execution paths, activating the Dynamic Squad system, Context Bus messaging backbone, Phase Gates, and KPI tracking.

## Current State

| Module | Built | Wired | Notes |
|--------|-------|-------|-------|
| `phase3/bus/bus_daemon.py` | ✅ | ❌ | Only referenced by `ui-1/api`, no production consumers |
| `phase3/squads/orchestrator.py` | ✅ | ❌ | CCI scores computed but never drive routing |
| `phase3/gate/*.py` | ✅ | ❌ | 5 fail-closed gates, never called |
| `phase3/kpi/` | ✅ | ❌ | Dashboard built, no data inputs |

## Scope

| ID | Task | Priority |
|----|------|----------|
| 5-A | Context Bus wiring — phase3/bus as unified message backbone | P1 |
| 5-B | Dynamic Squads activation — CCI scoring drives multi-agent routing | P1 |
| 5-C | Phase-Gate/KPI runtime — G0-G4 gates integrated into task execution | P2 |
| 5-D | Neural Link integration — injector.py wired into ask() context pipeline | P2 |

## Implementation Checklist

- [ ] 5-A: All system event publishers route through `phase3/bus`
- [ ] 5-A: Rate limiting and dead-lock detection on bus
- [ ] 5-B: `brain task` uses CCI scoring to select squad composition
- [ ] 5-B: CCI routing decisions logged and auditable
- [ ] 5-C: Phase gates called at task entry/exit points
- [ ] 5-C: KPI dashboard receives live data from task execution
- [ ] 5-D: `ask()` pipeline calls `neural_link/injector.py` for context enrichment

## Success Criteria

```
brain bus doctor          # no isolated routes
brain squad status        # shows CCI-driven composition
brain gate status         # shows G0-G4 health
brain kpi dashboard       # shows live metrics with data
```

## Risk: Event Storm

When wiring the bus, all N publishers × M subscribers create N×M potential message paths. Add rate limiting (max 100 events/second) and cycle-detection before enabling in production.

## Dependencies

- **Prerequisite**: RFC-014 §2.5-D (EventBus migration) — bus consumers need migration shim
- **Prerequisite**: RFC-015 (Governance) — gate enforcement needs Governor
## Meta-Mechanism

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
