from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from typing import cast

import pytest
from event_bus.bus.models import BROADCAST_TARGET, MessageEnvelope, create_envelope
from event_bus.bus.router import MessageRouter, RouterConfig, _router
from event_bus.bus.state_machine import MessageLifecycleRegistry
from event_bus.core.constants import MessageType


def _valid_envelope(**overrides: object) -> MessageEnvelope:
    payload = {"task_id": "TASK-20260220-001", "ok": True}
    envelope = create_envelope(
        message_type=MessageType.TASK_ASSIGNED.value,
        source="worker",
        target="alpha",
        payload=payload,
        priority="normal",
    )
    if not overrides:
        return envelope
    return MessageEnvelope(
        event_id=cast(str, overrides.get("event_id", envelope.event_id)),
        intent_id=cast(str, overrides.get("intent_id", envelope.intent_id)),
        message_type=cast(str, overrides.get("message_type", envelope.message_type)),
        source=cast(str, overrides.get("source", envelope.source)),
        target=cast(str, overrides.get("target", envelope.target)),
        payload=cast(dict[str, object], overrides.get("payload", dict(envelope.payload))),
        timestamp=cast(str, overrides.get("timestamp", envelope.timestamp)),
        ttl_seconds=cast(int, overrides.get("ttl_seconds", envelope.ttl_seconds)),
        priority=cast(str, overrides.get("priority", envelope.priority)),
    )


def test_subscribe_returns_subscription() -> None:
    router = MessageRouter()
    subscription = router.subscribe("alpha", "task.*", "R")
    assert subscription.subscriber_id == "alpha"
    assert subscription.channel_pattern == "task.*"


def test_subscribe_deduplicates_same_pattern_and_raci() -> None:
    router = MessageRouter()
    first = router.subscribe("alpha", "task.*", "R")
    second = router.subscribe("alpha", "task.*", "R")
    assert first is second
    assert len(router.list_subscriptions()) == 1


def test_unsubscribe_existing_subscription_returns_true() -> None:
    router = MessageRouter()
    router.subscribe("alpha", "task.*", "R")
    assert router.unsubscribe("alpha", "task.*") is True
    assert router.list_subscriptions() == ()


def test_unsubscribe_missing_subscription_returns_false() -> None:
    router = MessageRouter()
    assert router.unsubscribe("alpha", "task.*") is False


def test_command_routes_only_to_target_subscriber() -> None:
    router = MessageRouter()
    router.subscribe("alpha", "task.*", "R")
    router.subscribe("beta", "task.*", "I")

    receipts = router.route(_valid_envelope(target="alpha"))

    assert len(receipts) == 1
    assert receipts[0].subscriber_id == "alpha"


def test_command_returns_empty_when_target_not_subscribed() -> None:
    router = MessageRouter()
    router.subscribe("beta", "task.*", "I")
    assert router.route(_valid_envelope(target="alpha")) == []


def test_command_requires_matching_channel_pattern() -> None:
    router = MessageRouter()
    router.subscribe("alpha", "rfc.*", "R")
    assert router.route(_valid_envelope(target="alpha")) == []


def test_command_filter_false_blocks_delivery() -> None:
    router = MessageRouter()
    router.subscribe("alpha", "task.*", "R", filter_fn=lambda _: False)
    assert router.route(_valid_envelope(target="alpha")) == []


def test_command_filter_exception_fails_closed() -> None:
    router = MessageRouter()

    def _boom(_: MessageEnvelope) -> bool:
        raise RuntimeError("bad filter")

    router.subscribe("alpha", "task.*", "R", filter_fn=_boom)
    assert router.route(_valid_envelope(target="alpha")) == []


def test_event_broadcast_delivers_to_all_matching_subscribers() -> None:
    router = MessageRouter()
    router.subscribe("alpha", "task.*", "R")
    router.subscribe("beta", "task.*", "I")
    router.subscribe("gamma", "rfc.*", "C")

    receipts = router.route(_valid_envelope(target=BROADCAST_TARGET))

    assert {item.subscriber_id for item in receipts} == {"alpha", "beta"}


def test_event_broadcast_with_no_subscribers_returns_empty_list() -> None:
    router = MessageRouter()
    assert router.route(_valid_envelope(target=BROADCAST_TARGET)) == []


def test_event_broadcast_deduplicates_same_subscriber_multiple_patterns() -> None:
    router = MessageRouter()
    router.subscribe("alpha", "task.*", "R")
    router.subscribe("alpha", "*", "I")

    receipts = router.route(_valid_envelope(target=BROADCAST_TARGET))

    assert len(receipts) == 1
    assert receipts[0].subscriber_id == "alpha"


def test_event_filter_function_is_applied() -> None:
    router = MessageRouter()
    router.subscribe("allow", "task.*", "R", filter_fn=lambda env: bool(env.payload["ok"]))
    router.subscribe("deny", "task.*", "I", filter_fn=lambda _: False)

    receipts = router.route(_valid_envelope(target=BROADCAST_TARGET))

    assert [item.subscriber_id for item in receipts] == ["allow"]


def test_channel_pattern_glob_matches_rfc_message() -> None:
    router = MessageRouter()
    router.subscribe("board", "rfc.*", "A")

    envelope = _valid_envelope(
        message_type=MessageType.RFC_REVIEW_REQUEST.value,
        target=BROADCAST_TARGET,
    )
    receipts = router.route(envelope)

    assert [item.subscriber_id for item in receipts] == ["board"]


def test_unknown_prefix_message_routes_with_normalized_topic() -> None:
    router = MessageRouter()
    router.subscribe("watcher", "status.*", "I")

    envelope = _valid_envelope(
        message_type=MessageType.STATUS_UPDATE.value,
        target=BROADCAST_TARGET,
    )
    receipts = router.route(envelope)

    assert [item.subscriber_id for item in receipts] == ["watcher"]


def test_ttl_expired_message_is_rejected() -> None:
    router = MessageRouter()
    router.subscribe("alpha", "task.*", "R")
    old_ts = (datetime.now(timezone.utc) - timedelta(seconds=120)).isoformat()
    envelope = _valid_envelope(target="alpha", timestamp=old_ts, ttl_seconds=1)

    with pytest.raises(ValueError, match="expired"):
        router.route(envelope)


def test_invalid_id_message_is_rejected() -> None:
    router = MessageRouter()
    router.subscribe("alpha", "task.*", "R")
    envelope = cast(
        MessageEnvelope,
        SimpleNamespace(
            event_id="BAD-20260220-001",
            intent_id="INT-20260220-001",
            message_type=MessageType.TASK_ASSIGNED.value,
            source="worker",
            target="alpha",
            payload={"x": 1},
            timestamp=datetime.now(timezone.utc).isoformat(),
            ttl_seconds=300,
            priority="normal",
        ),
    )

    with pytest.raises(ValueError, match="event_id"):
        router.route(envelope)


def test_unknown_message_type_is_rejected_fail_closed() -> None:
    router = MessageRouter()
    router.subscribe("alpha", "task.*", "R")
    envelope = cast(
        MessageEnvelope,
        SimpleNamespace(
            event_id="EVT-20260220-001",
            intent_id="INT-20260220-001",
            message_type="NOT_CANONICAL",
            source="worker",
            target="alpha",
            payload={"x": 1},
            timestamp=datetime.now(timezone.utc).isoformat(),
            ttl_seconds=300,
            priority="normal",
        ),
    )

    with pytest.raises(ValueError, match="Unknown message_type"):
        router.route(envelope)


def test_routing_registers_message_lifecycle() -> None:
    registry = MessageLifecycleRegistry()
    router = MessageRouter(lifecycle_registry=registry)
    router.subscribe("alpha", "task.*", "R")
    envelope = _valid_envelope(target="alpha")

    router.route(envelope)

    assert registry.get(envelope.event_id) is not None


def test_router_module_singleton_exists() -> None:
    assert isinstance(_router, MessageRouter)


def test_list_subscriptions_returns_deterministic_order() -> None:
    router = MessageRouter()
    router.subscribe("beta", "task.*", "I")
    router.subscribe("alpha", "task.*", "R")

    listing = router.list_subscriptions()
    assert [item.subscriber_id for item in listing] == ["alpha", "beta"]


def test_custom_router_config_prefix_mapping_is_applied() -> None:
    config = RouterConfig(prefix_to_channel={"status": "status.*"})
    router = MessageRouter(config=config)
    router.subscribe("watcher", "status.*", "I")

    envelope = _valid_envelope(
        message_type=MessageType.STATUS_UPDATE.value,
        target=BROADCAST_TARGET,
    )
    receipts = router.route(envelope)

    assert [item.subscriber_id for item in receipts] == ["watcher"]


def test_ack_required_propagates_by_priority() -> None:
    router = MessageRouter()
    router.subscribe("alpha", "task.*", "R")
    envelope = _valid_envelope(target="alpha", priority="high")

    receipts = router.route(envelope)

    assert len(receipts) == 1
    assert receipts[0].ack_required is True


def test_thread_safety_concurrent_subscribe_and_route() -> None:
    router = MessageRouter()

    def subscribe_one(index: int) -> None:
        router.subscribe(f"sub-{index:03d}", "task.*", "I")

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(subscribe_one, range(80)))

    envelope = _valid_envelope(target=BROADCAST_TARGET)
    receipts = router.route(envelope)

    assert len(receipts) == 80
