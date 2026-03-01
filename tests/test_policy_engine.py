"""
Test Policy Engine
"""

import tempfile
from pathlib import Path

import pytest
import yaml
from age.models import Layer, Policy, Trigger, TriggerType
from age.policy_engine import PolicyEngine, PolicyIndex, PolicyValidator


@pytest.fixture
def temp_policy_file():
    """Create temporary policy file"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        policy_config = {
            'version': '1.0',
            'policies': [
                {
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
            ]
        }
        yaml.dump(policy_config, f)
        temp_path = Path(f.name)

    yield temp_path

    # Cleanup
    temp_path.unlink()


def test_policy_index_add():
    """Test adding policy to index"""
    index = PolicyIndex()

    policy = Policy(
        name='test',
        description='Test',
        layer=Layer.L4,
        capability='test',
        triggers=[Trigger(type=TriggerType.PULSE, interval=3)],
        constraints=None,
        actions=None
    )

    index.add(policy)

    assert 3 in index.pulse_index
    assert policy in index.pulse_index[3]


def test_policy_index_query():
    """Test querying policy index"""
    index = PolicyIndex()

    policy = Policy(
        name='test',
        description='Test',
        layer=Layer.L4,
        capability='test',
        triggers=[Trigger(type=TriggerType.PULSE, interval=3)],
        constraints=None,
        actions=None
    )

    index.add(policy)

    trigger = Trigger(type=TriggerType.PULSE, interval=3)
    results = index.query(trigger)

    assert len(results) == 1
    assert results[0] == policy


def test_policy_validator():
    """Test policy validation"""
    validator = PolicyValidator()

    # Valid policy
    valid_policy = Policy(
        name='test',
        description='Test',
        layer=Layer.L4,
        capability='test',
        triggers=[Trigger(type=TriggerType.PULSE, interval=3)],
        constraints=None,
        actions=None
    )

    assert validator.validate(valid_policy)

    # Invalid policy (no triggers)
    invalid_policy = Policy(
        name='test',
        description='Test',
        layer=Layer.L4,
        capability='test',
        triggers=[],
        constraints=None,
        actions=None
    )

    assert not validator.validate(invalid_policy)


def test_policy_engine_load(temp_policy_file):
    """Test loading policies from file"""
    engine = PolicyEngine(temp_policy_file)
    engine.load_policies()

    assert len(engine.policies) == 1
    assert 'test-policy' in engine.policies


def test_policy_engine_match():
    """Test policy matching"""
    engine = PolicyEngine(Path('nonexistent.yaml'))

    # Add policy manually
    policy = Policy(
        name='test',
        description='Test',
        layer=Layer.L4,
        capability='test',
        triggers=[Trigger(type=TriggerType.PULSE, interval=3)],
        constraints=None,
        actions=None
    )

    engine.policies['test'] = policy
    engine.policy_index.add(policy)

    # Match
    trigger = Trigger(type=TriggerType.PULSE, interval=3)
    matched = engine.match_policies(trigger)

    assert len(matched) == 1
    assert matched[0].name == 'test'


def test_policy_engine_get_policy():
    """Test getting policy by name"""
    engine = PolicyEngine(Path('nonexistent.yaml'))

    policy = Policy(
        name='test',
        description='Test',
        layer=Layer.L4,
        capability='test',
        triggers=[],
        constraints=None,
        actions=None
    )

    engine.policies['test'] = policy

    result = engine.get_policy('test')
    assert result == policy

    result = engine.get_policy('nonexistent')
    assert result is None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
