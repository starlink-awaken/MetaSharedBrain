from __future__ import annotations

import json
import pathlib
from collections.abc import Generator
from typing import cast

import pytest
from event_bus.bus.ack_manager import _ack_manager
from event_bus.bus.models import MessageEnvelope
from event_bus.bus.router import _router
from event_bus.bus.state_machine import _registry as _lifecycle_registry
from event_bus.bus.telemetry import BusTelemetry, get_bus_telemetry
from event_bus.core.constants import MessageType
from event_bus.kpi import alerts as alerts_module
from event_bus.kpi import baseline as baseline_module
from event_bus.kpi import dashboard_export as dashboard_export_module
from event_bus.kpi import trend as trend_module
from event_bus.kpi.alerts import KPIAlertSeverity
from event_bus.kpi.dashboard_export import get_kpi_dashboard_exporter
from event_bus.kpi.trend import TrendDirection
from event_bus.runtime import bootstrap as bootstrap_module
from event_bus.runtime import orchestrator as orchestrator_module
from event_bus.runtime.bootstrap import bootstrap_event_bus
from event_bus.squads.telemetry import SquadTelemetry, get_squad_telemetry
from memory import event_log as event_log_module
from memory.event_log import EventLogManager


def _seed_bus_baseline(
    bus: BusTelemetry, *, profile: str, published: int, delivered: int, dlq: int
) -> None:
    for index in range(published):
        event_id = f"EVT-{profile}-{index:03d}"
        bus.record_publish(event_id, "task.*", "TASK_ASSIGNED", subscriber_count=1)
        if index < delivered:
            bus.record_delivery(event_id)
            bus.record_ack(event_id)
        if index < dlq:
            bus.record_dlq(event_id)


def _seed_squad_baseline(
    squad: SquadTelemetry,
    *,
    squad_id: str,
    formation_time_seconds: float,
    completed: bool,
    cci_utilization: float,
) -> None:
    squad.record_formation(squad_id, formation_time_seconds)
    squad.record_completion(squad_id, completed)
    squad.record_cci(squad_id, cci_utilization)


@pytest.fixture(autouse=True)
def _isolate_runtime(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> Generator[None, None, None]:
    monkeypatch.setattr(event_log_module, "Path", pathlib.Path, raising=False)

    manager = EventLogManager(
        db_path=str(tmp_path / "event_log.db"),
        audit_dir=str(tmp_path / "audit"),
        batch_size=1,
        batch_timeout=0.05,
    )

    monkeypatch.setattr(bootstrap_module, "_create_event_log_manager", lambda: manager)
    monkeypatch.setattr(bootstrap_module, "_runtime_state", None)
    monkeypatch.setattr(orchestrator_module, "_orchestrator", None)
    monkeypatch.setattr(baseline_module, "_collector", None)
    monkeypatch.setattr(trend_module, "_trend_analyzer", None)
    monkeypatch.setattr(alerts_module, "_alert_manager", None)
    monkeypatch.setattr(dashboard_export_module, "_dashboard_exporter", None)

    with _router._lock:
        _router._subscriptions_by_subscriber.clear()
    with _ack_manager._lock:
        _ack_manager._trackers.clear()
    with _lifecycle_registry._lock:
        _lifecycle_registry._lifecycles.clear()

    get_bus_telemetry().reset()
    get_squad_telemetry().reset()

    dashboard_path = pathlib.Path(".sisyphus/runtime/kpi_dashboard.json")
    dashboard_path.unlink(missing_ok=True)

    yield

    manager.stop()
    with _router._lock:
        _router._subscriptions_by_subscriber.clear()
    with _ack_manager._lock:
        _ack_manager._trackers.clear()
    with _lifecycle_registry._lock:
        _lifecycle_registry._lifecycles.clear()

    get_bus_telemetry().reset()
    get_squad_telemetry().reset()
    dashboard_path.unlink(missing_ok=True)


def test_kpi_pipeline_end_to_end_degradation_alert_export_and_bus_delivery() -> None:
    state = bootstrap_event_bus()
    collector = baseline_module.get_kpi_collector()
    collector.reset()

    bus = get_bus_telemetry()
    squad = get_squad_telemetry()
    bus.reset()
    squad.reset()

    _seed_bus_baseline(bus, profile="20260221A", published=20, delivered=20, dlq=0)
    _seed_squad_baseline(
        squad,
        squad_id="SQD-kpi-good-001",
        formation_time_seconds=1.0,
        completed=True,
        cci_utilization=0.95,
    )
    previous = collector.collect_baseline(metadata={"phase": "baseline-good"})

    bus.reset()
    squad.reset()
    _seed_bus_baseline(bus, profile="20260221B", published=20, delivered=0, dlq=20)
    _seed_squad_baseline(
        squad,
        squad_id="SQD-kpi-bad-001",
        formation_time_seconds=8.0,
        completed=False,
        cci_utilization=0.60,
    )
    current = collector.collect_baseline(metadata={"phase": "baseline-bad"})

    analyzer = trend_module.get_trend_analyzer()
    trends = analyzer.analyze_trend(current=current, previous=previous)
    stability_score = analyzer.get_stability_score(trends)

    assert previous.baseline_id != current.baseline_id
    assert any(item.direction is TrendDirection.DEGRADING for item in trends)
    assert stability_score < 0.5

    status_updates: list[MessageEnvelope] = []

    def _capture_status(envelope: MessageEnvelope) -> bool:
        status_updates.append(envelope)
        return True

    state.bus_router.subscribe("kpi-status-monitor", "status.*", "I", filter_fn=_capture_status)

    alerts = state.kpi_manager.evaluate_baselines(current=current, previous=previous)
    severities = {alert.severity for alert in alerts}

    assert KPIAlertSeverity.ERROR in severities
    assert KPIAlertSeverity.CRITICAL in severities

    assert status_updates
    assert all(item.message_type == MessageType.STATUS_UPDATE.value for item in status_updates)
    assert any(
        cast(dict[str, object], item.payload).get("event") == "KPI_ALERT" for item in status_updates
    )

    exporter = get_kpi_dashboard_exporter()
    dashboard = exporter.export_state(trends=trends, alerts=alerts)

    dashboard_path = pathlib.Path(".sisyphus/runtime/kpi_dashboard.json")
    assert dashboard_path.exists()

    serialized = json.loads(dashboard_path.read_text(encoding="utf-8"))
    assert serialized == dashboard

    assert isinstance(serialized["snapshot_id"], str)
    assert isinstance(serialized["timestamp"], str)
    assert serialized["overall_status"] == "critical"

    trends_payload = cast(dict[str, object], serialized["trends"])
    by_kpi = cast(dict[str, dict[str, object]], trends_payload["by_kpi"])
    assert by_kpi["throughput"]["direction"] == "degrading"
    assert by_kpi["throughput"]["degradation_ratio"] == pytest.approx(1.0)

    alerts_payload = cast(dict[str, object], serialized["alerts"])
    counts = cast(dict[str, int], alerts_payload["counts_by_severity"])
    assert counts["ERROR"] >= 1
    assert counts["CRITICAL"] >= 1
