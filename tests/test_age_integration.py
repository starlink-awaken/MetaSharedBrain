"""
Integration Tests for AGE
Tests end-to-end flows.
"""

import tempfile
import time
from pathlib import Path

import pytest
import yaml
from age.age_engine import AGEEngine
from age.capability import Capability
from age.models import CapabilityMetadata, ExecutionContext, ExecutionResult


class TestCapability(Capability):
    """Test capability that tracks executions"""

    def __init__(self):
        self.executions = []

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        self.executions.append({
            'policy': context.policy.name,
            'trigger': context.trigger.type.value
        })
        return ExecutionResult(
            success=True,
            data={'executed': True},
            metrics={'count': len(self.executions)}
        )

    def validate(self, config: dict) -> bool:
        return True

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(
            name='test_capability',
            version='1.0.0',
            description='Test capability'
        )


@pytest.fixture
def temp_root_dir():
    """Create temporary root directory with policy config"""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)

        # Create governance directory
        gov_dir = root / "04-governance" / "04-policies"
        gov_dir.mkdir(parents=True)

        # Create policy config
        policy_config = {
            'version': '1.0',
            'policies': [
                {
                    'name': 'test-policy',
                    'description': 'Test policy',
                    'layer': 'L4',
                    'capability': 'test_capability',
                    'triggers': [
                        {'type': 'manual', 'command': 'test'}
                    ],
                    'constraints': {
                        'max_duration': 60,
                        'priority': 'medium',
                        'conflict_resolution': 'skip',
                        'resource_limits': {
                            'cpu_percent': 1,
                            'memory_mb': 50
                        }
                    }
                }
            ]
        }

        with open(gov_dir / "age-policies.yaml", 'w') as f:
            yaml.dump(policy_config, f)

        yield root


def test_age_engine_initialization(temp_root_dir):
    """Test AGE engine initialization"""
    age = AGEEngine(temp_root_dir)

    assert age.root_dir == temp_root_dir
    assert age.policy_engine is not None
    assert age.scheduler is not None
    assert age.capability_manager is not None
    assert age.execution_engine is not None


def test_age_engine_start_stop(temp_root_dir):
    """Test AGE engine start and stop"""
    age = AGEEngine(temp_root_dir)

    age.start()
    assert age._running

    age.stop()
    assert not age._running


def test_age_engine_manual_trigger(temp_root_dir):
    """Test manual policy trigger"""
    age = AGEEngine(temp_root_dir)

    # Register test capability
    test_cap = TestCapability()
    age.capability_manager.register(test_cap)

    # Start AGE
    age.start()

    # Trigger policy
    execution_id = age.trigger_manual('test-policy')
    assert execution_id is not None

    # Wait for execution
    time.sleep(1)

    # Check execution happened
    assert len(test_cap.executions) == 1
    assert test_cap.executions[0]['policy'] == 'test-policy'

    # Stop AGE
    age.stop()


def test_age_engine_status(temp_root_dir):
    """Test AGE engine status"""
    age = AGEEngine(temp_root_dir)

    # Register capability
    test_cap = TestCapability()
    age.capability_manager.register(test_cap)

    # Start AGE
    age.start()

    # Get status
    status = age.get_status()

    assert status['running']
    assert status['policies_loaded'] == 1
    assert status['capabilities_registered'] == 1
    assert 'scheduler' in status
    assert 'capability_health' in status

    # Stop AGE
    age.stop()


def test_age_engine_pulse_trigger(temp_root_dir):
    """Test pulse-based trigger"""
    # Create policy with pulse trigger
    gov_dir = temp_root_dir / "04-governance" / "04-policies"
    policy_config = {
        'version': '1.0',
        'policies': [
            {
                'name': 'pulse-policy',
                'description': 'Pulse policy',
                'layer': 'L4',
                'capability': 'test_capability',
                'triggers': [
                    {'type': 'pulse', 'interval': 3}
                ],
                'constraints': {
                    'max_duration': 60,
                    'priority': 'medium',
                    'conflict_resolution': 'skip',
                    'resource_limits': {
                        'cpu_percent': 1,
                        'memory_mb': 50
                    }
                }
            }
        ]
    }

    with open(gov_dir / "age-policies.yaml", 'w') as f:
        yaml.dump(policy_config, f)

    age = AGEEngine(temp_root_dir)

    # Register capability
    test_cap = TestCapability()
    age.capability_manager.register(test_cap)

    # Start AGE
    age.start()

    # Trigger pulse
    count = age.trigger_pulse(3)
    assert count == 1

    # Wait for execution
    time.sleep(1)

    # Check execution
    assert len(test_cap.executions) == 1

    # Stop AGE
    age.stop()


def test_age_engine_event_trigger(temp_root_dir):
    """Test event-based trigger"""
    # Create policy with event trigger
    gov_dir = temp_root_dir / "04-governance" / "04-policies"
    policy_config = {
        'version': '1.0',
        'policies': [
            {
                'name': 'event-policy',
                'description': 'Event policy',
                'layer': 'L4',
                'capability': 'test_capability',
                'triggers': [
                    {'type': 'event', 'pattern': 'file.edited:*.md'}
                ],
                'constraints': {
                    'max_duration': 60,
                    'priority': 'medium',
                    'conflict_resolution': 'skip',
                    'resource_limits': {
                        'cpu_percent': 1,
                        'memory_mb': 50
                    }
                }
            }
        ]
    }

    with open(gov_dir / "age-policies.yaml", 'w') as f:
        yaml.dump(policy_config, f)

    age = AGEEngine(temp_root_dir)

    # Register capability
    test_cap = TestCapability()
    age.capability_manager.register(test_cap)

    # Start AGE
    age.start()

    # Trigger event
    count = age.trigger_event('file.edited:test.md')
    assert count == 1

    # Wait for execution
    time.sleep(1)

    # Check execution
    assert len(test_cap.executions) == 1

    # Stop AGE
    age.stop()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
