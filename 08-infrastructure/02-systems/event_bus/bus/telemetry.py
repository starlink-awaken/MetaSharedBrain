from __future__ import annotations

import logging
import math
import time
from collections import deque
from dataclasses import dataclass, replace
from threading import Lock

from event_bus.bus.models import CHANNELS

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class TelemetryRecord:
    event_id: str
    channel: str
    message_type: str
    published_at: float
    delivered_at: float | None = None
    acknowledged_at: float | None = None
    dlq_at: float | None = None
    subscriber_count: int = 0


@dataclass(frozen=True, slots=True)
class ChannelMetrics:
    channel: str
    total_published: int = 0
    total_delivered: int = 0
    total_acknowledged: int = 0
    total_dlq: int = 0
    avg_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    delivery_rate: float = 0.0
    ack_rate: float = 0.0


class BusTelemetry:
    def __init__(self, max_records: int = 10000) -> None:
        if not isinstance(max_records, int) or max_records <= 0:
            raise ValueError("max_records must be a positive integer.")
        self._max_records = max_records
        self._records: dict[str, TelemetryRecord] = {}
        self._order: deque[str] = deque(maxlen=max_records)
        self._lock = Lock()

    def record_publish(
        self,
        event_id: str,
        channel: str,
        message_type: str,
        subscriber_count: int = 0,
    ) -> None:
        try:
            if not isinstance(event_id, str) or event_id.strip() == "":
                return
            if not isinstance(channel, str) or channel.strip() == "":
                return
            if not isinstance(message_type, str) or message_type.strip() == "":
                return
            resolved_subscriber_count = max(int(subscriber_count), 0)
            now = time.time()

            with self._lock:
                if event_id in self._records:
                    existing = self._records[event_id]
                    self._records[event_id] = replace(
                        existing,
                        channel=channel,
                        message_type=message_type,
                        subscriber_count=resolved_subscriber_count,
                    )
                    return

                if len(self._order) == self._max_records:
                    evicted_event_id = self._order.popleft()
                    self._records.pop(evicted_event_id, None)

                self._order.append(event_id)
                self._records[event_id] = TelemetryRecord(
                    event_id=event_id,
                    channel=channel,
                    message_type=message_type,
                    published_at=now,
                    subscriber_count=resolved_subscriber_count,
                )
        except Exception:
            logger.exception("telemetry record_publish failed for event_id=%r", event_id)

    def record_delivery(self, event_id: str) -> None:
        self._record_timestamp(event_id=event_id, field_name="delivered_at")

    def record_ack(self, event_id: str) -> None:
        self._record_timestamp(event_id=event_id, field_name="acknowledged_at")

    def record_dlq(self, event_id: str) -> None:
        self._record_timestamp(event_id=event_id, field_name="dlq_at")

    def get_channel_metrics(self, channel: str) -> ChannelMetrics:
        with self._lock:
            values = tuple(self._records.values())
        return self._compute_channel_metrics(channel=channel, records=values)

    def get_all_metrics(self) -> dict[str, ChannelMetrics]:
        with self._lock:
            values = tuple(self._records.values())

        channels = {channel.name for channel in CHANNELS}
        channels.update(record.channel for record in values)
        return {
            channel_name: self._compute_channel_metrics(channel=channel_name, records=values)
            for channel_name in sorted(channels)
        }

    def get_summary(self) -> dict[str, float | int]:
        with self._lock:
            values = tuple(self._records.values())

        total_published = len(values)
        total_delivered = sum(1 for item in values if item.delivered_at is not None)
        total_acknowledged = sum(1 for item in values if item.acknowledged_at is not None)
        total_dlq = sum(1 for item in values if item.dlq_at is not None)
        latencies = self._latencies_ms(values)

        return {
            "total_published": total_published,
            "total_delivered": total_delivered,
            "total_acknowledged": total_acknowledged,
            "total_dlq": total_dlq,
            "avg_latency_ms": self._average(latencies),
            "p95_latency_ms": self._p95(latencies),
            "delivery_rate": self._safe_ratio(total_delivered, total_published),
            "ack_rate": self._safe_ratio(total_acknowledged, total_delivered),
            "active_channels": len({item.channel for item in values}),
            "max_records": self._max_records,
        }

    def reset(self) -> None:
        with self._lock:
            self._records.clear()
            self._order.clear()

    def _record_timestamp(self, event_id: str, field_name: str) -> None:
        try:
            if not isinstance(event_id, str) or event_id.strip() == "":
                return

            with self._lock:
                record = self._records.get(event_id)
                if record is None:
                    return
                self._records[event_id] = replace(record, **{field_name: time.time()})
        except Exception:
            logger.exception("telemetry %s failed for event_id=%r", field_name, event_id)

    @classmethod
    def _compute_channel_metrics(
        cls,
        *,
        channel: str,
        records: tuple[TelemetryRecord, ...],
    ) -> ChannelMetrics:
        selected = [item for item in records if item.channel == channel]
        total_published = len(selected)
        total_delivered = sum(1 for item in selected if item.delivered_at is not None)
        total_acknowledged = sum(1 for item in selected if item.acknowledged_at is not None)
        total_dlq = sum(1 for item in selected if item.dlq_at is not None)
        latencies = cls._latencies_ms(selected)
        return ChannelMetrics(
            channel=channel,
            total_published=total_published,
            total_delivered=total_delivered,
            total_acknowledged=total_acknowledged,
            total_dlq=total_dlq,
            avg_latency_ms=cls._average(latencies),
            p95_latency_ms=cls._p95(latencies),
            delivery_rate=cls._safe_ratio(total_delivered, total_published),
            ack_rate=cls._safe_ratio(total_acknowledged, total_delivered),
        )

    @staticmethod
    def _latencies_ms(records: tuple[TelemetryRecord, ...] | list[TelemetryRecord]) -> list[float]:
        return [
            (item.delivered_at - item.published_at) * 1000.0
            for item in records
            if item.delivered_at is not None
        ]

    @staticmethod
    def _average(values: list[float]) -> float:
        if not values:
            return 0.0
        return float(sum(values) / len(values))

    @staticmethod
    def _p95(values: list[float]) -> float:
        if not values:
            return 0.0
        ordered = sorted(values)
        index = max(0, math.ceil(len(ordered) * 0.95) - 1)
        return float(ordered[index])

    @staticmethod
    def _safe_ratio(numerator: int, denominator: int) -> float:
        if denominator <= 0:
            return 0.0
        return float(numerator / denominator)


_telemetry: BusTelemetry | None = None


def get_bus_telemetry() -> BusTelemetry:
    global _telemetry
    if _telemetry is None:
        _telemetry = BusTelemetry()
    return _telemetry


__all__ = ["BusTelemetry", "ChannelMetrics", "TelemetryRecord", "get_bus_telemetry"]
