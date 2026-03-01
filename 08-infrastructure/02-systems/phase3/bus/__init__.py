"""phase3.bus — Context Bus package.

Public surface
--------------
``EventBusBridge``
    Drop-in replacement for the deprecated ``hive.event_bus.EventBus``.
    See :mod:`phase3.bus.bridge` and RFC-017-A for migration details.

``MessageRouter`` / ``_router``
    In-process pub/sub router used internally by the bridge and by
    phase3-native consumers.

``create_envelope`` / ``MessageEnvelope``
    Helpers for constructing typed bus messages.
"""

from event_bus.bus.bridge import EventBusBridge, HiveEvent  # noqa: F401
from event_bus.bus.models import (  # noqa: F401
    BROADCAST_TARGET,
    CANONICAL_MESSAGE_TYPE_VALUES,
    MessageEnvelope,
    create_envelope,
)
from event_bus.bus.router import MessageRouter, _router  # noqa: F401

__all__ = [
    "BROADCAST_TARGET",
    "CANONICAL_MESSAGE_TYPE_VALUES",
    "EventBusBridge",
    "HiveEvent",
    "MessageEnvelope",
    "MessageRouter",
    "_router",
    "create_envelope",
]
