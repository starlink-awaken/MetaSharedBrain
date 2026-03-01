from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError
from unittest.mock import patch

import pytest
from event_bus.bus.telemetry import BusTelemetry, ChannelMetrics, TelemetryRecord, get_bus_telemetry


def test_telemetry_record_is_frozen() -> None:
    record = TelemetryRecord(
        event_id="EVT-20260220-001",
        channel="task.*",
        message_type="TASK_ASSIGNED",
        published_at=100.0,
    )
    with pytest.raises(FrozenInstanceError):
        record.channel = "rfc.*"  # type: ignore[misc]


def test_channel_metrics_is_frozen() -> None:
    metrics = ChannelMetrics(channel="task.*")
    with pytest.raises(FrozenInstanceError):
        metrics.total_published = 1  # type: ignore[misc]


def test_record_publish_delivery_ack_flow() -> None:
    telemetry = BusTelemetry()
    telemetry.record_publish("EVT-20260220-002", "task.*", "TASK_ASSIGNED", subscriber_count=2)
    telemetry.record_delivery("EVT-20260220-002")
    telemetry.record_ack("EVT-20260220-002")

    metrics = telemetry.get_channel_metrics("task.*")
    assert metrics.total_published == 1
    assert metrics.total_delivered == 1
    assert metrics.total_acknowledged == 1
    assert metrics.delivery_rate == 1.0
    assert metrics.ack_rate == 1.0


def test_record_dlq_updates_channel_metrics() -> None:
    telemetry = BusTelemetry()
    telemetry.record_publish("EVT-20260220-003", "rfc.*", "RFC_SUBMITTED")
    telemetry.record_dlq("EVT-20260220-003")
    metrics = telemetry.get_channel_metrics("rfc.*")
    assert metrics.total_published == 1
    assert metrics.total_dlq == 1


def test_record_methods_ignore_unknown_event_ids() -> None:
    telemetry = BusTelemetry()
    telemetry.record_delivery("EVT-20260220-999")
    telemetry.record_ack("EVT-20260220-999")
    telemetry.record_dlq("EVT-20260220-999")
    summary = telemetry.get_summary()
    assert summary["total_published"] == 0
    assert summary["total_delivered"] == 0


def test_latency_computation_in_milliseconds() -> None:
    telemetry = BusTelemetry()
    with patch("time.time", side_effect=[100.0, 100.25]):
        telemetry.record_publish("EVT-20260220-004", "task.*", "TASK_ASSIGNED")
        telemetry.record_delivery("EVT-20260220-004")
    metrics = telemetry.get_channel_metrics("task.*")
    assert metrics.avg_latency_ms == pytest.approx(250.0)
    assert metrics.p95_latency_ms == pytest.approx(250.0)


def test_delivery_and_ack_rates_partial() -> None:
    telemetry = BusTelemetry()
    telemetry.record_publish("EVT-20260220-005", "task.*", "TASK_ASSIGNED")
    telemetry.record_publish("EVT-20260220-006", "task.*", "TASK_ASSIGNED")
    telemetry.record_delivery("EVT-20260220-005")
    telemetry.record_ack("EVT-20260220-005")

    metrics = telemetry.get_channel_metrics("task.*")
    assert metrics.delivery_rate == pytest.approx(0.5)
    assert metrics.ack_rate == pytest.approx(1.0)


def test_ack_rate_divide_by_zero_safe() -> None:
    telemetry = BusTelemetry()
    telemetry.record_publish("EVT-20260220-007", "task.*", "TASK_ASSIGNED")
    telemetry.record_ack("EVT-20260220-007")
    metrics = telemetry.get_channel_metrics("task.*")
    assert metrics.delivery_rate == 0.0
    assert metrics.ack_rate == 0.0


def test_ring_buffer_overflow_evicts_oldest_record() -> None:
    telemetry = BusTelemetry(max_records=2)
    telemetry.record_publish("EVT-20260220-008", "task.*", "TASK_ASSIGNED")
    telemetry.record_publish("EVT-20260220-009", "task.*", "TASK_ASSIGNED")
    telemetry.record_publish("EVT-20260220-010", "task.*", "TASK_ASSIGNED")

    telemetry.record_delivery("EVT-20260220-008")
    telemetry.record_delivery("EVT-20260220-009")
    telemetry.record_delivery("EVT-20260220-010")

    metrics = telemetry.get_channel_metrics("task.*")
    assert metrics.total_published == 2
    assert metrics.total_delivered == 2


def test_reset_clears_all_records_and_order() -> None:
    telemetry = BusTelemetry()
    telemetry.record_publish("EVT-20260220-011", "task.*", "TASK_ASSIGNED")
    telemetry.record_delivery("EVT-20260220-011")
    telemetry.reset()
    assert telemetry.get_summary()["total_published"] == 0
    assert telemetry.get_channel_metrics("task.*") == ChannelMetrics(channel="task.*")


def test_multiple_channels_are_tracked_independently() -> None:
    telemetry = BusTelemetry()
    telemetry.record_publish("EVT-20260220-012", "task.*", "TASK_ASSIGNED")
    telemetry.record_publish("EVT-20260220-013", "rfc.*", "RFC_SUBMITTED")
    telemetry.record_delivery("EVT-20260220-012")
    telemetry.record_dlq("EVT-20260220-013")

    task_metrics = telemetry.get_channel_metrics("task.*")
    rfc_metrics = telemetry.get_channel_metrics("rfc.*")
    assert task_metrics.total_delivered == 1
    assert rfc_metrics.total_dlq == 1


def test_get_all_metrics_includes_known_channels() -> None:
    telemetry = BusTelemetry()
    metrics = telemetry.get_all_metrics()
    for key in ["task.*", "rfc.*", "squad.*", "gate.*", "kpi.*"]:
        assert key in metrics
        assert metrics[key].channel == key


def test_get_summary_contains_expected_keys() -> None:
    telemetry = BusTelemetry()
    telemetry.record_publish("EVT-20260220-014", "task.*", "TASK_ASSIGNED")
    summary = telemetry.get_summary()
    assert set(summary.keys()) == {
        "total_published",
        "total_delivered",
        "total_acknowledged",
        "total_dlq",
        "avg_latency_ms",
        "p95_latency_ms",
        "delivery_rate",
        "ack_rate",
        "active_channels",
        "max_records",
    }


def test_p95_latency_uses_known_dataset() -> None:
    telemetry = BusTelemetry()
    timeline = [
        1.0,
        1.010,
        2.0,
        2.020,
        3.0,
        3.030,
        4.0,
        4.040,
        5.0,
        5.050,
        6.0,
        6.060,
        7.0,
        7.070,
        8.0,
        8.080,
        9.0,
        9.090,
        10.0,
        10.100,
    ]
    with patch("time.time", side_effect=timeline):
        for idx in range(10):
            event_id = f"EVT-20260220-{100 + idx:03d}"
            telemetry.record_publish(event_id, "task.*", "TASK_ASSIGNED")
            telemetry.record_delivery(event_id)
    metrics = telemetry.get_channel_metrics("task.*")
    assert metrics.p95_latency_ms == pytest.approx(100.0)


def test_thread_safety_under_concurrent_publish_and_delivery() -> None:
    telemetry = BusTelemetry(max_records=500)
    event_ids = [f"EVT-20260220-{idx:03d}" for idx in range(200, 350)]

    def publish_one(event_id: str) -> None:
        telemetry.record_publish(event_id, "task.*", "TASK_ASSIGNED")

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(publish_one, event_ids))

    def deliver_one(event_id: str) -> None:
        telemetry.record_delivery(event_id)

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(deliver_one, event_ids))

    metrics = telemetry.get_channel_metrics("task.*")
    assert metrics.total_published == len(event_ids)
    assert metrics.total_delivered == len(event_ids)


def test_singleton_factory_returns_same_instance() -> None:
    import event_bus.bus.telemetry as telemetry_module

    telemetry_module._telemetry = None
    first = get_bus_telemetry()
    second = get_bus_telemetry()
    assert first is second


def test_record_publish_invalid_inputs_do_not_raise() -> None:
    telemetry = BusTelemetry()
    telemetry.record_publish("", "task.*", "TASK_ASSIGNED")
    telemetry.record_publish("EVT-20260220-015", "", "TASK_ASSIGNED")
    telemetry.record_publish("EVT-20260220-016", "task.*", "")
    assert telemetry.get_summary()["total_published"] == 0


def test_duplicate_event_publish_updates_latest_metadata() -> None:
    telemetry = BusTelemetry()
    telemetry.record_publish("EVT-20260220-017", "task.*", "TASK_ASSIGNED", subscriber_count=1)
    telemetry.record_publish("EVT-20260220-017", "rfc.*", "RFC_SUBMITTED", subscriber_count=4)

    task_metrics = telemetry.get_channel_metrics("task.*")
    rfc_metrics = telemetry.get_channel_metrics("rfc.*")
    assert task_metrics.total_published == 0
    assert rfc_metrics.total_published == 1


def test_max_records_validation() -> None:
    with pytest.raises(ValueError, match="positive integer"):
        BusTelemetry(max_records=0)
