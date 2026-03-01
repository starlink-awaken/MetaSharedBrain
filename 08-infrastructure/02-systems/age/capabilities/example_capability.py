"""
Example Capability
Template for creating new AGE capabilities.
"""

import logging
from pathlib import Path

from ..capability import Capability
from ..models import CapabilityMetadata, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)


class ExampleCapability(Capability):
    """
    Example capability implementation.
    Use this as a template for creating new capabilities.
    """

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        logger.info("ExampleCapability initialized")

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Execute the capability.

        This is where the main logic goes.
        """
        try:
            logger.info(f"Executing ExampleCapability for policy: {context.policy.name}")

            # Example: Do some work
            result_data = {
                'message': 'Example capability executed successfully',
                'policy': context.policy.name,
                'trigger': context.trigger.type.value
            }

            # Example: Collect metrics
            metrics = {
                'execution_time_ms': 100,
                'items_processed': 0
            }

            return ExecutionResult(
                success=True,
                data=result_data,
                metrics=metrics
            )

        except Exception as e:
            logger.error(f"ExampleCapability execution failed: {e}")
            return ExecutionResult(
                success=False,
                error=str(e)
            )

    def validate(self, config: dict) -> bool:
        """
        Validate capability configuration.
        """
        # Example: Check required config keys
        required = ['root_dir']
        return all(k in config for k in required)

    def get_metadata(self) -> CapabilityMetadata:
        """
        Get capability metadata.
        """
        return CapabilityMetadata(
            name='example_capability',
            version='1.0.0',
            description='Example capability for demonstration',
            dependencies=[],
            author='@Prime'
        )

    def on_load(self) -> None:
        """Called when capability is loaded"""
        logger.info("ExampleCapability loaded")

    def on_unload(self) -> None:
        """Called when capability is unloaded"""
        logger.info("ExampleCapability unloaded")

    def health_check(self) -> bool:
        """Check capability health"""
        # Example: Check if root_dir exists
        return self.root_dir.exists()
