from __future__ import annotations

import json
import os
import threading
import time
from collections.abc import Callable, Mapping
from datetime import datetime, timezone
from pathlib import Path
from types import MappingProxyType

from event_bus.kpi.alerts import KPIAlert, KPIAlertSeverity
from event_bus.kpi.baseline import PRIMARY_KPIS, SECONDARY_KPIS, TERTIARY_KPIS
from event_bus.kpi.trend import KPITrend, TrendDirection

_EPSILON = 1e-12
_DEFAULT_AGENT_VERSION = "phase3-kpi-dashboard-exporter/1.0.0"
_SEVERITY_PENALTIES: Mapping[KPIAlertSeverity, float] = MappingProxyType(
    {
        KPIAlertSeverity.INFO: 0.02,
        KPIAlertSeverity.WARN: 0.06,
        KPIAlertSeverity.ERROR: 0.12,
        KPIAlertSeverity.CRITICAL: 0.20,
    }
)
_BUCKET_WEIGHTS: Mapping[str, float] = MappingProxyType(
    {
        "primary": 0.50,
        "secondary": 0.30,
        "tertiary": 0.20,
    }
)


def _clamp_unit_interval(value: float) -> float:
    numeric = float(value)
    if numeric < 0.0:
        return 0.0
    if numeric > 1.0:
        return 1.0
    return numeric


def _trend_item_score(trend: KPITrend) -> float:
    if trend.direction in {TrendDirection.STABLE, TrendDirection.IMPROVING}:
        return 1.0
    tolerance = float(trend.tolerance)
    if tolerance <= _EPSILON:
        return 0.0
    return _clamp_unit_interval(1.0 - (float(trend.degradation_ratio) / tolerance))


class KPIDashboardExporter:
    def __init__(
        self,
        *,
        output_path: Path | None = None,
        time_provider: Callable[[], float] | None = None,
        agent_version: str = _DEFAULT_AGENT_VERSION,
    ) -> None:
        root_path = Path(__file__).resolve().parents[4]
        self._output_path = (
            output_path or root_path / ".sisyphus" / "runtime" / "kpi_dashboard.json"
        )
        self._time_provider = time_provider or time.time
        self._agent_version = agent_version
        self._lock = threading.Lock()
        self._snapshot_counter = 0

    def export_state(
        self,
        trends: tuple[KPITrend, ...],
        alerts: tuple[KPIAlert, ...],
    ) -> dict[str, object]:
        if not isinstance(trends, tuple):
            raise ValueError("trends must be tuple[KPITrend, ...].")
        if not isinstance(alerts, tuple):
            raise ValueError("alerts must be tuple[KPIAlert, ...].")
        for trend in trends:
            if not isinstance(trend, KPITrend):
                raise ValueError("trends must contain only KPITrend instances.")
        for alert in alerts:
            if not isinstance(alert, KPIAlert):
                raise ValueError("alerts must contain only KPIAlert instances.")

        now = float(self._time_provider())
        now_iso = datetime.fromtimestamp(now, tz=timezone.utc).isoformat()

        with self._lock:
            self._snapshot_counter += 1
            snapshot_id = f"KPI-DASHBOARD-{int(now * 1000)}-{self._snapshot_counter:06d}"
            trends_payload = self._build_trends_payload(trends)
            alerts_payload = self._build_alerts_payload(alerts)
            stability = trends_payload["stability"]
            alert_penalty = float(alerts_payload["penalty_score"])
            weighted_stability = float(stability["weighted_score"])
            health_score = _clamp_unit_interval(weighted_stability - alert_penalty)
            health_score_pct = round(health_score * 100.0, 2)

            dashboard: dict[str, object] = {
                "timestamp": now_iso,
                "last_updated": now_iso,
                "snapshot_id": snapshot_id,
                "agent_version": self._agent_version,
                "health_score": round(health_score, 6),
                "overall_health_score": health_score_pct,
                "overall_status": self._resolve_status(health_score),
                "stability_score": round(weighted_stability, 6),
                "alert_penalty": round(alert_penalty, 6),
                "trends": trends_payload,
                "alerts": alerts_payload,
            }

            self._persist_atomic(dashboard)
            return dashboard

    @staticmethod
    def _resolve_status(health_score: float) -> str:
        score_pct = health_score * 100.0
        if score_pct >= 70.0:
            return "healthy"
        if score_pct >= 40.0:
            return "degraded"
        return "critical"

    def _build_trends_payload(self, trends: tuple[KPITrend, ...]) -> dict[str, object]:
        by_name = {trend.kpi_name: trend for trend in trends}

        def bucket_items(names: tuple[str, ...]) -> list[dict[str, object]]:
            items: list[dict[str, object]] = []
            for name in names:
                trend = by_name.get(name)
                if trend is None:
                    continue
                items.append(self._serialize_trend(trend))
            return items

        primary = bucket_items(PRIMARY_KPIS)
        secondary = bucket_items(SECONDARY_KPIS)
        tertiary = bucket_items(TERTIARY_KPIS)
        flat = [self._serialize_trend(item) for item in trends]

        primary_score = self._bucket_score(primary)
        secondary_score = self._bucket_score(secondary)
        tertiary_score = self._bucket_score(tertiary)
        weighted_score = _clamp_unit_interval(
            primary_score * _BUCKET_WEIGHTS["primary"]
            + secondary_score * _BUCKET_WEIGHTS["secondary"]
            + tertiary_score * _BUCKET_WEIGHTS["tertiary"]
        )

        return {
            "primary": primary,
            "secondary": secondary,
            "tertiary": tertiary,
            "flat": flat,
            "by_kpi": {item["kpi_name"]: item for item in flat},
            "stability": {
                "primary": round(primary_score, 6),
                "secondary": round(secondary_score, 6),
                "tertiary": round(tertiary_score, 6),
                "weighted_score": round(weighted_score, 6),
            },
        }

    @staticmethod
    def _bucket_score(items: list[dict[str, object]]) -> float:
        if not items:
            return 0.0
        values = [float(item["item_score"]) for item in items]
        return _clamp_unit_interval(sum(values) / len(values))

    @staticmethod
    def _serialize_trend(trend: KPITrend) -> dict[str, object]:
        return {
            "kpi_name": trend.kpi_name,
            "unit": trend.unit,
            "threshold_operator": trend.threshold_operator,
            "threshold": trend.threshold,
            "previous_value": trend.previous_value,
            "current_value": trend.current_value,
            "delta": trend.delta,
            "percentage_change": trend.percentage_change,
            "degradation_ratio": trend.degradation_ratio,
            "direction": trend.direction.value,
            "exceeds_tolerance": trend.exceeds_tolerance,
            "tolerance": trend.tolerance,
            "previous_baseline_id": trend.previous_baseline_id,
            "current_baseline_id": trend.current_baseline_id,
            "item_score": round(_trend_item_score(trend), 6),
        }

    def _build_alerts_payload(self, alerts: tuple[KPIAlert, ...]) -> dict[str, object]:
        active = [self._serialize_alert(alert) for alert in alerts if alert.status == "active"]
        counts = {
            KPIAlertSeverity.INFO.value: 0,
            KPIAlertSeverity.WARN.value: 0,
            KPIAlertSeverity.ERROR.value: 0,
            KPIAlertSeverity.CRITICAL.value: 0,
        }
        penalty = 0.0

        for item in active:
            severity = str(item["severity"])
            counts[severity] = counts.get(severity, 0) + 1
            enum_severity = KPIAlertSeverity(severity)
            penalty += _SEVERITY_PENALTIES[enum_severity]

        return {
            "active": active,
            "active_count": len(active),
            "counts_by_severity": counts,
            "penalty_score": round(_clamp_unit_interval(penalty), 6),
            "has_critical": counts[KPIAlertSeverity.CRITICAL.value] > 0,
        }

    @staticmethod
    def _serialize_alert(alert: KPIAlert) -> dict[str, object]:
        return {
            "alert_id": alert.alert_id,
            "severity": alert.severity.value,
            "kpi_name": alert.kpi_name,
            "trend_summary": alert.trend_summary,
            "escalation_level": alert.escalation_level,
            "created_at": alert.created_at,
            "last_seen_at": alert.last_seen_at,
            "status": alert.status,
            "trend_depth": alert.trend_depth,
            "exceeds_tolerance": alert.exceeds_tolerance,
            "baseline_pair": [alert.baseline_pair[0], alert.baseline_pair[1]],
        }

    def _persist_atomic(self, payload: dict[str, object]) -> None:
        output_path = self._output_path
        output_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = output_path.with_suffix(output_path.suffix + ".tmp")
        encoded = json.dumps(payload, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
        with temp_path.open("w", encoding="utf-8") as handle:
            handle.write(encoded)
        os.replace(temp_path, output_path)


_dashboard_exporter: KPIDashboardExporter | None = None
_dashboard_exporter_lock = threading.Lock()


def get_kpi_dashboard_exporter() -> KPIDashboardExporter:
    global _dashboard_exporter
    if _dashboard_exporter is not None:
        return _dashboard_exporter

    with _dashboard_exporter_lock:
        if _dashboard_exporter is None:
            _dashboard_exporter = KPIDashboardExporter()
    return _dashboard_exporter


__all__ = ["KPIDashboardExporter", "get_kpi_dashboard_exporter"]
