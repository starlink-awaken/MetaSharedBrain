---
Type: Knowledge
Status: ARCHIVED
Version: '1.0'
Owner: '@Prime'
Authority: 09-output/INDEX.md
Layer: L4
Created: '2026-02-27'
---
# Legacy DB Archive (RFC-014)

Archived on 2026-02-27 as part of RFC-014 DB deduplication.

## Files

| File | Original Path | Reason |
|------|--------------|--------|
| neural-bus.db | 07-memory/04-sqlite/neural-bus.db | Duplicate of neural_bus.db (underscore); no code references |
| system-state.db | 07-memory/04-sqlite/system-state.db | Duplicate of system_state.db (underscore); no code references |
| hive_memory_02state.db | 07-memory/02-state/hive_memory.db | Older version (3 tables vs 8 tables in canonical); no code references |

## Canonical Replacements

- `neural_bus.db` → `07-memory/04-sqlite/neural_bus.db`
- `system_state.db` → `07-memory/04-sqlite/system_state.db`
- `hive_memory.db` → `07-memory/04-sqlite/hive_memory.db`
