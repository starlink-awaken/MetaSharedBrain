"""
AGE Capability Manager
Registers, discovers, and manages capability plugins.
"""

import logging
from typing import Any

from .capability import Capability
from .models import HealthStatus

logger = logging.getLogger(__name__)


class HealthChecker:
    """Checks health of capabilities"""

    def check(self, capability: Capability) -> HealthStatus:
        """Check capability health"""
        try:
            if capability.health_check():
                return HealthStatus.HEALTHY
            else:
                return HealthStatus.DEGRADED
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return HealthStatus.UNHEALTHY


class CapabilityManager:
    """
    Capability Manager handles capability lifecycle.
    """

    def __init__(self, event_bus: Any | None = None):
        self.bus = event_bus
        self.capabilities: dict[str, Capability] = {}
        self.health_checker = HealthChecker()

    def register(self, capability: Capability) -> None:
        """Register a capability"""
        # Validate capability
        if not self._validate(capability):
            raise ValueError("Invalid capability")

        # Get metadata
        metadata = capability.get_metadata()

        # Check dependencies
        if not self._check_dependencies(capability):
            raise ValueError(f"Missing dependencies for: {metadata.name}")

        # Register
        self.capabilities[metadata.name] = capability
        capability.on_load()

        logger.info(f"Registered capability: {metadata.name}")

        if self.bus:
            self.bus.publish('capability.registered', {'name': metadata.name})

    def unregister(self, name: str) -> None:
        """Unregister a capability"""
        if name in self.capabilities:
            capability = self.capabilities[name]
            capability.on_unload()
            del self.capabilities[name]
            logger.info(f"Unregistered capability: {name}")

            if self.bus:
                self.bus.publish('capability.unregistered', {'name': name})

    def get(self, name: str) -> Capability | None:
        """Get capability by name"""
        return self.capabilities.get(name)

    def health_check(self) -> dict[str, HealthStatus]:
        """Check health of all capabilities"""
        results = {}
        for name, capability in self.capabilities.items():
            results[name] = self.health_checker.check(capability)
        return results

    def _validate(self, capability: Capability) -> bool:
        """Validate capability interface"""
        required_methods = ['execute', 'validate', 'get_metadata']
        for method in required_methods:
            if not hasattr(capability, method):
                logger.error(f"Capability missing method: {method}")
                return False
        return True

    def _check_dependencies(self, capability: Capability) -> bool:
        """Check if capability dependencies are satisfied"""
        metadata = capability.get_metadata()
        for dep in metadata.dependencies:
            if dep not in self.capabilities:
                logger.error(f"Missing dependency: {dep}")
                return False
        return True

    def list_capabilities(self) -> list:
        """List all registered capabilities"""
        return [
            {
                'name': cap.get_metadata().name,
                'version': cap.get_metadata().version,
                'description': cap.get_metadata().description,
                'health': self.health_checker.check(cap).value
            }
            for cap in self.capabilities.values()
        ]
