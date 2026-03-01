"""EventBus Compatibility Bridge — RFC-017-A

Drop-in replacement for ``hive.event_bus.EventBus`` that internally routes
through the phase3 ``MessageRouter`` while preserving the original
``subscribe`` / ``publish`` / ``emit`` API for gradual, zero-disruption
migration.

Migration status
----------------
- phase3/bus/bridge.py                           ← this file (canonical)
- hive/telemetry_api.py                          ← migrated (RFC-017-A)
- 10-support/03-bridge/sharedbrain-interface.py  ← pending (RFC-017-B)
- 10-support/03-bridge/brain_core_mixin.py       ← pending (RFC-017-B)
- hive/secure_event_bus.py                       ← pending (RFC-017-C)

Usage (migration)
-----------------
Old::

    from event_bus import EventBus
    bus = EventBus()

New (one-line change)::

    from event_bus.bus.bridge import EventBusBridge as EventBus
    bus = EventBus()

All ``subscribe`` / ``publish`` / ``emit`` call-sites remain unchanged.
"""

from __future__ import annotations

import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from threading import Lock
from typing import Any

from event_bus.bus.models import BROADCAST_TARGET, create_envelope
from event_bus.bus.router import MessageRouter, RouterConfig
from event_bus.core.constants import MessageType

# ---------------------------------------------------------------------------
# Intent → Canonical MessageType mapping
# ---------------------------------------------------------------------------
# Maps lower-cased, underscore-normalised legacy intent strings to the
# canonical MessageType enum values used by the phase3 bus.  Unknown intents
# fall back to STATUS_UPDATE, which is the safest no-op signal.

_INTENT_TO_MESSAGE_TYPE: dict[str, str] = {
    # ── telemetry / UI control ──────────────────────────────────────────
    "ui_mass_adjustment": MessageType.STATUS_UPDATE.value,
    "telemetry_update": MessageType.STATUS_UPDATE.value,
    "telemetry_flush": MessageType.STATUS_UPDATE.value,
    "status_update": MessageType.STATUS_UPDATE.value,
    "neural_pulse": MessageType.STATUS_UPDATE.value,
    # ── task lifecycle ──────────────────────────────────────────────────
    "task_assigned": MessageType.TASK_ASSIGNED.value,
    "task_completed": MessageType.TASK_COMPLETED.value,
    "task_blocked": MessageType.TASK_BLOCKED.value,
    # ── RFC lifecycle ───────────────────────────────────────────────────
    "rfc_submitted": MessageType.RFC_SUBMITTED.value,
    "rfc_review": MessageType.RFC_REVIEW_REQUEST.value,
    "rfc_review_request": MessageType.RFC_REVIEW_REQUEST.value,
    "rfc_status": MessageType.RFC_STATUS.value,
    # ── system events ───────────────────────────────────────────────────
    "system_reload": MessageType.SYSTEM_RELOAD.value,
    "session_start": MessageType.SESSION_START.value,
    "session_end": MessageType.SESSION_END.value,
    "interrupt": MessageType.INTERRUPT.value,
    "help_needed": MessageType.HELP_NEEDED.value,
    "change_propagation": MessageType.CHANGE_PROPAGATION.value,
    "retro_complete": MessageType.RETRO_COMPLETE.value,
    "standard_published": MessageType.STANDARD_PUBLISHED.value,
}

_DEFAULT_MESSAGE_TYPE: str = MessageType.STATUS_UPDATE.value

# Channel wildcard used when registering bridge subscribers in the router
# fnmatch("task.completed", "*") → True, so "*" matches all topics.
_BRIDGE_CHANNEL_PATTERN = "*"


def _resolve_message_type(intent: str | None) -> str:
    """Map a legacy intent string to a canonical ``MessageType`` value.

    Normalises the intent to lowercase with underscores, then performs
    exact → prefix → suffix lookups before falling back to STATUS_UPDATE.
    """
    if not intent:
        return _DEFAULT_MESSAGE_TYPE

    normalised = intent.lower().replace("-", "_").strip()

    # Exact match
    if normalised in _INTENT_TO_MESSAGE_TYPE:
        return _INTENT_TO_MESSAGE_TYPE[normalised]

    # Prefix / suffix fuzzy match
    for key, value in _INTENT_TO_MESSAGE_TYPE.items():
        if normalised.startswith(key) or key.startswith(normalised):
            return value

    return _DEFAULT_MESSAGE_TYPE


# ---------------------------------------------------------------------------
# HiveEvent — preserved for backward-compat with legacy subscriber callbacks
# ---------------------------------------------------------------------------


@dataclass
class HiveEvent:
    """Legacy event envelope — mirrors ``hive.event_bus.HiveEvent`` exactly.

    Existing subscriber callbacks receive this object unchanged so that
    migrated callers need no modifications beyond the import swap.
    """

    trace_id: str
    sender: str
    receiver: str
    intent: str
    payload: dict[str, Any]
    signature: str = ""
    context_hash: str = ""
    timestamp: float = field(default_factory=time.time)


# ---------------------------------------------------------------------------
# EventBusBridge
# ---------------------------------------------------------------------------


class EventBusBridge:
    """Drop-in replacement for ``hive.event_bus.EventBus``.

    Maintains full backward-compat (subscribe / publish / emit) while
    internally routing through the phase3 ``MessageRouter`` for observability,
    RACI accounting, and dead-letter queueing.

    Thread-safety
    ~~~~~~~~~~~~~
    All public methods are safe to call from multiple threads.  The singleton
    instance is created exactly once even under concurrent construction.
    """

    _instance: EventBusBridge | None = None
    _class_lock: Lock = Lock()

    # ------------------------------------------------------------------
    # Singleton construction
    # ------------------------------------------------------------------

    def __new__(cls) -> EventBusBridge:
        with cls._class_lock:
            if cls._instance is None:
                inst = super().__new__(cls)
                inst._init()
                cls._instance = inst
        return cls._instance

    def _init(self) -> None:
        """One-time instance initialiser (invoked once from ``__new__``)."""
        # Legacy registry: receiver → [callback, ...]
        self._legacy_subscribers: dict[str, list[Callable[[HiveEvent], None]]] = {}
        self._legacy_lock: Lock = Lock()

        # Dead-letter queue (mirrors EventBus.dlq)
        self.dlq: list[HiveEvent] = []

        # Phase3 in-process router — no network socket required
        self._router: MessageRouter = MessageRouter(config=RouterConfig())

    # ------------------------------------------------------------------
    # Public API  — subscribe / publish / emit
    # ------------------------------------------------------------------

    def subscribe(self, receiver: str, callback: Callable[[HiveEvent], None]) -> None:
        """Register *callback* for events targeted at *receiver*.

        Preserves ``EventBus.subscribe(receiver, callback)`` signature
        exactly.  Also registers *receiver* in the phase3 router (RACI
        role **I**nformed) for observability; this registration is
        best-effort and never raises.
        """
        with self._legacy_lock:
            self._legacy_subscribers.setdefault(receiver, []).append(callback)

        # Best-effort phase3 router registration
        try:
            self._router.subscribe(
                subscriber_id=receiver,
                channel_pattern=_BRIDGE_CHANNEL_PATTERN,
                raci_type="I",
            )
        except Exception:
            pass

    def unsubscribe(self, receiver: str) -> None:
        """Remove all callbacks registered for *receiver*.

        Not present in original EventBus but added here for completeness
        and testability; safe to call whether or not *receiver* was
        previously subscribed.
        """
        with self._legacy_lock:
            self._legacy_subscribers.pop(receiver, None)
        try:
            self._router.unsubscribe(
                subscriber_id=receiver,
                channel_pattern=_BRIDGE_CHANNEL_PATTERN,
            )
        except Exception:
            pass

    def publish(self, event_dict: dict[str, Any]) -> None:
        """Publish an event, routing to both phase3 router and legacy callbacks.

        Preserves ``EventBus.publish(event_dict)`` signature exactly.
        *event_dict* must contain ``sender``, ``receiver``, ``intent``,
        ``payload`` keys (``trace_id`` is auto-generated when absent).
        """
        if "trace_id" not in event_dict:
            event_dict = {**event_dict, "trace_id": str(uuid.uuid4())}

        event = HiveEvent(
            trace_id=event_dict.get("trace_id", str(uuid.uuid4())),
            sender=event_dict.get("sender", "unknown"),
            receiver=event_dict.get("receiver", "all"),
            intent=event_dict.get("intent", ""),
            payload=event_dict.get("payload", {}),
            signature=event_dict.get("signature", ""),
            context_hash=event_dict.get("context_hash", ""),
        )

        # Phase3 routing first (observability, receipts, lifecycle tracking)
        self._route_via_phase3(event)

        # Legacy callback routing (actual delivery to registered receivers)
        self._route_legacy(event)

    def emit(self, event_dict: dict[str, Any]) -> None:
        """Alias for :meth:`publish` — some callers prefer this name."""
        self.publish(event_dict)

    # ------------------------------------------------------------------
    # Introspection helpers
    # ------------------------------------------------------------------

    @property
    def subscribers(self) -> dict[str, list[Callable]]:
        """Read-only view of the legacy subscriber registry.

        Mirrors the ``EventBus.subscribers`` attribute so that code that
        inspects the registry directly continues to work.
        """
        with self._legacy_lock:
            return dict(self._legacy_subscribers)

    def list_phase3_subscriptions(self) -> tuple:
        """Return the current phase3 router subscription list.

        Useful for introspection / testing; not part of the legacy API.
        """
        return self._router.list_subscriptions()

    # ------------------------------------------------------------------
    # Internal: phase3 routing
    # ------------------------------------------------------------------

    def _route_via_phase3(self, event: HiveEvent) -> None:
        """Wrap the ``HiveEvent`` in a ``MessageEnvelope`` and route it
        through the phase3 ``MessageRouter``.

        Failures are swallowed intentionally — phase3 routing is
        best-effort for bridge callers; legacy delivery is the source
        of truth during the migration window.
        """
        try:
            target = BROADCAST_TARGET if event.receiver == "all" else event.receiver
            message_type = _resolve_message_type(event.intent)

            envelope = create_envelope(
                message_type=message_type,
                source=event.sender,
                target=target,
                payload={
                    "intent": event.intent,
                    "trace_id": event.trace_id,
                    **{k: v for k, v in event.payload.items() if isinstance(v, (str, int, float, bool, type(None)))},
                },
            )
            self._router.route(envelope)
        except Exception:
            # Best-effort: never propagate phase3 exceptions to callers
            pass

    # ------------------------------------------------------------------
    # Internal: legacy callback routing
    # ------------------------------------------------------------------

    def _route_legacy(self, event: HiveEvent) -> None:
        """Deliver *event* to registered legacy callbacks.

        Mirrors the original ``EventBus`` routing logic exactly:

        * ``receiver == "all"``  → broadcast to every registered callback
        * ``receiver`` in registry → deliver to that receiver's callbacks
        * no match               → append to DLQ
        """
        receiver = event.receiver

        with self._legacy_lock:
            if receiver == "all":
                callbacks: list[Callable] = [
                    cb
                    for cbs in self._legacy_subscribers.values()
                    for cb in cbs
                ]
            elif receiver in self._legacy_subscribers:
                callbacks = list(self._legacy_subscribers[receiver])
            else:
                self.dlq.append(event)
                return

        for callback in callbacks:
            try:
                callback(event)
            except Exception as exc:
                print(f"[EventBusBridge] Error in subscriber '{receiver}': {exc}")
                self.dlq.append(event)

    # ------------------------------------------------------------------
    # Class-level reset (test isolation helper)
    # ------------------------------------------------------------------

    @classmethod
    def _reset(cls) -> None:
        """Destroy the singleton instance — for test isolation ONLY.

        Do NOT call in production code.
        """
        with cls._class_lock:
            cls._instance = None


__all__ = [
    "EventBusBridge",
    "HiveEvent",
    "_resolve_message_type",
]
