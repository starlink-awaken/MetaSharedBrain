from __future__ import annotations

import math
import threading
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType

from event_bus.bus.telemetry import BusTelemetry, ChannelMetrics, get_bus_telemetry
from event_bus.core.constants import KPI_MAPPING
from event_bus.squads.telemetry import SquadTelemetry, get_squad_telemetry

PRIMARY_KPIS: tuple[str, ...] = ("throughput", "latency", "error_rate")
SECONDARY_KPIS: tuple[str, ...] = ("cci_utilization", "squad_formation_time")
TERTIARY_KPIS: tuple[str, ...] = ("audit_coverage", "waiver_rate")

_VALID_OPERATORS = frozenset({">=", "<=", "=="})
_UNITS: Mapping[str, str] = MappingProxyType(
    {
        "throughput": "ratio",
        "latency": "ms",
        "error_rate": "ratio",
        "cci_utilization": "ratio",
        "squad_formation_time": "seconds",
        "audit_coverage": "ratio",
        "waiver_rate": "ratio",
    }
)


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


def _to_finite(value: float | int, *, fallback: float = 0.0) -> float:
    numeric = float(value)
    if math.isfinite(numeric):
        return numeric
    return float(fallback)


def _require_finite(value: float | int, field_name: str) -> float:
    numeric = _to_finite(value, fallback=float("nan"))
    if not math.isfinite(numeric):
        raise ValueError(f"{field_name} must be finite.")
    return numeric


def _require_positive_timestamp(value: float | int, field_name: str) -> float:
    numeric = _require_finite(value, field_name)
    if numeric <= 0.0:
        raise ValueError(f"{field_name} must be a positive timestamp.")
    return numeric


@dataclass(frozen=True, slots=True)
class KPIValue:
    name: str
    value: float
    unit: str
    evidence_refs: tuple[str, ...]
    collected_at: float
    threshold_operator: str
    threshold: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", _require_non_empty(self.name, "name"))
        object.__setattr__(self, "unit", _require_non_empty(self.unit, "unit"))
        object.__setattr__(self, "value", _require_finite(self.value, "value"))
        object.__setattr__(self, "threshold", _require_finite(self.threshold, "threshold"))
        object.__setattr__(
            self,
            "collected_at",
            _require_positive_timestamp(self.collected_at, "collected_at"),
        )
        if self.threshold_operator not in _VALID_OPERATORS:
            raise ValueError("threshold_operator must be one of: >=, <=, ==.")
        if not self.evidence_refs:
            raise ValueError("evidence_refs must not be empty.")
        object.__setattr__(
            self,
            "evidence_refs",
            tuple(_require_non_empty(ref, "evidence_ref") for ref in self.evidence_refs),
        )


@dataclass(frozen=True, slots=True)
class KPIBaseline:
    baseline_id: str
    collected_at: float
    primary: tuple[KPIValue, ...]
    secondary: tuple[KPIValue, ...]
    tertiary: tuple[KPIValue, ...]
    evidence_refs: tuple[str, ...]
    metadata: Mapping[str, object]

    def __post_init__(self) -> None:
        object.__setattr__(self, "baseline_id", _require_non_empty(self.baseline_id, "baseline_id"))
        object.__setattr__(
            self,
            "collected_at",
            _require_positive_timestamp(self.collected_at, "collected_at"),
        )
        self._validate_bucket("primary", self.primary, PRIMARY_KPIS)
        self._validate_bucket("secondary", self.secondary, SECONDARY_KPIS)
        self._validate_bucket("tertiary", self.tertiary, TERTIARY_KPIS)

        if not self.evidence_refs:
            raise ValueError("evidence_refs must not be empty.")
        object.__setattr__(
            self,
            "evidence_refs",
            tuple(_require_non_empty(ref, "evidence_ref") for ref in self.evidence_refs),
        )

        if not isinstance(self.metadata, Mapping):
            raise ValueError("metadata must be a mapping.")
        if not isinstance(self.metadata, MappingProxyType):
            object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))

    @staticmethod
    def _validate_bucket(
        bucket_name: str,
        values: tuple[KPIValue, ...],
        expected_order: tuple[str, ...],
    ) -> None:
        names = tuple(item.name for item in values)
        if names != expected_order:
            raise ValueError(
                f"{bucket_name} KPIs must be ordered as {expected_order}; got {names}."
            )

    def as_mapping(self) -> Mapping[str, KPIValue]:
        merged = {item.name: item for item in self.primary + self.secondary + self.tertiary}
        return MappingProxyType(merged)


@dataclass(frozen=True, slots=True)
class _BusAggregate:
    total_published: float
    total_delivered: float
    total_acknowledged: float
    total_dlq: float
    avg_latency_ms: float
    delivery_rate: float
    ack_rate: float
    channels_seen: float


class KPIBaselineCollector:
    def __init__(
        self,
        *,
        bus_telemetry: BusTelemetry | None = None,
        squad_telemetry: SquadTelemetry | None = None,
        time_provider: Callable[[], float] | None = None,
    ) -> None:
        self._bus_telemetry = bus_telemetry or get_bus_telemetry()
        self._squad_telemetry = squad_telemetry or get_squad_telemetry()
        self._time_provider = time_provider or time.time
        self._lock = threading.Lock()
        self._counter = 0
        self._snapshots: list[KPIBaseline] = []

    def collect_baseline(self, metadata: Mapping[str, object] | None = None) -> KPIBaseline:
        collected_at = _require_positive_timestamp(self._time_provider(), "collected_at")
        bus_metrics = self._bus_telemetry.get_all_metrics()
        squad_summary = self._squad_telemetry.get_summary()
        bus_aggregate = self._aggregate_bus_metrics(bus_metrics)

        throughput = self._clamp_ratio(bus_aggregate.delivery_rate)
        latency = max(0.0, _to_finite(bus_aggregate.avg_latency_ms, fallback=0.0))
        error_rate = self._safe_ratio(bus_aggregate.total_dlq, bus_aggregate.total_published)
        cci_utilization = self._clamp_ratio(self._read_float(squad_summary, "avg_cci_utilization"))
        squad_formation_time = max(
            0.0,
            _to_finite(self._read_float(squad_summary, "avg_formation_time_seconds"), fallback=0.0),
        )
        audit_coverage = self._clamp_ratio(
            (
                self._clamp_ratio(bus_aggregate.ack_rate)
                + self._clamp_ratio(self._read_float(squad_summary, "avg_completion_rate"))
            )
            / 2.0
        )
        waiver_rate = self._safe_ratio(
            bus_aggregate.total_dlq,
            bus_aggregate.total_acknowledged + bus_aggregate.total_dlq,
        )

        primary = (
            self._build_value(
                name="throughput",
                value=throughput,
                collected_at=collected_at,
                evidence_refs=(
                    "bus.metrics.*.total_delivered",
                    "bus.metrics.*.total_published",
                ),
            ),
            self._build_value(
                name="latency",
                value=latency,
                collected_at=collected_at,
                evidence_refs=(
                    "bus.metrics.*.avg_latency_ms",
                    "bus.metrics.*.total_delivered",
                ),
            ),
            self._build_value(
                name="error_rate",
                value=error_rate,
                collected_at=collected_at,
                evidence_refs=(
                    "bus.metrics.*.total_dlq",
                    "bus.metrics.*.total_published",
                ),
            ),
        )

        secondary = (
            self._build_value(
                name="cci_utilization",
                value=cci_utilization,
                collected_at=collected_at,
                evidence_refs=(
                    "squad.summary.avg_cci_utilization",
                    "squad.summary.total_squads",
                ),
            ),
            self._build_value(
                name="squad_formation_time",
                value=squad_formation_time,
                collected_at=collected_at,
                evidence_refs=(
                    "squad.summary.avg_formation_time_seconds",
                    "squad.summary.total_squads",
                ),
            ),
        )

        tertiary = (
            self._build_value(
                name="audit_coverage",
                value=audit_coverage,
                collected_at=collected_at,
                evidence_refs=(
                    "bus.metrics.*.ack_rate",
                    "squad.summary.avg_completion_rate",
                ),
            ),
            self._build_value(
                name="waiver_rate",
                value=waiver_rate,
                collected_at=collected_at,
                evidence_refs=(
                    "bus.metrics.*.total_dlq",
                    "bus.metrics.*.total_acknowledged",
                ),
            ),
        )

        with self._lock:
            self._counter += 1
            baseline = KPIBaseline(
                baseline_id=f"KPI-BASELINE-{self._counter:06d}",
                collected_at=collected_at,
                primary=primary,
                secondary=secondary,
                tertiary=tertiary,
                evidence_refs=self._merge_evidence_refs(primary, secondary, tertiary),
                metadata=MappingProxyType(dict(metadata or {})),
            )
            self._snapshots.append(baseline)
            return baseline

    def get_snapshots(self) -> tuple[KPIBaseline, ...]:
        with self._lock:
            return tuple(self._snapshots)

    def get_latest(self) -> KPIBaseline | None:
        with self._lock:
            if not self._snapshots:
                return None
            return self._snapshots[-1]

    def reset(self) -> None:
        with self._lock:
            self._counter = 0
            self._snapshots.clear()

    def _build_value(
        self,
        *,
        name: str,
        value: float,
        collected_at: float,
        evidence_refs: tuple[str, ...],
    ) -> KPIValue:
        operator, threshold = self._resolve_threshold(name)
        return KPIValue(
            name=name,
            value=value,
            unit=_UNITS[name],
            evidence_refs=evidence_refs,
            collected_at=collected_at,
            threshold_operator=operator,
            threshold=threshold,
        )

    @staticmethod
    def _aggregate_bus_metrics(metrics: Mapping[str, ChannelMetrics]) -> _BusAggregate:
        if not metrics:
            return _BusAggregate(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

        values = tuple(metrics.values())
        total_published = sum(max(0.0, _to_finite(item.total_published)) for item in values)
        total_delivered = sum(max(0.0, _to_finite(item.total_delivered)) for item in values)
        total_acknowledged = sum(max(0.0, _to_finite(item.total_acknowledged)) for item in values)
        total_dlq = sum(max(0.0, _to_finite(item.total_dlq)) for item in values)

        latency_weight = sum(max(0.0, _to_finite(item.total_delivered)) for item in values)
        weighted_latency_total = sum(
            max(0.0, _to_finite(item.avg_latency_ms)) * max(0.0, _to_finite(item.total_delivered))
            for item in values
        )
        avg_latency_ms = 0.0 if latency_weight <= 0.0 else weighted_latency_total / latency_weight

        return _BusAggregate(
            total_published=total_published,
            total_delivered=total_delivered,
            total_acknowledged=total_acknowledged,
            total_dlq=total_dlq,
            avg_latency_ms=avg_latency_ms,
            delivery_rate=KPIBaselineCollector._safe_ratio(total_delivered, total_published),
            ack_rate=KPIBaselineCollector._safe_ratio(total_acknowledged, total_delivered),
            channels_seen=float(len(values)),
        )

    @staticmethod
    def _read_float(summary: Mapping[str, float | int], key: str) -> float:
        return _to_finite(summary.get(key, 0.0), fallback=0.0)

    @staticmethod
    def _safe_ratio(numerator: float, denominator: float) -> float:
        if denominator <= 0.0:
            return 0.0
        return KPIBaselineCollector._clamp_ratio(numerator / denominator)

    @staticmethod
    def _clamp_ratio(value: float) -> float:
        numeric = _to_finite(value, fallback=0.0)
        if numeric < 0.0:
            return 0.0
        if numeric > 1.0:
            return 1.0
        return numeric

    @staticmethod
    def _merge_evidence_refs(*buckets: tuple[KPIValue, ...]) -> tuple[str, ...]:
        refs: list[str] = []
        seen: set[str] = set()
        for bucket in buckets:
            for item in bucket:
                for ref in item.evidence_refs:
                    if ref in seen:
                        continue
                    seen.add(ref)
                    refs.append(ref)
        return tuple(refs)

    @staticmethod
    def _resolve_threshold(name: str) -> tuple[str, float]:
        resolved: Mapping[str, tuple[str, float]] = MappingProxyType(
            {
                "throughput": (">=", float(KPI_MAPPING["primary"].metrics[0].threshold)),
                "latency": ("<=", float(KPI_MAPPING["tertiary"].metrics[1].threshold) * 1000.0),
                "error_rate": ("<=", float(KPI_MAPPING["tertiary"].metrics[2].threshold)),
                "cci_utilization": (">=", float(KPI_MAPPING["secondary"].metrics[0].threshold)),
                "squad_formation_time": ("<=", float(KPI_MAPPING["tertiary"].metrics[1].threshold)),
                "audit_coverage": (">=", float(KPI_MAPPING["primary"].metrics[0].threshold)),
                "waiver_rate": ("<=", float(KPI_MAPPING["tertiary"].metrics[2].threshold)),
            }
        )
        threshold = resolved.get(name)
        if threshold is None:
            raise ValueError(f"Unknown KPI '{name}'.")
        return threshold


_collector: KPIBaselineCollector | None = None
_collector_lock = threading.Lock()


def get_kpi_collector() -> KPIBaselineCollector:
    global _collector
    if _collector is not None:
        return _collector
    with _collector_lock:
        if _collector is None:
            _collector = KPIBaselineCollector()
    return _collector


__all__ = [
    "KPIBaseline",
    "KPIBaselineCollector",
    "KPIValue",
    "PRIMARY_KPIS",
    "SECONDARY_KPIS",
    "TERTIARY_KPIS",
    "get_kpi_collector",
]
