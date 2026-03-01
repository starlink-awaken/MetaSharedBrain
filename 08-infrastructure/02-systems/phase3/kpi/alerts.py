from __future__ import annotations

import itertools
import threading
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Any

from event_bus.bus.models import BROADCAST_TARGET, create_envelope
from event_bus.bus.router import MessageRouter, _router
from event_bus.core.constants import MessageType
from event_bus.kpi.baseline import KPIBaseline
from event_bus.kpi.trend import KPITrend, KPITrendAnalyzer, TrendDirection, get_trend_analyzer

_EPSILON = 1e-12
_DEDUP_WINDOW_SECONDS = 300.0
_ESCALATION_WINDOWS_SECONDS: tuple[float, ...] = (300.0, 900.0, 1800.0)


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


def _require_non_negative_int(value: int, field_name: str) -> int:
    if not isinstance(value, int) or value < 0:
        raise ValueError(f"{field_name} must be a non-negative integer.")
    return value


def _require_positive_timestamp(value: float, field_name: str) -> float:
    timestamp = float(value)
    if timestamp <= 0.0:
        raise ValueError(f"{field_name} must be a positive timestamp.")
    return timestamp


def _sanitize_baseline_token(value: str) -> str:
    token = _require_non_empty(value, "baseline_id").replace("KPI-BASELINE-", "")
    safe = "".join(ch for ch in token if ch.isalnum() or ch in {"-", "_"})
    return safe or "unknown"


class KPIAlertSeverity(Enum):
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


_SEVERITY_ORDER: tuple[KPIAlertSeverity, ...] = (
    KPIAlertSeverity.INFO,
    KPIAlertSeverity.WARN,
    KPIAlertSeverity.ERROR,
    KPIAlertSeverity.CRITICAL,
)


@dataclass(frozen=True, slots=True)
class KPIAlert:
    alert_id: str
    severity: KPIAlertSeverity
    kpi_name: str
    trend_summary: str
    escalation_level: int
    created_at: float
    last_seen_at: float
    status: str
    trend_depth: float
    exceeds_tolerance: bool
    baseline_pair: tuple[str, str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "alert_id", _require_non_empty(self.alert_id, "alert_id"))
        object.__setattr__(self, "kpi_name", _require_non_empty(self.kpi_name, "kpi_name"))
        object.__setattr__(
            self, "trend_summary", _require_non_empty(self.trend_summary, "trend_summary")
        )
        object.__setattr__(
            self,
            "escalation_level",
            _require_non_negative_int(self.escalation_level, "escalation_level"),
        )
        object.__setattr__(
            self, "created_at", _require_positive_timestamp(self.created_at, "created_at")
        )
        object.__setattr__(
            self,
            "last_seen_at",
            _require_positive_timestamp(self.last_seen_at, "last_seen_at"),
        )
        object.__setattr__(self, "status", _require_non_empty(self.status, "status"))

        depth = float(self.trend_depth)
        if depth < 0.0:
            raise ValueError("trend_depth must be non-negative.")
        object.__setattr__(self, "trend_depth", depth)

        if not isinstance(self.baseline_pair, tuple) or len(self.baseline_pair) != 2:
            raise ValueError("baseline_pair must be (previous_baseline_id, current_baseline_id).")
        object.__setattr__(
            self,
            "baseline_pair",
            (
                _require_non_empty(self.baseline_pair[0], "previous_baseline_id"),
                _require_non_empty(self.baseline_pair[1], "current_baseline_id"),
            ),
        )


@dataclass(frozen=True, slots=True)
class _ActiveAlertState:
    alert_id: str
    created_at: float
    last_seen_at: float
    escalation_level: int
    trend_depth: float
    exceeds_tolerance: bool
    trend_summary: str
    baseline_pair: tuple[str, str]


class KPIAlertManager:
    def __init__(
        self,
        *,
        router: MessageRouter | Any | None = None,
        trend_analyzer: KPITrendAnalyzer | None = None,
        time_provider: Callable[[], float] | None = None,
    ) -> None:
        self._router = router or _router
        self._trend_analyzer = trend_analyzer or get_trend_analyzer()
        self._time_provider = time_provider or time.time
        self._lock = threading.Lock()
        self._counter = itertools.count(1)
        self._active_by_kpi: dict[str, _ActiveAlertState] = {}
        self._last_published_at_by_kpi: dict[str, float] = {}

    def evaluate_baselines(
        self, current: KPIBaseline, previous: KPIBaseline
    ) -> tuple[KPIAlert, ...]:
        if not isinstance(current, KPIBaseline) or not isinstance(previous, KPIBaseline):
            raise ValueError("current and previous must be KPIBaseline instances.")
        trends = self._trend_analyzer.analyze_trend(current=current, previous=previous)
        return self.check_alerts(trends)

    def check_alerts(self, trends: tuple[KPITrend, ...]) -> tuple[KPIAlert, ...]:
        if not isinstance(trends, tuple):
            raise ValueError("trends must be a tuple[KPITrend, ...].")

        now = _require_positive_timestamp(self._time_provider(), "current_time")
        emitted: list[KPIAlert] = []

        with self._lock:
            active_names: set[str] = set()
            for trend in trends:
                if not isinstance(trend, KPITrend):
                    raise ValueError("trends must contain only KPITrend instances.")
                if not self._is_issue(trend):
                    continue

                active_names.add(trend.kpi_name)
                next_state = self._resolve_state(trend=trend, now=now)
                self._active_by_kpi[trend.kpi_name] = next_state

                if self._is_suppressed(kpi_name=trend.kpi_name, now=now):
                    continue

                self._last_published_at_by_kpi[trend.kpi_name] = now
                emitted.append(self._to_alert(kpi_name=trend.kpi_name, state=next_state))

            for stale_name in tuple(self._active_by_kpi.keys()):
                if stale_name not in active_names:
                    del self._active_by_kpi[stale_name]
                    self._last_published_at_by_kpi.pop(stale_name, None)

        for alert in emitted:
            self._publish_alert(alert)
        return tuple(emitted)

    def active_alerts(self) -> Mapping[str, KPIAlert]:
        with self._lock:
            snapshot = {
                kpi_name: self._to_alert(kpi_name=kpi_name, state=state)
                for kpi_name, state in sorted(self._active_by_kpi.items())
            }
        return MappingProxyType(snapshot)

    def reset(self) -> None:
        with self._lock:
            self._counter = itertools.count(1)
            self._active_by_kpi.clear()
            self._last_published_at_by_kpi.clear()

    @staticmethod
    def _is_issue(trend: KPITrend) -> bool:
        return trend.direction is TrendDirection.DEGRADING or bool(trend.exceeds_tolerance)

    def _resolve_state(self, *, trend: KPITrend, now: float) -> _ActiveAlertState:
        previous = self._active_by_kpi.get(trend.kpi_name)
        if previous is None:
            created_at = now
            escalation_level = 0
            alert_id = self._build_alert_id(trend=trend, timestamp=now)
        else:
            created_at = previous.created_at
            escalation_level = max(
                previous.escalation_level,
                self._compute_escalation_level(created_at=created_at, now=now),
            )
            alert_id = previous.alert_id

        return _ActiveAlertState(
            alert_id=alert_id,
            created_at=created_at,
            last_seen_at=now,
            escalation_level=escalation_level,
            trend_depth=float(max(0.0, trend.degradation_ratio)),
            exceeds_tolerance=bool(trend.exceeds_tolerance),
            trend_summary=(
                f"{trend.kpi_name} {trend.direction.value}: "
                f"delta={trend.delta:.6f}, ratio={trend.degradation_ratio:.6f}, "
                f"tol={trend.tolerance:.6f}, exceeds={trend.exceeds_tolerance}."
            ),
            baseline_pair=(trend.previous_baseline_id, trend.current_baseline_id),
        )

    def _build_alert_id(self, *, trend: KPITrend, timestamp: float) -> str:
        sequence = next(self._counter)
        kpi_token = trend.kpi_name.replace("_", "-").lower()
        baseline_token = _sanitize_baseline_token(trend.current_baseline_id)
        ts_token = str(int(timestamp))
        return f"KPI-ALERT-{kpi_token}-{baseline_token}-{ts_token}-{sequence:06d}"

    @staticmethod
    def _compute_escalation_level(*, created_at: float, now: float) -> int:
        elapsed = max(0.0, now - created_at)
        return sum(1 for boundary in _ESCALATION_WINDOWS_SECONDS if elapsed >= boundary)

    def _is_suppressed(self, *, kpi_name: str, now: float) -> bool:
        last_published_at = self._last_published_at_by_kpi.get(kpi_name)
        if last_published_at is None:
            return False
        return (now - last_published_at) < _DEDUP_WINDOW_SECONDS

    @staticmethod
    def _base_severity(*, trend_depth: float, exceeds_tolerance: bool) -> KPIAlertSeverity:
        depth = max(0.0, float(trend_depth))
        if depth <= _EPSILON and not exceeds_tolerance:
            return KPIAlertSeverity.INFO
        if not exceeds_tolerance:
            return KPIAlertSeverity.WARN
        if depth >= 1.0:
            return KPIAlertSeverity.CRITICAL
        return KPIAlertSeverity.ERROR

    @staticmethod
    def _apply_escalation(*, base: KPIAlertSeverity, escalation_level: int) -> KPIAlertSeverity:
        base_index = _SEVERITY_ORDER.index(base)
        resolved_index = min(base_index + max(0, escalation_level), len(_SEVERITY_ORDER) - 1)
        return _SEVERITY_ORDER[resolved_index]

    def _to_alert(self, *, kpi_name: str, state: _ActiveAlertState) -> KPIAlert:
        base_severity = self._base_severity(
            trend_depth=state.trend_depth,
            exceeds_tolerance=state.exceeds_tolerance,
        )
        severity = self._apply_escalation(
            base=base_severity, escalation_level=state.escalation_level
        )
        return KPIAlert(
            alert_id=state.alert_id,
            severity=severity,
            kpi_name=kpi_name,
            trend_summary=state.trend_summary,
            escalation_level=state.escalation_level,
            created_at=state.created_at,
            last_seen_at=state.last_seen_at,
            status="active",
            trend_depth=state.trend_depth,
            exceeds_tolerance=state.exceeds_tolerance,
            baseline_pair=state.baseline_pair,
        )

    def _publish_alert(self, alert: KPIAlert) -> None:
        payload = {
            "channel": "kpi.alerts",
            "event": "KPI_ALERT",
            "alert_id": alert.alert_id,
            "severity": alert.severity.value,
            "kpi_name": alert.kpi_name,
            "trend_summary": alert.trend_summary,
            "escalation_level": alert.escalation_level,
            "status": alert.status,
            "created_at": alert.created_at,
            "last_seen_at": alert.last_seen_at,
            "trend_depth": alert.trend_depth,
            "exceeds_tolerance": alert.exceeds_tolerance,
            "baseline_pair": alert.baseline_pair,
        }
        envelope = create_envelope(
            message_type=MessageType.STATUS_UPDATE.value,
            source="kpi_alert_manager",
            target=BROADCAST_TARGET,
            payload=payload,
            priority="high"
            if alert.severity in {KPIAlertSeverity.ERROR, KPIAlertSeverity.CRITICAL}
            else "normal",
        )

        try:
            publish_fn = getattr(self._router, "publish", None)
            if callable(publish_fn):
                publish_fn(envelope)
                return

            route_fn = getattr(self._router, "route", None)
            if callable(route_fn):
                route_fn(envelope)
        except Exception:
            return


_alert_manager: KPIAlertManager | None = None
_alert_manager_lock = threading.Lock()


def get_kpi_alert_manager() -> KPIAlertManager:
    global _alert_manager
    if _alert_manager is not None:
        return _alert_manager

    with _alert_manager_lock:
        if _alert_manager is None:
            _alert_manager = KPIAlertManager()
    return _alert_manager


__all__ = ["KPIAlert", "KPIAlertManager", "KPIAlertSeverity", "get_kpi_alert_manager"]
