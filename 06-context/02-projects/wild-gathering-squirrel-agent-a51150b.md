---
Type: Documentation
Status: DRAFT
Version: 1.0
Created: 2026-02-20
Layer: L3
Owner: TBD
Authority: 06-context/INDEX.md
---


# P0-4 Governor Fallback Stub Fix Plan

## Problem Analysis
The Governor's fallback stub (`_StubHealthManager`) unconditionally returns `{"status": "ok", "load": 0.5, "fallback": True}`, providing no real security. This is in `08-infrastructure/02-systems/governance/in_situ_governor.py` lines 29-54.

## Root Cause
- `_StubHealthManager.evaluate_system_health()` returns hardcoded "ok" without checking actual system health
- `SystemHealthManager` class lacks the `evaluate_system_health()` method

## Files to Modify
1. `/Volumes/Model/Workspace/SharedBrain/08-infrastructure/02-systems/governance/health_manager.py`
   - Add `evaluate_system_health()` method with real health checks

2. `/Volumes/Model/Workspace/SharedBrain/08-infrastructure/02-systems/governance/in_situ_governor.py`
   - Update `_StubHealthManager` to make real health checks when used as fallback

## Implementation Details

### 1. Add `evaluate_system_health()` to SystemHealthManager
Real health checks should:
- Check event_log.db size and event count
- Check pending event ratio
- Check memory usage
- Return appropriate status based on load thresholds

### 2. Improve Stub Fallback
When the real SystemHealthManager cannot be loaded, the stub should:
- Actually check the database size and event counts
- Return real load estimates instead of hardcoded 0.5

### 3. Integration with Runtime Intercept
The `pre_action_intercept()` method in `InSituGovernor` already uses:
- `_estimate_context_load()` for Rule-R checks
- `interrupt_manager.check_for_preemption()` for Rule-I checks

The fix ensures these checks use real data instead of stubs.

## Acceptance Criteria
- [ ] `SystemHealthManager.evaluate_system_health()` returns real health status
- [ ] Stub fallback performs actual health checks
- [ ] Runtime intercept correctly blocks unauthorized operations when load is high
- [ ] No hardcoded "ok" responses in production code path
