from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from fnmatch import fnmatch
from threading import Lock
from types import MappingProxyType

from event_bus.bus.id_binding import BusIdManager, bus_id_manager
from event_bus.bus.models import BROADCAST_TARGET, DeliveryReceipt, MessageEnvelope, Subscription
from event_bus.bus.state_machine import MessageLifecycleRegistry, _registry
from event_bus.core.constants import CANONICAL_MESSAGE_TYPES, MessageType


def _canonical_message_type_values() -> frozenset[str]:
    return frozenset(
        message_type.value if isinstance(message_type, MessageType) else str(message_type)
        for message_type in CANONICAL_MESSAGE_TYPES
    )


@dataclass(frozen=True, slots=True)
class RouterConfig:
    broadcast_target: str = BROADCAST_TARGET
    prefix_to_channel: Mapping[str, str] = MappingProxyType(
        {
            "task": "task.*",
            "rfc": "rfc.*",
            "squad": "squad.*",
            "gate": "gate.*",
            "kpi": "kpi.*",
        }
    )

    def __post_init__(self) -> None:
        if not isinstance(self.broadcast_target, str) or self.broadcast_target.strip() == "":
            raise ValueError("broadcast_target must be a non-empty string.")
        if not isinstance(self.prefix_to_channel, Mapping):
            raise ValueError("prefix_to_channel must be a mapping.")

        frozen = MappingProxyType(dict(self.prefix_to_channel))
        for prefix, channel in frozen.items():
            if not isinstance(prefix, str) or prefix.strip() == "":
                raise ValueError("prefix_to_channel keys must be non-empty strings.")
            if not isinstance(channel, str) or channel.strip() == "":
                raise ValueError("prefix_to_channel values must be non-empty strings.")
        object.__setattr__(self, "prefix_to_channel", frozen)


class MessageRouter:
    def __init__(
        self,
        *,
        config: RouterConfig | None = None,
        id_manager: BusIdManager | None = None,
        lifecycle_registry: MessageLifecycleRegistry | None = None,
    ) -> None:
        self._config = config or RouterConfig()
        self._id_manager = id_manager or bus_id_manager
        self._lifecycle_registry = lifecycle_registry or _registry
        self._subscriptions_by_subscriber: dict[str, list[Subscription]] = {}
        self._lock = Lock()
        self._canonical_message_types = _canonical_message_type_values()

    def subscribe(
        self,
        subscriber_id: str,
        channel_pattern: str,
        raci_type: str,
        filter_fn: Callable[[MessageEnvelope], bool] | None = None,
    ) -> Subscription:
        subscription = Subscription(
            subscriber_id=subscriber_id,
            channel_pattern=channel_pattern,
            raci_type=raci_type,
            filter_fn=filter_fn,
        )
        with self._lock:
            bucket = self._subscriptions_by_subscriber.setdefault(subscriber_id, [])
            for existing in bucket:
                if existing.channel_pattern == channel_pattern and existing.raci_type == raci_type:
                    return existing
            bucket.append(subscription)
        return subscription

    def unsubscribe(self, subscriber_id: str, channel_pattern: str) -> bool:
        with self._lock:
            bucket = self._subscriptions_by_subscriber.get(subscriber_id)
            if bucket is None:
                return False

            kept = [item for item in bucket if item.channel_pattern != channel_pattern]
            if len(kept) == len(bucket):
                return False

            if kept:
                self._subscriptions_by_subscriber[subscriber_id] = kept
            else:
                del self._subscriptions_by_subscriber[subscriber_id]
            return True

    def route(self, envelope: MessageEnvelope) -> list[DeliveryReceipt]:
        self._validate_for_route(envelope)
        self._lifecycle_registry.get_or_register(envelope.event_id)

        with self._lock:
            subscriptions = tuple(
                sorted(
                    (
                        item
                        for bucket in self._subscriptions_by_subscriber.values()
                        for item in bucket
                    ),
                    key=lambda item: (item.subscriber_id, item.channel_pattern, item.raci_type),
                )
            )

        channel_topic = self._message_type_to_topic(envelope.message_type)
        if envelope.target == self._config.broadcast_target:
            return self._route_event(
                envelope=envelope, channel_topic=channel_topic, subs=subscriptions
            )
        return self._route_command(
            envelope=envelope, channel_topic=channel_topic, subs=subscriptions
        )

    def list_subscriptions(self) -> tuple[Subscription, ...]:
        with self._lock:
            return tuple(
                sorted(
                    (
                        item
                        for bucket in self._subscriptions_by_subscriber.values()
                        for item in bucket
                    ),
                    key=lambda item: (item.subscriber_id, item.channel_pattern, item.raci_type),
                )
            )

    def _route_command(
        self,
        *,
        envelope: MessageEnvelope,
        channel_topic: str,
        subs: tuple[Subscription, ...],
    ) -> list[DeliveryReceipt]:
        target_subs = (item for item in subs if item.subscriber_id == envelope.target)
        if not any(True for _ in target_subs):
            return []

        for item in subs:
            if item.subscriber_id != envelope.target:
                continue
            if not fnmatch(channel_topic, item.channel_pattern):
                continue
            if not self._passes_filter(item, envelope):
                continue
            return [
                DeliveryReceipt.from_envelope(envelope=envelope, subscriber_id=item.subscriber_id)
            ]
        return []

    def _route_event(
        self,
        *,
        envelope: MessageEnvelope,
        channel_topic: str,
        subs: tuple[Subscription, ...],
    ) -> list[DeliveryReceipt]:
        receipts: list[DeliveryReceipt] = []
        delivered_subscribers: set[str] = set()
        for item in subs:
            if item.subscriber_id in delivered_subscribers:
                continue
            if not fnmatch(channel_topic, item.channel_pattern):
                continue
            if not self._passes_filter(item, envelope):
                continue
            delivered_subscribers.add(item.subscriber_id)
            receipts.append(
                DeliveryReceipt.from_envelope(envelope=envelope, subscriber_id=item.subscriber_id)
            )
        return receipts

    def _validate_for_route(self, envelope: MessageEnvelope) -> None:
        errors = self._id_manager.validate_message_ids(envelope)
        if errors:
            raise ValueError("; ".join(errors))

        if envelope.message_type not in self._canonical_message_types:
            raise ValueError(f"Unknown message_type '{envelope.message_type}'.")

        timestamp = envelope.timestamp
        if timestamp.endswith("Z"):
            timestamp = f"{timestamp[:-1]}+00:00"

        created_at = datetime.fromisoformat(timestamp)
        expires_at = created_at.timestamp() + envelope.ttl_seconds
        now_utc = datetime.now(timezone.utc).timestamp()
        if now_utc > expires_at:
            raise ValueError(f"Message '{envelope.event_id}' expired and cannot be routed.")

    def _message_type_to_topic(self, message_type: str) -> str:
        prefix, _, suffix = message_type.lower().partition("_")
        mapped = self._config.prefix_to_channel.get(prefix)
        if mapped is not None:
            stem = mapped[:-1] if mapped.endswith("*") else mapped
            return f"{stem}{suffix}" if suffix else stem.rstrip(".")
        return message_type.lower().replace("_", ".")

    @staticmethod
    def _passes_filter(subscription: Subscription, envelope: MessageEnvelope) -> bool:
        filter_fn = subscription.filter_fn
        if filter_fn is None:
            return True
        if not callable(filter_fn):
            return False
        try:
            return bool(filter_fn(envelope))
        except Exception:
            return False


_router = MessageRouter()


__all__ = ["MessageRouter", "RouterConfig", "_router"]
