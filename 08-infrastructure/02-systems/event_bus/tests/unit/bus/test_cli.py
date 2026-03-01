from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import event_bus.bus.cli as cli
from event_bus.core.constants import MessageType


def _envelope(
    event_id: str = "EVT-20260220-001", message_type: str | None = None
) -> SimpleNamespace:
    return SimpleNamespace(
        event_id=event_id,
        message_type=message_type or MessageType.TASK_ASSIGNED.value,
    )


def _entry(
    entry_id: str,
    message_type: str = MessageType.TASK_ASSIGNED.value,
    reason: str = "error",
) -> SimpleNamespace:
    return SimpleNamespace(
        entry_id=entry_id,
        envelope=_envelope(event_id=f"EVT-{entry_id[-3:]}", message_type=message_type),
        reason=reason,
        reason_detail="failure",
        created_at=123.0,
    )


def _pending(event_id: str, subscriber_id: str = "alpha") -> SimpleNamespace:
    return SimpleNamespace(
        event_id=event_id,
        subscriber_id=subscriber_id,
        status="pending",
        retry_count=0,
        timeout_seconds=300.0,
    )


def test_bus_publish_success_returns_ok_payload() -> None:
    router = MagicMock()
    router.publish = None
    router.route.return_value = [SimpleNamespace(subscriber_id="alpha")]

    with (
        patch.object(cli, "create_envelope", return_value=_envelope("EVT-20260220-101")),
        patch.object(cli, "_get_router", return_value=router),
    ):
        result = cli.bus_publish(
            message_type=MessageType.TASK_ASSIGNED.value,
            source="worker",
            target="alpha",
            payload={"ok": True},
            channel="task.*",
        )

    assert result == {"status": "ok", "event_id": "EVT-20260220-101", "channel": "task.*"}


def test_bus_publish_invalid_message_type_returns_1001() -> None:
    result = cli.bus_publish("NOT_VALID", "worker", "alpha", {"ok": True})
    assert result == {"status": "error", "code": 1001, "message": "invalid_message_type"}


def test_bus_publish_invalid_channel_returns_1002() -> None:
    result = cli.bus_publish(
        MessageType.TASK_ASSIGNED.value,
        "worker",
        "alpha",
        {"ok": True},
        channel="invalid.*",
    )
    assert result == {"status": "error", "code": 1002, "message": "invalid_channel"}


def test_bus_publish_router_returns_no_receipts_returns_1004() -> None:
    router = MagicMock()
    router.publish = None
    router.route.return_value = []
    with (
        patch.object(cli, "create_envelope", return_value=_envelope("EVT-20260220-102")),
        patch.object(cli, "_get_router", return_value=router),
    ):
        result = cli.bus_publish(MessageType.TASK_ASSIGNED.value, "worker", "alpha", {"ok": True})
    assert result == {"status": "error", "code": 1004, "message": "no_subscribers"}


def test_bus_publish_router_exception_returns_1003() -> None:
    router = MagicMock()
    router.publish = None
    router.route.side_effect = RuntimeError("boom")
    with (
        patch.object(cli, "create_envelope", return_value=_envelope("EVT-20260220-103")),
        patch.object(cli, "_get_router", return_value=router),
    ):
        result = cli.bus_publish(MessageType.TASK_ASSIGNED.value, "worker", "alpha", {"ok": True})
    assert result["status"] == "error"
    assert result["code"] == 1003
    assert result["message"].startswith("router_error")


def test_bus_publish_prefers_publish_method_when_available() -> None:
    router = MagicMock()
    router.publish.return_value = [SimpleNamespace(subscriber_id="alpha")]
    router.route.return_value = []
    with (
        patch.object(cli, "create_envelope", return_value=_envelope("EVT-20260220-104")),
        patch.object(cli, "_get_router", return_value=router),
    ):
        result = cli.bus_publish(MessageType.TASK_ASSIGNED.value, "worker", "alpha", {"ok": True})

    assert result["status"] == "ok"
    router.publish.assert_called_once()
    router.route.assert_not_called()


def test_bus_status_with_all_channels_non_verbose() -> None:
    telemetry = MagicMock()
    telemetry.get_all_metrics.return_value = {
        "task.*": SimpleNamespace(channel="task.*", total_published=2),
        "rfc.*": SimpleNamespace(channel="rfc.*", total_published=1),
    }
    telemetry.get_summary.return_value = {"total_published": 3}
    ack = MagicMock()
    ack.get_pending.return_value = [_pending("EVT-1"), _pending("EVT-2")]
    ack.get_stats.return_value = {"pending": 2}
    dlq = MagicMock()
    dlq.size = 5
    dlq.get_stats.return_value = {"error": 5}
    sink = MagicMock()
    sink.get_stats.return_value = {"total_persisted": 10}

    with (
        patch.object(cli, "_get_telemetry", return_value=telemetry),
        patch.object(cli, "_get_ack_manager", return_value=ack),
        patch.object(cli, "_get_dlq", return_value=dlq),
        patch.object(cli, "_get_event_log_sink", return_value=sink),
    ):
        result = cli.bus_status()

    assert result["status"] == "ok"
    assert result["pending_acks"] == 2
    assert result["dlq_size"] == 5
    assert "pending_ack_details" not in result
    assert set(result["channels"]) == {"task.*", "rfc.*"}


def test_bus_status_channel_and_verbose() -> None:
    telemetry = MagicMock()
    telemetry.get_channel_metrics.return_value = SimpleNamespace(
        channel="task.*", total_published=1
    )
    telemetry.get_summary.return_value = {"total_published": 1}
    ack = MagicMock()
    ack.get_pending.return_value = [_pending("EVT-1", "alpha")]
    ack.get_stats.return_value = {"pending": 1}
    dlq = MagicMock()
    dlq.size = 0
    dlq.get_stats.return_value = {"error": 0}
    sink = MagicMock()
    sink.get_stats.return_value = {"total_persisted": 1}

    with (
        patch.object(cli, "_get_telemetry", return_value=telemetry),
        patch.object(cli, "_get_ack_manager", return_value=ack),
        patch.object(cli, "_get_dlq", return_value=dlq),
        patch.object(cli, "_get_event_log_sink", return_value=sink),
    ):
        result = cli.bus_status(channel="task.*", verbose=True)

    assert result["status"] == "ok"
    assert set(result["channels"]) == {"task.*"}
    assert len(result["pending_ack_details"]) == 1
    assert result["pending_ack_details"][0]["subscriber_id"] == "alpha"


def test_bus_status_invalid_channel_returns_1002() -> None:
    result = cli.bus_status(channel="invalid.*")
    assert result == {"status": "error", "code": 1002, "message": "invalid_channel"}


def test_bus_status_unexpected_error_returns_error_dict() -> None:
    with patch.object(cli, "_get_telemetry", side_effect=RuntimeError("boom")):
        result = cli.bus_status()
    assert result["status"] == "error"
    assert result["code"] == 1003


def test_bus_replay_specific_entry_success() -> None:
    entry = _entry("DLQ-20260220-001")
    dlq = MagicMock()
    dlq.get.return_value = entry
    router = MagicMock()
    router.publish = None
    router.route.return_value = [SimpleNamespace(subscriber_id="alpha")]

    with (
        patch.object(cli, "_get_dlq", return_value=dlq),
        patch.object(cli, "_get_router", return_value=router),
    ):
        result = cli.bus_replay(entry_id=entry.entry_id)

    assert result["status"] == "ok"
    assert result["replayed"] == 1
    assert result["failed"] == 0
    dlq.remove.assert_called_once_with(entry.entry_id)


def test_bus_replay_specific_entry_not_found_returns_2001() -> None:
    dlq = MagicMock()
    dlq.get.return_value = None
    with (
        patch.object(cli, "_get_dlq", return_value=dlq),
        patch.object(cli, "_get_router", return_value=MagicMock()),
    ):
        result = cli.bus_replay(entry_id="DLQ-missing")
    assert result == {"status": "error", "code": 2001, "message": "entry_not_found"}


def test_bus_replay_specific_entry_no_receipts_returns_2002() -> None:
    entry = _entry("DLQ-20260220-002")
    dlq = MagicMock()
    dlq.get.return_value = entry
    router = MagicMock()
    router.publish = None
    router.route.return_value = []

    with (
        patch.object(cli, "_get_dlq", return_value=dlq),
        patch.object(cli, "_get_router", return_value=router),
    ):
        result = cli.bus_replay(entry_id=entry.entry_id)

    assert result == {"status": "error", "code": 2002, "message": "replay_failed"}


def test_bus_replay_specific_entry_exception_returns_2002() -> None:
    entry = _entry("DLQ-20260220-003")
    dlq = MagicMock()
    dlq.get.return_value = entry
    router = MagicMock()
    router.publish = None
    router.route.side_effect = RuntimeError("boom")
    with (
        patch.object(cli, "_get_dlq", return_value=dlq),
        patch.object(cli, "_get_router", return_value=router),
    ):
        result = cli.bus_replay(entry_id=entry.entry_id)
    assert result["status"] == "error"
    assert result["code"] == 2002
    assert result["message"].startswith("replay_failed")


def test_bus_replay_invalid_channel_returns_2003() -> None:
    result = cli.bus_replay(channel="invalid.*")
    assert result == {"status": "error", "code": 2003, "message": "invalid_channel"}


def test_bus_replay_list_only_when_no_filters() -> None:
    entries = [_entry("DLQ-20260220-011"), _entry("DLQ-20260220-012")]
    dlq = MagicMock()
    dlq.list_entries.return_value = entries

    with (
        patch.object(cli, "_get_dlq", return_value=dlq),
        patch.object(cli, "_get_router", return_value=MagicMock()),
    ):
        result = cli.bus_replay(max_entries=2)

    assert result["status"] == "ok"
    assert result["replayed"] == 0
    assert result["failed"] == 0
    assert len(result["entries"]) == 2


def test_bus_replay_by_channel_replays_matching_entries() -> None:
    entries = [
        _entry("DLQ-20260220-021", message_type=MessageType.TASK_ASSIGNED.value),
        _entry("DLQ-20260220-022", message_type=MessageType.RFC_SUBMITTED.value),
    ]
    dlq = MagicMock()
    dlq.list_entries.return_value = entries
    router = MagicMock()
    router.publish = None
    router.route.return_value = [SimpleNamespace(subscriber_id="alpha")]

    with (
        patch.object(cli, "_get_dlq", return_value=dlq),
        patch.object(cli, "_get_router", return_value=router),
    ):
        result = cli.bus_replay(channel="task.*")

    assert result["status"] == "ok"
    assert result["replayed"] == 1
    assert result["failed"] == 0
    assert len(result["entries"]) == 1
    assert result["entries"][0]["channel"] == "task.*"


def test_bus_replay_by_channel_counts_failed_entries() -> None:
    entries = [_entry("DLQ-20260220-031"), _entry("DLQ-20260220-032")]
    dlq = MagicMock()
    dlq.list_entries.return_value = entries
    router = MagicMock()
    router.publish = None
    router.route.side_effect = [[SimpleNamespace(subscriber_id="alpha")], []]

    with (
        patch.object(cli, "_get_dlq", return_value=dlq),
        patch.object(cli, "_get_router", return_value=router),
    ):
        result = cli.bus_replay(channel="task.*")

    assert result["status"] == "ok"
    assert result["replayed"] == 1
    assert result["failed"] == 1


def test_bus_reset_without_confirm_returns_3001() -> None:
    result = cli.bus_reset(confirm=False)
    assert result == {"status": "error", "code": 3001, "message": "confirmation_required"}


def test_bus_reset_with_confirm_calls_reset_apis() -> None:
    telemetry = MagicMock()
    dlq = MagicMock()
    ack = MagicMock()

    with (
        patch.object(cli, "_get_telemetry", return_value=telemetry),
        patch.object(cli, "_get_dlq", return_value=dlq),
        patch.object(cli, "_get_ack_manager", return_value=ack),
    ):
        result = cli.bus_reset(confirm=True)

    assert result == {"status": "ok", "reset": ["telemetry", "dlq", "ack_stats"]}
    telemetry.reset.assert_called_once()
    dlq.clear.assert_called_once()
    ack.reset.assert_called_once()


def test_bus_reset_fallback_clears_trackers_when_reset_missing() -> None:
    class LockStub:
        def __enter__(self) -> LockStub:
            return self

        def __exit__(self, exc_type: object, exc: object, tb: object) -> bool:
            return False

    ack = SimpleNamespace(_lock=LockStub(), _trackers={"a": 1})
    with (
        patch.object(cli, "_get_telemetry", return_value=MagicMock()),
        patch.object(cli, "_get_dlq", return_value=MagicMock()),
        patch.object(cli, "_get_ack_manager", return_value=ack),
    ):
        result = cli.bus_reset(confirm=True)

    assert result["status"] == "ok"
    assert ack._trackers == {}


def test_error_maps_are_stable() -> None:
    assert cli.PUBLISH_ERRORS == {
        1001: "invalid_message_type",
        1002: "invalid_channel",
        1003: "router_error",
        1004: "no_subscribers",
    }
    assert cli.REPLAY_ERRORS == {
        2001: "entry_not_found",
        2002: "replay_failed",
        2003: "invalid_channel",
    }
    assert cli.RESET_ERRORS == {3001: "confirmation_required"}
