"""
Test Scheduler
"""

from datetime import datetime

import pytest
from age.models import (
    ConflictResolution,
    Constraints,
    Execution,
    Layer,
    Policy,
    Priority,
    ResourceLimits,
    Trigger,
    TriggerType,
)
from age.scheduler import ConflictResolver, PriorityQueue, ResourceTracker, Scheduler


def test_priority_queue():
    """Test priority queue"""
    queue = PriorityQueue()

    # Create executions with different priorities
    exec_low = Execution(
        id='1',
        policy=Policy(
            name='low',
            description='',
            layer=Layer.L4,
            capability='test',
            triggers=[],
            constraints=Constraints(priority=Priority.LOW),
            actions=None
        ),
        trigger=Trigger(type=TriggerType.MANUAL),
        priority=Priority.LOW,
        scheduled_at=datetime.now()
    )

    exec_high = Execution(
        id='2',
        policy=Policy(
            name='high',
            description='',
            layer=Layer.L4,
            capability='test',
            triggers=[],
            constraints=Constraints(priority=Priority.HIGH),
            actions=None
        ),
        trigger=Trigger(type=TriggerType.MANUAL),
        priority=Priority.HIGH,
        scheduled_at=datetime.now()
    )

    # Add in reverse priority order
    queue.put(exec_low)
    queue.put(exec_high)

    # High priority should come first
    first = queue.get(timeout=1.0)
    assert first.id == '2'

    second = queue.get(timeout=1.0)
    assert second.id == '1'


def test_resource_tracker():
    """Test resource tracker"""
    tracker = ResourceTracker()

    execution = Execution(
        id='1',
        policy=Policy(
            name='test',
            description='',
            layer=Layer.L4,
            capability='test',
            triggers=[],
            constraints=Constraints(
                resource_limits=ResourceLimits(
                    cpu_percent=2,
                    memory_mb=50,
                    concurrent=1
                )
            ),
            actions=None
        ),
        trigger=Trigger(type=TriggerType.MANUAL),
        priority=Priority.MEDIUM,
        scheduled_at=datetime.now()
    )

    # Should be able to run
    assert tracker.can_run(execution)

    # Allocate resources
    tracker.allocate(execution)
    assert tracker.current_cpu == 2
    assert tracker.current_memory == 50
    assert tracker.current_concurrent == 1

    # Release resources
    tracker.release(execution)
    assert tracker.current_cpu == 0
    assert tracker.current_memory == 0
    assert tracker.current_concurrent == 0


def test_conflict_resolver():
    """Test conflict resolver"""
    resolver = ConflictResolver()

    # Create policies with different conflict resolution strategies
    policy_skip = Policy(
        name='skip',
        description='',
        layer=Layer.L4,
        capability='test',
        triggers=[],
        constraints=Constraints(
            priority=Priority.LOW,
            conflict_resolution=ConflictResolution.SKIP
        ),
        actions=None
    )

    policy_queue = Policy(
        name='queue',
        description='',
        layer=Layer.L4,
        capability='test',
        triggers=[],
        constraints=Constraints(
            priority=Priority.MEDIUM,
            conflict_resolution=ConflictResolution.QUEUE
        ),
        actions=None
    )

    policies = [policy_skip, policy_queue]
    resolved = resolver.resolve(policies)

    # Both should be in resolved list
    assert len(resolved) >= 1


def test_scheduler_schedule():
    """Test scheduler scheduling"""
    scheduler = Scheduler()

    policy = Policy(
        name='test',
        description='',
        layer=Layer.L4,
        capability='test',
        triggers=[],
        constraints=Constraints(priority=Priority.MEDIUM),
        actions=None
    )

    trigger = Trigger(type=TriggerType.MANUAL)

    execution_ids = scheduler.schedule([policy], trigger)

    assert len(execution_ids) == 1
    assert scheduler.queue.size() == 1


def test_scheduler_status():
    """Test scheduler status"""
    scheduler = Scheduler()

    status = scheduler.get_status()

    assert 'queue_size' in status
    assert 'running_count' in status
    assert 'resource_usage' in status
    assert status['queue_size'] == 0
    assert status['running_count'] == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
