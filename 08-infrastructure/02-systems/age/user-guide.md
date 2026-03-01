---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-AGE'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L4
---

# AGE User Guide

## 📚 Table of Contents
1. [Introduction](#introduction)
2. [Quick Start](#quick-start)
3. [Core Concepts](#core-concepts)
4. [Using AGE](#using-age)
5. [Dashboard](#dashboard)
6. [MAPE-K Loop](#mape-k-loop)
7. [Adaptive Learning](#adaptive-learning)
8. [Troubleshooting](#troubleshooting)

## Introduction

AGE (Autonomous Governance Engine) is a self-adaptive governance framework that automatically optimizes policies based on execution results.

**Key Features:**
- 🔄 MAPE-K Loop for autonomous optimization
- 🧠 Adaptive learning from execution patterns
- 📊 Real-time monitoring dashboard
- 🎯 Policy-driven governance
- 🔌 Pluggable capability system

## Quick Start

### Installation

```bash
# Install dependencies
pip install pyyaml rich

# Deploy AGE
python 08-infrastructure/02-systems/age/deploy.py deploy
```

### Basic Usage

```python
from age.age_engine import AGEEngine
from age.policy_engine import PolicyEngine

# Initialize
policy_engine = PolicyEngine()
policy_engine.load_policies('04-governance/04-policies/age-policies.yaml')

age = AGEEngine(policy_engine)
age.start()

# Trigger policy manually
age.trigger_policy('terminology-l1-scan')

# Stop
age.stop()
```

## Core Concepts

### Policies

Policies define governance rules with triggers, constraints, and actions.

```yaml
- name: terminology-l1-scan
  layer: L2
  capability: terminology_checker
  triggers:
    - type: pulse
      level: 1
  constraints:
    max_duration: 300s
    priority: medium
```

### Capabilities

Capabilities are pluggable components that execute governance tasks.

```python
from age.capability import Capability

class MyCapability(Capability):
    def execute(self, context):
        # Your logic here
        return ExecutionResult(success=True)
```

### MAPE-K Loop

The Monitor-Analyze-Plan-Execute-Knowledge loop enables autonomous optimization:

1. **Monitor**: Collect execution metrics
2. **Analyze**: Detect patterns
3. **Plan**: Generate optimization strategies
4. **Execute**: Apply strategies
5. **Knowledge**: Store learnings

## Using AGE

### Running Policies

**Manual Trigger:**
```python
age.trigger_policy('policy-name')
```

**Pulse Trigger:**
Policies with pulse triggers run automatically at specified intervals.

**Event Trigger:**
Policies with event triggers run when matching events occur.

### Viewing Metrics

```python
from age.feedback_analyzer import MetricsCollector

collector = MetricsCollector()
metrics = collector.get_metrics('policy-name', hours=24)

print(f"Executions: {metrics['execution_count']}")
print(f"Success Rate: {metrics['success_rate']:.1%}")
print(f"Violations: {metrics['violation_count']}")
```

## Dashboard

### CLI Dashboard

```bash
# Show main dashboard
python 08-infrastructure/02-systems/age/dashboard_cli.py

# Show policy details
python 08-infrastructure/02-systems/age/dashboard_cli.py policy terminology-l1-scan
```

**Dashboard Features:**
- System summary (24h)
- Policy statistics
- Recent executions
- Success rates
- Violation counts

## MAPE-K Loop

### Running MAPE-K Cycle

```python
from age.feedback_analyzer import FeedbackAnalyzer

analyzer = FeedbackAnalyzer()

# Run full cycle
result = analyzer.run_cycle(
    policy_name='terminology-l1-scan',
    hours=24,
    dry_run=False  # Set True to simulate
)

print(f"Strategies generated: {len(result['strategies'])}")
print(f"Strategies applied: {sum(1 for r in result['results'] if r['success'])}")
```

### Understanding Strategies

AGE generates optimization strategies based on patterns:

**Reduce Frequency:**
- When: Low violation rate + high execution frequency
- Effect: Reduces resource usage

**Increase Frequency:**
- When: High violation rate
- Effect: Catches violations earlier

**Reduce Depth:**
- When: High duration + low violations
- Effect: Faster execution

**Increase Depth:**
- When: Fast execution + high violations
- Effect: More thorough scanning

## Adaptive Learning

### Learning from Metrics

```python
from age.adaptive_learning import AdaptiveLearningSystem

learning = AdaptiveLearningSystem()

# Get recommendations
recommendations = learning.learn_from_metrics(
    'policy-name',
    metrics,
    current_config={'scan_interval': 3600, 'scan_depth': 'medium'}
)

# Apply learning
for opt in recommendations['optimizations']:
    learning.apply_learning('policy-name', opt)
```

### Learning Types

1. **Frequency Tuning**: Adjusts scan intervals
2. **Depth Optimization**: Changes scan depth
3. **Threshold Adjustment**: Tunes alert thresholds
4. **Resource Optimization**: Adjusts CPU/memory limits

### Viewing Learning History

```python
summary = learning.get_learning_summary('policy-name', days=7)

print(f"Total learnings: {summary['total_learnings']}")
print(f"By type: {summary['by_type']}")
```

## Troubleshooting

### Common Issues

**Issue: Policies not loading**
```bash
# Check policy file syntax
python -c "import yaml; yaml.safe_load(open('04-governance/04-policies/age-policies.yaml'))"
```

**Issue: High resource usage**
```python
# Check resource limits in policies
# Adjust constraints.resource_limits.cpu_percent
# Adjust constraints.resource_limits.memory_mb
```

**Issue: MAPE-K not optimizing**
```python
# Check if enabled
analyzer.enabled = True

# Check if enough data
metrics = collector.get_metrics('policy-name', hours=24)
print(f"Executions: {metrics['execution_count']}")  # Need 10+ for patterns
```

### Logs

```bash
# View AGE logs
tail -f 07-memory/06-feedback/age-logs/age.log

# View metrics database
sqlite3 07-memory/05-state/age_metrics.db "SELECT * FROM execution_metrics LIMIT 10"
```

### Getting Help

1. Check logs for error messages
2. Run deployment check: `python deploy.py check`
3. Run tests: `pytest 08-infrastructure/02-systems/age/tests/ -v`
4. Review policy configuration
5. Check capability health: `capability_manager.health_check()`

## Best Practices

1. **Start with dry_run=True** when testing MAPE-K
2. **Monitor metrics regularly** using dashboard
3. **Review learning recommendations** before applying
4. **Set appropriate resource limits** in policies
5. **Use layered governance** (L0 for critical, L2 for governance, L4 for optimization)
6. **Test policies** before production deployment
7. **Keep policies simple** and focused
8. **Document policy decisions** in policy descriptions

## Advanced Topics

### Custom Capabilities

See `08-infrastructure/02-systems/age/capabilities/` for examples.

### Policy Composition

Combine multiple policies for complex governance scenarios.

### Integration with Pulse Engine

AGE integrates with Pulse Engine for time-based triggers.

### Metrics Export

Export metrics to external monitoring systems (Prometheus, Grafana).

---

**Version**: 3.0.0 (Phase 3 Complete)  
**Last Updated**: 2026-02-28  
**Status**: Production Ready
