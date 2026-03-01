from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError
from datetime import datetime

import pytest
from event_bus.bus.state_machine import (
    InvalidTransitionError,
    MessageLifecycle,
    MessageLifecycleRegistry,
    MessageStateChange,
)


def test_message_lifecycle_full_flow() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-101")

    assert lifecycle.current_state == "PENDING"
    assert lifecycle.mark_read() == "READ"
    assert lifecycle.acknowledge() == "ACKNOWLEDGED"
    assert lifecycle.archive() == "ARCHIVED"
    assert lifecycle.is_terminal is True


def test_invalid_transition_pending_to_acknowledged_raises() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-102")

    with pytest.raises(InvalidTransitionError):
        lifecycle.acknowledge()


def test_invalid_transition_pending_to_archived_raises() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-103")

    with pytest.raises(InvalidTransitionError):
        lifecycle.archive()


def test_invalid_transition_read_to_pending_raises() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-104")
    lifecycle.mark_read()

    with pytest.raises(InvalidTransitionError):
        lifecycle._machine.transition("PENDING")


def test_message_state_change_is_frozen() -> None:
    change = MessageStateChange(
        event_id="EVT-20260220-105",
        from_state="PENDING",
        to_state="READ",
        changed_at="2026-02-20T12:00:00+00:00",
        reason="opened",
    )

    with pytest.raises(FrozenInstanceError):
        change.reason = "edited"  # type: ignore[misc]


def test_history_records_all_transitions() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-106")
    lifecycle.mark_read("open")
    lifecycle.acknowledge("received")
    lifecycle.archive("retention")

    history = lifecycle.history
    assert len(history) == 3
    assert history[0].from_state == "PENDING"
    assert history[0].to_state == "READ"
    assert history[1].from_state == "READ"
    assert history[1].to_state == "ACKNOWLEDGED"
    assert history[2].from_state == "ACKNOWLEDGED"
    assert history[2].to_state == "ARCHIVED"


def test_history_property_returns_immutable_copy() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-107")
    lifecycle.mark_read()

    history = lifecycle.history
    with pytest.raises(AttributeError):
        history.append("x")  # type: ignore[attr-defined]


def test_current_state_updates_correctly() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-108")

    assert lifecycle.current_state == "PENDING"
    lifecycle.mark_read()
    assert lifecycle.current_state == "READ"
    lifecycle.acknowledge()
    assert lifecycle.current_state == "ACKNOWLEDGED"


def test_is_terminal_false_in_pending() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-109")
    assert lifecycle.is_terminal is False


def test_is_terminal_false_in_read() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-110")
    lifecycle.mark_read()
    assert lifecycle.is_terminal is False


def test_is_terminal_false_in_acknowledged() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-111")
    lifecycle.mark_read()
    lifecycle.acknowledge()
    assert lifecycle.is_terminal is False


def test_is_terminal_true_in_archived() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-112")
    lifecycle.mark_read()
    lifecycle.acknowledge()
    lifecycle.archive()
    assert lifecycle.is_terminal is True


def test_register_creates_new_lifecycle() -> None:
    registry = MessageLifecycleRegistry()
    lifecycle = registry.register("EVT-20260220-113")

    assert isinstance(lifecycle, MessageLifecycle)
    assert lifecycle.current_state == "PENDING"


def test_get_returns_registered_lifecycle() -> None:
    registry = MessageLifecycleRegistry()
    lifecycle = registry.register("EVT-20260220-114")

    assert registry.get("EVT-20260220-114") is lifecycle


def test_get_returns_none_for_unknown_event() -> None:
    registry = MessageLifecycleRegistry()

    assert registry.get("EVT-20260220-999") is None


def test_get_or_register_creates_when_missing() -> None:
    registry = MessageLifecycleRegistry()

    lifecycle = registry.get_or_register("EVT-20260220-115")
    assert lifecycle.current_state == "PENDING"
    assert registry.get("EVT-20260220-115") is lifecycle


def test_get_or_register_returns_existing_instance() -> None:
    registry = MessageLifecycleRegistry()
    first = registry.get_or_register("EVT-20260220-116")
    second = registry.get_or_register("EVT-20260220-116")

    assert first is second


def test_remove_returns_true_for_existing() -> None:
    registry = MessageLifecycleRegistry()
    registry.register("EVT-20260220-117")

    assert registry.remove("EVT-20260220-117") is True


def test_remove_returns_false_for_unknown() -> None:
    registry = MessageLifecycleRegistry()

    assert registry.remove("EVT-20260220-118") is False


def test_active_count_excludes_terminal_lifecycles() -> None:
    registry = MessageLifecycleRegistry()
    active = registry.register("EVT-20260220-119")
    archived = registry.register("EVT-20260220-120")
    archived.mark_read()
    archived.acknowledge()
    archived.archive()

    assert active.current_state == "PENDING"
    assert archived.current_state == "ARCHIVED"
    assert registry.active_count == 1


def test_all_states_returns_current_state_mapping() -> None:
    registry = MessageLifecycleRegistry()
    first = registry.register("EVT-20260220-121")
    second = registry.register("EVT-20260220-122")
    first.mark_read()
    second.mark_read()
    second.acknowledge()

    assert registry.all_states() == {
        "EVT-20260220-121": "READ",
        "EVT-20260220-122": "ACKNOWLEDGED",
    }


def test_thread_safety_concurrent_register_and_get() -> None:
    registry = MessageLifecycleRegistry()
    event_ids = [f"EVT-20260220-{index:03d}" for index in range(200, 260)]

    def register_and_read(event_id: str) -> MessageLifecycle | None:
        registry.register(event_id)
        return registry.get(event_id)

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(register_and_read, event_ids))

    assert len(results) == len(event_ids)
    assert all(result is not None for result in results)
    assert len(registry.all_states()) == len(event_ids)


def test_mark_read_reason_records_in_history() -> None:
    lifecycle = MessageLifecycle(event_id="EVT-20260220-123")

    lifecycle.mark_read(reason="opened_by_worker")
    history = lifecycle.history

    assert len(history) == 1
    assert history[0].reason == "opened_by_worker"
    datetime.fromisoformat(history[0].changed_at)
