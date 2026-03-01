"""Squad telemetry metrics.

Metrics: formation_time, completion_rate, cci_utilization, coordination_overhead.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass

__all__ = (
    "SquadMetrics",
    "SquadTelemetry",
    "get_squad_telemetry",
)


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


def _require_non_negative(value: float, field_name: str) -> float:
    numeric = float(value)
    if numeric < 0.0:
        raise ValueError(f"{field_name} must be >= 0.0.")
    return numeric


def _require_unit_interval(value: float, field_name: str) -> float:
    numeric = float(value)
    if not 0.0 <= numeric <= 1.0:
        raise ValueError(f"{field_name} must be in [0.0, 1.0].")
    return numeric


@dataclass(frozen=True, slots=True)
class SquadMetrics:
    squad_id: str
    formation_time_seconds: float
    completion_rate: float
    cci_utilization: float
    coordination_overhead: float
    collected_at: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "squad_id", _require_non_empty(self.squad_id, "squad_id"))
        object.__setattr__(
            self,
            "formation_time_seconds",
            _require_non_negative(self.formation_time_seconds, "formation_time_seconds"),
        )
        object.__setattr__(
            self,
            "completion_rate",
            _require_unit_interval(self.completion_rate, "completion_rate"),
        )
        object.__setattr__(
            self,
            "cci_utilization",
            _require_unit_interval(self.cci_utilization, "cci_utilization"),
        )
        object.__setattr__(
            self,
            "coordination_overhead",
            _require_non_negative(self.coordination_overhead, "coordination_overhead"),
        )
        object.__setattr__(self, "collected_at", float(self.collected_at))


class SquadTelemetry:
    def __init__(self) -> None:
        self._metrics: dict[str, SquadMetrics] = {}
        self._completion_counts: dict[str, tuple[int, int]] = {}
        self._lock = threading.Lock()

    def record_formation(self, squad_id: str, formation_time: float) -> None:
        """Record squad formation time."""
        resolved_squad_id = _require_non_empty(squad_id, "squad_id")
        resolved_formation_time = _require_non_negative(formation_time, "formation_time")

        with self._lock:
            baseline = self._metrics.get(resolved_squad_id)
            self._metrics[resolved_squad_id] = self._build_metrics(
                squad_id=resolved_squad_id,
                formation_time_seconds=resolved_formation_time,
                completion_rate=baseline.completion_rate if baseline is not None else 0.0,
                cci_utilization=baseline.cci_utilization if baseline is not None else 0.0,
                coordination_overhead=baseline.coordination_overhead
                if baseline is not None
                else 0.0,
            )

    def record_completion(self, squad_id: str, success: bool) -> None:
        """Record squad completion status."""
        resolved_squad_id = _require_non_empty(squad_id, "squad_id")

        with self._lock:
            previous_successes, previous_total = self._completion_counts.get(
                resolved_squad_id, (0, 0)
            )
            next_successes = previous_successes + (1 if bool(success) else 0)
            next_total = previous_total + 1
            self._completion_counts[resolved_squad_id] = (next_successes, next_total)

            baseline = self._metrics.get(resolved_squad_id)
            completion_rate = float(next_successes / next_total)
            self._metrics[resolved_squad_id] = self._build_metrics(
                squad_id=resolved_squad_id,
                formation_time_seconds=(
                    baseline.formation_time_seconds if baseline is not None else 0.0
                ),
                completion_rate=completion_rate,
                cci_utilization=baseline.cci_utilization if baseline is not None else 0.0,
                coordination_overhead=baseline.coordination_overhead
                if baseline is not None
                else 0.0,
            )

    def record_cci(self, squad_id: str, avg_cci: float) -> None:
        """Record average CCI utilization."""
        resolved_squad_id = _require_non_empty(squad_id, "squad_id")
        resolved_avg_cci = _require_unit_interval(avg_cci, "avg_cci")

        with self._lock:
            baseline = self._metrics.get(resolved_squad_id)
            self._metrics[resolved_squad_id] = self._build_metrics(
                squad_id=resolved_squad_id,
                formation_time_seconds=(
                    baseline.formation_time_seconds if baseline is not None else 0.0
                ),
                completion_rate=baseline.completion_rate if baseline is not None else 0.0,
                cci_utilization=resolved_avg_cci,
                coordination_overhead=baseline.coordination_overhead
                if baseline is not None
                else 0.0,
            )

    def record_coordination(self, squad_id: str, overhead_seconds: float) -> None:
        """Record coordination overhead."""
        resolved_squad_id = _require_non_empty(squad_id, "squad_id")
        resolved_overhead = _require_non_negative(overhead_seconds, "overhead_seconds")

        with self._lock:
            baseline = self._metrics.get(resolved_squad_id)
            next_overhead = (
                baseline.coordination_overhead + resolved_overhead
                if baseline is not None
                else resolved_overhead
            )
            self._metrics[resolved_squad_id] = self._build_metrics(
                squad_id=resolved_squad_id,
                formation_time_seconds=(
                    baseline.formation_time_seconds if baseline is not None else 0.0
                ),
                completion_rate=baseline.completion_rate if baseline is not None else 0.0,
                cci_utilization=baseline.cci_utilization if baseline is not None else 0.0,
                coordination_overhead=next_overhead,
            )

    def get_metrics(self, squad_id: str) -> SquadMetrics | None:
        """Get metrics for a squad."""
        resolved_squad_id = _require_non_empty(squad_id, "squad_id")
        with self._lock:
            return self._metrics.get(resolved_squad_id)

    def get_summary(self) -> dict[str, float | int]:
        """Get aggregate summary of all squad metrics."""
        with self._lock:
            snapshots = tuple(self._metrics.values())

        total_squads = len(snapshots)
        if total_squads == 0:
            return {
                "total_squads": 0,
                "avg_formation_time_seconds": 0.0,
                "avg_completion_rate": 0.0,
                "avg_cci_utilization": 0.0,
                "avg_coordination_overhead": 0.0,
            }

        return {
            "total_squads": total_squads,
            "avg_formation_time_seconds": float(
                sum(item.formation_time_seconds for item in snapshots) / total_squads
            ),
            "avg_completion_rate": float(
                sum(item.completion_rate for item in snapshots) / total_squads
            ),
            "avg_cci_utilization": float(
                sum(item.cci_utilization for item in snapshots) / total_squads
            ),
            "avg_coordination_overhead": float(
                sum(item.coordination_overhead for item in snapshots) / total_squads
            ),
        }

    def reset(self) -> None:
        """Reset all telemetry records."""
        with self._lock:
            self._metrics.clear()
            self._completion_counts.clear()

    @staticmethod
    def _build_metrics(
        *,
        squad_id: str,
        formation_time_seconds: float,
        completion_rate: float,
        cci_utilization: float,
        coordination_overhead: float,
    ) -> SquadMetrics:
        return SquadMetrics(
            squad_id=squad_id,
            formation_time_seconds=formation_time_seconds,
            completion_rate=completion_rate,
            cci_utilization=cci_utilization,
            coordination_overhead=coordination_overhead,
            collected_at=time.time(),
        )


_telemetry: SquadTelemetry | None = None
_telemetry_lock = threading.Lock()


def get_squad_telemetry() -> SquadTelemetry:
    global _telemetry
    if _telemetry is not None:
        return _telemetry

    with _telemetry_lock:
        if _telemetry is None:
            _telemetry = SquadTelemetry()
    return _telemetry
