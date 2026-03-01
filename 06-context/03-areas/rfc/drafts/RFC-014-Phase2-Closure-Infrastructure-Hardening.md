---
Type: Protocol
Status: DRAFT
Version: '0.1'
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L2
---

# RFC-014: Phase 2 Closure & Infrastructure Hardening

## Status

**DRAFT** — Pending @Prime review and approval

## Summary

This RFC formally closes Phase 2 of SharedBrain development by addressing six critical technical debts that prevent Phase 3 infrastructure from being reliable. The items span packaging, database integrity, API correctness, and module lifecycle management.

## Motivation

Phase 2 left a series of structural issues that compound as Phase 3 builds on top:

1. **338 `sys.path.insert` calls** — brittle import scaffolding that breaks in installed environments
2. **Database pairs with duplicate names** — `hive_memory.db` and `neural_bus.db` each have hyphenated and underscored variants that may have diverged
3. **Blocking `input()` in `brain_analysis_mixin.py`** — destroys async and API deployment modes
4. **EventBus migration** — deprecated `hive.event_bus` callers need routing to `phase3/bus/`
5. **Cortex lifecycle** — `genesis-cortex/` and `hybrid-cortex/` are superseded but still present, causing confusion
6. **Bridge mixin test gap** — zero test coverage on `brain_*_mixin.py` modules

## Scope

| ID | Task | Priority | Risk |
|----|------|----------|------|
| 2.5-A | pyproject.toml editable install — eliminate `sys.path.insert` | P0 | Low |
| 2.5-B | DB de-dup — schema diff + content compare + merge | P0 | High |
| 2.5-C | Fix `ask()` blocking — replace `input()` with event-bus human-intervention request | P0 | Low |
| 2.5-D | EventBus migration shim | P1 | Medium |
| 2.5-E | Archive superseded cortex modules | P1 | Low |
| 2.5-F | Bridge mixin baseline tests | P1 | Low |

## Out of Scope

- Phase 3 feature wiring (covered by RFC-017)
- Governor implementation (covered by RFC-015)
- Neural Pulsar daemon (covered by RFC-016)

## Success Criteria

```
python -c "import brain"                   # no sys.path errors
brain ask "test"                           # returns without blocking
07-memory/04-sqlite/ has no duplicate pairs
hive.event_bus imports emit DeprecationWarning
genesis-cortex/ archived under 09-output/
```

## Implementation Checklist

- [ ] 2.5-A: pyproject.toml editable install
- [ ] 2.5-B: DB de-dup (requires @Prime sign-off on source-of-truth selection)
- [ ] 2.5-C: Fix ask() blocking
- [ ] 2.5-D: EventBus migration shim (partial: compat layer created)
- [ ] 2.5-E: Archive cortex modules
- [ ] 2.5-F: Bridge mixin tests

## Decision Required from @Prime

- DB de-dup **source-of-truth**: for each duplicate pair, which file should be the canonical source?
  - `hive_memory.db` vs `hive-memory.db`
  - `neural_bus.db` vs `neural-bus.db`

## Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| DB merge loses data | Medium | Critical | Schema diff + row count compare + backup before merge |
| ask() event-bus change breaks existing callers | Low | Medium | Keep blocking mode as fallback for TTY-detected contexts |

## References

- Architecture doc: `08-infrastructure/02-systems/`
- Phase 2 completion summary: `AGE_PHASE2_COMPLETE.md`
- Phase 3 blueprint: `03-vision/02-strategy/phase3-symbiosis-blueprint.md`
## Meta-Mechanism

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
