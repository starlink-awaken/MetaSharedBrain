"""
Test Economy Capability
"""

from datetime import datetime

import pytest
from age.capabilities.economy_capability import EconomyCapability
from age.models import (
    Constraints,
    ExecutionContext,
    Layer,
    Policy,
    Trigger,
    TriggerType,
)


@pytest.fixture
def economy_capability():
    """Create EconomyCapability instance"""
    return EconomyCapability(ledger=None, memory=None)


@pytest.fixture
def test_context():
    """Create test execution context"""
    policy = Policy(
        name='test-economy-policy',
        description='Test policy',
        layer=Layer.L2,
        capability='economy_manager',
        triggers=[Trigger(type=TriggerType.MANUAL)],
        constraints=Constraints()
    )

    return ExecutionContext(
        policy=policy,
        trigger=Trigger(type=TriggerType.MANUAL),
        timestamp=datetime.now(),
        parameters={}
    )


def test_economy_capability_metadata(economy_capability):
    """Test capability metadata"""
    metadata = economy_capability.get_metadata()

    assert metadata.name == 'economy_manager'
    assert metadata.version == '2.0.0'
    assert 'economic' in metadata.description.lower()


def test_economy_capability_validate(economy_capability):
    """Test capability validation"""
    # Economy has no required config
    assert economy_capability.validate({})
    assert economy_capability.validate({'any': 'config'})


def test_economy_capability_health_check(economy_capability):
    """Test capability health check"""
    result = economy_capability.health_check()
    assert result is True


def test_economy_capability_execute_finalize_task(economy_capability, test_context):
    """Test task finalization"""
    test_context.parameters = {
        'task_type': 'finalize_task',
        'task_id': 'task-123',
        'utility': 10.0,
        'authors': ['author1', 'author2']
    }

    result = economy_capability.execute(test_context)

    assert result is not None
    assert result.success
    assert 'finalization' in result.data['results']
    assert result.data['results']['finalization']['task_id'] == 'task-123'
    assert result.data['tasks_processed'] == 1


def test_economy_capability_execute_log_hygiene(economy_capability, test_context):
    """Test hygiene logging"""
    test_context.parameters = {
        'task_type': 'log_hygiene',
        'hygiene_data': {
            'directory': '/test/dir',
            'io_ratio': 0.5,
            'io_count': 100
        }
    }

    result = economy_capability.execute(test_context)

    assert result is not None
    assert result.success
    assert 'hygiene' in result.data['results']
    assert result.data['hygiene_logged'] == 1


def test_economy_capability_execute_invalid_type(economy_capability, test_context):
    """Test invalid task type"""
    test_context.parameters = {'task_type': 'invalid'}

    result = economy_capability.execute(test_context)

    assert not result.success
    assert 'Unknown task_type' in result.error


def test_economy_capability_finalize_without_task_id(economy_capability, test_context):
    """Test finalization without task_id"""
    test_context.parameters = {
        'task_type': 'finalize_task',
        'utility': 10.0
    }

    result = economy_capability.execute(test_context)

    assert not result.success


def test_economy_capability_royalty_calculation(economy_capability, test_context):
    """Test royalty calculation"""
    test_context.parameters = {
        'task_type': 'finalize_task',
        'task_id': 'task-456',
        'utility': 100.0,
        'authors': ['author1']
    }

    result = economy_capability.execute(test_context)

    finalization = result.data['results']['finalization']
    assert finalization['base_reward'] == 200.0  # utility * 2.0
    assert finalization['royalty_amount'] == 10.0  # 5% of base_reward


def test_economy_capability_statistics(economy_capability, test_context):
    """Test statistics"""
    # Process first task
    test_context.parameters = {
        'task_type': 'finalize_task',
        'task_id': 'task-1',
        'utility': 10.0,
        'authors': ['author1']
    }
    economy_capability.execute(test_context)

    # Process second task
    test_context.parameters = {
        'task_type': 'finalize_task',
        'task_id': 'task-2',
        'utility': 20.0,
        'authors': ['author2']
    }
    economy_capability.execute(test_context)

    stats = economy_capability.get_statistics()

    assert stats['tasks_processed'] == 2
    assert stats['total_royalties_distributed'] == 0.0  # No ledger, so no actual distribution
    assert stats['hygiene_suggestions_logged'] == 0


def test_economy_capability_lifecycle(economy_capability):
    """Test capability lifecycle hooks"""
    # Should not raise exceptions
    economy_capability.on_load()
    economy_capability.on_unload()


def test_economy_capability_process_task_finalization(economy_capability):
    """Test _process_task_finalization method"""
    params = {
        'task_id': 'task-789',
        'utility': 50.0,
        'authors': ['author1', 'author2', 'author3']
    }

    result = economy_capability._process_task_finalization(params)

    assert result['success']
    assert result['task_id'] == 'task-789'
    assert result['utility'] == 50.0
    assert result['base_reward'] == 100.0
    assert result['royalty_amount'] == 5.0
    assert result['authors_count'] == 3


def test_economy_capability_log_hygiene_suggestion(economy_capability):
    """Test _log_hygiene_suggestion method"""
    params = {
        'hygiene_data': {
            'directory': '/test/path',
            'io_ratio': 0.4,
            'reason': 'High entropy'
        }
    }

    result = economy_capability._log_hygiene_suggestion(params)

    assert result['success']
    assert result['directory'] == '/test/path'
    assert 'hygiene_data' in result


def test_economy_capability_multiple_operations(economy_capability, test_context):
    """Test multiple operations"""
    # Finalize task
    test_context.parameters = {
        'task_type': 'finalize_task',
        'task_id': 'task-multi',
        'utility': 15.0,
        'authors': ['author1']
    }
    result1 = economy_capability.execute(test_context)
    assert result1.success

    # Log hygiene
    test_context.parameters = {
        'task_type': 'log_hygiene',
        'hygiene_data': {'directory': '/test'}
    }
    result2 = economy_capability.execute(test_context)
    assert result2.success

    # Check counters
    assert economy_capability.tasks_processed == 1
    assert economy_capability.hygiene_suggestions_logged == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
