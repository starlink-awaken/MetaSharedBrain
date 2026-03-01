from __future__ import annotations

import threading
import time
from dataclasses import FrozenInstanceError
from unittest.mock import patch

import pytest
from event_bus.squads.telemetry import SquadMetrics, SquadTelemetry, get_squad_telemetry


def test_squad_metrics_creation_and_frozen() -> None:
    metrics = SquadMetrics(
        squad_id="SQD-20260220-001",
        formation_time_seconds=2.5,
        completion_rate=0.75,
        cci_utilization=0.8,
        coordination_overhead=1.2,
        collected_at=time.time(),
    )
    assert metrics.squad_id == "SQD-20260220-001"
    assert metrics.completion_rate == pytest.approx(0.75)
    with pytest.raises(FrozenInstanceError):
        metrics.squad_id = "SQD-20260220-002"  # type: ignore[misc]


@pytest.mark.parametrize("completion_rate", (-0.1, 1.1))
def test_squad_metrics_rejects_out_of_range_completion_rate(completion_rate: float) -> None:
    with pytest.raises(ValueError, match="completion_rate"):
        SquadMetrics(
            squad_id="SQD-20260220-001",
            formation_time_seconds=1.0,
            completion_rate=completion_rate,
            cci_utilization=0.2,
            coordination_overhead=0.3,
            collected_at=time.time(),
        )


def test_record_formation_stores_correctly() -> None:
    telemetry = SquadTelemetry()
    telemetry.record_formation("SQD-20260220-001", 3.5)

    metrics = telemetry.get_metrics("SQD-20260220-001")
    assert metrics is not None
    assert metrics.formation_time_seconds == pytest.approx(3.5)
    assert metrics.completion_rate == pytest.approx(0.0)


def test_record_completion_updates_rate() -> None:
    telemetry = SquadTelemetry()
    squad_id = "SQD-20260220-001"

    telemetry.record_completion(squad_id, True)
    telemetry.record_completion(squad_id, False)
    telemetry.record_completion(squad_id, True)

    metrics = telemetry.get_metrics(squad_id)
    assert metrics is not None
    assert metrics.completion_rate == pytest.approx(2.0 / 3.0)


def test_record_cci_stores_utilization() -> None:
    telemetry = SquadTelemetry()
    telemetry.record_cci("SQD-20260220-001", 0.67)

    metrics = telemetry.get_metrics("SQD-20260220-001")
    assert metrics is not None
    assert metrics.cci_utilization == pytest.approx(0.67)


def test_record_coordination_stores_overhead() -> None:
    telemetry = SquadTelemetry()
    telemetry.record_coordination("SQD-20260220-001", 1.2)

    metrics = telemetry.get_metrics("SQD-20260220-001")
    assert metrics is not None
    assert metrics.coordination_overhead == pytest.approx(1.2)


def test_record_coordination_accumulates_overhead() -> None:
    telemetry = SquadTelemetry()
    squad_id = "SQD-20260220-001"
    telemetry.record_coordination(squad_id, 0.2)
    telemetry.record_coordination(squad_id, 0.3)
    telemetry.record_coordination(squad_id, 0.5)

    metrics = telemetry.get_metrics(squad_id)
    assert metrics is not None
    assert metrics.coordination_overhead == pytest.approx(1.0)


def test_get_metrics_returns_correct_data() -> None:
    telemetry = SquadTelemetry()
    squad_id = "SQD-20260220-001"
    telemetry.record_formation(squad_id, 4.0)
    telemetry.record_completion(squad_id, True)
    telemetry.record_completion(squad_id, True)
    telemetry.record_cci(squad_id, 0.9)
    telemetry.record_coordination(squad_id, 0.7)

    metrics = telemetry.get_metrics(squad_id)
    assert metrics is not None
    assert metrics.squad_id == squad_id
    assert metrics.formation_time_seconds == pytest.approx(4.0)
    assert metrics.completion_rate == pytest.approx(1.0)
    assert metrics.cci_utilization == pytest.approx(0.9)
    assert metrics.coordination_overhead == pytest.approx(0.7)


def test_get_metrics_for_unknown_squad_returns_none() -> None:
    telemetry = SquadTelemetry()
    assert telemetry.get_metrics("SQD-20260220-404") is None


def test_get_summary_aggregates_correctly() -> None:
    telemetry = SquadTelemetry()
    telemetry.record_formation("SQD-20260220-001", 2.0)
    telemetry.record_completion("SQD-20260220-001", True)
    telemetry.record_cci("SQD-20260220-001", 0.4)
    telemetry.record_coordination("SQD-20260220-001", 0.6)

    telemetry.record_formation("SQD-20260220-002", 6.0)
    telemetry.record_completion("SQD-20260220-002", False)
    telemetry.record_cci("SQD-20260220-002", 0.8)
    telemetry.record_coordination("SQD-20260220-002", 1.4)

    summary = telemetry.get_summary()
    assert summary["total_squads"] == 2
    assert summary["avg_formation_time_seconds"] == pytest.approx(4.0)
    assert summary["avg_completion_rate"] == pytest.approx(0.5)
    assert summary["avg_cci_utilization"] == pytest.approx(0.6)
    assert summary["avg_coordination_overhead"] == pytest.approx(1.0)


def test_empty_telemetry_summary_returns_zeros() -> None:
    telemetry = SquadTelemetry()
    assert telemetry.get_summary() == {
        "total_squads": 0,
        "avg_formation_time_seconds": 0.0,
        "avg_completion_rate": 0.0,
        "avg_cci_utilization": 0.0,
        "avg_coordination_overhead": 0.0,
    }


def test_singleton_get_squad_telemetry_returns_same_instance() -> None:
    with patch("phase3.squads.telemetry._telemetry", None):
        first = get_squad_telemetry()
        second = get_squad_telemetry()
    assert first is second


def test_thread_safety_for_completion_and_coordination() -> None:
    telemetry = SquadTelemetry()
    squad_id = "SQD-20260220-001"
    worker_count = 8
    updates_per_worker = 200

    def worker() -> None:
        for index in range(updates_per_worker):
            telemetry.record_completion(squad_id, index % 2 == 0)
            telemetry.record_coordination(squad_id, 0.01)

    threads = [threading.Thread(target=worker) for _ in range(worker_count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    metrics = telemetry.get_metrics(squad_id)
    assert metrics is not None
    assert metrics.completion_rate == pytest.approx(0.5)
    assert metrics.coordination_overhead == pytest.approx(worker_count * updates_per_worker * 0.01)


def test_multiple_records_for_same_squad_merge_correctly() -> None:
    telemetry = SquadTelemetry()
    squad_id = "SQD-20260220-001"
    telemetry.record_formation(squad_id, 3.0)
    telemetry.record_completion(squad_id, True)
    telemetry.record_cci(squad_id, 0.3)
    telemetry.record_coordination(squad_id, 0.4)
    collected_at_before = telemetry.get_metrics(squad_id)
    assert collected_at_before is not None

    telemetry.record_completion(squad_id, False)
    telemetry.record_cci(squad_id, 0.7)
    telemetry.record_coordination(squad_id, 0.6)
    merged = telemetry.get_metrics(squad_id)

    assert merged is not None
    assert merged.formation_time_seconds == pytest.approx(3.0)
    assert merged.completion_rate == pytest.approx(0.5)
    assert merged.cci_utilization == pytest.approx(0.7)
    assert merged.coordination_overhead == pytest.approx(1.0)
    assert merged.collected_at >= collected_at_before.collected_at


def test_record_completion_without_existing_formation_uses_defaults() -> None:
    telemetry = SquadTelemetry()
    squad_id = "SQD-20260220-001"

    telemetry.record_completion(squad_id, True)
    metrics = telemetry.get_metrics(squad_id)

    assert metrics is not None
    assert metrics.formation_time_seconds == pytest.approx(0.0)
    assert metrics.cci_utilization == pytest.approx(0.0)
    assert metrics.coordination_overhead == pytest.approx(0.0)


def test_record_formation_overwrites_previous_formation_time() -> None:
    telemetry = SquadTelemetry()
    squad_id = "SQD-20260220-001"
    telemetry.record_formation(squad_id, 2.0)
    telemetry.record_formation(squad_id, 5.0)

    metrics = telemetry.get_metrics(squad_id)
    assert metrics is not None
    assert metrics.formation_time_seconds == pytest.approx(5.0)


@pytest.mark.parametrize(
    ("method", "args", "message"),
    (
        ("record_formation", ("", 1.0), "squad_id"),
        ("record_formation", ("SQD-20260220-001", -1.0), "formation_time"),
        ("record_cci", ("SQD-20260220-001", 1.2), "avg_cci"),
        ("record_coordination", ("SQD-20260220-001", -0.1), "overhead_seconds"),
        ("get_metrics", ("",), "squad_id"),
    ),
)
def test_input_validation(method: str, args: tuple[object, ...], message: str) -> None:
    telemetry = SquadTelemetry()
    fn = getattr(telemetry, method)
    with pytest.raises(ValueError, match=message):
        fn(*args)


def test_reset_clears_all_metrics() -> None:
    telemetry = SquadTelemetry()
    telemetry.record_formation("SQD-20260220-001", 1.0)
    telemetry.record_completion("SQD-20260220-001", True)

    telemetry.reset()

    assert telemetry.get_metrics("SQD-20260220-001") is None
    assert telemetry.get_summary()["total_squads"] == 0
