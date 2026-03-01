from __future__ import annotations

import itertools
import threading
from dataclasses import dataclass
from datetime import datetime, timezone

from event_bus.bus.models import MessageEnvelope
from event_bus.core.id_validator import IdValidator, InvalidIdError


@dataclass(frozen=True, slots=True)
class IdBinding:
    id_value: str
    id_type: str
    created_at: str
    bound_to: str | None = None


class BusIdManager:
    def __init__(self) -> None:
        self._event_counter = itertools.count(1)
        self._intent_counter = itertools.count(1)
        self._counter_lock = threading.Lock()

    @staticmethod
    def _date_token() -> str:
        return datetime.now(timezone.utc).strftime("%Y%m%d")

    @staticmethod
    def _iso_timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    def _next_sequence(self, *, id_type: str) -> int:
        with self._counter_lock:
            if id_type == "event_id":
                return next(self._event_counter)
            if id_type == "intent_id":
                return next(self._intent_counter)

        raise InvalidIdError(
            f"Unsupported id_type '{id_type}'. Expected 'event_id' or 'intent_id'."
        )

    def generate_event_id(self) -> str:
        seq = self._next_sequence(id_type="event_id")
        return f"EVT-{self._date_token()}-{seq:03d}"

    def generate_intent_id(self) -> str:
        seq = self._next_sequence(id_type="intent_id")
        return f"INT-{self._date_token()}-{seq:03d}"

    def validate_event_id(self, id_str: str) -> bool:
        return self.is_valid_id(id_str=id_str, id_type="event_id")

    def validate_intent_id(self, id_str: str) -> bool:
        return self.is_valid_id(id_str=id_str, id_type="intent_id")

    def validate_message_ids(self, envelope: MessageEnvelope) -> list[str]:
        errors: list[str] = []

        if not self.validate_event_id(envelope.event_id):
            errors.append(
                "Invalid event_id "
                f"'{envelope.event_id}'. Expected pattern: EVT-{{YYYYMMDD}}-{{seq}}."
            )

        if not self.validate_intent_id(envelope.intent_id):
            errors.append(
                "Invalid intent_id "
                f"'{envelope.intent_id}'. Expected pattern: INT-{{YYYYMMDD}}-{{seq}}."
            )

        return errors

    def bind(self, id_value: str, id_type: str, bound_to: str | None = None) -> IdBinding:
        if not self.is_valid_id(id_str=id_value, id_type=id_type):
            raise InvalidIdError(f"Cannot bind invalid {id_type} '{id_value}'.")

        return IdBinding(
            id_value=id_value,
            id_type=id_type,
            created_at=self._iso_timestamp(),
            bound_to=bound_to,
        )

    def is_valid_id(self, id_str: str, id_type: str) -> bool:
        return IdValidator.validate(id_string=id_str, id_type=id_type)


bus_id_manager = BusIdManager()


__all__ = [
    "BusIdManager",
    "IdBinding",
    "IdValidator",
    "InvalidIdError",
    "bus_id_manager",
]
