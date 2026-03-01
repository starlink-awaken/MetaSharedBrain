from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from threading import Lock

from event_bus.core.state_machines import (
    InvalidTransitionError,
    MessageStateMachine,
    create_message_machine,
)


@dataclass(frozen=True, slots=True)
class MessageStateChange:
    event_id: str
    from_state: str
    to_state: str
    changed_at: str
    reason: str = ""


class MessageLifecycle:
    def __init__(self, event_id: str):
        self._event_id = event_id
        self._machine: MessageStateMachine = create_message_machine()
        self._history: list[MessageStateChange] = []

    @property
    def current_state(self) -> str:
        return self._machine.current_state

    @property
    def history(self) -> tuple[MessageStateChange, ...]:
        return tuple(self._history)

    @property
    def is_terminal(self) -> bool:
        return self._machine.is_terminal()

    def mark_read(self, reason: str = "") -> str:
        return self._transition_to("READ", reason)

    def acknowledge(self, reason: str = "") -> str:
        return self._transition_to("ACKNOWLEDGED", reason)

    def archive(self, reason: str = "") -> str:
        return self._transition_to("ARCHIVED", reason)

    def _transition_to(self, target_state: str, reason: str) -> str:
        previous_state = self._machine.current_state
        next_machine = self._machine.transition(target_state)
        self._history.append(
            MessageStateChange(
                event_id=self._event_id,
                from_state=previous_state,
                to_state=next_machine.current_state,
                changed_at=datetime.now(timezone.utc).isoformat(),
                reason=reason,
            )
        )
        self._machine = next_machine
        return self._machine.current_state


class MessageLifecycleRegistry:
    def __init__(self) -> None:
        self._lifecycles: dict[str, MessageLifecycle] = {}
        self._lock = Lock()

    def register(self, event_id: str) -> MessageLifecycle:
        with self._lock:
            lifecycle = MessageLifecycle(event_id=event_id)
            self._lifecycles[event_id] = lifecycle
            return lifecycle

    def get(self, event_id: str) -> MessageLifecycle | None:
        with self._lock:
            return self._lifecycles.get(event_id)

    def get_or_register(self, event_id: str) -> MessageLifecycle:
        with self._lock:
            existing = self._lifecycles.get(event_id)
            if existing is not None:
                return existing

            lifecycle = MessageLifecycle(event_id=event_id)
            self._lifecycles[event_id] = lifecycle
            return lifecycle

    def remove(self, event_id: str) -> bool:
        with self._lock:
            if event_id not in self._lifecycles:
                return False

            del self._lifecycles[event_id]
            return True

    @property
    def active_count(self) -> int:
        with self._lock:
            return sum(1 for lifecycle in self._lifecycles.values() if not lifecycle.is_terminal)

    def all_states(self) -> dict[str, str]:
        with self._lock:
            return {
                event_id: lifecycle.current_state
                for event_id, lifecycle in self._lifecycles.items()
            }


_registry = MessageLifecycleRegistry()


__all__ = [
    "InvalidTransitionError",
    "MessageLifecycle",
    "MessageLifecycleRegistry",
    "MessageStateChange",
    "_registry",
]
