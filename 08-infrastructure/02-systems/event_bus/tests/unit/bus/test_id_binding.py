from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError
from datetime import datetime
from types import SimpleNamespace
from typing import cast

import pytest
from event_bus.bus.id_binding import BusIdManager, IdBinding, bus_id_manager
from event_bus.bus.models import MessageEnvelope
from event_bus.core.constants import MessageType
from event_bus.core.id_validator import IdValidator, InvalidIdError


def _valid_envelope() -> MessageEnvelope:
    return MessageEnvelope(
        event_id="EVT-20260220-101",
        intent_id="INT-20260220-001",
        message_type=MessageType.TASK_ASSIGNED.value,
        source="worker",
        target="squad_lead",
        payload={"task_id": "TASK-20260220-017"},
        timestamp="2026-02-20T12:00:00+00:00",
    )


def _seq_token(id_value: str) -> int:
    return int(id_value.rsplit("-", maxsplit=1)[-1])


def test_generate_event_id_matches_expected_pattern() -> None:
    manager = BusIdManager()
    event_id = manager.generate_event_id()
    assert manager.validate_event_id(event_id) is True


def test_generate_intent_id_matches_expected_pattern() -> None:
    manager = BusIdManager()
    intent_id = manager.generate_intent_id()
    assert manager.validate_intent_id(intent_id) is True


def test_generate_event_id_is_monotonically_increasing() -> None:
    manager = BusIdManager()
    first = manager.generate_event_id()
    second = manager.generate_event_id()
    assert _seq_token(second) == _seq_token(first) + 1


def test_generate_intent_id_is_monotonically_increasing() -> None:
    manager = BusIdManager()
    first = manager.generate_intent_id()
    second = manager.generate_intent_id()
    assert _seq_token(second) == _seq_token(first) + 1


def test_event_and_intent_counters_are_separate() -> None:
    manager = BusIdManager()
    event_id = manager.generate_event_id()
    intent_id = manager.generate_intent_id()
    assert _seq_token(event_id) == 1
    assert _seq_token(intent_id) == 1


@pytest.mark.parametrize(
    "candidate",
    ["EVT-20260220-001", "EVT-20260101-123", "EVT-20261231-1000"],
)
def test_validate_event_id_accepts_valid_ids(candidate: str) -> None:
    assert BusIdManager().validate_event_id(candidate) is True


@pytest.mark.parametrize(
    "candidate",
    ["EVT-20260220-1", "BAD-20260220-001", "EVT-2026022-001", ""],
)
def test_validate_event_id_rejects_invalid_ids(candidate: str) -> None:
    assert BusIdManager().validate_event_id(candidate) is False


@pytest.mark.parametrize(
    "candidate",
    ["INT-20260220-001", "INT-20260101-321", "INT-20261231-1000"],
)
def test_validate_intent_id_accepts_valid_ids(candidate: str) -> None:
    assert BusIdManager().validate_intent_id(candidate) is True


@pytest.mark.parametrize(
    "candidate",
    ["INT-20260220-1", "BAD-20260220-001", "INT-2026022-001", ""],
)
def test_validate_intent_id_rejects_invalid_ids(candidate: str) -> None:
    assert BusIdManager().validate_intent_id(candidate) is False


def test_validate_message_ids_returns_empty_list_for_valid_envelope() -> None:
    errors = BusIdManager().validate_message_ids(_valid_envelope())
    assert errors == []


def test_validate_message_ids_reports_invalid_event_id() -> None:
    envelope = cast(
        MessageEnvelope,
        SimpleNamespace(event_id="BAD-20260220-001", intent_id="INT-20260220-001"),
    )
    errors = BusIdManager().validate_message_ids(envelope)
    assert len(errors) == 1
    assert "event_id" in errors[0]


def test_validate_message_ids_reports_invalid_intent_id() -> None:
    envelope = cast(
        MessageEnvelope,
        SimpleNamespace(event_id="EVT-20260220-001", intent_id="BAD-20260220-001"),
    )
    errors = BusIdManager().validate_message_ids(envelope)
    assert len(errors) == 1
    assert "intent_id" in errors[0]


def test_validate_message_ids_reports_both_invalid_ids() -> None:
    envelope = cast(
        MessageEnvelope,
        SimpleNamespace(event_id="bad", intent_id="bad"),
    )
    errors = BusIdManager().validate_message_ids(envelope)
    assert len(errors) == 2


def test_bind_creates_id_binding_record() -> None:
    manager = BusIdManager()
    binding = manager.bind("EVT-20260220-001", "event_id", bound_to="task-123")
    assert binding.id_value == "EVT-20260220-001"
    assert binding.id_type == "event_id"
    assert binding.bound_to == "task-123"


def test_bind_created_at_is_iso8601() -> None:
    binding = BusIdManager().bind("INT-20260220-001", "intent_id")
    parsed = datetime.fromisoformat(binding.created_at)
    assert parsed.tzinfo is not None


def test_bind_rejects_invalid_id() -> None:
    with pytest.raises(InvalidIdError):
        BusIdManager().bind("BAD-20260220-001", "event_id")


def test_id_binding_is_frozen() -> None:
    binding = IdBinding(
        id_value="EVT-20260220-001",
        id_type="event_id",
        created_at="2026-02-20T12:00:00+00:00",
    )
    with pytest.raises(FrozenInstanceError):
        binding.id_value = "EVT-20260220-002"  # type: ignore[misc]


def test_is_valid_id_delegates_to_id_validator(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[str, str]] = []

    def _fake_validate(cls: type[IdValidator], id_string: str, id_type: str) -> bool:
        calls.append((id_string, id_type))
        return True

    monkeypatch.setattr(IdValidator, "validate", classmethod(_fake_validate))

    result = BusIdManager().is_valid_id("EVT-20260220-001", "event_id")
    assert result is True
    assert calls == [("EVT-20260220-001", "event_id")]


def test_is_valid_id_returns_false_for_unknown_type() -> None:
    assert BusIdManager().is_valid_id("EVT-20260220-001", "unknown_type") is False


def test_thread_safety_event_ids_have_no_collisions() -> None:
    manager = BusIdManager()
    with ThreadPoolExecutor(max_workers=8) as executor:
        ids = list(executor.map(lambda _: manager.generate_event_id(), range(300)))

    assert len(ids) == 300
    assert len(set(ids)) == 300
    sequences = sorted(_seq_token(value) for value in ids)
    assert sequences == list(range(1, 301))


def test_thread_safety_intent_ids_have_no_collisions() -> None:
    manager = BusIdManager()
    with ThreadPoolExecutor(max_workers=8) as executor:
        ids = list(executor.map(lambda _: manager.generate_intent_id(), range(300)))

    assert len(ids) == 300
    assert len(set(ids)) == 300
    sequences = sorted(_seq_token(value) for value in ids)
    assert sequences == list(range(1, 301))


def test_module_singleton_instance_exists() -> None:
    assert isinstance(bus_id_manager, BusIdManager)
