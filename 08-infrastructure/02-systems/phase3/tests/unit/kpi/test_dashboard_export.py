from __future__ import annotations

import json
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import event_bus.kpi.dashboard_export as dashboard_export
import pytest
from event_bus.kpi.alerts import KPIAlert, KPIAlertSeverity
from event_bus.kpi.baseline import PRIMARY_KPIS, SECONDARY_KPIS, TERTIARY_KPIS
from event_bus.kpi.dashboard_export import KPIDashboardExporter, get_kpi_dashboard_exporter
from event_bus.kpi.trend import KPITrend, TrendDirection

_ALL_KPIS: tuple[str, ...] = PRIMARY_KPIS + SECONDARY_KPIS + TERTIARY_KPIS


def _trend(
    kpi_name: str,
    *,
    direction: TrendDirection = TrendDirection.STABLE,
    degradation_ratio: float = 0.0,
    tolerance: float = 0.2,
) -> KPITrend:
    return KPITrend(
        kpi_name=kpi_name,
        unit="ratio",
        threshold_operator=">=",
        threshold=0.8,
        previous_value=1.0,
        current_value=1.0,
        delta=0.0,
        percentage_change=0.0,
        degradation_ratio=degradation_ratio,
        direction=direction,
        exceeds_tolerance=degradation_ratio > tolerance,
        tolerance=tolerance,
        previous_baseline_id="KPI-BASELINE-000001",
        current_baseline_id="KPI-BASELINE-000002",
    )


def _alert(alert_id: str, severity: KPIAlertSeverity, *, status: str = "active") -> KPIAlert:
    return KPIAlert(
        alert_id=alert_id,
        severity=severity,
        kpi_name="throughput",
        trend_summary="trend",
        escalation_level=1,
        created_at=1000.0,
        last_seen_at=1001.0,
        status=status,
        trend_depth=0.2,
        exceeds_tolerance=True,
        baseline_pair=("KPI-BASELINE-000001", "KPI-BASELINE-000002"),
    )


def test_export_state_builds_flattened_dashboard_and_persists_json(tmp_path: Path) -> None:
    output_path = tmp_path / "kpi_dashboard.json"
    exporter = KPIDashboardExporter(output_path=output_path, time_provider=lambda: 2000.0)

    trends = tuple(_trend(name) for name in _ALL_KPIS)
    alerts = (
        _alert("KPI-ALERT-1", KPIAlertSeverity.WARN),
        _alert("KPI-ALERT-2", KPIAlertSeverity.INFO, status="resolved"),
    )

    dashboard = exporter.export_state(trends=trends, alerts=alerts)

    assert dashboard["timestamp"] == "1970-01-01T00:33:20+00:00"
    assert dashboard["last_updated"] == dashboard["timestamp"]
    assert dashboard["snapshot_id"].startswith("KPI-DASHBOARD-2000000-")
    assert dashboard["agent_version"] == "phase3-kpi-dashboard-exporter/1.0.0"
    assert dashboard["overall_health_score"] == 94.0
    assert dashboard["overall_status"] == "healthy"
    assert dashboard["health_score"] == pytest.approx(0.94)

    trends_payload = dashboard["trends"]
    assert len(trends_payload["primary"]) == len(PRIMARY_KPIS)
    assert len(trends_payload["secondary"]) == len(SECONDARY_KPIS)
    assert len(trends_payload["tertiary"]) == len(TERTIARY_KPIS)
    assert len(trends_payload["flat"]) == len(_ALL_KPIS)
    assert set(trends_payload["by_kpi"].keys()) == set(_ALL_KPIS)

    alerts_payload = dashboard["alerts"]
    assert alerts_payload["active_count"] == 1
    assert alerts_payload["counts_by_severity"]["WARN"] == 1
    assert alerts_payload["counts_by_severity"]["INFO"] == 0

    loaded = json.loads(output_path.read_text(encoding="utf-8"))
    assert loaded == dashboard
    json.dumps(dashboard)


def test_export_state_computes_weighted_stability_minus_alert_penalty(tmp_path: Path) -> None:
    output_path = tmp_path / "kpi_dashboard.json"
    exporter = KPIDashboardExporter(output_path=output_path, time_provider=lambda: 1500.0)

    trends = []
    for name in _ALL_KPIS:
        if name == "throughput":
            trends.append(
                _trend(
                    name,
                    direction=TrendDirection.DEGRADING,
                    degradation_ratio=0.2,
                    tolerance=0.2,
                )
            )
        else:
            trends.append(_trend(name, direction=TrendDirection.STABLE))

    alerts = (
        _alert("KPI-ALERT-W", KPIAlertSeverity.WARN),
        _alert("KPI-ALERT-E", KPIAlertSeverity.ERROR),
    )

    dashboard = exporter.export_state(trends=tuple(trends), alerts=alerts)

    assert dashboard["stability_score"] == pytest.approx(0.833333, abs=1e-6)
    assert dashboard["alert_penalty"] == pytest.approx(0.18)
    assert dashboard["health_score"] == pytest.approx(0.653333, abs=1e-6)
    assert dashboard["overall_health_score"] == pytest.approx(65.33)
    assert dashboard["overall_status"] == "degraded"


def test_export_state_uses_atomic_rename(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    output_path = tmp_path / "kpi_dashboard.json"
    exporter = KPIDashboardExporter(output_path=output_path, time_provider=lambda: 1000.0)

    calls: list[tuple[object, object]] = []
    original_replace = dashboard_export.os.replace

    def _spy_replace(src: object, dst: object) -> None:
        calls.append((src, dst))
        original_replace(src, dst)

    monkeypatch.setattr(dashboard_export.os, "replace", _spy_replace)

    exporter.export_state(trends=tuple(_trend(name) for name in _ALL_KPIS), alerts=())

    assert len(calls) == 1
    src, dst = calls[0]
    assert str(src).endswith(".tmp")
    assert str(dst).endswith("kpi_dashboard.json")
    assert output_path.exists()


def test_export_state_validates_input_types(tmp_path: Path) -> None:
    exporter = KPIDashboardExporter(output_path=tmp_path / "kpi_dashboard.json")

    with pytest.raises(ValueError, match="trends must be tuple"):
        exporter.export_state(trends=[], alerts=())  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="alerts must be tuple"):
        exporter.export_state(trends=(), alerts=[])  # type: ignore[arg-type]


def test_get_kpi_dashboard_exporter_is_thread_safe_singleton() -> None:
    dashboard_export._dashboard_exporter = None
    lock = threading.Lock()
    instance_ids: list[int] = []

    def _load_one() -> None:
        instance = get_kpi_dashboard_exporter()
        with lock:
            instance_ids.append(id(instance))

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(lambda _: _load_one(), range(24)))

    assert len(set(instance_ids)) == 1
