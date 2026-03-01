from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError

import pytest
from event_bus.bus.dlq import DeadLetterQueue, DlqReason, _dlq
from event_bus.bus.models import MessageEnvelope, create_envelope
from event_bus.core.constants import MessageType


def _envelope(target: str = "alpha") -> MessageEnvelope:
    return create_envelope(
        message_type=MessageType.TASK_ASSIGNED.value,
        source="router",
        target=target,
        payload={"task_id": "TASK-20260220-001", "ok": True},
    )


def test_add_entry_accepts_all_reason_types() -> None:
    dlq = DeadLetterQueue()
    reasons = [reason.value for reason in DlqReason]

    for index, reason in enumerate(reasons):
        entry = dlq.add(
            envelope=_envelope(target=f"sub-{index}"),
            reason=reason,
            reason_detail=f"failure-{reason}",
        )
        assert entry.reason == reason

    assert dlq.size == len(reasons)


def test_add_preserves_original_envelope_reference_for_lineage() -> None:
    dlq = DeadLetterQueue()
    envelope = _envelope()

    entry = dlq.add(envelope, DlqReason.ERROR.value, "handler failed")

    assert entry.envelope is envelope


def test_add_generates_unique_dlq_entry_ids() -> None:
    dlq = DeadLetterQueue()
    first = dlq.add(_envelope(), DlqReason.TIMEOUT.value, "ack timeout")
    second = dlq.add(_envelope(), DlqReason.TIMEOUT.value, "ack timeout")

    assert first.entry_id.startswith("DLQ-")
    assert second.entry_id.startswith("DLQ-")
    assert first.entry_id != second.entry_id


def test_add_rejects_invalid_reason() -> None:
    dlq = DeadLetterQueue()

    with pytest.raises(ValueError, match="reason must be one of"):
        dlq.add(_envelope(), "invalid", "bad reason")


def test_get_entry_by_id_found() -> None:
    dlq = DeadLetterQueue()
    entry = dlq.add(_envelope(), DlqReason.UNDELIVERABLE.value, "route miss")

    fetched = dlq.get(entry.entry_id)

    assert fetched is entry


def test_get_entry_by_id_not_found() -> None:
    dlq = DeadLetterQueue()
    assert dlq.get("DLQ-0-000001") is None


def test_list_entries_without_filter_returns_all() -> None:
    dlq = DeadLetterQueue()
    first = dlq.add(_envelope(), DlqReason.TIMEOUT.value, "ack timeout")
    second = dlq.add(_envelope(), DlqReason.ERROR.value, "processing failed")

    entries = dlq.list_entries()

    assert {item.entry_id for item in entries} == {first.entry_id, second.entry_id}


def test_list_entries_with_reason_filter_only_returns_matches() -> None:
    dlq = DeadLetterQueue()
    timeout_entry = dlq.add(_envelope(), DlqReason.TIMEOUT.value, "timeout")
    dlq.add(_envelope(), DlqReason.ERROR.value, "error")

    entries = dlq.list_entries(reason=DlqReason.TIMEOUT.value)

    assert len(entries) == 1
    assert entries[0].entry_id == timeout_entry.entry_id


def test_list_entries_respects_limit() -> None:
    dlq = DeadLetterQueue()
    for _ in range(5):
        dlq.add(_envelope(), DlqReason.ERROR.value, "failed")

    entries = dlq.list_entries(limit=2)

    assert len(entries) == 2


def test_list_entries_rejects_invalid_filter_reason() -> None:
    dlq = DeadLetterQueue()

    with pytest.raises(ValueError, match="reason must be one of"):
        dlq.list_entries(reason="unknown")


def test_list_entries_rejects_invalid_limit() -> None:
    dlq = DeadLetterQueue()

    with pytest.raises(ValueError, match="limit must be a positive integer"):
        dlq.list_entries(limit=0)


def test_remove_existing_entry_returns_true() -> None:
    dlq = DeadLetterQueue()
    entry = dlq.add(_envelope(), DlqReason.REJECTED.value, "policy rejected")

    removed = dlq.remove(entry.entry_id)

    assert removed is True
    assert dlq.get(entry.entry_id) is None


def test_remove_missing_entry_returns_false() -> None:
    dlq = DeadLetterQueue()
    assert dlq.remove("DLQ-0-000001") is False


def test_size_tracks_add_and_remove_operations() -> None:
    dlq = DeadLetterQueue()
    a = dlq.add(_envelope(), DlqReason.TIMEOUT.value, "timeout")
    b = dlq.add(_envelope(), DlqReason.ERROR.value, "error")
    assert dlq.size == 2

    dlq.remove(a.entry_id)
    assert dlq.size == 1

    dlq.remove(b.entry_id)
    assert dlq.size == 0


def test_clear_purges_all_entries() -> None:
    dlq = DeadLetterQueue()
    dlq.add(_envelope(), DlqReason.TIMEOUT.value, "timeout")
    dlq.add(_envelope(), DlqReason.ERROR.value, "error")

    dlq.clear()

    assert dlq.size == 0
    assert dlq.list_entries() == []


def test_get_stats_reports_reason_counts() -> None:
    dlq = DeadLetterQueue()
    dlq.add(_envelope(), DlqReason.TIMEOUT.value, "timeout")
    dlq.add(_envelope(), DlqReason.TIMEOUT.value, "timeout")
    dlq.add(_envelope(), DlqReason.EXHAUSTED.value, "retries exhausted")

    stats = dlq.get_stats()

    assert stats == {
        "error": 0,
        "exhausted": 1,
        "rejected": 0,
        "timeout": 2,
        "undeliverable": 0,
    }


def test_entry_is_frozen_immutable() -> None:
    dlq = DeadLetterQueue()
    entry = dlq.add(_envelope(), DlqReason.ERROR.value, "boom")

    with pytest.raises(FrozenInstanceError):
        entry.reason = DlqReason.TIMEOUT.value  # type: ignore[misc]


def test_retry_history_is_stored_as_immutable_tuple_and_copied() -> None:
    dlq = DeadLetterQueue()
    original_retry_history = [{"attempt": 1, "at": 1.0, "error": "socket timeout"}]

    entry = dlq.add(
        _envelope(),
        DlqReason.EXHAUSTED.value,
        "max retries reached",
        retry_history=original_retry_history,
    )
    original_retry_history.append({"attempt": 2, "at": 2.0, "error": "later mutation"})

    assert isinstance(entry.retry_history, tuple)
    assert len(entry.retry_history) == 1
    with pytest.raises(TypeError):
        entry.retry_history[0] = {"attempt": 9, "at": 9.0, "error": "mutate"}  # type: ignore[index]


def test_multiple_entries_can_reference_same_envelope_for_different_subscribers() -> None:
    dlq = DeadLetterQueue()
    envelope = _envelope(target="alpha")

    entry_alpha = dlq.add(
        envelope,
        DlqReason.ERROR.value,
        "subscriber alpha failed",
        source_subscriber_id="alpha",
    )
    entry_beta = dlq.add(
        envelope,
        DlqReason.ERROR.value,
        "subscriber beta failed",
        source_subscriber_id="beta",
    )

    assert entry_alpha.envelope is envelope
    assert entry_beta.envelope is envelope
    assert entry_alpha.entry_id != entry_beta.entry_id
    assert dlq.size == 2


def test_thread_safety_concurrent_adds_keep_all_entries() -> None:
    dlq = DeadLetterQueue()
    total = 120

    def add_one(index: int) -> str:
        entry = dlq.add(
            envelope=_envelope(target=f"sub-{index:03d}"),
            reason=DlqReason.ERROR.value,
            reason_detail="concurrent error",
        )
        return entry.entry_id

    with ThreadPoolExecutor(max_workers=12) as executor:
        entry_ids = list(executor.map(add_one, range(total)))

    assert dlq.size == total
    assert len(set(entry_ids)) == total
    assert dlq.get_stats()[DlqReason.ERROR.value] == total


def test_module_singleton_exists() -> None:
    assert isinstance(_dlq, DeadLetterQueue)
