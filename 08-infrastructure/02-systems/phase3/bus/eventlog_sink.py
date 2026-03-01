from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from threading import Lock

from event_bus.bus.models import MessageEnvelope

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True, init=False)
class EventLogSink:
    _event_log_manager: object | None
    _lock: Lock
    _total_persisted: int
    _errors: int
    _last_persisted_at: str | None

    def __init__(self, event_log_manager: object | None = None) -> None:
        object.__setattr__(self, "_event_log_manager", event_log_manager)
        object.__setattr__(self, "_lock", Lock())
        object.__setattr__(self, "_total_persisted", 0)
        object.__setattr__(self, "_errors", 0)
        object.__setattr__(self, "_last_persisted_at", None)

    def _get_manager(self) -> object:
        with self._lock:
            manager = self._event_log_manager
            if manager is not None:
                return manager
            from memory.event_log import EventLogManager

            manager = EventLogManager()
            object.__setattr__(self, "_event_log_manager", manager)
            return manager

    def _record_success(self) -> None:
        now_utc = datetime.now(timezone.utc).isoformat()
        with self._lock:
            object.__setattr__(self, "_total_persisted", self._total_persisted + 1)
            object.__setattr__(self, "_last_persisted_at", now_utc)

    def _record_error(self) -> None:
        with self._lock:
            object.__setattr__(self, "_errors", self._errors + 1)

    @staticmethod
    def _is_non_empty_string(value: object) -> bool:
        return isinstance(value, str) and value.strip() != ""

    def persist_message(
        self,
        envelope: MessageEnvelope,
        state_before: str,
        state_after: str,
        evidence_refs: tuple[str, ...] | None = None,
    ) -> str:
        if not isinstance(envelope, MessageEnvelope):
            return ""
        if not self._is_non_empty_string(state_before):
            return ""
        if not self._is_non_empty_string(state_after):
            return ""

        payload = {
            "event_id": envelope.event_id,
            "source": envelope.source,
            "target": envelope.target,
            "payload": dict(envelope.payload),
            "state_before": state_before,
            "state_after": state_after,
            "evidence_refs": tuple(evidence_refs or ()),
            "timestamp": envelope.timestamp,
            "ttl_seconds": envelope.ttl_seconds,
            "priority": envelope.priority,
        }
        intent_id = envelope.intent_id if self._is_non_empty_string(envelope.intent_id) else None
        causality_id = envelope.event_id

        try:
            manager = self._get_manager()
            event_id = manager.append_event(
                event_type=envelope.message_type,
                payload=payload,
                intent_id=intent_id,
                causality_id=causality_id,
            )
        except Exception as exc:
            self._record_error()
            logger.warning("Failed to persist bus message to event log: %s", exc)
            return ""

        if not self._is_non_empty_string(event_id):
            self._record_error()
            logger.warning("EventLogManager.append_event returned invalid event id.")
            return ""

        self._record_success()
        return event_id

    def persist_state_change(
        self,
        envelope: MessageEnvelope,
        old_state: str,
        new_state: str,
    ) -> str:
        return self.persist_message(
            envelope=envelope,
            state_before=old_state,
            state_after=new_state,
            evidence_refs=(),
        )

    def persist_dlq_entry(self, dlq_entry: object) -> str:
        envelope = getattr(dlq_entry, "envelope", None)
        if not isinstance(envelope, MessageEnvelope):
            return ""

        reason = getattr(dlq_entry, "reason", "unknown")
        reason_detail = getattr(dlq_entry, "reason_detail", "")
        entry_id = getattr(dlq_entry, "entry_id", "")
        created_at = getattr(dlq_entry, "created_at", None)
        retry_history = tuple(getattr(dlq_entry, "retry_history", ()))
        source_subscriber_id = getattr(dlq_entry, "source_subscriber_id", None)

        evidence_refs = (
            f"dlq_reason:{reason}",
            f"dlq_entry:{entry_id}",
        )
        state_before = "delivery"
        state_after = "dlq"

        payload_overrides = {
            "dlq_entry_id": entry_id,
            "dlq_reason": reason,
            "dlq_reason_detail": reason_detail,
            "dlq_created_at": created_at,
            "dlq_retry_history": retry_history,
            "dlq_source_subscriber_id": source_subscriber_id,
        }

        if not self._is_non_empty_string(state_before):
            return ""
        if not self._is_non_empty_string(state_after):
            return ""

        payload = {
            "event_id": envelope.event_id,
            "source": envelope.source,
            "target": envelope.target,
            "payload": {**dict(envelope.payload), **payload_overrides},
            "state_before": state_before,
            "state_after": state_after,
            "evidence_refs": evidence_refs,
            "timestamp": envelope.timestamp,
            "ttl_seconds": envelope.ttl_seconds,
            "priority": envelope.priority,
        }

        try:
            manager = self._get_manager()
            event_id = manager.append_event(
                event_type="DLQ_ENTRY",
                payload=payload,
                intent_id=envelope.intent_id,
                causality_id=envelope.event_id,
            )
        except Exception as exc:
            self._record_error()
            logger.warning("Failed to persist DLQ entry to event log: %s", exc)
            return ""

        if not self._is_non_empty_string(event_id):
            self._record_error()
            logger.warning("EventLogManager.append_event returned invalid event id for DLQ entry.")
            return ""

        self._record_success()
        return event_id

    def get_stats(self) -> dict[str, int | str | None]:
        with self._lock:
            return {
                "total_persisted": self._total_persisted,
                "errors": self._errors,
                "last_persisted_at": self._last_persisted_at,
            }


_sink: EventLogSink | None = None
_sink_lock = Lock()


def get_event_log_sink() -> EventLogSink:
    global _sink
    with _sink_lock:
        if _sink is None:
            _sink = EventLogSink()
        return _sink


__all__ = ["EventLogSink", "get_event_log_sink", "_sink"]
