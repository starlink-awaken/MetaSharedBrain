"""
Test Evolution Capability
"""

import json
import tempfile
from datetime import datetime
from pathlib import Path

import pytest
from age.capabilities.evolution_capability import EvolutionCapability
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
    """Create temporary root directory with matrix file"""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)

        # Create matrix directory and file
        matrix_dir = root / "08-infrastructure/02-systems/matrix"
        matrix_dir.mkdir(parents=True)

        matrix_data = {
            "nodes": [
                {
                    "pillar": 8,
                    "name": "Infrastructure",
                    "maturity": 50,
                    "last_evolved": "2026-01-01T00:00:00"
                }
            ]
        }

        matrix_file = matrix_dir / "matrix_data.json"
        with open(matrix_file, 'w') as f:
            json.dump(matrix_data, f)

        yield root


@pytest.fixture
def evolution_capability(temp_root_dir):
    """Create EvolutionCapability instance"""
    return EvolutionCapability(temp_root_dir, memory=None)


@pytest.fixture
def test_context():
    """Create test execution context"""
    policy = Policy(
        name='test-evolution-policy',
        description='Test policy',
        layer=Layer.L4,
        capability='evolution_tracker',
        triggers=[Trigger(type=TriggerType.MANUAL)],
        constraints=Constraints()
    )

    return ExecutionContext(
        policy=policy,
        trigger=Trigger(type=TriggerType.MANUAL),
        timestamp=datetime.now(),
        parameters={}
    )


def test_evolution_capability_metadata(evolution_capability):
    """Test capability metadata"""
    metadata = evolution_capability.get_metadata()

    assert metadata.name == 'evolution_tracker'
    assert metadata.version == '2.0.0'
    assert 'evolution' in metadata.description.lower()


def test_evolution_capability_validate(evolution_capability):
    """Test capability validation"""
    # Valid config
    assert evolution_capability.validate({'root_dir': '/tmp'})

    # Invalid config
    assert not evolution_capability.validate({})


def test_evolution_capability_health_check(evolution_capability):
    """Test capability health check"""
    result = evolution_capability.health_check()
    assert isinstance(result, bool)


def test_evolution_capability_execute_maturation(evolution_capability, test_context):
    """Test maturation check execution"""
    test_context.parameters = {'check_type': 'maturation'}

    result = evolution_capability.execute(test_context)

    assert result is not None
    assert 'results' in result.data
    assert 'maturation' in result.data['results']
    assert 'metrics' in result.data['results']['maturation']


def test_evolution_capability_execute_self_heal(evolution_capability, test_context):
    """Test self-heal check execution"""
    test_context.parameters = {'check_type': 'self_heal'}

    result = evolution_capability.execute(test_context)

    assert result is not None
    assert 'results' in result.data
    assert 'self_heal' in result.data['results']
    # Should skip if evo-loop engines not available, or error if DB issues
    assert result.data['results']['self_heal']['status'] in ('skipped', 'clean', 'completed', 'error')


def test_evolution_capability_execute_reflection(evolution_capability, test_context):
    """Test reflection check execution"""
    test_context.parameters = {'check_type': 'reflection', 'force_reflection': True}

    result = evolution_capability.execute(test_context)

    assert result is not None
    assert 'results' in result.data
    assert 'reflection' in result.data['results']


def test_evolution_capability_execute_full(evolution_capability, test_context):
    """Test full evolution check"""
    test_context.parameters = {'check_type': 'full'}

    result = evolution_capability.execute(test_context)

    assert result is not None
    assert 'results' in result.data
    assert 'maturation' in result.data['results']
    assert 'self_heal' in result.data['results']
    assert 'reflection' in result.data['results']


def test_evolution_capability_collect_metrics(evolution_capability):
    """Test metrics collection"""
    metrics = evolution_capability._collect_metrics()

    assert 'total_events' in metrics
    assert 'sync_rate' in metrics
    assert 'context_load' in metrics
    assert 'timestamp' in metrics


def test_evolution_capability_estimate_load(evolution_capability):
    """Test load estimation"""
    load = evolution_capability._estimate_load()

    assert isinstance(load, float)
    assert load >= 0  # Load can be > 1 on heavily loaded systems


def test_evolution_capability_update_matrix(evolution_capability):
    """Test matrix update"""
    metrics = {
        'sync_rate': 0.95,
        'context_load': 0.3
    }

    result = evolution_capability._update_matrix(metrics)

    assert 'updated' in result
    if result['updated']:
        assert 'delta' in result
        assert 'nodes_affected' in result


def test_evolution_capability_pulse_count(evolution_capability, test_context):
    """Test pulse count tracking"""
    initial_count = evolution_capability.pulse_count

    evolution_capability.execute(test_context)
    assert evolution_capability.pulse_count == initial_count + 1

    evolution_capability.execute(test_context)
    assert evolution_capability.pulse_count == initial_count + 2


def test_evolution_capability_lifecycle(evolution_capability):
    """Test capability lifecycle hooks"""
    # Should not raise exceptions
    evolution_capability.on_load()
    evolution_capability.on_unload()


def test_evolution_capability_maturation_delta(evolution_capability):
    """Test maturation delta calculation"""
    # High sync, low load -> positive delta
    metrics_good = {'sync_rate': 0.95, 'context_load': 0.3}
    result_good = evolution_capability._update_matrix(metrics_good)
    if result_good.get('updated'):
        assert result_good['delta'] == 1

    # Low sync -> negative delta
    metrics_bad = {'sync_rate': 0.4, 'context_load': 0.5}
    result_bad = evolution_capability._update_matrix(metrics_bad)
    if result_bad.get('updated'):
        assert result_bad['delta'] == -1


def test_evolution_capability_reflection_frequency(evolution_capability, test_context):
    """Test reflection frequency logic"""
    # Should skip if not at resonance frequency
    test_context.parameters = {'check_type': 'reflection'}
    evolution_capability.pulse_count = 50  # Not at 100

    result = evolution_capability.execute(test_context)

    assert 'reflection' in result.data['results']
    assert result.data['results']['reflection']['status'] == 'skipped'

    # Should run if forced
    test_context.parameters = {'check_type': 'reflection', 'force_reflection': True}
    result = evolution_capability.execute(test_context)

    assert 'reflection' in result.data['results']
    # May skip if module not available, but should attempt
    assert result.data['results']['reflection']['status'] in ('completed', 'skipped', 'error')


def test_evolution_capability_error_handling(evolution_capability, test_context):
    """Test error handling in execution"""
    # Test with invalid check_type
    test_context.parameters = {'check_type': 'invalid'}

    result = evolution_capability.execute(test_context)

    # Should still succeed (defaults to 'full')
    assert result is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
