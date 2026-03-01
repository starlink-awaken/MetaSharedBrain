from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from threading import Lock

from event_bus.bus.models import DeliveryReceipt
from event_bus.bus.state_machine import _registry

VALID_ACK_STATUSES = frozenset({"pending", "acked", "timeout", "exhausted"})


@dataclass(frozen=True, slots=True)
class AckTracker:
    event_id: str
    subscriber_id: str
    created_at: datetime
    timeout_seconds: float = 300.0
    max_retries: int = 3
    retry_count: int = 0
    last_retry_at: datetime | None = None
    status: str = "pending"

    def __post_init__(self) -> None:
        if not isinstance(self.event_id, str) or self.event_id.strip() == "":
            raise ValueError("event_id must be a non-empty string.")
        if not isinstance(self.subscriber_id, str) or self.subscriber_id.strip() == "":
            raise ValueError("subscriber_id must be a non-empty string.")
        if not isinstance(self.created_at, datetime):
            raise ValueError("created_at must be a datetime.")
        if self.created_at.tzinfo is None:
            raise ValueError("created_at must be timezone-aware (UTC).")
        if not isinstance(self.timeout_seconds, (int, float)) or self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be a positive number.")
        if not isinstance(self.max_retries, int) or self.max_retries < 0:
            raise ValueError("max_retries must be a non-negative integer.")
        if not isinstance(self.retry_count, int) or self.retry_count < 0:
            raise ValueError("retry_count must be a non-negative integer.")
        if self.retry_count > self.max_retries:
            raise ValueError("retry_count cannot exceed max_retries.")
        if self.last_retry_at is not None:
            if not isinstance(self.last_retry_at, datetime):
                raise ValueError("last_retry_at must be a datetime when provided.")
            if self.last_retry_at.tzinfo is None:
                raise ValueError("last_retry_at must be timezone-aware (UTC).")
        if self.status not in VALID_ACK_STATUSES:
            raise ValueError(f"status must be one of: {sorted(VALID_ACK_STATUSES)}.")


class AckManager:
    def __init__(self) -> None:
        self._trackers: dict[tuple[str, str], AckTracker] = {}
        self._lock = Lock()

    def track(self, receipt: DeliveryReceipt, timeout_seconds: float = 300.0) -> None:
        if not receipt.ack_required:
            return

        tracker = AckTracker(
            event_id=receipt.event_id,
            subscriber_id=receipt.subscriber_id,
            created_at=datetime.now(timezone.utc),
            timeout_seconds=timeout_seconds,
        )
        key = (receipt.event_id, receipt.subscriber_id)
        with self._lock:
            self._trackers[key] = tracker

    def acknowledge(self, event_id: str, subscriber_id: str) -> AckTracker | None:
        key = (event_id, subscriber_id)
        should_advance_lifecycle = False
        with self._lock:
            existing = self._trackers.get(key)
            if existing is None:
                return None
            if existing.status == "acked":
                updated = existing
            else:
                updated = replace(existing, status="acked")
                should_advance_lifecycle = True
            self._trackers[key] = updated

        if not should_advance_lifecycle:
            return updated

        lifecycle = _registry.get(event_id)
        if lifecycle is not None:
            try:
                if lifecycle.current_state == "PENDING":
                    lifecycle.mark_read(reason="ack_manager_auto_read")
                lifecycle.acknowledge(reason="ack_manager_acknowledged")
            except Exception:
                return updated
        return updated

    def check_timeouts(self) -> list[AckTracker]:
        timed_out: list[AckTracker] = []
        now_utc = datetime.now(timezone.utc).timestamp()

        with self._lock:
            for key, tracker in tuple(self._trackers.items()):
                if tracker.status != "pending":
                    continue

                expires_at = tracker.created_at.timestamp() + tracker.timeout_seconds
                if expires_at >= now_utc:
                    continue

                updated = replace(tracker, status="timeout")
                self._trackers[key] = updated
                timed_out.append(updated)

        return timed_out

    def retry(self, event_id: str, subscriber_id: str) -> AckTracker | None:
        key = (event_id, subscriber_id)
        now = datetime.now(timezone.utc)

        with self._lock:
            existing = self._trackers.get(key)
            if existing is None:
                return None
            if existing.status == "acked":
                return existing
            if existing.retry_count >= existing.max_retries:
                exhausted = replace(existing, status="exhausted")
                self._trackers[key] = exhausted
                return None

            next_retry_count = existing.retry_count + 1
            next_timeout = min(existing.timeout_seconds * (2**next_retry_count), 900.0)
            updated = replace(
                existing,
                created_at=now,
                timeout_seconds=next_timeout,
                retry_count=next_retry_count,
                last_retry_at=now,
                status="pending",
            )
            self._trackers[key] = updated
            return updated

    def get_pending(self, subscriber_id: str | None = None) -> list[AckTracker]:
        with self._lock:
            pending = [
                tracker for tracker in self._trackers.values() if tracker.status == "pending"
            ]
        if subscriber_id is None:
            return sorted(pending, key=lambda item: (item.event_id, item.subscriber_id))
        return sorted(
            (item for item in pending if item.subscriber_id == subscriber_id),
            key=lambda item: (item.event_id, item.subscriber_id),
        )

    def get_stats(self) -> dict[str, int]:
        with self._lock:
            values = tuple(self._trackers.values())
        return {
            "total_tracked": len(values),
            "pending": sum(1 for item in values if item.status == "pending"),
            "acked": sum(1 for item in values if item.status == "acked"),
            "timed_out": sum(1 for item in values if item.status == "timeout"),
            "exhausted": sum(1 for item in values if item.status == "exhausted"),
        }


_ack_manager = AckManager()


__all__ = ["AckManager", "AckTracker", "VALID_ACK_STATUSES", "_ack_manager"]
