"""
Test Health Capability
"""

import tempfile
from datetime import datetime
from pathlib import Path

import pytest
from age.capabilities.health_capability import HealthCapability
from age.models import (
    Constraints,
    ExecutionContext,
    Layer,
    Policy,
    Trigger,
    TriggerType,
)


@pytest.fixture
def temp_root_dir():
    """Create temporary root directory"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def health_capability(temp_root_dir):
    """Create HealthCapability instance"""
    return HealthCapability(temp_root_dir)


@pytest.fixture
def test_context():
    """Create test execution context"""
    policy = Policy(
        name='test-health-policy',
        description='Test policy',
        layer=Layer.L4,
        capability='health_checker',
        triggers=[Trigger(type=TriggerType.MANUAL)],
        constraints=Constraints()
    )

    return ExecutionContext(
        policy=policy,
        trigger=Trigger(type=TriggerType.MANUAL),
        timestamp=datetime.now(),
        parameters={}
    )


def test_health_capability_metadata(health_capability):
    """Test capability metadata"""
    metadata = health_capability.get_metadata()

    assert metadata.name == 'health_checker'
    assert metadata.version == '2.0.0'
    assert 'health monitoring' in metadata.description.lower()


def test_health_capability_validate(health_capability):
    """Test capability validation"""
    # Valid config
    assert health_capability.validate({'root_dir': '/tmp'})

    # Invalid config
    assert not health_capability.validate({})


def test_health_capability_health_check(health_capability):
    """Test capability health check"""
    # Should return True if system supports load checking
    result = health_capability.health_check()
    assert isinstance(result, bool)


def test_health_capability_execute_load_check(health_capability, test_context):
    """Test load check execution"""
    test_context.parameters = {'check_type': 'load'}

    result = health_capability.execute(test_context)

    assert result is not None
    assert 'results' in result.data
    assert 'load' in result.data['results']
    assert 'load_percent' in result.data['results']['load']
    assert 'metrics' in result.__dict__
    assert 'load_percent' in result.metrics


def test_health_capability_execute_entropy_check(health_capability, test_context):
    """Test entropy check execution"""
    test_context.parameters = {'check_type': 'entropy'}

    result = health_capability.execute(test_context)

    assert result is not None
    assert 'results' in result.data
    assert 'entropy' in result.data['results']
    # Should skip if no audit database
    assert result.data['results']['entropy']['status'] in ('skipped', 'clean', 'error')


def test_health_capability_execute_full_check(health_capability, test_context):
    """Test full health check execution"""
    test_context.parameters = {'check_type': 'full'}

    result = health_capability.execute(test_context)

    assert result is not None
    assert 'results' in result.data
    assert 'load' in result.data['results']
    assert 'entropy' in result.data['results']
    assert 'warnings' in result.data
    assert isinstance(result.data['warnings'], list)


def test_health_capability_check_load(health_capability):
    """Test _check_load method"""
    load_result = health_capability._check_load()

    assert 'load_percent' in load_result
    assert 'status' in load_result
    assert load_result['status'] in ('nominal', 'warning', 'critical', 'error')

    if load_result['status'] != 'error':
        assert 'load_1min' in load_result
        assert 'cpu_count' in load_result


def test_health_capability_scan_for_entropy_no_db(health_capability):
    """Test entropy scan without audit database"""
    entropy_result = health_capability._scan_for_entropy()

    assert 'hotspots' in entropy_result
    assert 'total_io' in entropy_result
    assert 'status' in entropy_result
    # Should skip if no database
    assert entropy_result['status'] == 'skipped'


def test_health_capability_pulse_count(health_capability, test_context):
    """Test pulse count tracking"""
    initial_count = health_capability.pulse_count

    health_capability.execute(test_context)
    assert health_capability.pulse_count == initial_count + 1

    health_capability.execute(test_context)
    assert health_capability.pulse_count == initial_count + 2


def test_health_capability_lifecycle(health_capability):
    """Test capability lifecycle hooks"""
    # Should not raise exceptions
    health_capability.on_load()
    health_capability.on_unload()


def test_health_capability_custom_threshold(health_capability, test_context):
    """Test custom entropy threshold"""
    test_context.parameters = {
        'check_type': 'entropy',
        'entropy_threshold': 0.5
    }

    result = health_capability.execute(test_context)

    assert result is not None
    if 'entropy' in result.data['results']:
        entropy_data = result.data['results']['entropy']
        if 'threshold' in entropy_data:
            assert entropy_data['threshold'] == 0.5


def test_health_capability_error_handling(health_capability, test_context):
    """Test error handling in execution"""
    # Test with invalid check_type
    test_context.parameters = {'check_type': 'invalid'}

    result = health_capability.execute(test_context)

    # Should still succeed (defaults to 'full')
    assert result is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
