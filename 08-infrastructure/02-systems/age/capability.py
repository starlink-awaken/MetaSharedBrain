"""
AGE Capability Interface
Abstract base class for all AGE capabilities.
"""

from abc import ABC, abstractmethod

from .models import CapabilityMetadata, ExecutionContext, ExecutionResult


class Capability(ABC):
    """
    Abstract base class for all capabilities.
    All capabilities must implement this interface.
    """

    @abstractmethod
    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Execute the capability.

        Args:
            context: Execution context with policy and trigger info

        Returns:
            ExecutionResult with success status and data
        """
        pass

    @abstractmethod
    def validate(self, config: dict) -> bool:
        """
        Validate capability configuration.

        Args:
            config: Configuration dictionary

        Returns:
            True if configuration is valid
        """
        pass

    @abstractmethod
    def get_metadata(self) -> CapabilityMetadata:
        """
        Get capability metadata.

        Returns:
            CapabilityMetadata with name, version, dependencies, etc.
        """
        pass

    def on_load(self) -> None:  # noqa: B027
        """Called when capability is loaded"""
        pass

    def on_unload(self) -> None:  # noqa: B027
        """Called when capability is unloaded"""
        pass

    def health_check(self) -> bool:
        """
        Check capability health.

        Returns:
            True if healthy
        """
        return True
