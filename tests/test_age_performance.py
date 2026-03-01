"""
Performance Tests for AGE
Validates latency and throughput characteristics.
"""

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
from pathlib import Path

from age.capability import Capability
from age.capability_manager import CapabilityManager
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
from age.policy_engine import PolicyEngine
from age.scheduler import Scheduler

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class NoopCapability(Capability):
    """Does nothing — used for scheduling / throughput tests."""

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        return ExecutionResult(success=True)

    def validate(self, config: dict) -> bool:
        return True

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(name="noop", version="1.0", description="noop")


def _make_policy(name: str, trigger_type: TriggerType = TriggerType.PULSE, interval: int = 3) -> Policy:
    return Policy(
        name=name,
        description="perf test",
        layer=Layer.L4,
        capability="noop",
        triggers=[Trigger(type=trigger_type, interval=interval)],
        constraints=Constraints(
            max_duration=timedelta(seconds=10),
            priority=Priority.MEDIUM,
            resource_limits=ResourceLimits(cpu_percent=1, memory_mb=5),
        ),
        actions=Actions(),
    )


def _make_execution(policy: Policy, exec_id: str = "e-001") -> Execution:
    return Execution(
        id=exec_id,
        policy=policy,
        trigger=Trigger(type=TriggerType.PULSE, interval=3),
        priority=Priority.MEDIUM,
        scheduled_at=datetime.now(),
    )


# ---------------------------------------------------------------------------
# test_policy_match_latency
# ---------------------------------------------------------------------------


def test_policy_match_latency():
    """
    Create 100 policies, measure time to match a trigger — must be < 10 ms.
    """
    engine = PolicyEngine(Path("nonexistent.yaml"))

    # Register 100 pulse policies with varying intervals
    for i in range(1, 101):
        policy = _make_policy(f"policy-{i}", interval=i)
        engine.policies[policy.name] = policy
        engine.policy_index.add(policy)

    # Warm-up
    trigger = Trigger(type=TriggerType.PULSE, interval=50)
    engine.match_policies(trigger)

    # Timed run
    iterations = 200
    start = time.perf_counter()
    for _ in range(iterations):
        engine.match_policies(trigger)
    elapsed_ms = (time.perf_counter() - start) / iterations * 1000

    assert elapsed_ms < 10, f"Policy match took {elapsed_ms:.2f} ms — exceeds 10 ms budget"


# ---------------------------------------------------------------------------
# test_scheduler_throughput
# ---------------------------------------------------------------------------


def test_scheduler_throughput():
    """
    Enqueue 50 executions via Scheduler.schedule() — all must be accepted
    within 100 ms total.
    """
    scheduler = Scheduler()

    policies = [_make_policy(f"sched-{i}") for i in range(50)]
    trigger = Trigger(type=TriggerType.PULSE, interval=3)

    start = time.perf_counter()
    execution_ids = scheduler.schedule(policies, trigger)
    elapsed_ms = (time.perf_counter() - start) * 1000

    assert len(execution_ids) == 50, f"Expected 50 scheduled executions, got {len(execution_ids)}"
    assert elapsed_ms < 100, f"Scheduling 50 executions took {elapsed_ms:.2f} ms — exceeds 100 ms budget"


# ---------------------------------------------------------------------------
# test_concurrent_execution
# ---------------------------------------------------------------------------


def test_concurrent_execution():
    """
    5 concurrent capability executions must all complete without errors.
    """
    cap_manager = CapabilityManager()
    cap_manager.register(NoopCapability())
    engine = ExecutionEngine(cap_manager, max_workers=10)

    policy = _make_policy("concurrent-policy")

    results = []
    errors: list[Exception] = []

    def run(exec_id: str) -> ExecutionResult:
        execution = _make_execution(policy, exec_id=exec_id)
        return engine._execute_sync(execution)

    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(run, f"exec-{i}") for i in range(5)]
        for future in as_completed(futures):
            try:
                results.append(future.result())
            except Exception as exc:
                errors.append(exc)

    engine.shutdown(wait=True)

    assert not errors, f"Concurrent executions raised errors: {errors}"
    assert len(results) == 5
    assert all(r.success for r in results), "Not all concurrent executions succeeded"
