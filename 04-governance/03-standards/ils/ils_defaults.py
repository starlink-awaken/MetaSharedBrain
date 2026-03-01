"""
Unified Immune & Law System (ILS) — Default Plugin Implementations

Concrete wrappers around existing SharedBrain infrastructure components:
  - DefaultAuthorizer     (wraps In-situ Governor)
  - DefaultHealthChecker  (wraps System Health Manager)
  - DefaultEventLogger    (wraps Event Log)

Also exports the module-level singleton helpers: _ils_instance / get_ils.

Authority: 04-governance/03-standards/usgs-specification.md
Layer: L2 (Governance)
Split-from: ils_core.py lines 1345-1538
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import TYPE_CHECKING

from .ils_plugins import AuthorizerPlugin, EventLoggerPlugin, HealthCheckerPlugin
from .ils_types import ActionIntent, Event, EventType

if TYPE_CHECKING:
    from .ils_engine import ImmuneLawSystem

# ============================================================================
# DEFAULT PLUGIN IMPLEMENTATIONS (wrapping existing components)
# ============================================================================


class DefaultAuthorizer(AuthorizerPlugin):
    """Default authorizer wrapping In-situ Governor."""

    def __init__(self):
        try:
            from in_situ_governor import InSituGovernor  # type: ignore[import]

            self.governor = InSituGovernor()
        except ImportError:
            self.governor = None

    def authorize(
        self,
        intent: ActionIntent,
        actor_layer: int,
    ) -> tuple[bool, str, str]:
        """
        Delegate to existing In-situ Governor.
        """
        if self.governor:
            try:
                from in_situ_governor import (  # type: ignore[import]
                    ActionIntent as GovernorIntent,
                )

                governor_intent = GovernorIntent(
                    id=str(uuid.uuid4()),
                    actor=intent.actor,
                    target_path=intent.target_path,
                    operation=intent.operation,
                    target_layer=intent.target_layer,
                    reversible=intent.reversible,
                    priority=intent.priority,
                )
                result = self.governor.pre_action_intercept(governor_intent, actor_layer)
                permitted = (
                    result.value == "permitted"
                    if hasattr(result, "value")
                    else str(result) == "permitted"
                )
                return (
                    permitted,
                    f"Governor decision: {result.value if hasattr(result, 'value') else result}",
                    "rule-governor-delegate",
                )
            except Exception as e:
                return False, f"Governor error: {str(e)}", "rule-governor-error"

        if intent.target_layer < actor_layer:
            return False, "Layer violation", "rule-layer-access"

        return True, "Authorized (Fallback)", "rule-default-permit"


class DefaultHealthChecker(HealthCheckerPlugin):
    """Default health checker wrapping System Health Manager."""

    def __init__(self):
        try:
            from health_manager import SystemHealthManager  # type: ignore[import]

            self.manager = SystemHealthManager()
        except ImportError:
            self.manager = None

    def get_system_health(self) -> tuple[float, str]:
        """
        Get current system health status.
        """
        if self.manager:
            status = self.manager.evaluate_system_health()
            return status.get("load", 0.0), status.get("status", "unknown")

        return 0.5, "healthy"

    def handle_emergency(self) -> bool:
        """
        Handle emergency.
        """
        if self.manager:
            return self.manager.trigger_emergency_protocol()

        return True


class DefaultEventLogger(EventLoggerPlugin):
    """Default event logger wrapping Event Log."""

    def __init__(self):
        try:
            from event_log import EventLogManager  # type: ignore[import]

            # Resolve project root from this file's location:
            # .../SharedBrain/04-governance/03-standards/ils/ils_defaults.py
            #   -> .parent = ils/
            #   -> .parent.parent = 03-standards/
            #   -> .parent.parent.parent = 04-governance/
            #   -> .parent.parent.parent.parent = SharedBrain/ (project root)
            _root_dir = Path(__file__).resolve().parent.parent.parent.parent
            self.manager = EventLogManager(
                db_path=str(_root_dir / "07-memory/02-state/event_log.db"),
                audit_dir=str(_root_dir / "07-memory/09-audit"),
            )
        except ImportError:
            self.manager = None

        self._events: list[Event] = []

    def append_event(self, event: Event) -> str:
        """
        Log an event.
        """
        if self.manager:
            self.manager.commit(
                event.type.value,
                {
                    "id": event.id,
                    "actor": event.actor,
                    "action": event.action,
                    "target": event.target,
                    "result": event.result,
                    "payload": event.payload,
                },
            )

        self._events.append(event)
        return event.id

    def retrieve_events(
        self,
        actor: str | None = None,
        start_time: float | None = None,
        end_time: float | None = None,
        limit: int = 100,
    ) -> list[Event]:
        """Retrieve events matching criteria from memory and DB."""
        # 1. Start with memory cache
        result = list(self._events)

        # 2. If we need more or have a manager, pull from DB
        if self.manager and hasattr(self.manager, "read_all_events"):
            try:
                db_events = self.manager.read_all_events()
                for de in db_events:
                    # Map correctly from the nested structure
                    outer_payload = de.get("payload", {})
                    inner_payload = outer_payload.get("payload", {})
                    e = Event(
                        id=de["id"],
                        type=(
                            EventType(de["type"])
                            if de["type"] in [t.value for t in EventType]
                            else EventType.SYSTEM
                        ),
                        timestamp=de["timestamp"],
                        actor=outer_payload.get("actor", "system"),
                        action=outer_payload.get("action", "unknown"),
                        target=outer_payload.get("target", "unknown"),
                        result=de["status"],
                        payload=inner_payload,  # This is where 'revert_info' lives
                    )

                    # Deduplicate by ID
                    if not any(x.id == e.id for x in result):
                        result.append(e)
            except Exception:
                pass

        # 3. Apply filters
        if actor:
            result = [e for e in result if e.actor == actor]
        if start_time:
            result = [e for e in result if e.timestamp >= start_time]
        if end_time:
            result = [e for e in result if e.timestamp <= end_time]

        result.sort(key=lambda x: x.timestamp, reverse=True)
        return result[:limit]


# ============================================================================
# SINGLETON INSTANCE
# ============================================================================

_ils_instance: ImmuneLawSystem | None = None


def get_ils() -> ImmuneLawSystem:
    """Get or create the singleton ILS instance."""
    global _ils_instance
    if _ils_instance is None:
        # Deferred import to avoid circular dependency
        from .ils_engine import ImmuneLawSystem  # noqa: PLC0415

        _ils_instance = ImmuneLawSystem()
    return _ils_instance
