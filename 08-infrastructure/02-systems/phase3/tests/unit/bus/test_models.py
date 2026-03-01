from __future__ import annotations

import re
from dataclasses import FrozenInstanceError
from datetime import datetime
from types import MappingProxyType

import pytest
from event_bus.bus.models import (
    ACK_REQUIRED_PRIORITIES,
    BROADCAST_TARGET,
    CHANNELS,
    DEFAULT_TTL_SECONDS,
    VALID_PRIORITIES,
    Channel,
    DeliveryReceipt,
    MessageEnvelope,
    Subscription,
    create_envelope,
)
from event_bus.core.constants import MessageType


def _valid_envelope_kwargs() -> dict[str, object]:
    return {
        "event_id": "EVT-20260220-101",
        "intent_id": "INT-20260220-001",
        "message_type": MessageType.TASK_ASSIGNED.value,
        "source": "worker",
        "target": "squad_lead",
        "payload": {"task_id": "TASK-20260220-017", "status": "assigned"},
        "timestamp": "2026-02-20T12:00:00+00:00",
        "ttl_seconds": 300,
        "priority": "normal",
    }


def test_message_envelope_accepts_valid_fields() -> None:
    envelope = MessageEnvelope(**_valid_envelope_kwargs())

    assert envelope.event_id == "EVT-20260220-101"
    assert envelope.intent_id == "INT-20260220-001"
    assert envelope.message_type == MessageType.TASK_ASSIGNED.value
    assert envelope.priority == "normal"
    assert isinstance(envelope.payload, MappingProxyType)


def test_message_envelope_rejects_invalid_event_id() -> None:
    kwargs = _valid_envelope_kwargs()
    kwargs["event_id"] = "BAD-20260220-101"

    with pytest.raises(ValueError, match="event_id"):
        MessageEnvelope(**kwargs)


def test_message_envelope_rejects_invalid_intent_id() -> None:
    kwargs = _valid_envelope_kwargs()
    kwargs["intent_id"] = "BAD-20260220-001"

    with pytest.raises(ValueError, match="intent_id"):
        MessageEnvelope(**kwargs)


def test_message_envelope_rejects_unknown_message_type() -> None:
    kwargs = _valid_envelope_kwargs()
    kwargs["message_type"] = "UNKNOWN_TYPE"

    with pytest.raises(ValueError, match="message_type"):
        MessageEnvelope(**kwargs)


def test_message_envelope_rejects_invalid_priority() -> None:
    kwargs = _valid_envelope_kwargs()
    kwargs["priority"] = "urgent"

    with pytest.raises(ValueError, match="priority"):
        MessageEnvelope(**kwargs)


@pytest.mark.parametrize("ttl_seconds", [0, -1])
def test_message_envelope_rejects_non_positive_ttl(ttl_seconds: int) -> None:
    kwargs = _valid_envelope_kwargs()
    kwargs["ttl_seconds"] = ttl_seconds

    with pytest.raises(ValueError, match="ttl_seconds"):
        MessageEnvelope(**kwargs)


@pytest.mark.parametrize(("field_name", "field_value"), [("source", ""), ("target", "")])
def test_message_envelope_rejects_empty_source_or_target(field_name: str, field_value: str) -> None:
    kwargs = _valid_envelope_kwargs()
    kwargs[field_name] = field_value

    with pytest.raises(ValueError, match=field_name):
        MessageEnvelope(**kwargs)


def test_message_envelope_rejects_invalid_timestamp() -> None:
    kwargs = _valid_envelope_kwargs()
    kwargs["timestamp"] = "not-iso8601"

    with pytest.raises(ValueError, match="timestamp"):
        MessageEnvelope(**kwargs)


def test_message_envelope_payload_is_frozen_mapping_proxy() -> None:
    envelope = MessageEnvelope(**_valid_envelope_kwargs())

    with pytest.raises(TypeError):
        envelope.payload["new_key"] = "value"  # type: ignore[index]


def test_channel_creation() -> None:
    channel = Channel(name="task.*", description="Task flow")

    assert channel.name == "task.*"
    assert channel.description == "Task flow"


def test_subscription_creation() -> None:
    subscription = Subscription(
        subscriber_id="worker",
        channel_pattern="task.*",
        raci_type="R",
    )

    assert subscription.subscriber_id == "worker"
    assert subscription.channel_pattern == "task.*"
    assert subscription.raci_type == "R"
    assert subscription.filter_fn is None


def test_subscription_rejects_invalid_raci_type() -> None:
    with pytest.raises(ValueError, match="raci_type"):
        Subscription(subscriber_id="worker", channel_pattern="task.*", raci_type="X")


def test_delivery_receipt_creation_and_defaults() -> None:
    receipt = DeliveryReceipt(
        event_id="EVT-20260220-101",
        subscriber_id="worker",
        delivered_at="2026-02-20T12:00:00+00:00",
        ack_required=True,
    )

    assert receipt.event_id == "EVT-20260220-101"
    assert receipt.subscriber_id == "worker"
    assert receipt.ack_required is True
    assert receipt.acked is False


def test_delivery_receipt_ack_required_logic_for_high_priority() -> None:
    envelope = create_envelope(
        message_type=MessageType.TASK_BLOCKED.value,
        source="worker",
        target="squad_lead",
        payload={"blocked": True},
        priority="high",
    )

    receipt = DeliveryReceipt.from_envelope(envelope=envelope, subscriber_id="board")
    assert receipt.ack_required is True


def test_delivery_receipt_ack_required_logic_for_low_priority() -> None:
    envelope = create_envelope(
        message_type=MessageType.STATUS_UPDATE.value,
        source="worker",
        target=BROADCAST_TARGET,
        payload={"status": "ok"},
        priority="low",
    )

    receipt = DeliveryReceipt.from_envelope(envelope=envelope, subscriber_id="prime")
    assert receipt.ack_required is False


def test_create_envelope_generates_valid_ids() -> None:
    envelope = create_envelope(
        message_type=MessageType.TASK_COMPLETED.value,
        source="worker",
        target="squad_lead",
        payload={"result": "done"},
    )

    assert re.fullmatch(r"EVT-[0-9]{8}-[0-9]{3,}", envelope.event_id)
    assert re.fullmatch(r"INT-[0-9]{8}-[0-9]{3,}", envelope.intent_id)


def test_create_envelope_respects_explicit_intent_id() -> None:
    envelope = create_envelope(
        message_type=MessageType.RFC_STATUS.value,
        source="architect",
        target="board",
        payload={"state": "REVIEW"},
        intent_id="INT-20260220-999",
    )

    assert envelope.intent_id == "INT-20260220-999"


def test_create_envelope_monotonic_counter_increments() -> None:
    first = create_envelope(
        message_type=MessageType.STATUS_UPDATE.value,
        source="worker",
        target="board",
        payload={"n": 1},
    )
    second = create_envelope(
        message_type=MessageType.STATUS_UPDATE.value,
        source="worker",
        target="board",
        payload={"n": 2},
    )

    first_seq = int(first.event_id.split("-")[-1])
    second_seq = int(second.event_id.split("-")[-1])
    assert second_seq == first_seq + 1


def test_create_envelope_applies_default_priority_and_ttl() -> None:
    envelope = create_envelope(
        message_type=MessageType.HELP_NEEDED.value,
        source="worker",
        target="architect",
        payload={"help": "schema"},
    )

    assert envelope.priority == "normal"
    assert envelope.ttl_seconds == DEFAULT_TTL_SECONDS


def test_constants_values() -> None:
    assert VALID_PRIORITIES == frozenset({"critical", "high", "normal", "low"})
    assert ACK_REQUIRED_PRIORITIES == frozenset({"critical", "high"})
    assert BROADCAST_TARGET == "*"


def test_channels_constant_contains_contract_channels() -> None:
    names = {channel.name for channel in CHANNELS}
    assert names == {"rfc.*", "task.*", "squad.*", "gate.*", "kpi.*"}


def test_message_envelope_is_frozen() -> None:
    envelope = MessageEnvelope(**_valid_envelope_kwargs())

    with pytest.raises(FrozenInstanceError):
        envelope.source = "other"  # type: ignore[misc]


def test_create_envelope_timestamp_is_valid_iso8601() -> None:
    envelope = create_envelope(
        message_type=MessageType.STATUS_UPDATE.value,
        source="worker",
        target="board",
        payload={"ok": True},
    )

    parsed = datetime.fromisoformat(envelope.timestamp)
    assert parsed.tzinfo is not None
