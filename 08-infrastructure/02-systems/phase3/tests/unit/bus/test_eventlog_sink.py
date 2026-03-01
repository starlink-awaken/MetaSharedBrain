from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import event_bus.bus.eventlog_sink as sink_module
import pytest
from event_bus.bus.dlq import DeadLetterQueue, DlqReason
from event_bus.bus.eventlog_sink import EventLogSink, get_event_log_sink
from event_bus.bus.models import MessageEnvelope, create_envelope
from event_bus.core.constants import MessageType


def _envelope(target: str = "worker.alpha") -> MessageEnvelope:
    return create_envelope(
        message_type=MessageType.TASK_ASSIGNED.value,
        source="router",
        target=target,
        payload={"task_id": "TASK-20260220-001", "ok": True},
    )


def test_persist_message_happy_path_maps_envelope_to_append_event() -> None:
    manager = MagicMock()
    manager.append_event.return_value = "evlog-001"
    sink = EventLogSink(event_log_manager=manager)
    envelope = _envelope()

    persisted = sink.persist_message(
        envelope=envelope,
        state_before="queued",
        state_after="dispatched",
        evidence_refs=("proof:1", "proof:2"),
    )

    assert persisted == "evlog-001"
    manager.append_event.assert_called_once()
    kwargs = manager.append_event.call_args.kwargs
    assert kwargs["event_type"] == envelope.message_type
    assert kwargs["intent_id"] == envelope.intent_id
    assert kwargs["causality_id"] == envelope.event_id
    assert kwargs["payload"]["event_id"] == envelope.event_id
    assert kwargs["payload"]["source"] == envelope.source
    assert kwargs["payload"]["target"] == envelope.target
    assert kwargs["payload"]["payload"] == dict(envelope.payload)
    assert kwargs["payload"]["state_before"] == "queued"
    assert kwargs["payload"]["state_after"] == "dispatched"
    assert kwargs["payload"]["evidence_refs"] == ("proof:1", "proof:2")


def test_persist_message_defaults_evidence_refs_to_empty_tuple() -> None:
    manager = MagicMock()
    manager.append_event.return_value = "evlog-001"
    sink = EventLogSink(event_log_manager=manager)

    sink.persist_message(_envelope(), "queued", "delivered")

    kwargs = manager.append_event.call_args.kwargs
    assert kwargs["payload"]["evidence_refs"] == ()


def test_persist_message_rejects_non_envelope_without_raising() -> None:
    manager = MagicMock()
    sink = EventLogSink(event_log_manager=manager)

    persisted = sink.persist_message(  # type: ignore[arg-type]
        envelope="bad",
        state_before="queued",
        state_after="delivered",
    )

    assert persisted == ""
    manager.append_event.assert_not_called()


@pytest.mark.parametrize("before,after", [(None, "ok"), ("ok", None), ("", "ok"), ("ok", "")])
def test_persist_message_rejects_invalid_state_strings(before: object, after: object) -> None:
    manager = MagicMock()
    sink = EventLogSink(event_log_manager=manager)

    persisted = sink.persist_message(  # type: ignore[arg-type]
        envelope=_envelope(),
        state_before=before,
        state_after=after,
    )

    assert persisted == ""
    manager.append_event.assert_not_called()


def test_persist_message_swallow_manager_errors_and_count_stats() -> None:
    manager = MagicMock()
    manager.append_event.side_effect = RuntimeError("db offline")
    sink = EventLogSink(event_log_manager=manager)

    persisted = sink.persist_message(_envelope(), "queued", "delivered")

    assert persisted == ""
    assert sink.get_stats()["errors"] == 1
    assert sink.get_stats()["total_persisted"] == 0


def test_persist_message_invalid_returned_event_id_counts_error() -> None:
    manager = MagicMock()
    manager.append_event.return_value = None
    sink = EventLogSink(event_log_manager=manager)

    persisted = sink.persist_message(_envelope(), "queued", "delivered")

    assert persisted == ""
    assert sink.get_stats()["errors"] == 1


def test_persist_state_change_uses_empty_evidence_refs() -> None:
    manager = MagicMock()
    manager.append_event.return_value = "evlog-002"
    sink = EventLogSink(event_log_manager=manager)

    persisted = sink.persist_state_change(_envelope(), old_state="pending", new_state="acked")

    assert persisted == "evlog-002"
    kwargs = manager.append_event.call_args.kwargs
    assert kwargs["payload"]["state_before"] == "pending"
    assert kwargs["payload"]["state_after"] == "acked"
    assert kwargs["payload"]["evidence_refs"] == ()


def test_persist_dlq_entry_happy_path_records_dlq_metadata() -> None:
    manager = MagicMock()
    manager.append_event.return_value = "evlog-dlq-001"
    sink = EventLogSink(event_log_manager=manager)
    dlq = DeadLetterQueue()
    entry = dlq.add(
        envelope=_envelope(),
        reason=DlqReason.ERROR.value,
        reason_detail="handler failed",
        retry_history=[{"attempt": 1, "at": 1.23, "error": "timeout"}],
        source_subscriber_id="subscriber.alpha",
    )

    persisted = sink.persist_dlq_entry(entry)

    assert persisted == "evlog-dlq-001"
    kwargs = manager.append_event.call_args.kwargs
    assert kwargs["event_type"] == "DLQ_ENTRY"
    assert kwargs["causality_id"] == entry.envelope.event_id
    assert kwargs["payload"]["state_after"] == "dlq"
    assert kwargs["payload"]["payload"]["dlq_entry_id"] == entry.entry_id
    assert kwargs["payload"]["payload"]["dlq_reason"] == DlqReason.ERROR.value


def test_persist_dlq_entry_rejects_missing_envelope() -> None:
    manager = MagicMock()
    sink = EventLogSink(event_log_manager=manager)

    persisted = sink.persist_dlq_entry(SimpleNamespace(reason="error"))

    assert persisted == ""
    manager.append_event.assert_not_called()


def test_persist_dlq_entry_swallow_manager_exception() -> None:
    manager = MagicMock()
    manager.append_event.side_effect = ValueError("boom")
    sink = EventLogSink(event_log_manager=manager)
    entry = DeadLetterQueue().add(_envelope(), DlqReason.ERROR.value, "handler failed")

    persisted = sink.persist_dlq_entry(entry)

    assert persisted == ""
    assert sink.get_stats()["errors"] == 1


def test_get_stats_initial_values() -> None:
    sink = EventLogSink(event_log_manager=MagicMock())

    assert sink.get_stats() == {
        "total_persisted": 0,
        "errors": 0,
        "last_persisted_at": None,
    }


def test_get_stats_updates_after_successful_persist() -> None:
    manager = MagicMock()
    manager.append_event.return_value = "evlog-003"
    sink = EventLogSink(event_log_manager=manager)

    sink.persist_message(_envelope(), "queued", "delivered")

    stats = sink.get_stats()
    assert stats["total_persisted"] == 1
    assert stats["errors"] == 0
    assert isinstance(stats["last_persisted_at"], str)


def test_get_event_log_sink_returns_singleton_instance() -> None:
    with patch.object(sink_module, "_sink", None):
        first = get_event_log_sink()
        second = get_event_log_sink()

    assert isinstance(first, EventLogSink)
    assert first is second


def test_get_event_log_sink_thread_safe_singleton() -> None:
    with patch.object(sink_module, "_sink", None):
        with ThreadPoolExecutor(max_workers=12) as executor:
            instances = list(executor.map(lambda _: get_event_log_sink(), range(100)))

    first = instances[0]
    assert all(item is first for item in instances)


def test_lazy_default_manager_initializes_once() -> None:
    manager = MagicMock()
    manager.append_event.side_effect = ["evlog-1", "evlog-2"]
    sink = EventLogSink()

    with patch("memory.event_log.EventLogManager", return_value=manager) as manager_ctor:
        first = sink.persist_message(_envelope(), "queued", "sent")
        second = sink.persist_message(_envelope(), "sent", "acked")

    assert first == "evlog-1"
    assert second == "evlog-2"
    assert manager_ctor.call_count == 1


def test_persist_message_thread_safe_stats_consistent() -> None:
    manager = MagicMock()
    manager.append_event.side_effect = [f"evlog-{index}" for index in range(120)]
    sink = EventLogSink(event_log_manager=manager)

    def persist(index: int) -> str:
        envelope = _envelope(target=f"worker-{index:03d}")
        return sink.persist_message(envelope, "queued", "delivered")

    with ThreadPoolExecutor(max_workers=16) as executor:
        persisted_ids = list(executor.map(persist, range(120)))

    assert all(item.startswith("evlog-") for item in persisted_ids)
    assert sink.get_stats()["total_persisted"] == 120
    assert sink.get_stats()["errors"] == 0
