from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError, replace
from datetime import datetime, timedelta, timezone

import pytest
from event_bus.bus.ack_manager import AckManager, AckTracker, _ack_manager
from event_bus.bus.models import DeliveryReceipt


def _receipt(event_id: str, subscriber_id: str = "alpha", ack_required: bool = True) -> DeliveryReceipt:
    return DeliveryReceipt(
        event_id=event_id,
        subscriber_id=subscriber_id,
        delivered_at=datetime.now(timezone.utc).isoformat(),
        ack_required=ack_required,
        acked=False,
    )


def _seed_pending(manager: AckManager, event_id: str, subscriber_id: str = "alpha") -> tuple[str, str]:
    manager.track(_receipt(event_id=event_id, subscriber_id=subscriber_id, ack_required=True))
    return (event_id, subscriber_id)


def test_ack_tracker_is_frozen() -> None:
    tracker = AckTracker("EVT-20260220-001", "alpha", datetime.now(timezone.utc))
    with pytest.raises(FrozenInstanceError):
        tracker.status = "acked"  # type: ignore[misc]


def test_ack_tracker_validation_rejects_bad_inputs() -> None:
    with pytest.raises(ValueError, match="status"):
        AckTracker("EVT-20260220-002", "alpha", datetime.now(timezone.utc), status="bad")
    with pytest.raises(ValueError, match="timezone-aware"):
        AckTracker("EVT-20260220-003", "alpha", datetime.now())


def test_track_adds_pending_for_ack_required_receipt() -> None:
    manager = AckManager()
    manager.track(_receipt(event_id="EVT-20260220-004", ack_required=True))
    pending = manager.get_pending()
    assert len(pending) == 1
    assert pending[0].event_id == "EVT-20260220-004"
    assert pending[0].status == "pending"


def test_track_skips_non_ack_required_receipt() -> None:
    manager = AckManager()
    manager.track(_receipt(event_id="EVT-20260220-005", ack_required=False))
    assert manager.get_pending() == []
    assert manager.get_stats()["total_tracked"] == 0


def test_track_overwrites_existing_key_with_latest_tracker() -> None:
    manager = AckManager()
    receipt = _receipt(event_id="EVT-20260220-006", subscriber_id="alpha", ack_required=True)
    manager.track(receipt, timeout_seconds=30.0)
    manager.track(receipt, timeout_seconds=300.0)
    pending = manager.get_pending()
    assert len(pending) == 1
    assert pending[0].timeout_seconds == 300.0


def test_acknowledge_marks_tracker_as_acked() -> None:
    manager = AckManager()
    _seed_pending(manager, "EVT-20260220-007")
    tracker = manager.acknowledge("EVT-20260220-007", "alpha")
    assert tracker is not None
    assert tracker.status == "acked"
    assert manager.get_pending() == []


def test_acknowledge_is_idempotent() -> None:
    manager = AckManager()
    _seed_pending(manager, "EVT-20260220-008")
    first = manager.acknowledge("EVT-20260220-008", "alpha")
    second = manager.acknowledge("EVT-20260220-008", "alpha")
    assert first is not None and first.status == "acked"
    assert second is not None and second.status == "acked"


def test_acknowledge_unknown_tracker_returns_none() -> None:
    manager = AckManager()
    assert manager.acknowledge("EVT-20260220-999", "ghost") is None


def test_acknowledge_calls_registry_lifecycle_when_available(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = AckManager()
    _seed_pending(manager, "EVT-20260220-009")

    class FakeLifecycle:
        def __init__(self) -> None:
            self.current_state = "PENDING"
            self.read_calls = 0
            self.ack_calls = 0

        def mark_read(self, reason: str = "") -> str:
            self.read_calls += 1
            self.current_state = "READ"
            return self.current_state

        def acknowledge(self, reason: str = "") -> str:
            self.ack_calls += 1
            self.current_state = "ACKNOWLEDGED"
            return self.current_state

    class FakeRegistry:
        def __init__(self, lifecycle: FakeLifecycle) -> None:
            self._lifecycle = lifecycle

        def get(self, event_id: str) -> FakeLifecycle | None:
            return self._lifecycle if event_id == "EVT-20260220-009" else None

    fake_lifecycle = FakeLifecycle()
    monkeypatch.setattr("phase3.bus.ack_manager._registry", FakeRegistry(fake_lifecycle))
    manager.acknowledge("EVT-20260220-009", "alpha")
    assert fake_lifecycle.read_calls == 1
    assert fake_lifecycle.ack_calls == 1


def test_check_timeouts_marks_expired_pending_tracker() -> None:
    manager = AckManager()
    key = _seed_pending(manager, "EVT-20260220-010")
    with manager._lock:  # noqa: SLF001
        tracker = manager._trackers[key]  # noqa: SLF001
        manager._trackers[key] = replace(  # noqa: SLF001
            tracker,
            created_at=datetime.now(timezone.utc) - timedelta(seconds=601),
            timeout_seconds=300.0,
        )
    timed_out = manager.check_timeouts()
    assert len(timed_out) == 1
    assert timed_out[0].status == "timeout"
    assert manager.get_stats()["timed_out"] == 1


def test_check_timeouts_ignores_non_pending_statuses() -> None:
    manager = AckManager()
    key = _seed_pending(manager, "EVT-20260220-011")
    with manager._lock:  # noqa: SLF001
        tracker = manager._trackers[key]  # noqa: SLF001
        manager._trackers[key] = replace(tracker, status="acked")  # noqa: SLF001
    assert manager.check_timeouts() == []
    assert manager.get_stats()["acked"] == 1


def test_retry_updates_count_last_retry_and_timeout_backoff() -> None:
    manager = AckManager()
    _seed_pending(manager, "EVT-20260220-012")
    retry_1 = manager.retry("EVT-20260220-012", "alpha")
    retry_2 = manager.retry("EVT-20260220-012", "alpha")
    assert retry_1 is not None and retry_1.retry_count == 1
    assert retry_1 is not None and retry_1.timeout_seconds == 600.0
    assert retry_1 is not None and retry_1.last_retry_at is not None
    assert retry_2 is not None and retry_2.retry_count == 2
    assert retry_2 is not None and retry_2.timeout_seconds == 900.0


def test_retry_backoff_is_capped_at_900_seconds() -> None:
    manager = AckManager()
    _seed_pending(manager, "EVT-20260220-013")
    manager.retry("EVT-20260220-013", "alpha")
    manager.retry("EVT-20260220-013", "alpha")
    retry_3 = manager.retry("EVT-20260220-013", "alpha")
    assert retry_3 is not None
    assert retry_3.retry_count == 3
    assert retry_3.timeout_seconds == 900.0


def test_retry_exceeding_max_marks_exhausted_and_returns_none() -> None:
    manager = AckManager()
    _seed_pending(manager, "EVT-20260220-014")
    manager.retry("EVT-20260220-014", "alpha")
    manager.retry("EVT-20260220-014", "alpha")
    manager.retry("EVT-20260220-014", "alpha")
    exhausted = manager.retry("EVT-20260220-014", "alpha")
    assert exhausted is None
    assert manager.get_stats()["exhausted"] == 1
    assert manager.get_pending() == []


def test_retry_on_acked_tracker_returns_same_tracker() -> None:
    manager = AckManager()
    _seed_pending(manager, "EVT-20260220-015")
    manager.acknowledge("EVT-20260220-015", "alpha")
    result = manager.retry("EVT-20260220-015", "alpha")
    assert result is not None
    assert result.status == "acked"
    assert result.retry_count == 0


def test_retry_unknown_tracker_returns_none() -> None:
    manager = AckManager()
    assert manager.retry("EVT-20260220-999", "ghost") is None


def test_get_pending_can_filter_by_subscriber() -> None:
    manager = AckManager()
    _seed_pending(manager, "EVT-20260220-016", subscriber_id="alpha")
    _seed_pending(manager, "EVT-20260220-017", subscriber_id="beta")
    only_alpha = manager.get_pending(subscriber_id="alpha")
    assert len(only_alpha) == 1
    assert only_alpha[0].subscriber_id == "alpha"


def test_get_stats_reports_all_status_counts() -> None:
    manager = AckManager()
    _seed_pending(manager, "EVT-20260220-018", "alpha")
    _seed_pending(manager, "EVT-20260220-019", "alpha")
    _seed_pending(manager, "EVT-20260220-020", "beta")
    _seed_pending(manager, "EVT-20260220-021", "beta")
    manager.acknowledge("EVT-20260220-019", "alpha")
    manager.retry("EVT-20260220-020", "beta")
    manager.retry("EVT-20260220-020", "beta")
    manager.retry("EVT-20260220-020", "beta")
    manager.retry("EVT-20260220-020", "beta")
    key = ("EVT-20260220-021", "beta")
    with manager._lock:  # noqa: SLF001
        tracker = manager._trackers[key]  # noqa: SLF001
        manager._trackers[key] = replace(  # noqa: SLF001
            tracker,
            created_at=datetime.now(timezone.utc) - timedelta(seconds=601),
            timeout_seconds=300.0,
        )
    manager.check_timeouts()
    assert manager.get_stats() == {
        "total_tracked": 4,
        "pending": 1,
        "acked": 1,
        "timed_out": 1,
        "exhausted": 1,
    }


def test_get_pending_returns_deterministic_sorted_order() -> None:
    manager = AckManager()
    _seed_pending(manager, "EVT-20260220-031", "beta")
    _seed_pending(manager, "EVT-20260220-030", "alpha")
    pending = manager.get_pending()
    assert [(item.event_id, item.subscriber_id) for item in pending] == [
        ("EVT-20260220-030", "alpha"),
        ("EVT-20260220-031", "beta"),
    ]


def test_thread_safety_concurrent_track_and_acknowledge() -> None:
    manager = AckManager()
    event_ids = [f"EVT-20260220-{idx:03d}" for idx in range(100, 180)]

    def track_one(event_id: str) -> None:
        manager.track(_receipt(event_id=event_id, ack_required=True))

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(track_one, event_ids))

    def ack_one(event_id: str) -> None:
        manager.acknowledge(event_id, "alpha")

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(ack_one, event_ids))

    stats = manager.get_stats()
    assert stats["total_tracked"] == len(event_ids)
    assert stats["acked"] == len(event_ids)


def test_module_singleton_exists() -> None:
    assert isinstance(_ack_manager, AckManager)
