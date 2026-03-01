"""
AGE Scheduler
Queues, prioritizes, and schedules policy executions.
"""

import heapq
import logging
import threading
import time
from datetime import datetime
from typing import Any
from uuid import uuid4

from .models import ConflictResolution, Execution, Policy, Priority, Trigger

logger = logging.getLogger(__name__)


class PriorityQueue:
    """
    Priority queue for executions.
    Higher priority executions are dequeued first.
    """

    def __init__(self):
        self._queue: list[tuple] = []
        self._counter = 0
        self._lock = threading.Lock()

    def put(self, execution: Execution) -> None:
        """Add execution to queue"""
        with self._lock:
            priority = self._priority_value(execution.priority)
            heapq.heappush(self._queue, (priority, self._counter, execution))
            self._counter += 1

    def get(self, timeout: float | None = None) -> Execution | None:
        """Get highest priority execution"""
        start_time = time.time()
        while True:
            with self._lock:
                if self._queue:
                    _, _, execution = heapq.heappop(self._queue)
                    return execution

            if timeout and (time.time() - start_time) > timeout:
                return None

            time.sleep(0.1)

    def size(self) -> int:
        """Get queue size"""
        with self._lock:
            return len(self._queue)

    def _priority_value(self, priority: Priority) -> int:
        """Convert priority to numeric value (lower is higher priority)"""
        return {
            Priority.CRITICAL: 0,
            Priority.HIGH: 1,
            Priority.MEDIUM: 2,
            Priority.LOW: 3
        }[priority]


class ResourceTracker:
    """Tracks resource usage"""

    def __init__(self):
        self.cpu_limit = 5.0  # 5% CPU
        self.memory_limit = 500  # 500MB
        self.concurrent_limit = 10

        self.current_cpu = 0.0
        self.current_memory = 0
        self.current_concurrent = 0
        self._lock = threading.Lock()

    def can_run(self, execution: Execution) -> bool:
        """Check if execution can run within resource limits"""
        with self._lock:
            limits = execution.policy.constraints.resource_limits
            return (
                self.current_cpu + limits.cpu_percent <= self.cpu_limit and
                self.current_memory + limits.memory_mb <= self.memory_limit and
                self.current_concurrent < self.concurrent_limit
            )

    def allocate(self, execution: Execution) -> None:
        """Allocate resources for execution"""
        with self._lock:
            limits = execution.policy.constraints.resource_limits
            self.current_cpu += limits.cpu_percent
            self.current_memory += limits.memory_mb
            self.current_concurrent += 1

    def release(self, execution: Execution) -> None:
        """Release resources after execution"""
        with self._lock:
            limits = execution.policy.constraints.resource_limits
            self.current_cpu = max(0, self.current_cpu - limits.cpu_percent)
            self.current_memory = max(0, self.current_memory - limits.memory_mb)
            self.current_concurrent = max(0, self.current_concurrent - 1)


class ConflictResolver:
    """Resolves conflicts between policies"""

    def resolve(self, policies: list[Policy]) -> list[Policy]:
        """Resolve conflicts and return policies to execute"""
        if len(policies) <= 1:
            return policies

        # Simple implementation: apply conflict resolution strategy
        resolved = []
        for policy in policies:
            strategy = policy.constraints.conflict_resolution

            if strategy == ConflictResolution.SKIP:
                # Skip if conflicts with higher priority
                if not self._has_higher_priority_conflict(policy, policies):
                    resolved.append(policy)
            elif strategy == ConflictResolution.QUEUE:
                # Always queue
                resolved.append(policy)
            elif strategy == ConflictResolution.OVERRIDE:
                # Always execute
                resolved.append(policy)
            elif strategy == ConflictResolution.MERGE:
                # Merge (simplified: just execute)
                resolved.append(policy)

        return resolved

    def _has_higher_priority_conflict(self, policy: Policy, policies: list[Policy]) -> bool:
        """Check if there's a higher priority conflicting policy"""
        policy_priority = self._priority_value(policy.constraints.priority)
        for other in policies:
            if other.name != policy.name:
                other_priority = self._priority_value(other.constraints.priority)
                if other_priority < policy_priority:
                    return True
        return False

    def _priority_value(self, priority: Priority) -> int:
        """Convert priority to numeric value"""
        return {
            Priority.CRITICAL: 0,
            Priority.HIGH: 1,
            Priority.MEDIUM: 2,
            Priority.LOW: 3
        }[priority]


class Scheduler:
    """
    Scheduler manages execution queue and conflict resolution.
    """

    def __init__(self, event_bus: Any | None = None):
        self.bus = event_bus
        self.queue = PriorityQueue()
        self.running: dict[str, Execution] = {}
        self.resource_tracker = ResourceTracker()
        self.conflict_resolver = ConflictResolver()
        self._stop_flag = False
        self._scheduler_thread: threading.Thread | None = None

    def schedule(self, policies: list[Policy], trigger: Trigger) -> list[str]:
        """Schedule policies for execution"""
        # Resolve conflicts
        resolved = self.conflict_resolver.resolve(policies)

        # Create executions
        execution_ids = []
        for policy in resolved:
            execution = Execution(
                id=str(uuid4()),
                policy=policy,
                trigger=trigger,
                priority=policy.constraints.priority,
                scheduled_at=datetime.now()
            )
            self.queue.put(execution)
            execution_ids.append(execution.id)
            logger.info(f"Scheduled execution: {execution.id} for policy: {policy.name}")

        return execution_ids

    def start(self, executor: Any) -> None:
        """Start scheduler loop"""
        self._stop_flag = False
        self._scheduler_thread = threading.Thread(target=self._run, args=(executor,))
        self._scheduler_thread.daemon = True
        self._scheduler_thread.start()
        logger.info("Scheduler started")

    def stop(self) -> None:
        """Stop scheduler loop"""
        self._stop_flag = True
        if self._scheduler_thread:
            self._scheduler_thread.join(timeout=5)
        logger.info("Scheduler stopped")

    def _run(self, executor: Any) -> None:
        """Main scheduler loop"""
        while not self._stop_flag:
            # Get next execution
            execution = self.queue.get(timeout=1.0)
            if not execution:
                continue

            # Check resource availability
            if not self.resource_tracker.can_run(execution):
                # Re-queue if resources not available
                self.queue.put(execution)
                time.sleep(0.5)
                continue

            # Allocate resources
            self.resource_tracker.allocate(execution)

            # Execute
            self.running[execution.id] = execution
            executor.execute(execution, callback=self._on_complete)

    def _on_complete(self, execution: Execution) -> None:
        """Callback when execution completes"""
        if execution.id in self.running:
            del self.running[execution.id]

        self.resource_tracker.release(execution)

        if self.bus:
            self.bus.publish('execution.complete', {
                'execution_id': execution.id,
                'policy': execution.policy.name,
                'success': execution.result.success if execution.result else False
            })

    def get_status(self) -> dict:
        """Get scheduler status"""
        return {
            'queue_size': self.queue.size(),
            'running_count': len(self.running),
            'resource_usage': {
                'cpu': self.resource_tracker.current_cpu,
                'memory': self.resource_tracker.current_memory,
                'concurrent': self.resource_tracker.current_concurrent
            }
        }
