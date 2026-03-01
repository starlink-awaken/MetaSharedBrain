# DEPRECATED (RFC-012/013/014): Use 08-infrastructure/02-systems/event-bus/bus/ instead.
# This module is retained for backward-compat only. Do NOT add new subscribers here.
# Migration guide: https://github.com/SharedBrain/SharedBrain/blob/main/04-governance/01-rfc/RFC-017-phase3-runtime-integration.md
#
# For a backward-compatible migration shim that emits targeted warnings and
# provides wrap_for_phase3() bridging, use hive.event_bus_compat instead.
#
# Active callers that must migrate to phase3/bus (RFC-014 tracking):
#   - hive/telemetry_api.py
#   - 10-support/03-bridge/sharedbrain-interface.py
#   - 10-support/03-bridge/brain_core_mixin.py
import time
import uuid
import warnings
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

warnings.warn(
    "hive.event_bus is deprecated (RFC-014). Migrate to phase3.bus.bus_daemon. "
    "See 04-governance/01-rfc/RFC-017.",
    DeprecationWarning,
    stacklevel=2,
)


@dataclass
class HiveEvent:
    trace_id: str
    sender: str
    receiver: str
    intent: str
    payload: dict[str, Any]
    signature: str = ""
    context_hash: str = ""
    timestamp: float = field(default_factory=time.time)


class EventBus:
    """
    TraceID Hive Event Bus (RFC-001).
    Singleton pub/sub broker for cross-realm communication.
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.subscribers = {}
            cls._instance.dlq = []
        return cls._instance

    def subscribe(self, receiver: str, callback: Callable):
        if receiver not in self.subscribers:
            self.subscribers[receiver] = []
        self.subscribers[receiver].append(callback)

    def publish(self, event_dict: dict[str, Any]):
        if "trace_id" not in event_dict:
            event_dict["trace_id"] = str(uuid.uuid4())

        event = HiveEvent(**event_dict)

        # Route to subscribers
        receiver = event.receiver

        # RFC-026: Support broadcast via "all"
        if receiver == "all":
            all_targets = list(self.subscribers.values())
            for callbacks in all_targets:
                for callback in callbacks:
                    try:
                        callback(event)
                    except Exception as e:
                        print(f"[EventBus] Error in broadcast subscriber: {e}")
            return

        if receiver in self.subscribers:
            for callback in self.subscribers[receiver]:
                try:
                    callback(event)
                except Exception as e:
                    print(f"[EventBus] Error in subscriber {receiver}: {e}")
                    self.dlq.append(event)
        else:
            # No subscriber, send to DLQ
            self.dlq.append(event)
