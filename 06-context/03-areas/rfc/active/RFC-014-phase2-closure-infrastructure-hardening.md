---
Type: RFC
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
RFC-ID: RFC-014
Created: '2026-02-27'
Layer: L2
Authority: 04-governance/INDEX.md
Implements: RFC-013
---

# RFC-014: Phase 2 Closure & Infrastructure Hardening

## Summary

Closes the remaining open items from Phase 2 (RFC-013) and fixes four critical infrastructure
defects discovered during the deep architecture review (2026-02-27).

## Motivation

The deep architecture review revealed that Phase 2 was not fully closed:
- pyproject.toml had invalid `include` patterns (`08_infrastructure*`) that don't match hyphenated dirs
- Two pairs of duplicate SQLite DBs existed with potential data divergence
- `ask()` had a blocking `input()` call that prevents API deployment
- 338 `sys.path.insert()` hacks remained even after Phase 2 claimed to address this

Additionally, two deprecated cortex directories (`genesis-cortex/`, `hybrid-cortex/`) were still
present in the active codebase despite having `DEPRECATED.md` files.

## Changes

### 2.5-A: pyproject.toml + lib/bootstrap.py

**Problem**: `include = ["08_infrastructure*", "10_support*"]` never worked — Python package
discovery requires valid identifier names, and `08-infrastructure` (with hyphen) cannot be a
Python package name. The 338 `sys.path.insert()` calls persisted.

**Fix**:
- Fixed `pyproject.toml` to only include `lib*` (the actual valid Python package)
- Created `lib/bootstrap.py` — single centralized path setup, replaces 338 per-file hacks
- Updated `conftest.py` to use `lib.bootstrap` for all test runs
- Auto-bootstrap on import (`ensure_paths()` called at module level)

**Migration**: New code should add `import lib.bootstrap` at entry points instead of per-file
`sys.path.insert()` calls. Existing hacks continue working during migration window.

### 2.5-B: DB Deduplication

**Problem**: Two pairs of duplicate SQLite databases existed (hyphen vs underscore naming),
plus an older `07-memory/02-state/hive_memory.db` with fewer tables than the canonical copy.

**Resolution**:
- `neural-bus.db` → archived (0 code references; `neural_bus.db` is canonical)
- `system-state.db` → archived (0 code references; `system_state.db` is canonical)
- `07-memory/02-state/hive_memory.db` → archived (3 tables vs 8 in canonical `07-memory/04-sqlite/hive_memory.db`)
- Archive location: `09-output/02-archive/legacy-dbs-20260227/`

### 2.5-C: Fix ask() Blocking input()

**Problem**: Both `brain_analysis_mixin.py:149` and `sharedbrain-interface.py:523` called `input()`
without checking if a TTY is present. In API/batch/pipe contexts, this blocks the event loop.

**Fix**: Added `sys.stdin.isatty()` check before `input()`. Non-interactive contexts auto-deny
with `Code: ETHICS_OVERRIDE_NON_INTERACTIVE` — the safe default for high-risk actions.

The existing `except (EOFError, KeyboardInterrupt)` handlers are preserved for edge cases.

### 2.5-D: EventBus Deprecation Warning

**Problem**: `hive/event_bus.py` was marked deprecated but had no runtime warning. 6 active
callers would not know to migrate.

**Fix**: Added `warnings.warn(DeprecationWarning)` at module import. Migration guide and caller
list documented in the file. Full migration to `phase3/bus` is scheduled for RFC-017.

### 2.5-E: Archive Deprecated Cortex Directories

**Problem**: `genesis-cortex/` and `hybrid-cortex/` had `DEPRECATED.md` files but remained
in `08-infrastructure/02-systems/`, causing confusion about the canonical cortex location.

**Fix**:
- Moved both to `09-output/02-archive/deprecated-cortex-20260227/`
- Updated `ui-1/api/routers/cortex.py` to import from canonical `cortex.cortex.Cortex`
  instead of the archived `hybrid_cortex.HybridCortex`

## Files Changed

| File | Change |
|------|--------|
| `pyproject.toml` | Fixed include patterns, added package-data for lib |
| `lib/bootstrap.py` | New — centralized sys.path setup |
| `lib/__init__.py` | No change |
| `conftest.py` | Uses lib.bootstrap |
| `10-support/03-bridge/brain_analysis_mixin.py` | isatty() guard on input() |
| `10-support/03-bridge/sharedbrain-interface.py` | isatty() guard on input() |
| `08-infrastructure/02-systems/hive/event_bus.py` | DeprecationWarning on import |
| `08-infrastructure/02-systems/ui-1/api/routers/cortex.py` | Use canonical cortex |
| `07-memory/04-sqlite/neural-bus.db` | Removed (archived) |
| `07-memory/04-sqlite/system-state.db` | Removed (archived) |
| `08-infrastructure/02-systems/genesis-cortex/` | Moved to archive |
| `08-infrastructure/02-systems/hybrid-cortex/` | Moved to archive |

## Deferred to Later RFCs

| Item | RFC |
|------|-----|
| Full EventBus → phase3/bus migration for 6 callers | RFC-017 |
| Bridge Mixin test coverage (currently zero) | RFC-015 |
| Full sys.path hack elimination (338 → 0) | Gradual, RFC-015+ |

## Verification

```bash
# Test bootstrap works
python3 -c "import lib.bootstrap; from phase3.core.constants import CANONICAL_MESSAGE_TYPES; print('ok')"

# Test Ethics-Override non-interactive
echo "" | python3 -c "
import sys
sys.stdin = open('/dev/null')
import lib.bootstrap
"

# Test DB duplicates removed
ls 07-memory/04-sqlite/*.db  # should NOT include neural-bus.db or system-state.db
```

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
