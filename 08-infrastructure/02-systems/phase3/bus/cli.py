from __future__ import annotations

"""Programmatic Context Bus CLI commands.

This module intentionally exposes plain functions (no argparse/click) so callers
can invoke Context Bus commands from other modules and existing CLI surfaces.
All public functions are fail-safe and return JSON-serializable dictionaries.
"""

import importlib  # noqa: E402
import logging  # noqa: E402
from dataclasses import asdict  # noqa: E402
from typing import Any  # noqa: E402

from event_bus.bus.models import (  # noqa: E402
    CANONICAL_MESSAGE_TYPE_VALUES,
    CHANNELS,
    create_envelope,
)

logger = logging.getLogger(__name__)

PUBLISH_ERRORS: dict[int, str] = {
    1001: "invalid_message_type",
    1002: "invalid_channel",
    1003: "router_error",
    1004: "no_subscribers",
}
REPLAY_ERRORS: dict[int, str] = {
    2001: "entry_not_found",
    2002: "replay_failed",
    2003: "invalid_channel",
}
RESET_ERRORS: dict[int, str] = {
    3001: "confirmation_required",
}

_VALID_CHANNELS = frozenset(channel.name for channel in CHANNELS)
_PREFIX_TO_CHANNEL = {
    "task": "task.*",
    "rfc": "rfc.*",
    "squad": "squad.*",
    "gate": "gate.*",
    "kpi": "kpi.*",
}


def _error(code: int, message: str) -> dict[str, Any]:
    return {"status": "error", "code": code, "message": message}


def _resolve_singleton(module_path: str, getter_name: str, fallback_name: str) -> Any:
    module = importlib.import_module(module_path)
    getter = getattr(module, getter_name, None)
    if callable(getter):
        return getter()
    return getattr(module, fallback_name)


def _get_router() -> Any:
    return _resolve_singleton("phase3.bus.router", "get_router", "_router")


def _get_ack_manager() -> Any:
    return _resolve_singleton("phase3.bus.ack_manager", "get_ack_manager", "_ack_manager")


def _get_dlq() -> Any:
    return _resolve_singleton("phase3.bus.dlq", "get_dlq", "_dlq")


def _get_event_log_sink() -> Any:
    return _resolve_singleton("phase3.bus.eventlog_sink", "get_event_log_sink", "_sink")


def _get_telemetry() -> Any:
    return _resolve_singleton("phase3.bus.telemetry", "get_bus_telemetry", "_telemetry")


def _derive_channel(message_type: str) -> str:
    prefix = message_type.lower().partition("_")[0]
    if prefix in _PREFIX_TO_CHANNEL:
        return _PREFIX_TO_CHANNEL[prefix]
    return f"{prefix}.*" if prefix else "unknown"


def _validate_channel(channel: str) -> bool:
    return channel in _VALID_CHANNELS


def _publish_envelope(router: Any, envelope: Any) -> list[Any]:
    publish_fn = getattr(router, "publish", None)
    if callable(publish_fn):
        return list(publish_fn(envelope))
    route_fn = getattr(router, "route", None)
    if callable(route_fn):
        return list(route_fn(envelope))
    raise RuntimeError("router_publish_method_missing")


def _entry_channel(entry: Any) -> str:
    envelope = getattr(entry, "envelope", None)
    message_type = getattr(envelope, "message_type", "")
    return _derive_channel(str(message_type))


def _serialize_entry(entry: Any) -> dict[str, Any]:
    envelope = getattr(entry, "envelope", None)
    return {
        "entry_id": getattr(entry, "entry_id", ""),
        "reason": getattr(entry, "reason", ""),
        "reason_detail": getattr(entry, "reason_detail", ""),
        "event_id": getattr(envelope, "event_id", ""),
        "message_type": getattr(envelope, "message_type", ""),
        "channel": _entry_channel(entry),
        "created_at": getattr(entry, "created_at", None),
    }


def _metrics_to_dict(metrics: Any) -> dict[str, Any]:
    try:
        return asdict(metrics)
    except Exception:
        return dict(vars(metrics))


def bus_publish(
    message_type: str,
    source: str,
    target: str,
    payload: dict,
    channel: str | None = None,
    priority: str = "normal",
) -> dict[str, Any]:
    """Publish one envelope and return deterministic publish result."""
    try:
        if message_type not in CANONICAL_MESSAGE_TYPE_VALUES:
            return _error(1001, PUBLISH_ERRORS[1001])

        resolved_channel = channel or _derive_channel(message_type)
        if channel is not None and not _validate_channel(channel):
            return _error(1002, PUBLISH_ERRORS[1002])

        envelope = create_envelope(
            message_type=message_type,
            source=source,
            target=target,
            payload=payload,
            priority=priority,
        )
        router = _get_router()
        receipts = _publish_envelope(router, envelope)
        if not receipts:
            return _error(1004, PUBLISH_ERRORS[1004])

        return {"status": "ok", "event_id": envelope.event_id, "channel": resolved_channel}
    except Exception as exc:
        logger.exception("bus_publish failed")
        return _error(1003, f"{PUBLISH_ERRORS[1003]}:{exc}")


def bus_status(channel: str | None = None, verbose: bool = False) -> dict[str, Any]:
    """Return bus status summary, with optional channel filter and verbose ack details."""
    try:
        if channel is not None and not _validate_channel(channel):
            return _error(1002, PUBLISH_ERRORS[1002])

        telemetry = _get_telemetry()
        ack_manager = _get_ack_manager()
        dlq = _get_dlq()
        sink = _get_event_log_sink()

        if channel is None:
            channels_metrics = {
                name: _metrics_to_dict(metrics)
                for name, metrics in telemetry.get_all_metrics().items()
            }
        else:
            channels_metrics = {channel: _metrics_to_dict(telemetry.get_channel_metrics(channel))}

        pending_items = ack_manager.get_pending()
        result: dict[str, Any] = {
            "status": "ok",
            "channels": channels_metrics,
            "pending_acks": len(pending_items),
            "dlq_size": int(dlq.size),
            "telemetry": telemetry.get_summary(),
            "ack_stats": ack_manager.get_stats(),
            "dlq_stats": dlq.get_stats(),
            "event_log": sink.get_stats(),
        }
        if verbose:
            result["pending_ack_details"] = [
                {
                    "event_id": item.event_id,
                    "subscriber_id": item.subscriber_id,
                    "status": item.status,
                    "retry_count": item.retry_count,
                    "timeout_seconds": item.timeout_seconds,
                }
                for item in pending_items
            ]
        return result
    except Exception as exc:
        logger.exception("bus_status failed")
        return _error(1003, f"status_error:{exc}")


def bus_replay(
    entry_id: str | None = None,
    channel: str | None = None,
    max_entries: int = 10,
) -> dict[str, Any]:
    """Replay DLQ entries by entry id or channel, or list entries when no filters exist."""
    try:
        if channel is not None and not _validate_channel(channel):
            return _error(2003, REPLAY_ERRORS[2003])
        if not isinstance(max_entries, int) or max_entries <= 0:
            max_entries = 10

        dlq = _get_dlq()
        router = _get_router()

        if entry_id is not None:
            entry = dlq.get(entry_id)
            if entry is None:
                return _error(2001, REPLAY_ERRORS[2001])
            try:
                receipts = _publish_envelope(router, entry.envelope)
                if not receipts:
                    return _error(2002, REPLAY_ERRORS[2002])
                dlq.remove(entry.entry_id)
                return {
                    "status": "ok",
                    "replayed": 1,
                    "failed": 0,
                    "entries": [_serialize_entry(entry)],
                }
            except Exception as exc:
                logger.exception("bus_replay failed for entry_id=%s", entry_id)
                return _error(2002, f"{REPLAY_ERRORS[2002]}:{exc}")

        entries = list(dlq.list_entries(limit=max_entries))
        if channel is not None:
            entries = [item for item in entries if _entry_channel(item) == channel]

        if entry_id is None and channel is None:
            return {
                "status": "ok",
                "replayed": 0,
                "failed": 0,
                "entries": [_serialize_entry(item) for item in entries],
            }

        replayed = 0
        failed = 0
        replay_entries: list[dict[str, Any]] = []
        for item in entries:
            try:
                receipts = _publish_envelope(router, item.envelope)
                if not receipts:
                    failed += 1
                    replay_entries.append({**_serialize_entry(item), "status": "failed"})
                    continue
                replayed += 1
                dlq.remove(item.entry_id)
                replay_entries.append({**_serialize_entry(item), "status": "replayed"})
            except Exception:
                failed += 1
                replay_entries.append({**_serialize_entry(item), "status": "failed"})

        return {
            "status": "ok",
            "replayed": replayed,
            "failed": failed,
            "entries": replay_entries,
        }
    except Exception as exc:
        logger.exception("bus_replay failed")
        return _error(2002, f"{REPLAY_ERRORS[2002]}:{exc}")


def bus_reset(confirm: bool = False) -> dict[str, Any]:
    """Reset telemetry, DLQ, and ack tracking with explicit confirmation guard."""
    try:
        if not confirm:
            return _error(3001, RESET_ERRORS[3001])

        telemetry = _get_telemetry()
        dlq = _get_dlq()
        ack_manager = _get_ack_manager()

        telemetry.reset()
        dlq.clear()

        reset_ack = getattr(ack_manager, "reset", None)
        if callable(reset_ack):
            reset_ack()
        else:
            lock = getattr(ack_manager, "_lock", None)
            trackers = getattr(ack_manager, "_trackers", None)
            if lock is not None and trackers is not None:
                with lock:
                    trackers.clear()

        return {"status": "ok", "reset": ["telemetry", "dlq", "ack_stats"]}
    except Exception as exc:
        logger.exception("bus_reset failed")
        return _error(3001, f"reset_failed:{exc}")


__all__ = [
    "PUBLISH_ERRORS",
    "REPLAY_ERRORS",
    "RESET_ERRORS",
    "bus_publish",
    "bus_replay",
    "bus_reset",
    "bus_status",
]
