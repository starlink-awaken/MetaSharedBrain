from __future__ import annotations

import threading

import pytest
from event_bus.bus.models import MessageEnvelope, create_envelope
from event_bus.bus.reflex_bridge import ReflexBridge
from event_bus.core.constants import MessageType


class FakeReflex:
    def __init__(self) -> None:
        self._handlers: dict[str, list] = {}
        self._dispatched: list[tuple[str, dict[str, object]]] = []

    def on(self, event_type: str, callback) -> None:
        self._handlers.setdefault(event_type, []).append(callback)

    def dispatch(self, event_type: str, payload: dict[str, object] | None = None) -> None:
        resolved_payload = payload or {}
        self._dispatched.append((event_type, resolved_payload))
        for callback in self._handlers.get(event_type, []):
            callback(resolved_payload)


def _build_envelope(
    index: int = 1, message_type: str = MessageType.TASK_ASSIGNED.value
) -> MessageEnvelope:
    token = f"{index:03d}"
    return MessageEnvelope(
        event_id=f"EVT-20260220-{token}",
        intent_id=f"INT-20260220-{token}",
        message_type=message_type,
        source="worker",
        target="board",
        payload={"index": index, "ok": True},
        timestamp="2026-02-20T12:00:00+00:00",
        priority="normal",
    )


def test_forward_count_initial_value_is_zero() -> None:
    bridge = ReflexBridge(reflex_instance=FakeReflex())
    assert bridge.forward_count == 0


def test_bridge_construction_with_explicit_reflex_instance() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    bridge.forward_to_reflex(_build_envelope())
    assert len(fake._dispatched) == 1


def test_bridge_construction_without_reflex_instance_graceful() -> None:
    bridge = ReflexBridge(reflex_instance=None)
    assert bridge.forward_count == 0


def test_forward_to_reflex_dispatches_correct_event_type() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    envelope = _build_envelope(message_type=MessageType.TASK_COMPLETED.value)

    bridge.forward_to_reflex(envelope)

    dispatched_event_type, _ = fake._dispatched[0]
    assert dispatched_event_type == MessageType.TASK_COMPLETED.value


def test_forward_to_reflex_includes_all_envelope_fields() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    envelope = _build_envelope(7)

    bridge.forward_to_reflex(envelope)

    _, payload = fake._dispatched[0]
    assert payload["event_id"] == envelope.event_id
    assert payload["intent_id"] == envelope.intent_id
    assert payload["source"] == envelope.source
    assert payload["target"] == envelope.target
    assert payload["payload"] == dict(envelope.payload)
    assert payload["timestamp"] == envelope.timestamp
    assert payload["priority"] == envelope.priority


def test_forward_to_reflex_increments_forward_count() -> None:
    bridge = ReflexBridge(reflex_instance=FakeReflex())
    bridge.forward_to_reflex(_build_envelope())
    assert bridge.forward_count == 1


def test_forward_to_reflex_multiple_messages_accumulate_count() -> None:
    bridge = ReflexBridge(reflex_instance=FakeReflex())
    bridge.forward_to_reflex(_build_envelope(1))
    bridge.forward_to_reflex(_build_envelope(2))
    bridge.forward_to_reflex(_build_envelope(3))
    assert bridge.forward_count == 3


def test_forward_to_reflex_none_reflex_is_graceful_noop(caplog: pytest.LogCaptureFixture) -> None:
    bridge = ReflexBridge(reflex_instance=None)
    bridge._reflex = None

    with caplog.at_level("WARNING"):
        bridge.forward_to_reflex(_build_envelope())

    assert bridge.forward_count == 0
    assert "Reflex instance is unavailable" in caplog.text


def test_on_reflex_event_registers_callback_receiving_message_envelope() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event(MessageType.TASK_ASSIGNED.value, received.append)

    fake.dispatch(MessageType.TASK_ASSIGNED.value, {"source": "alpha", "target": "beta"})

    assert len(received) == 1
    assert isinstance(received[0], MessageEnvelope)


def test_on_reflex_event_converts_canonical_event_type_correctly() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event(MessageType.TASK_COMPLETED.value, received.append)

    fake.dispatch(MessageType.TASK_COMPLETED.value, {})

    assert received[0].message_type == MessageType.TASK_COMPLETED.value


def test_on_reflex_event_unknown_event_type_falls_back_to_status_update() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event("SOMETHING_UNKNOWN", received.append)

    fake.dispatch("SOMETHING_UNKNOWN", {})

    assert received[0].message_type == MessageType.STATUS_UPDATE.value


def test_on_reflex_event_extracts_source_from_payload() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event(MessageType.STATUS_UPDATE.value, received.append)

    fake.dispatch(MessageType.STATUS_UPDATE.value, {"source": "matrix"})

    assert received[0].source == "matrix"


def test_on_reflex_event_defaults_source_to_reflex_when_missing() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event(MessageType.STATUS_UPDATE.value, received.append)

    fake.dispatch(MessageType.STATUS_UPDATE.value, {})

    assert received[0].source == "reflex"


def test_on_reflex_event_extracts_target_from_payload() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event(MessageType.STATUS_UPDATE.value, received.append)

    fake.dispatch(MessageType.STATUS_UPDATE.value, {"target": "board"})

    assert received[0].target == "board"


def test_on_reflex_event_defaults_target_to_broadcast_when_missing() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event(MessageType.STATUS_UPDATE.value, received.append)

    fake.dispatch(MessageType.STATUS_UPDATE.value, {})

    assert received[0].target == "*"


def test_registered_event_types_returns_registered_types() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    bridge.on_reflex_event(MessageType.TASK_ASSIGNED.value, lambda _: None)
    bridge.on_reflex_event(MessageType.TASK_COMPLETED.value, lambda _: None)

    assert bridge.registered_event_types == (
        MessageType.TASK_ASSIGNED.value,
        MessageType.TASK_COMPLETED.value,
    )


def test_round_trip_forward_then_reverse_listener_receives_envelope() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event(MessageType.TASK_ASSIGNED.value, received.append)
    envelope = create_envelope(
        message_type=MessageType.TASK_ASSIGNED.value,
        source="worker",
        target="board",
        payload={"task_id": "TASK-20260220-001"},
    )

    bridge.forward_to_reflex(envelope)

    assert bridge.forward_count == 1
    assert len(received) == 1
    assert received[0].message_type == MessageType.TASK_ASSIGNED.value


def test_thread_safety_concurrent_forward_calls_keep_count_consistent() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    total = 200

    def worker(start: int, end: int) -> None:
        for idx in range(start, end):
            bridge.forward_to_reflex(_build_envelope(idx))

    threads = [
        threading.Thread(target=worker, args=(1, 51)),
        threading.Thread(target=worker, args=(51, 101)),
        threading.Thread(target=worker, args=(101, 151)),
        threading.Thread(target=worker, args=(151, 201)),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert bridge.forward_count == total
    assert len(fake._dispatched) == total


def test_on_reflex_event_extracts_priority_from_payload() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event(MessageType.STATUS_UPDATE.value, received.append)

    fake.dispatch(MessageType.STATUS_UPDATE.value, {"priority": "high"})

    assert received[0].priority == "high"


def test_on_reflex_event_defaults_priority_to_normal_when_missing() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event(MessageType.STATUS_UPDATE.value, received.append)

    fake.dispatch(MessageType.STATUS_UPDATE.value, {})

    assert received[0].priority == "normal"


def test_on_reflex_event_with_none_reflex_logs_warning(caplog: pytest.LogCaptureFixture) -> None:
    bridge = ReflexBridge(reflex_instance=None)
    bridge._reflex = None

    with caplog.at_level("WARNING"):
        bridge.on_reflex_event(MessageType.STATUS_UPDATE.value, lambda _: None)

    assert MessageType.STATUS_UPDATE.value in bridge.registered_event_types
    assert "reverse listener not attached" in caplog.text


def test_on_reflex_event_keeps_payload_content_in_envelope() -> None:
    fake = FakeReflex()
    bridge = ReflexBridge(reflex_instance=fake)
    received: list[MessageEnvelope] = []
    bridge.on_reflex_event(MessageType.STATUS_UPDATE.value, received.append)

    fake.dispatch(MessageType.STATUS_UPDATE.value, {"x": 1, "y": "ok"})

    assert dict(received[0].payload)["x"] == 1
    assert dict(received[0].payload)["y"] == "ok"
