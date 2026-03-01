from __future__ import annotations

import itertools
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from types import MappingProxyType

from event_bus.core.constants import CANONICAL_MESSAGE_TYPES, ID_PATTERNS, MessageType

VALID_PRIORITIES = frozenset({"critical", "high", "normal", "low"})
ACK_REQUIRED_PRIORITIES = frozenset({"critical", "high"})
VALID_RACI_TYPES = frozenset({"R", "A", "C", "I"})
BROADCAST_TARGET = "*"
DEFAULT_TTL_SECONDS = 300

_counter = itertools.count(1)


def _iso8601_or_raise(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")

    candidate = value
    if candidate.endswith("Z"):
        candidate = f"{candidate[:-1]}+00:00"

    try:
        datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a valid ISO 8601 string.") from exc
    return value


def _non_empty_string_or_raise(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


def _match_id_or_raise(value: str, id_type: str) -> str:
    pattern = ID_PATTERNS[id_type]
    if re.fullmatch(pattern, value) is None:
        raise ValueError(f"{id_type} '{value}' does not match pattern {pattern.pattern}.")
    return value


def _canonical_message_type_values() -> frozenset[str]:
    values: set[str] = set()
    for message_type in CANONICAL_MESSAGE_TYPES:
        if isinstance(message_type, MessageType):
            values.add(message_type.value)
        else:
            values.add(str(message_type))
    return frozenset(values)


CANONICAL_MESSAGE_TYPE_VALUES = _canonical_message_type_values()


@dataclass(frozen=True, slots=True)
class MessageEnvelope:
    event_id: str
    intent_id: str
    message_type: str
    source: str
    target: str
    payload: Mapping[str, object]
    timestamp: str
    ttl_seconds: int = DEFAULT_TTL_SECONDS
    priority: str = "normal"

    def __post_init__(self) -> None:
        _match_id_or_raise(self.event_id, "event_id")
        _match_id_or_raise(self.intent_id, "intent_id")
        if self.message_type not in CANONICAL_MESSAGE_TYPE_VALUES:
            raise ValueError(
                "message_type must be one of canonical values: "
                f"{sorted(CANONICAL_MESSAGE_TYPE_VALUES)}."
            )
        if self.priority not in VALID_PRIORITIES:
            raise ValueError(
                f"priority '{self.priority}' must be one of: {sorted(VALID_PRIORITIES)}."
            )
        if not isinstance(self.ttl_seconds, int) or self.ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be a positive integer.")

        _non_empty_string_or_raise(self.source, "source")
        _non_empty_string_or_raise(self.target, "target")
        _iso8601_or_raise(self.timestamp, "timestamp")

        if not isinstance(self.payload, Mapping):
            raise ValueError("payload must be a mapping object.")

        object.__setattr__(self, "payload", MappingProxyType(dict(self.payload)))


@dataclass(frozen=True, slots=True)
class Channel:
    name: str
    description: str

    def __post_init__(self) -> None:
        _non_empty_string_or_raise(self.name, "name")
        _non_empty_string_or_raise(self.description, "description")


CHANNELS = frozenset(
    {
        Channel(name="rfc.*", description="RFC submission, review requests, and transitions."),
        Channel(name="task.*", description="Task assignment, completion, and blocked flow."),
        Channel(
            name="squad.*", description="Squad coordination and cross-squad execution notices."
        ),
        Channel(name="gate.*", description="Gate evidence readiness and gate outcome updates."),
        Channel(name="kpi.*", description="KPI baseline, trend, and metric health signals."),
    }
)


@dataclass(frozen=True, slots=True)
class Subscription:
    subscriber_id: str
    channel_pattern: str
    raci_type: str
    filter_fn: object | None = None

    def __post_init__(self) -> None:
        _non_empty_string_or_raise(self.subscriber_id, "subscriber_id")
        _non_empty_string_or_raise(self.channel_pattern, "channel_pattern")
        if self.raci_type not in VALID_RACI_TYPES:
            raise ValueError(
                f"raci_type '{self.raci_type}' must be one of: {sorted(VALID_RACI_TYPES)}."
            )


@dataclass(frozen=True, slots=True)
class DeliveryReceipt:
    event_id: str
    subscriber_id: str
    delivered_at: str
    ack_required: bool
    acked: bool = False

    def __post_init__(self) -> None:
        _match_id_or_raise(self.event_id, "event_id")
        _non_empty_string_or_raise(self.subscriber_id, "subscriber_id")
        _iso8601_or_raise(self.delivered_at, "delivered_at")

    @classmethod
    def from_envelope(cls, envelope: MessageEnvelope, subscriber_id: str) -> DeliveryReceipt:
        return cls(
            event_id=envelope.event_id,
            subscriber_id=subscriber_id,
            delivered_at=datetime.now(timezone.utc).isoformat(),
            ack_required=envelope.priority in ACK_REQUIRED_PRIORITIES,
            acked=False,
        )


def create_envelope(
    message_type: str,
    source: str,
    target: str,
    payload: dict,
    *,
    intent_id: str | None = None,
    priority: str = "normal",
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
) -> MessageEnvelope:
    seq = next(_counter)
    date_token = datetime.now(timezone.utc).strftime("%Y%m%d")
    sequence_token = f"{seq:03d}"
    event_id = f"EVT-{date_token}-{sequence_token}"
    resolved_intent_id = intent_id or f"INT-{date_token}-{sequence_token}"
    timestamp = datetime.now(timezone.utc).isoformat()

    return MessageEnvelope(
        event_id=event_id,
        intent_id=resolved_intent_id,
        message_type=message_type,
        source=source,
        target=target,
        payload=payload,
        timestamp=timestamp,
        ttl_seconds=ttl_seconds,
        priority=priority,
    )


__all__ = [
    "ACK_REQUIRED_PRIORITIES",
    "BROADCAST_TARGET",
    "CHANNELS",
    "CANONICAL_MESSAGE_TYPE_VALUES",
    "Channel",
    "DEFAULT_TTL_SECONDS",
    "DeliveryReceipt",
    "MessageEnvelope",
    "Subscription",
    "VALID_PRIORITIES",
    "create_envelope",
]
