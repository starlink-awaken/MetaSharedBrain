---
Type: Knowledge
Status: DRAFT
Version: '0.1'
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L4
---
# AGE Migration Guide

## 📖 Overview

This guide explains how to migrate existing capabilities (Pulse Subscribers, Hooks, CLI commands) to the AGE framework.

**Target Audience**: Developers migrating existing functionality to AGE

---

## 🎯 Migration Benefits

1. **Unified Management**: All governance in one place
2. **Better Scheduling**: Priority-based, conflict-aware
3. **Resource Control**: CPU, memory, concurrency limits
4. **Observability**: Centralized monitoring and logging
5. **Adaptivity**: MAPE-K loop for self-optimization

---

## 📋 Migration Checklist

### Phase 1: Preparation
- [ ] Identify capability to migrate
- [ ] Document current behavior
- [ ] Identify dependencies
- [ ] Plan testing strategy

### Phase 2: Implementation
- [ ] Create AGE capability class
- [ ] Implement execute() method
- [ ] Add validation and metadata
- [ ] Create policy configuration

### Phase 3: Testing
- [ ] Unit tests for capability
- [ ] Integration tests
- [ ] Parallel running validation
- [ ] Performance comparison

### Phase 4: Deployment
- [ ] Deploy to staging
- [ ] Monitor for issues
- [ ] Gradual rollout
- [ ] Deprecate old implementation

---

## 🔄 Migration Patterns

### Pattern 1: Pulse Subscriber → AGE Capability

**Example**: TerminologyPulseSubscriber → TerminologyCapability

#### Old Implementation (Pulse Subscriber)

```python
class TerminologyPulseSubscriber:
    def __init__(self, event_bus, root_dir, scan_interval=3):
        self.bus = event_bus
        self.root_dir = root_dir
        self.scan_interval = scan_interval
        self.bus.subscribe("terminology_pulse", self.on_pulse)
    
    def on_pulse(self, event):
        if event.intent != "system_pulse":
            return
        # Scan logic here
        violations = self._run_check()
        if violations:
            self._emit_violation_event(violations)
```

#### New Implementation (AGE Capability)

```python
from age.capability import Capability
from age.models import ExecutionContext, ExecutionResult, CapabilityMetadata

class TerminologyCapability(Capability):
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
    
    def execute(self, context: ExecutionContext) -> ExecutionResult:
        # Get parameters from context
        level = context.parameters.get('level', 1)
        
        # Run check
        violations = self._run_check(level)
        
        # Return result
        return ExecutionResult(
            success=len(violations) == 0,
            data={'violations': violations},
            metrics={'violation_count': len(violations)}
        )
    
    def validate(self, config: dict) -> bool:
        return 'root_dir' in config
    
    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(
            name='terminology_checker',
            version='2.0.0',
            description='Terminology consistency checking'
        )
```

#### Policy Configuration

```yaml
- name: terminology-consistency-l1
  description: "Quick terminology check"
  layer: L4
  capability: terminology_checker
  
  triggers:
    - type: pulse
      interval: 3
      levels: [1]
    - type: event
      pattern: "file.edited:*.md"
  
  constraints:
    max_duration: 300
    priority: medium
    conflict_resolution: skip
    resource_limits:
      cpu_percent: 5
      memory_mb: 100
```

#### Key Changes

1. **Trigger Handling**: Moved from event subscription to policy triggers
2. **Execution**: Moved from on_pulse() to execute()
3. **Configuration**: Moved from constructor args to policy YAML
4. **Result Reporting**: Standardized ExecutionResult format
5. **Metadata**: Added structured metadata

---

### Pattern 2: Hook → AGE Capability

**Example**: Pre-commit hook → AGE capability

#### Old Implementation (Hook)

```python
# .git/hooks/pre-commit
#!/usr/bin/env python3
import sys
from pathlib import Path

def check_files():
    # Check staged files
    violations = []
    for file in get_staged_files():
        if not validate_file(file):
            violations.append(file)
    
    if violations:
        print(f"Violations found: {violations}")
        sys.exit(1)

if __name__ == "__main__":
    check_files()
```

#### New Implementation (AGE Capability)

```python
class PreCommitCheckCapability(Capability):
    def execute(self, context: ExecutionContext) -> ExecutionResult:
        # Get staged files from context
        files = context.parameters.get('files', [])
        
        # Validate files
        violations = []
        for file in files:
            if not self._validate_file(file):
                violations.append(file)
        
        return ExecutionResult(
            success=len(violations) == 0,
            data={'violations': violations},
            metrics={'files_checked': len(files)}
        )
```

#### Policy Configuration

```yaml
- name: pre-commit-check
  description: "Pre-commit validation"
  layer: L2
  capability: pre_commit_checker
  
  triggers:
    - type: event
      pattern: "git.pre-commit"
  
  constraints:
    max_duration: 30
    priority: critical
    conflict_resolution: override
```

---

### Pattern 3: CLI Command → AGE Capability

**Example**: `./brain terminology` → AGE capability

#### Old Implementation (CLI)

```python
# In sharedbrain_interface.py
def cmd_terminology(args):
    """Run terminology check"""
    checker = TerminologyChecker()
    violations = checker.check_all()
    print(f"Found {len(violations)} violations")
```

#### New Implementation (AGE)

```python
# Capability already exists (TerminologyCapability)
# Just add manual trigger to policy

# In CLI:
def cmd_terminology(args):
    """Run terminology check via AGE"""
    age = get_age_engine()
    execution_id = age.trigger_manual('terminology-consistency-l1')
    print(f"Scheduled: {execution_id}")
```

#### Policy Configuration

```yaml
- name: terminology-consistency-l1
  triggers:
    - type: manual
      command: "brain terminology"
```

---

## 🛠️ Step-by-Step Migration

### Step 1: Create Capability Class

```python
# 08-infrastructure/02-systems/age/capabilities/my_capability.py

from age.capability import Capability
from age.models import ExecutionContext, ExecutionResult, CapabilityMetadata

class MyCapability(Capability):
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        # Initialize your capability
    
    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """Main execution logic"""
        try:
            # Your logic here
            result_data = self._do_work(context)
            
            return ExecutionResult(
                success=True,
                data=result_data,
                metrics={'items_processed': len(result_data)}
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                error=str(e)
            )
    
    def validate(self, config: dict) -> bool:
        """Validate configuration"""
        return 'root_dir' in config
    
    def get_metadata(self) -> CapabilityMetadata:
        """Return metadata"""
        return CapabilityMetadata(
            name='my_capability',
            version='1.0.0',
            description='My capability description',
            dependencies=[],
            author='@YourName'
        )
    
    def health_check(self) -> bool:
        """Check if capability is healthy"""
        return True
```

### Step 2: Register Capability

```python
# Update 08-infrastructure/02-systems/age/capabilities/__init__.py

from .my_capability import MyCapability

__all__ = [..., "MyCapability"]
```

### Step 3: Create Policy Configuration

```yaml
# Add to 04-governance/04-policies/age-policies.yaml

- name: my-policy
  description: "My policy description"
  layer: L4  # or L0, L2
  capability: my_capability
  
  triggers:
    - type: pulse
      interval: 3
    # or
    - type: event
      pattern: "file.edited:*.py"
    # or
    - type: manual
      command: "brain my-command"
  
  constraints:
    max_duration: 300
    priority: medium
    conflict_resolution: skip
    resource_limits:
      cpu_percent: 5
      memory_mb: 100
      concurrent: 1
  
  actions:
    on_success:
      - log_message:
          message: "Policy executed successfully"
    on_failure:
      - log_message:
          message: "Policy failed"
  
  feedback:
    metrics:
      - execution_time
      - success_rate
```

### Step 4: Write Tests

```python
# 08-infrastructure/02-systems/age/tests/test_my_capability.py

import pytest
from age.capabilities.my_capability import MyCapability
from age.models import ExecutionContext, Policy, Trigger

def test_my_capability_execute():
    """Test capability execution"""
    cap = MyCapability(Path('/tmp'))
    
    context = ExecutionContext(
        policy=create_test_policy(),
        trigger=Trigger(type='manual'),
        timestamp=datetime.now(),
        parameters={'level': 1}
    )
    
    result = cap.execute(context)
    
    assert result.success
    assert 'data' in result.data
```

### Step 5: Integration Test

```python
# Test with AGE engine
def test_my_capability_integration():
    age = AGEEngine(root_dir)
    cap = MyCapability(root_dir)
    age.capability_manager.register(cap)
    age.start()
    
    execution_id = age.trigger_manual('my-policy')
    time.sleep(1)
    
    # Verify execution
    assert execution_id is not None
    
    age.stop()
```

### Step 6: Parallel Running

```python
# Run old and new implementations in parallel
# Compare results
old_result = old_implementation()
new_result = age.trigger_manual('my-policy')

assert old_result == new_result
```

### Step 7: Deprecate Old Implementation

```python
# Mark old implementation as deprecated
@deprecated("Use AGE my-policy instead")
def old_implementation():
    ...
```

---

## 📊 Migration Tracking

### Capability Migration Status

| Capability | Status | Old Location | New Location | Notes |
|------------|--------|--------------|--------------|-------|
| TerminologyChecker | ✅ Complete | hive/subscribers/terminology_pulse_subscriber.py | age/capabilities/terminology_capability.py | 3 policies (L1, L2, L3) |
| HealthChecker | ⏳ Pending | hive/subscribers/health_subscriber.py | - | - |
| EvolutionChecker | ⏳ Pending | hive/subscribers/evolution_subscriber.py | - | - |
| WelfareChecker | ⏳ Pending | hive/subscribers/welfare_subscriber.py | - | - |
| EconomyChecker | ⏳ Pending | hive/subscribers/economy_subscriber.py | - | - |

---

## ⚠️ Common Pitfalls

### 1. Blocking Operations

**Problem**: Long-running operations block the executor thread

**Solution**: Use async operations or break into smaller chunks

```python
# Bad
def execute(self, context):
    for i in range(10000):
        process_item(i)  # Blocks for long time

# Good
def execute(self, context):
    batch = context.parameters.get('batch', 100)
    start = context.parameters.get('start', 0)
    for i in range(start, start + batch):
        process_item(i)
```

### 2. State Management

**Problem**: Capability state not preserved between executions

**Solution**: Use memory system or context parameters

```python
# Bad
class MyCapability:
    def __init__(self):
        self.counter = 0  # Lost between executions

# Good
class MyCapability:
    def execute(self, context):
        counter = self.memory.get('counter', 0)
        counter += 1
        self.memory.set('counter', counter)
```

### 3. Error Handling

**Problem**: Unhandled exceptions crash the executor

**Solution**: Always catch and return ExecutionResult

```python
# Bad
def execute(self, context):
    result = risky_operation()  # May throw
    return ExecutionResult(success=True, data=result)

# Good
def execute(self, context):
    try:
        result = risky_operation()
        return ExecutionResult(success=True, data=result)
    except Exception as e:
        return ExecutionResult(success=False, error=str(e))
```

---

## 📚 Resources

- **AGE README**: `08-infrastructure/02-systems/age/README.md`
- **Capability Interface**: `08-infrastructure/02-systems/age/capability.py`
- **Example Capability**: `08-infrastructure/02-systems/age/capabilities/example_capability.py`
- **Terminology Migration**: `08-infrastructure/02-systems/age/capabilities/terminology_capability.py`
- **Policy Configuration**: `04-governance/04-policies/age-policies.yaml`
- **Tests**: `08-infrastructure/02-systems/age/tests/`

---

## 🤝 Getting Help

- **Questions**: Create issue in `.kiro/specs/age-autonomous-governance-engine/`
- **Code Review**: Request review from @Architect
- **Testing Help**: See test examples in `tests/` directory

---

_"Migrate one capability at a time, validate thoroughly."_

**Migration Guide v1.0 - 2026-02-28**
