"""
AGE Execution Engine
Executes capabilities in controlled environment.
"""

import logging
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeoutError
from datetime import datetime
from typing import Any

from .capability_manager import CapabilityManager
from .models import Execution, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)


class TimeoutException(Exception):
    """Timeout exception"""
    pass


def timeout_handler(signum, frame):
    """Signal handler for timeout"""
    raise TimeoutException("Execution timeout")


class ExecutionEngine:
    """
    Execution Engine runs capabilities in controlled environment.
    """

    def __init__(self, capability_manager: CapabilityManager, event_bus: Any | None = None, max_workers: int = 10):
        self.capability_manager = capability_manager
        self.bus = event_bus
        self.executor_pool = ThreadPoolExecutor(max_workers=max_workers)

    def execute(self, execution: Execution, callback: Callable) -> None:
        """Execute a policy asynchronously"""
        future = self.executor_pool.submit(self._execute_sync, execution)
        future.add_done_callback(lambda f: callback(execution))

    def _execute_sync(self, execution: Execution) -> ExecutionResult:
        """Synchronous execution with timeout and error handling"""
        policy = execution.policy
        execution.started_at = datetime.now()

        # Get capability
        capability = self.capability_manager.get(policy.capability)
        if not capability:
            result = ExecutionResult(
                success=False,
                error=f"Capability not found: {policy.capability}"
            )
            execution.result = result
            execution.completed_at = datetime.now()
            return result

        # Create execution context
        context = ExecutionContext(
            policy=policy,
            trigger=execution.trigger,
            timestamp=datetime.now()
        )

        # Execute with timeout
        try:
            timeout_seconds = policy.constraints.max_duration.total_seconds()
            future = self.executor_pool.submit(capability.execute, context)
            result = future.result(timeout=timeout_seconds)

            execution.result = result
            execution.completed_at = datetime.now()

            # Publish success event
            if self.bus:
                self.bus.publish('execution.success', {
                    'execution_id': execution.id,
                    'policy': policy.name,
                    'result': result
                })

            logger.info(f"Execution completed: {execution.id} for policy: {policy.name}")
            return result

        except FutureTimeoutError:
            result = ExecutionResult(
                success=False,
                error=f"Execution timeout: {policy.constraints.max_duration}"
            )
            execution.result = result
            execution.completed_at = datetime.now()
            logger.error(f"Execution timeout: {execution.id}")
            return result

        except Exception as e:
            result = ExecutionResult(
                success=False,
                error=str(e)
            )
            execution.result = result
            execution.completed_at = datetime.now()
            logger.error(f"Execution error: {execution.id}: {e}")
            return result

    def shutdown(self, wait: bool = True) -> None:
        """Shutdown execution engine"""
        self.executor_pool.shutdown(wait=wait)
        logger.info("Execution engine shutdown")
