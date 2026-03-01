"""
Test Welfare Capability
"""

from datetime import datetime

import pytest
from age.capabilities.welfare_capability import WelfareCapability
from age.models import (
    Constraints,
    ExecutionContext,
    Layer,
    Policy,
    Trigger,
    TriggerType,
)


@pytest.fixture
def welfare_capability():
    """Create WelfareCapability instance"""
    return WelfareCapability(memory=None)


@pytest.fixture
def test_context():
    """Create test execution context"""
    policy = Policy(
        name='test-welfare-policy',
        description='Test policy',
        layer=Layer.L4,
        capability='welfare_manager',
        triggers=[Trigger(type=TriggerType.MANUAL)],
        constraints=Constraints()
    )

    return ExecutionContext(
        policy=policy,
        trigger=Trigger(type=TriggerType.MANUAL),
        timestamp=datetime.now(),
        parameters={}
    )


def test_welfare_capability_metadata(welfare_capability):
    """Test capability metadata"""
    metadata = welfare_capability.get_metadata()

    assert metadata.name == 'welfare_manager'
    assert metadata.version == '2.0.0'
    assert 'welfare' in metadata.description.lower()


def test_welfare_capability_validate(welfare_capability):
    """Test capability validation"""
    # Welfare has no required config
    assert welfare_capability.validate({})
    assert welfare_capability.validate({'any': 'config'})


def test_welfare_capability_health_check(welfare_capability):
    """Test capability health check"""
    result = welfare_capability.health_check()
    assert result is True


def test_welfare_capability_execute_default(welfare_capability, test_context):
    """Test default grant execution"""
    result = welfare_capability.execute(test_context)

    assert result is not None
    assert result.success
    assert result.data['grant_amount'] == 2.0
    assert result.data['reason'] == 'Metabolic maintenance grant'
    assert result.data['recipient'] == 'current_session'
    assert result.data['pulse_count'] == 1


def test_welfare_capability_execute_custom_amount(welfare_capability, test_context):
    """Test custom grant amount"""
    test_context.parameters = {'grant_amount': 5.0}

    result = welfare_capability.execute(test_context)

    assert result.success
    assert result.data['grant_amount'] == 5.0
    assert result.metrics['grant_amount'] == 5.0


def test_welfare_capability_execute_custom_recipient(welfare_capability, test_context):
    """Test custom recipient"""
    test_context.parameters = {
        'grant_amount': 3.0,
        'recipient': 'test_agent',
        'reason': 'Test grant'
    }

    result = welfare_capability.execute(test_context)

    assert result.success
    assert result.data['recipient'] == 'test_agent'
    assert result.data['reason'] == 'Test grant'


def test_welfare_capability_pulse_count(welfare_capability, test_context):
    """Test pulse count tracking"""
    assert welfare_capability.pulse_count == 0

    welfare_capability.execute(test_context)
    assert welfare_capability.pulse_count == 1

    welfare_capability.execute(test_context)
    assert welfare_capability.pulse_count == 2


def test_welfare_capability_total_granted(welfare_capability, test_context):
    """Test total granted tracking"""
    assert welfare_capability.total_granted == 0.0

    test_context.parameters = {'grant_amount': 2.0}
    welfare_capability.execute(test_context)
    assert welfare_capability.total_granted == 2.0

    test_context.parameters = {'grant_amount': 3.0}
    welfare_capability.execute(test_context)
    assert welfare_capability.total_granted == 5.0


def test_welfare_capability_grant_history(welfare_capability, test_context):
    """Test grant history tracking"""
    assert len(welfare_capability.grant_history) == 0

    welfare_capability.execute(test_context)
    assert len(welfare_capability.grant_history) == 1

    welfare_capability.execute(test_context)
    assert len(welfare_capability.grant_history) == 2

    history = welfare_capability.get_grant_history(limit=1)
    assert len(history) == 1


def test_welfare_capability_statistics(welfare_capability, test_context):
    """Test statistics"""
    test_context.parameters = {'grant_amount': 2.0}
    welfare_capability.execute(test_context)

    test_context.parameters = {'grant_amount': 4.0}
    welfare_capability.execute(test_context)

    stats = welfare_capability.get_statistics()

    assert stats['total_granted'] == 6.0
    assert stats['grant_count'] == 2
    assert stats['pulse_count'] == 2
    assert stats['average_grant'] == 3.0


def test_welfare_capability_lifecycle(welfare_capability):
    """Test capability lifecycle hooks"""
    # Should not raise exceptions
    welfare_capability.on_load()
    welfare_capability.on_unload()


def test_welfare_capability_grant_welfare(welfare_capability):
    """Test _grant_welfare method"""
    result = welfare_capability._grant_welfare(2.5, 'Test grant', 'test_user')

    assert result['success']
    assert 'grant' in result
    assert result['grant']['amount'] == 2.5
    assert result['grant']['reason'] == 'Test grant'
    assert result['grant']['recipient'] == 'test_user'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
