"""
Unified Immune & Law System (ILS) — Plugin ABCs

Abstract base classes that define the plugin contracts for:
  - AuthorizerPlugin   (authorization decisions)
  - HealthCheckerPlugin (system load & emergency protocols)
  - EventLoggerPlugin  (append / retrieve events)

Authority: 04-governance/03-standards/usgs-specification.md
Layer: L2 (Governance)
Split-from: ils_core.py lines 231-287
"""

from abc import ABC, abstractmethod

from .ils_types import ActionIntent, Event

# ============================================================================
# PLUGIN INTERFACES (for wrapping existing components)
# ============================================================================


class AuthorizerPlugin(ABC):
    """Interface for authorization plugins."""

    @abstractmethod
    def authorize(self, intent: ActionIntent, actor_layer: int) -> tuple[bool, str, str]:
        """
        Authorize an action.
        Returns: (permitted: bool, reason: str, rule_id: str)
        """
        pass


class HealthCheckerPlugin(ABC):
    """Interface for health checking plugins."""

    @abstractmethod
    def get_system_health(self) -> tuple[float, str]:
        """
        Get current system health.
        Returns: (load: float [0.0-1.0], status: str)
        """
        pass

    @abstractmethod
    def handle_emergency(self) -> bool:
        """Execute emergency protocol if needed."""
        pass


class EventLoggerPlugin(ABC):
    """Interface for event logging plugins."""

    @abstractmethod
    def append_event(self, event: Event) -> str:
        """
        Log an event.
        Returns: event_id
        """
        pass

    @abstractmethod
    def retrieve_events(
        self,
        actor: str | None = None,
        start_time: float | None = None,
        end_time: float | None = None,
        limit: int = 100,
    ) -> list[Event]:
        """Retrieve events matching criteria."""
        pass
