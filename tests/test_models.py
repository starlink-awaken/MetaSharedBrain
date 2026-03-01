"""
Test AGE Data Models
"""

from datetime import timedelta

import pytest
from age.models import (
    ConflictResolution,
    Constraints,
    Layer,
    Policy,
    Priority,
    ResourceLimits,
    Trigger,
    TriggerType,
)


def test_trigger_creation():
    """Test trigger creation"""
    trigger = Trigger(type=TriggerType.PULSE, interval=3)
    assert trigger.type == TriggerType.PULSE
    assert trigger.interval == 3


def test_trigger_matching():
    """Test trigger matching"""
    trigger1 = Trigger(type=TriggerType.PULSE, interval=3)
    trigger2 = Trigger(type=TriggerType.PULSE, interval=3)
    trigger3 = Trigger(type=TriggerType.PULSE, interval=5)

    assert trigger1.matches(trigger2)
    assert not trigger1.matches(trigger3)


def test_policy_from_dict():
    """Test policy creation from dictionary"""
    policy_dict = {
        'name': 'test-policy',
        'description': 'Test policy',
        'layer': 'L4',
        'capability': 'test_capability',
        'triggers': [
            {'type': 'pulse', 'interval': 3}
        ],
        'constraints': {
            'max_duration': 300,
            'priority': 'medium',
            'conflict_resolution': 'skip',
            'resource_limits': {
                'cpu_percent': 5,
                'memory_mb': 100
            }
        }
    }

    policy = Policy.from_dict(policy_dict)

    assert policy.name == 'test-policy'
    assert policy.layer == Layer.L4
    assert policy.capability == 'test_capability'
    assert len(policy.triggers) == 1
    assert policy.constraints.priority == Priority.MEDIUM


def test_resource_limits():
    """Test resource limits"""
    limits = ResourceLimits(cpu_percent=10, memory_mb=200, concurrent=2)

    assert limits.cpu_percent == 10
    assert limits.memory_mb == 200
    assert limits.concurrent == 2


def test_constraints():
    """Test constraints"""
    constraints = Constraints(
        max_duration=timedelta(seconds=600),
        priority=Priority.HIGH,
        conflict_resolution=ConflictResolution.QUEUE
    )

    assert constraints.max_duration.total_seconds() == 600
    assert constraints.priority == Priority.HIGH
    assert constraints.conflict_resolution == ConflictResolution.QUEUE


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
