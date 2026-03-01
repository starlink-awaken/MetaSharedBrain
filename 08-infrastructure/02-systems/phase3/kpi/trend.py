from __future__ import annotations

import math
import threading
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType

from event_bus.kpi.baseline import (
    PRIMARY_KPIS,
    SECONDARY_KPIS,
    TERTIARY_KPIS,
    KPIBaseline,
    KPIValue,
)

_EPSILON = 1e-12
_DEFAULT_TOLERANCE = 0.05

_KPI_ORDER: tuple[str, ...] = PRIMARY_KPIS + SECONDARY_KPIS + TERTIARY_KPIS

_BUCKET_WEIGHTS: Mapping[str, float] = MappingProxyType(
    {
        "primary": 0.50,
        "secondary": 0.30,
        "tertiary": 0.20,
    }
)


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


def _require_finite(value: float | int, field_name: str) -> float:
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{field_name} must be finite.")
    return numeric


def _clamp_unit_interval(value: float) -> float:
    if value < 0.0:
        return 0.0
    if value > 1.0:
        return 1.0
    return value


class TrendDirection(Enum):
    STABLE = "stable"
    IMPROVING = "improving"
    DEGRADING = "degrading"


@dataclass(frozen=True, slots=True)
class KPITrend:
    kpi_name: str
    unit: str
    threshold_operator: str
    threshold: float
    previous_value: float
    current_value: float
    delta: float
    percentage_change: float
    degradation_ratio: float
    direction: TrendDirection
    exceeds_tolerance: bool
    tolerance: float
    previous_baseline_id: str
    current_baseline_id: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "kpi_name", _require_non_empty(self.kpi_name, "kpi_name"))
        object.__setattr__(self, "unit", _require_non_empty(self.unit, "unit"))
        object.__setattr__(
            self, "threshold_operator", _require_non_empty(self.threshold_operator, "threshold_operator")
        )
        object.__setattr__(self, "threshold", _require_finite(self.threshold, "threshold"))
        object.__setattr__(self, "previous_value", _require_finite(self.previous_value, "previous_value"))
        object.__setattr__(self, "current_value", _require_finite(self.current_value, "current_value"))
        object.__setattr__(self, "delta", _require_finite(self.delta, "delta"))
        object.__setattr__(self, "percentage_change", _require_finite(self.percentage_change, "percentage_change"))
        object.__setattr__(self, "degradation_ratio", _require_finite(self.degradation_ratio, "degradation_ratio"))
        object.__setattr__(self, "tolerance", _require_finite(self.tolerance, "tolerance"))
        object.__setattr__(
            self, "previous_baseline_id", _require_non_empty(self.previous_baseline_id, "previous_baseline_id")
        )
        object.__setattr__(
            self, "current_baseline_id", _require_non_empty(self.current_baseline_id, "current_baseline_id")
        )


class KPITrendAnalyzer:
    def __init__(self, *, degradation_tolerance: float = _DEFAULT_TOLERANCE) -> None:
        self._degradation_tolerance = self._validate_tolerance(degradation_tolerance)

    @property
    def degradation_tolerance(self) -> float:
        return self._degradation_tolerance

    def analyze_trend(
        self,
        current: KPIBaseline,
        previous: KPIBaseline,
        *,
        degradation_tolerance: float | None = None,
    ) -> tuple[KPITrend, ...]:
        tolerance = self._degradation_tolerance
        if degradation_tolerance is not None:
            tolerance = self._validate_tolerance(degradation_tolerance)

        self._validate_baseline_comparison(current=current, previous=previous)

        current_map = current.as_mapping()
        previous_map = previous.as_mapping()

        trends: list[KPITrend] = []
        for kpi_name in _KPI_ORDER:
            current_value = self._require_kpi(current_map, kpi_name, source="current")
            previous_value = self._require_kpi(previous_map, kpi_name, source="previous")
            self._validate_kpi_pair(
                kpi_name=kpi_name,
                current_value=current_value,
                previous_value=previous_value,
            )

            delta = current_value.value - previous_value.value
            percentage_change = self._calculate_percentage_change(
                current=current_value.value,
                previous=previous_value.value,
            )
            direction = self._determine_direction(
                operator=current_value.threshold_operator,
                threshold=current_value.threshold,
                previous=previous_value.value,
                current=current_value.value,
                delta=delta,
            )
            degradation_ratio = self._calculate_degradation_ratio(
                operator=current_value.threshold_operator,
                threshold=current_value.threshold,
                previous=previous_value.value,
                current=current_value.value,
            )
            exceeds_tolerance = degradation_ratio > tolerance + _EPSILON

            trends.append(
                KPITrend(
                    kpi_name=kpi_name,
                    unit=current_value.unit,
                    threshold_operator=current_value.threshold_operator,
                    threshold=current_value.threshold,
                    previous_value=previous_value.value,
                    current_value=current_value.value,
                    delta=delta,
                    percentage_change=percentage_change,
                    degradation_ratio=degradation_ratio,
                    direction=direction,
                    exceeds_tolerance=exceeds_tolerance,
                    tolerance=tolerance,
                    previous_baseline_id=previous.baseline_id,
                    current_baseline_id=current.baseline_id,
                )
            )

        return tuple(trends)

    def get_stability_score(
        self,
        trends: tuple[KPITrend, ...],
        *,
        degradation_tolerance: float | None = None,
    ) -> float:
        tolerance = self._degradation_tolerance
        if degradation_tolerance is not None:
            tolerance = self._validate_tolerance(degradation_tolerance)

        if not trends:
            return 0.0

        trend_by_name = {trend.kpi_name: trend for trend in trends}
        expected_names = set(_KPI_ORDER)
        if set(trend_by_name.keys()) != expected_names:
            raise ValueError("trends must include exactly all KPI names from baseline buckets.")

        primary_score = self._bucket_score(
            trends=[trend_by_name[name] for name in PRIMARY_KPIS],
            tolerance=tolerance,
        )
        secondary_score = self._bucket_score(
            trends=[trend_by_name[name] for name in SECONDARY_KPIS],
            tolerance=tolerance,
        )
        tertiary_score = self._bucket_score(
            trends=[trend_by_name[name] for name in TERTIARY_KPIS],
            tolerance=tolerance,
        )

        score = (
            primary_score * _BUCKET_WEIGHTS["primary"]
            + secondary_score * _BUCKET_WEIGHTS["secondary"]
            + tertiary_score * _BUCKET_WEIGHTS["tertiary"]
        )
        return _clamp_unit_interval(score)

    @staticmethod
    def _validate_tolerance(value: float) -> float:
        numeric = float(value)
        if not math.isfinite(numeric):
            raise ValueError("degradation_tolerance must be finite.")
        if numeric < 0.0 or numeric > 1.0:
            raise ValueError("degradation_tolerance must be in [0.0, 1.0].")
        return numeric

    @staticmethod
    def _validate_baseline_comparison(*, current: KPIBaseline, previous: KPIBaseline) -> None:
        if not isinstance(current, KPIBaseline) or not isinstance(previous, KPIBaseline):
            raise ValueError("current and previous must be KPIBaseline instances.")
        if current.collected_at < previous.collected_at:
            raise ValueError(
                "current baseline must not be older than previous baseline for trend comparison."
            )

    @staticmethod
    def _require_kpi(mapping: Mapping[str, KPIValue], kpi_name: str, *, source: str) -> KPIValue:
        value = mapping.get(kpi_name)
        if value is None:
            raise ValueError(f"Missing KPI '{kpi_name}' in {source} baseline.")
        return value

    @staticmethod
    def _validate_kpi_pair(
        *,
        kpi_name: str,
        current_value: KPIValue,
        previous_value: KPIValue,
    ) -> None:
        if current_value.name != kpi_name or previous_value.name != kpi_name:
            raise ValueError(f"KPI name mismatch for '{kpi_name}'.")
        if current_value.unit != previous_value.unit:
            raise ValueError(f"KPI '{kpi_name}' unit mismatch between snapshots.")
        if current_value.threshold_operator != previous_value.threshold_operator:
            raise ValueError(
                f"KPI '{kpi_name}' threshold operator mismatch between snapshots."
            )
        if abs(current_value.threshold - previous_value.threshold) > _EPSILON:
            raise ValueError(f"KPI '{kpi_name}' threshold mismatch between snapshots.")

    @staticmethod
    def _calculate_percentage_change(*, current: float, previous: float) -> float:
        delta = current - previous
        denominator = abs(previous)
        if denominator <= _EPSILON:
            if abs(delta) <= _EPSILON:
                return 0.0
            return 1.0
        return delta / denominator

    @staticmethod
    def _determine_direction(
        *,
        operator: str,
        threshold: float,
        previous: float,
        current: float,
        delta: float,
    ) -> TrendDirection:
        if operator == ">=":
            if abs(delta) <= _EPSILON:
                return TrendDirection.STABLE
            return TrendDirection.IMPROVING if delta > 0.0 else TrendDirection.DEGRADING
        if operator == "<=":
            if abs(delta) <= _EPSILON:
                return TrendDirection.STABLE
            return TrendDirection.IMPROVING if delta < 0.0 else TrendDirection.DEGRADING
        if operator == "==":
            previous_distance = abs(previous - threshold)
            current_distance = abs(current - threshold)
            distance_delta = current_distance - previous_distance
            if abs(distance_delta) <= _EPSILON:
                return TrendDirection.STABLE
            return TrendDirection.IMPROVING if distance_delta < 0.0 else TrendDirection.DEGRADING
        raise ValueError(f"Unsupported threshold operator '{operator}'.")

    @staticmethod
    def _calculate_degradation_ratio(
        *,
        operator: str,
        threshold: float,
        previous: float,
        current: float,
    ) -> float:
        if operator == ">=":
            worsening = previous - current
            denominator = abs(previous)
        elif operator == "<=":
            worsening = current - previous
            denominator = abs(previous)
        elif operator == "==":
            previous_distance = abs(previous - threshold)
            current_distance = abs(current - threshold)
            worsening = current_distance - previous_distance
            denominator = max(previous_distance, abs(threshold))
        else:
            raise ValueError(f"Unsupported threshold operator '{operator}'.")

        if worsening <= _EPSILON:
            return 0.0
        if denominator <= _EPSILON:
            return 1.0
        ratio = worsening / denominator
        if not math.isfinite(ratio):
            return 1.0
        if ratio < 0.0:
            return 0.0
        return float(ratio)

    @staticmethod
    def _bucket_score(*, trends: list[KPITrend], tolerance: float) -> float:
        if not trends:
            return 0.0
        scores: list[float] = []
        for trend in trends:
            if trend.direction in {TrendDirection.STABLE, TrendDirection.IMPROVING}:
                scores.append(1.0)
                continue
            if tolerance <= _EPSILON:
                scores.append(0.0)
                continue
            score = 1.0 - (trend.degradation_ratio / tolerance)
            scores.append(_clamp_unit_interval(score))
        return sum(scores) / len(scores)


_trend_analyzer: KPITrendAnalyzer | None = None
_trend_analyzer_lock = threading.Lock()


def get_trend_analyzer() -> KPITrendAnalyzer:
    global _trend_analyzer
    if _trend_analyzer is not None:
        return _trend_analyzer

    with _trend_analyzer_lock:
        if _trend_analyzer is None:
            _trend_analyzer = KPITrendAnalyzer()
    return _trend_analyzer


__all__ = [
    "KPITrend",
    "KPITrendAnalyzer",
    "TrendDirection",
    "get_trend_analyzer",
]
