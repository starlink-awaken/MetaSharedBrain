"""
Tests for ExecutionEngine — covers execute(), _execute_sync(),
timeout handling, and failure callbacks.
"""

import time
from datetime import datetime, timedelta
from unittest.mock import MagicMock

import pytest
from age.capability import Capability
from age.execution_engine import ExecutionEngine
from age.models import (
    Actions,
    CapabilityMetadata,
    Constraints,
    Execution,
    ExecutionContext,
    ExecutionResult,
    Layer,
    Policy,
    Priority,
    ResourceLimits,
    Trigger,
    TriggerType,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_policy(
    name: str = "test-policy",
    capability: str = "fast_cap",
    max_duration: int = 5,
) -> Policy:
    return Policy(
        name=name,
        description="test",
        layer=Layer.L4,
        capability=capability,
        triggers=[Trigger(type=TriggerType.MANUAL, command="run")],
        constraints=Constraints(
            max_duration=timedelta(seconds=max_duration),
            priority=Priority.MEDIUM,
            resource_limits=ResourceLimits(cpu_percent=1, memory_mb=10),
        ),
        actions=Actions(),
    )


def _make_execution(policy: Policy) -> Execution:
    return Execution(
        id="exec-001",
        policy=policy,
        trigger=Trigger(type=TriggerType.MANUAL, command="run"),
        priority=Priority.MEDIUM,
        scheduled_at=datetime.now(),
    )


class FastCapability(Capability):
    """Succeeds instantly."""

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        return ExecutionResult(success=True, data={"done": True})

    def validate(self, config: dict) -> bool:
        return True

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(name="fast_cap", version="1.0", description="fast")


class FailingCapability(Capability):
    """Always raises an exception."""

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        raise RuntimeError("intentional failure")

    def validate(self, config: dict) -> bool:
        return True

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(name="fail_cap", version="1.0", description="fail")


class SlowCapability(Capability):
    """Sleeps longer than the policy timeout."""

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        time.sleep(10)
        return ExecutionResult(success=True)

    def validate(self, config: dict) -> bool:
        return True

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(name="slow_cap", version="1.0", description="slow")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def cap_manager():
    from age.capability_manager import CapabilityManager

    mgr = CapabilityManager()
    return mgr


@pytest.fixture()
def engine(cap_manager):
    return ExecutionEngine(cap_manager)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_execute_sync_success(cap_manager, engine):
    """_execute_sync returns successful result when capability succeeds."""
    cap = FastCapability()
    cap_manager.register(cap)

    policy = _make_policy(capability="fast_cap")
    execution = _make_execution(policy)

    result = engine._execute_sync(execution)

    assert result.success is True
    assert execution.result is not None
    assert execution.started_at is not None
    assert execution.completed_at is not None


def test_execute_sync_missing_capability(engine):
    """_execute_sync returns failure when capability is not registered."""
    policy = _make_policy(capability="nonexistent_cap")
    execution = _make_execution(policy)

    result = engine._execute_sync(execution)

    assert result.success is False
    assert "not found" in (result.error or "").lower()


def test_execute_sync_exception_handling(cap_manager, engine):
    """_execute_sync catches exceptions from capability and marks failure."""
    cap = FailingCapability()
    cap_manager.register(cap)

    policy = _make_policy(capability="fail_cap")
    execution = _make_execution(policy)

    result = engine._execute_sync(execution)

    assert result.success is False
    assert result.error is not None


def test_execute_sync_timeout(cap_manager, engine):
    """_execute_sync times out when capability exceeds max_duration."""
    cap = SlowCapability()
    cap_manager.register(cap)

    # Very short timeout so we don't wait 10 s in tests
    policy = _make_policy(capability="slow_cap", max_duration=1)
    execution = _make_execution(policy)

    result = engine._execute_sync(execution)

    assert result.success is False
    assert "timeout" in (result.error or "").lower()


def test_execute_calls_callback(cap_manager, engine):
    """execute() calls the provided callback after completion."""
    cap = FastCapability()
    cap_manager.register(cap)

    policy = _make_policy(capability="fast_cap")
    execution = _make_execution(policy)

    callback = MagicMock()
    engine.execute(execution, callback)

    # Give thread time to finish
    time.sleep(1)

    callback.assert_called_once_with(execution)


def test_execute_publishes_success_event(cap_manager):
    """execute() publishes execution.success event on the bus."""
    bus = MagicMock()
    engine = ExecutionEngine(cap_manager, event_bus=bus)

    cap = FastCapability()
    cap_manager.register(cap)

    policy = _make_policy(capability="fast_cap")
    execution = _make_execution(policy)

    engine._execute_sync(execution)

    bus.publish.assert_called_once()
    call_args = bus.publish.call_args
    assert call_args[0][0] == "execution.success"


def test_shutdown(engine):
    """shutdown() completes without error."""
    engine.shutdown(wait=True)
