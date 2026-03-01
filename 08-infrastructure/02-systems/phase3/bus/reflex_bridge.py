from __future__ import annotations

import logging
from collections.abc import Callable
from threading import Lock

from event_bus.bus.models import MessageEnvelope, create_envelope
from event_bus.core.constants import CANONICAL_MESSAGE_TYPES, MessageType

LOGGER = logging.getLogger(__name__)


class ReflexBridge:
    def __init__(self, reflex_instance: object | None = None) -> None:
        resolved_reflex = reflex_instance
        if resolved_reflex is None:
            try:
                from reflex.reflex import reflex as reflex_singleton

                resolved_reflex = reflex_singleton
            except Exception:
                LOGGER.warning("Reflex singleton import failed; bridge runs in no-op mode.")
                resolved_reflex = None

        self._reflex = resolved_reflex
        self._forwarded_count: int = 0
        self._reverse_listeners: dict[str, list[Callable[[MessageEnvelope], None]]] = {}
        self._lock = Lock()
        self._canonical_message_type_values = frozenset(
            message_type.value if isinstance(message_type, MessageType) else str(message_type)
            for message_type in CANONICAL_MESSAGE_TYPES
        )

    def forward_to_reflex(self, envelope: MessageEnvelope) -> None:
        payload = {
            "event_id": envelope.event_id,
            "intent_id": envelope.intent_id,
            "source": envelope.source,
            "target": envelope.target,
            "payload": dict(envelope.payload),
            "timestamp": envelope.timestamp,
            "priority": envelope.priority,
        }

        with self._lock:
            reflex_instance = self._reflex

        if reflex_instance is None:
            LOGGER.warning("Reflex instance is unavailable; skipping forward dispatch.")
            return

        reflex_instance.dispatch(envelope.message_type, payload)

        with self._lock:
            self._forwarded_count += 1

    def on_reflex_event(self, event_type: str, callback: Callable[[MessageEnvelope], None]) -> None:
        def wrapper(reflex_payload: dict[str, object] | None) -> None:
            payload_dict = reflex_payload if isinstance(reflex_payload, dict) else {}
            source = self._payload_string(payload_dict, "source", "reflex")
            target = self._payload_string(payload_dict, "target", "*")
            priority = self._payload_string(payload_dict, "priority", "normal")
            message_type = self._resolve_message_type(event_type)

            envelope = create_envelope(
                message_type=message_type,
                source=source,
                target=target,
                payload=dict(payload_dict),
                priority=priority,
            )
            callback(envelope)

        with self._lock:
            self._reverse_listeners.setdefault(event_type, []).append(callback)
            reflex_instance = self._reflex

        if reflex_instance is None:
            LOGGER.warning(
                "Reflex instance is unavailable; reverse listener not attached for event '%s'.",
                event_type,
            )
            return

        reflex_instance.on(event_type, wrapper)

    @property
    def forward_count(self) -> int:
        with self._lock:
            return self._forwarded_count

    @property
    def registered_event_types(self) -> tuple[str, ...]:
        with self._lock:
            return tuple(sorted(self._reverse_listeners.keys()))

    def _resolve_message_type(self, event_type: str) -> str:
        if event_type in self._canonical_message_type_values:
            return event_type
        return MessageType.STATUS_UPDATE.value

    @staticmethod
    def _payload_string(payload: dict[str, object], key: str, default: str) -> str:
        value = payload.get(key)
        return value if isinstance(value, str) and value.strip() else default


__all__ = ["ReflexBridge"]
