---
Type: Knowledge
Status: DRAFT
Version: 0.1.0
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: 2026-02-28
Layer: L4
---

# 🤖 AGE (Autonomous Governance Engine)

**Version**: 0.1.0 (Phase 1 - Foundation)  
**Status**: In Development  
**RFC**: RFC-036  
**Layer**: L0 (Heaven Layer)

## 📖 Overview

AGE is SharedBrain's unified policy-driven governance framework that transforms the system from a collection of automated tools into a truly autonomous self-governing system.

**Core Philosophy**: From automation to autonomy, from tools to intelligence, from control to coordination.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│              AGE Engine                      │
│  ┌──────────────────────────────────────┐  │
│  │  Policy Engine                        │  │
│  │  - Load & validate policies           │  │
│  │  - Policy matching & indexing         │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  Scheduler                            │  │
│  │  - Priority queue                     │  │
│  │  - Conflict resolution                │  │
│  │  - Resource tracking                  │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  Capability Manager                   │  │
│  │  - Register/discover capabilities     │  │
│  │  - Health checks                      │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  Execution Engine                     │  │
│  │  - Sandboxed execution                │  │
│  │  - Timeout & resource control         │  │
│  └──────────────────────────────────────┘  │
└─────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Installation

```python
from pathlib import Path
from age import AGEEngine

# Initialize AGE
root_dir = Path("/path/to/sharedbrain")
age = AGEEngine(root_dir, event_bus=None)

# Start AGE
age.start()

# Manually trigger a policy
age.trigger_manual("example-policy")

# Get status
status = age.get_status()
print(status)

# Stop AGE
age.stop()
```

### Creating a Capability

```python
from age.capability import Capability
from age.models import ExecutionContext, ExecutionResult, CapabilityMetadata

class MyCapability(Capability):
    def execute(self, context: ExecutionContext) -> ExecutionResult:
        # Your logic here
        return ExecutionResult(success=True, data={})
    
    def validate(self, config: dict) -> bool:
        return True
    
    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(
            name='my_capability',
            version='1.0.0',
            description='My custom capability'
        )

# Register capability
age.capability_manager.register(MyCapability())
```

### Defining a Policy

Edit `04-governance/04-policies/age-policies.yaml`:

```yaml
- name: my-policy
  description: "My custom policy"
  layer: L4
  capability: my_capability
  
  triggers:
    - type: pulse
      interval: 3
    - type: manual
      command: "age my-policy"
  
  constraints:
    max_duration: 300
    priority: medium
    conflict_resolution: skip
    resource_limits:
      cpu_percent: 5
      memory_mb: 100
  
  actions:
    on_success:
      - log_message:
          message: "Policy executed"
  
  feedback:
    metrics:
      - execution_time
```

## 📦 Components

### Policy Engine
- Loads policies from YAML configuration
- Indexes policies for fast matching
- Validates policy structure
- Matches policies to triggers

### Scheduler
- Priority-based execution queue
- Conflict detection and resolution
- Resource tracking (CPU, memory, concurrency)
- Async execution management

### Capability Manager
- Register/unregister capabilities
- Dependency checking
- Health monitoring
- Capability discovery

### Execution Engine
- Sandboxed capability execution
- Timeout enforcement
- Error handling and retry
- Execution logging

## 🎯 Trigger Types

### Pulse Trigger
Time-based triggers from Pulse Engine:
```yaml
triggers:
  - type: pulse
    interval: 3  # Ring 3
    levels: [1, 2, 3]  # L1: 15min, L2: 1h, L3: 3h
```

### Event Trigger
Event-based triggers from EventBus:
```yaml
triggers:
  - type: event
    pattern: "file.edited:*.md"
```

### Manual Trigger
Manual command-line triggers:
```yaml
triggers:
  - type: manual
    command: "brain my-command"
```

## 🔒 Layered Governance

### L0 (Heaven Layer)
- **Enforcement**: Mandatory, synchronous, blocking
- **Examples**: ILS security checks, core integrity
- **Failure**: Block operation, no bypass

### L2 (Governance Layer)
- **Enforcement**: Mandatory, asynchronous, exemptable
- **Examples**: Documentation standards, terminology
- **Failure**: Warn + report, temporary exemption allowed

### L4 (Infrastructure Layer)
- **Enforcement**: Advisory, background, non-blocking
- **Examples**: Performance optimization, refactoring
- **Failure**: Log + suggest, no enforcement

## 📊 Status & Monitoring

```python
# Get AGE status
status = age.get_status()
# {
#   'running': True,
#   'policies_loaded': 5,
#   'capabilities_registered': 3,
#   'scheduler': {
#     'queue_size': 2,
#     'running_count': 1,
#     'resource_usage': {...}
#   },
#   'capability_health': {...}
# }
```

## 🧪 Testing

```bash
# Run unit tests
pytest 08-infrastructure/02-systems/age/tests/

# Run integration tests
pytest 08-infrastructure/02-systems/age/tests/integration/

# Run with coverage
pytest --cov=age --cov-report=html
```

## 📚 Documentation

- **Spec**: `.kiro/specs/age-autonomous-governance-engine/`
- **RFC**: `04-governance/01-rfcs/RFC-036-AGE-Autonomous-Governance-Engine.md`
- **Design**: `.kiro/specs/age-autonomous-governance-engine/design.md`
- **Tasks**: `.kiro/specs/age-autonomous-governance-engine/tasks.md`

## 🔄 Development Status

### Phase 0: Preparation ✅
- [x] Requirements document
- [x] Technical design
- [x] RFC-036 proposal
- [x] Multi-role review

### Phase 1: Foundation (In Progress)
- [x] Core data models
- [x] Policy Engine
- [x] Scheduler
- [x] Capability Manager
- [x] Execution Engine
- [x] AGE Engine orchestrator
- [ ] Unit tests
- [ ] Integration tests
- [ ] Documentation

### Phase 2: Migration (Pending)
- [ ] Migrate Pulse subscribers
- [ ] Migrate Hook system
- [ ] Parallel running validation

### Phase 3: Enhancement (Pending)
- [ ] MAPE-K Loop
- [ ] Adaptive learning
- [ ] Dashboard

### Phase 4: Production (Pending)
- [ ] Production deployment
- [ ] Performance tuning
- [ ] User training

## 🎯 Success Metrics

| Metric | Current | Target | Status |
|--------|---------|--------|--------|
| Policy Centralization | 0% | 100% | 🟡 In Progress |
| Governance Coverage | 62% | 90% | ⏳ Pending |
| CPU Usage | N/A | <5% | ⏳ Pending |
| Response Time | N/A | Minutes | ⏳ Pending |

## 🤝 Contributing

See `.kiro/specs/age-autonomous-governance-engine/` for detailed implementation tasks.

## 📞 Contact

**Project Lead**: @Prime  
**Technical Lead**: @Architect  
**Questions**: Create issue in spec directory

---

_"From automation to autonomy, from tools to intelligence."_

**AGE v0.1.0 - Phase 1 Foundation**
