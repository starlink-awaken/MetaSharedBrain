from __future__ import annotations

import itertools
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from threading import Lock

from event_bus.bus.models import MessageEnvelope


class DlqReason(str, Enum):
    TIMEOUT = "timeout"
    EXHAUSTED = "exhausted"
    UNDELIVERABLE = "undeliverable"
    REJECTED = "rejected"
    ERROR = "error"


VALID_DLQ_REASONS = frozenset(reason.value for reason in DlqReason)
_entry_counter = itertools.count(1)


@dataclass(frozen=True, slots=True)
class DlqEntry:
    entry_id: str
    envelope: MessageEnvelope
    reason: str
    reason_detail: str
    created_at: float
    retry_history: tuple[dict[str, object], ...] = ()
    source_subscriber_id: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.entry_id, str) or self.entry_id.strip() == "":
            raise ValueError("entry_id must be a non-empty string.")
        if not isinstance(self.envelope, MessageEnvelope):
            raise ValueError("envelope must be a MessageEnvelope instance.")
        if self.reason not in VALID_DLQ_REASONS:
            raise ValueError(f"reason must be one of: {sorted(VALID_DLQ_REASONS)}.")
        if not isinstance(self.reason_detail, str) or self.reason_detail.strip() == "":
            raise ValueError("reason_detail must be a non-empty string.")
        if not isinstance(self.created_at, (int, float)) or self.created_at <= 0:
            raise ValueError("created_at must be a positive UTC timestamp.")

        normalized_history: list[dict[str, object]] = []
        for attempt in self.retry_history:
            if not isinstance(attempt, dict):
                raise ValueError("retry_history entries must be dictionaries.")
            if set(attempt.keys()) != {"attempt", "at", "error"}:
                raise ValueError("retry_history entries must include exactly: attempt, at, error.")
            normalized_history.append(
                {
                    "attempt": int(attempt["attempt"]),
                    "at": float(attempt["at"]),
                    "error": str(attempt["error"]),
                }
            )
        object.__setattr__(self, "retry_history", tuple(normalized_history))

        if self.source_subscriber_id is not None:
            if (
                not isinstance(self.source_subscriber_id, str)
                or self.source_subscriber_id.strip() == ""
            ):
                raise ValueError("source_subscriber_id must be a non-empty string when provided.")


class DeadLetterQueue:
    def __init__(self) -> None:
        self._entries: dict[str, DlqEntry] = {}
        self._lock = Lock()

    @property
    def size(self) -> int:
        with self._lock:
            return len(self._entries)

    def add(
        self,
        envelope: MessageEnvelope,
        reason: str,
        reason_detail: str,
        retry_history: list[dict[str, object]] | None = None,
        source_subscriber_id: str | None = None,
    ) -> DlqEntry:
        if reason not in VALID_DLQ_REASONS:
            raise ValueError(f"reason must be one of: {sorted(VALID_DLQ_REASONS)}.")

        created_at = datetime.now(timezone.utc).timestamp()
        retry_payload = retry_history or []

        with self._lock:
            sequence = next(_entry_counter)
            millis = int(created_at * 1000)
            entry_id = f"DLQ-{millis}-{sequence:06d}"
            entry = DlqEntry(
                entry_id=entry_id,
                envelope=envelope,
                reason=reason,
                reason_detail=reason_detail,
                created_at=created_at,
                retry_history=tuple(retry_payload),
                source_subscriber_id=source_subscriber_id,
            )
            self._entries[entry_id] = entry
            return entry

    def get(self, entry_id: str) -> DlqEntry | None:
        with self._lock:
            return self._entries.get(entry_id)

    def list_entries(self, reason: str | None = None, limit: int = 100) -> list[DlqEntry]:
        if reason is not None and reason not in VALID_DLQ_REASONS:
            raise ValueError(f"reason must be one of: {sorted(VALID_DLQ_REASONS)}.")
        if not isinstance(limit, int) or limit <= 0:
            raise ValueError("limit must be a positive integer.")

        with self._lock:
            entries = tuple(self._entries.values())

        if reason is not None:
            entries = tuple(item for item in entries if item.reason == reason)
        ordered = sorted(entries, key=lambda item: (item.created_at, item.entry_id), reverse=True)
        return ordered[:limit]

    def remove(self, entry_id: str) -> bool:
        with self._lock:
            if entry_id not in self._entries:
                return False
            del self._entries[entry_id]
            return True

    def clear(self) -> None:
        with self._lock:
            self._entries.clear()

    def get_stats(self) -> dict[str, int]:
        stats = dict.fromkeys(sorted(VALID_DLQ_REASONS), 0)
        with self._lock:
            values = tuple(self._entries.values())

        for entry in values:
            stats[entry.reason] += 1
        return stats


_dlq = DeadLetterQueue()


__all__ = [
    "DeadLetterQueue",
    "DlqEntry",
    "DlqReason",
    "VALID_DLQ_REASONS",
    "_dlq",
]
