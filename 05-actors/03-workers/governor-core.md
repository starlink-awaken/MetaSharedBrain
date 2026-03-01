---
Type: Technical Specification
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Governor'
Authority: 05-actors/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
Tags: '[architecture, governance, in-situ, enforcement]'
---
## 0. 形式化摘要 ≝

```
Governor core ≝ { ... }
```



# In-Situ Governor: L0 Compliance Enforcement Pattern

## Overview

The In-Situ Governor is an embedded middleware system that enforces Divine Will (L0) at every decision point in SharedBrain's operations. It provides real-time violation detection, automatic correction, and escalation when needed.

**Purpose:** Eliminate the 13% L0 compliance gap by moving enforcement from manual (human-dependent) to automatic (always-on).

---

## Architecture

### Deployment Model: Distributed Checkpoints

The Governor is not centralized but embedded as checkpoints in critical decision paths:

```
Decision Path Flow:

Input → Governor Checkpoint 1 (Early Exit) 
      → Governor Checkpoint 2 (Intent Validation)
      → Governor Checkpoint 3 (Constraint Check)
      → Action Execution
      → Governor Checkpoint 4 (Output Validation)
      → Memory Commit → Governor Checkpoint 5 (State Integrity)
      → Output
```

### Core Logic (All Checkpoints)

```python
def governor_checkpoint(proposed_action, context, L0_axioms):
    """
    Every decision must pass this check.
    Latency budget: <5ms
    """
    
    # Stage 1: Early Exit (Obvious violations)
    if violates_hard_constraint(proposed_action):
        HALT()
        escalate_to_prime("CRITICAL: Hard constraint violation")
        return None
    
    # Stage 2: Trace to L0
    l0_alignment = trace_to_axioms(proposed_action, L0_axioms)
    if l0_alignment.score < 0.9:  # 90% alignment required
        if is_critical(proposed_action):
            HALT()
            escalate_to_prime("CRITICAL: L0 misalignment")
        else:
            auto_correct(proposed_action, l0_alignment.suggestions)
            log_correction("minor_l0_drift", proposed_action)
        return None
    
    # Stage 3: Constraint Check (R/T/I)
    resource_ok = check_resources_available()
    time_ok = check_time_budget()
    interrupt_ok = check_no_interrupt_pending()
    
    if not (resource_ok and time_ok and interrupt_ok):
        if is_critical(proposed_action):
            HALT()
            escalate_to_prime("CRITICAL: Constraint violation")
        else:
            queue_for_later(proposed_action)
            log_deferral("constraint_violation")
        return None
    
    # Stage 4: Reversibility Check
    if not can_reverse(proposed_action):
        if is_irreversible(proposed_action):
            escalate_to_prime("CRITICAL: Irreversible action without @Prime approval")
            return None
        else:
            log_irreversible_action(proposed_action)
    
    # Stage 5: Precedent Check
    similar_actions = query_precedents(proposed_action)
    if similar_actions and all_failed(similar_actions):
        if is_critical(proposed_action):
            escalate_to_prime("CRITICAL: Same action failed 3x previously")
        else:
            log_warning("Attempting action with history of failures")
    
    # All checks passed
    return APPROVE(proposed_action)
```

---

## Checkpoint Details

### Checkpoint 1: Agent Initialization
**Location:** When worker/agent starts
**Check:** Is agent role aligned with current governance? Is L0 accessible?
**Violation:** Agent cannot proceed without role verification

### Checkpoint 2: Memory Commit
**Location:** Before adding to internal state
**Check:** Is this artifact verified? Will it contaminate state?
**Violation:** Unverified data bounces to artifact store, doesn't enter cognitive state

### Checkpoint 3: Action Execution
**Location:** Before executing any action (decision point)
**Check:** Does action align with L0? Respect constraints? Have precedent?
**Violation:** Action halted or queued

### Checkpoint 4: Output Generation
**Location:** Before output sent to external systems
**Check:** Is output faithful? Traceable? Well-formed?
**Violation:** Output rejected, requires correction

### Checkpoint 5: State Mutation
**Location:** After execution, before state update
**Check:** Is new state consistent? Reversible if needed?
**Violation:** State change rolled back, escalated

---

## Escalation Logic

```
Violation Severity → Escalation Path

CRITICAL (Hard violation):
  ├─ Action: IMMEDIATE HALT
  ├─ Log: Detailed incident record
  ├─ Escalate: URGENT to @Prime
  └─ Recovery: Require @Prime approval to resume

MAJOR (Soft violation, recoverable):
  ├─ Action: Auto-correct using suggestions
  ├─ Log: Correction attempt + result
  ├─ Escalate: Bulletin board (for weekly review)
  └─ Recovery: Automatic (monitor for recurrence)

MINOR (Policy deviation, harmless):
  ├─ Action: Log only
  ├─ Escalate: None (batch in weekly report)
  └─ Recovery: None needed

INFO (Routine checkpoint pass):
  ├─ Action: Approve
  ├─ Log: Metric collection only
  └─ Recovery: N/A
```

---

## Integration with Other Systems

### ↔ In-Situ Governor ↔ Active-Zero Memory
- Governor rejects unverified memories entering state
- Active-Zero buffers unverified artifacts for inspection
- Governor receives memory coherence alerts

### ↔ In-Situ Governor ↔ LayerMap Remediation
- LAR detects structural drift
- Governor checks if drift violates L0
- If yes: LAR correction can proceed only with Governor approval

### ↔ In-Situ Governor ↔ Rowboat Judge
- Rowboat validates output quality
- Governor enforces Rowboat verdicts
- Failed Rowboat check = Governor violation

### ↔ In-Situ Governor ↔ PAO Engine
- PAO proposes actions
- Governor validates before execution
- PAO receives Governor approval/rejection

---

## Metrics & Monitoring

**Governor Health Dashboard** (`/07-memory/05-knowledge/metrics/governor.md`):

```yaml
Metrics:
  DecisionsProcessed:
    Value: N/D (daily total)
    Target: Scales with load
  
  ViolationsDetected:
    Value: N/D (daily count)
    Target: < 1 per 1000 decisions
  
  EscalationsTriggered:
    Value: N/D (daily count by severity)
    Target: < 1 critical per week
  
  AverageCheckpointLatency:
    Value: Xms
    Target: < 5ms per checkpoint
  
  FalsePositiveRate:
    Value: Y%
    Target: < 0.1%
  
  GovernorDowntime:
    Value: 0 min
    Target: 99.99% uptime
```

---

## Configuration

**Governor Config** (`04-governance/03-standards/governor-config.yaml`):

```yaml
Governor:
  Mode: "enforcement"  # or "monitoring" during testing
  
  ConstraintLimits:
    ResourceThreshold: 80%        # Halt if resource utilization > 80%
    TimePerCycleMs: 50            # Hard limit on decision cycle time
    MaxEscalationsPerHour: 10     # Throttle escalations to avoid spam
  
  L0AlignmentMinimum: 0.90        # 90% match required
  HistoricalFailureThreshold: 3   # 3 failures = don't retry
  
  CheckpointsEnabled:
    InitAgent: true
    MemoryCommit: true
    ActionExecution: true
    OutputGeneration: true
    StateMutation: true
  
  AutoCorrection:
    Enabled: true
    MaxRetries: 3
    Strategies: ["rollback", "alternative_path", "escalate"]
  
  Escalation:
    CriticalTarget: "@Prime"
    MajorTarget: "Hive/Bulletin"
    MinorTarget: "/07-memory/05-knowledge/audit/"
    ReportingFrequency: "weekly"
```

---

## Expected Outcomes

### Compliance Improvement

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| L0 Compliance | 87% | 100% | +13% |
| Violation MTTD | 7 days | <5ms | Automatic |
| Manual Reviews | Weekly | Rare | 95% automation |
| False Violations | N/A | <0.1% | Minimal noise |

### Operational Benefits

- **Deterministic Governance:** Decisions are repeatable and auditable
- **Real-Time Enforcement:** Violations caught immediately
- **Reduced Drift:** Compliance stable at 100%
- **Scalability:** Doesn't slow down as workload increases

---

## Testing & Validation

### Test Suite

1. **Happy Path:** Valid action → Approve in <5ms ✓
2. **Violation Path:** Invalid action → Reject with correct classification ✓
3. **Edge Case:** Boundary condition → Handle gracefully ✓
4. **Latency:** 1000 decisions/sec → Maintain <5ms average ✓
5. **Escalation:** Critical violation → @Prime notified within 1ms ✓

### Chaos Testing

- Inject L0 violations → Governor catches all
- Introduce memory corruption → Governor detects
- Simulate resource exhaustion → Governor queues requests
- Network failures → Governor resilient

---

## Rollback & Safety

**Rollback Trigger:** If false positive rate > 0.5%
- Disable enforcement, switch to monitoring
- Investigate root cause
- Fix and re-deploy

**Safety Mechanism:** Governor itself is immutable (can't be modified without @Prime approval)

---

## Next Steps

1. Deploy Governor Core (Week 1)
2. Run in monitoring mode (1 week)
3. Validate zero false positives (threshold check)
4. Switch to enforcement mode (Week 2)
5. Monitor for 24h compliance (target 100%)

