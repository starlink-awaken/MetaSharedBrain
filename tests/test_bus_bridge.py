"""
Tests for phase3.bus.bridge — EventBusBridge compatibility shim (RFC-017-A).

Test strategy (TDD)
-------------------
RED  → tests written before bridge.py existed, verifying the interface.
GREEN → bridge.py written to make these pass.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Ensure phase3 package is importable
# ---------------------------------------------------------------------------
_INFRA = Path(__file__).resolve().parent.parent / "08-infrastructure" / "02-systems"
if str(_INFRA) not in sys.path:
    sys.path.insert(0, str(_INFRA))


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def reset_bridge_singleton():
    """Destroy the singleton before and after every test for isolation."""
    from event_bus.bus.bridge import EventBusBridge

    EventBusBridge._reset()
    yield
    EventBusBridge._reset()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _make_bus():
    from event_bus.bus.bridge import EventBusBridge

    return EventBusBridge()


# ===========================================================================
# 1. Singleton contract
# ===========================================================================


class TestSingleton:
    def test_same_instance_each_call(self):
        bus1 = _make_bus()
        bus2 = _make_bus()
        assert bus1 is bus2

    def test_reset_yields_fresh_instance(self):
        from event_bus.bus.bridge import EventBusBridge

        bus1 = _make_bus()
        EventBusBridge._reset()
        bus2 = _make_bus()
        assert bus1 is not bus2


# ===========================================================================
# 2. subscribe / unsubscribe
# ===========================================================================


class TestSubscribe:
    def test_subscribe_adds_callback(self):
        bus = _make_bus()
        received: list = []
        bus.subscribe("agent_a", received.append)
        assert "agent_a" in bus.subscribers
        assert len(bus.subscribers["agent_a"]) == 1

    def test_multiple_callbacks_same_receiver(self):
        bus = _make_bus()
        cb1, cb2 = lambda e: None, lambda e: None  # noqa: E731
        bus.subscribe("rx", cb1)
        bus.subscribe("rx", cb2)
        assert len(bus.subscribers["rx"]) == 2

    def test_unsubscribe_removes_receiver(self):
        bus = _make_bus()
        bus.subscribe("rx", lambda e: None)
        bus.unsubscribe("rx")
        assert "rx" not in bus.subscribers

    def test_unsubscribe_non_existent_is_safe(self):
        bus = _make_bus()
        bus.unsubscribe("ghost")  # must not raise


# ===========================================================================
# 3. publish — targeted delivery
# ===========================================================================


class TestPublishTargeted:
    def test_targeted_delivery(self):
        bus = _make_bus()
        received: list = []
        bus.subscribe("governor", received.append)
        bus.publish(
            {"sender": "ui", "receiver": "governor", "intent": "ui_mass_adjustment", "payload": {}}
        )
        assert len(received) == 1

    def test_correct_hive_event_fields(self):
        bus = _make_bus()
        captured: list = []
        bus.subscribe("governor", captured.append)
        bus.publish(
            {
                "sender": "control_panel",
                "receiver": "governor",
                "intent": "status_update",
                "payload": {"node_id": "n1", "mass": 42},
            }
        )
        evt = captured[0]
        assert evt.sender == "control_panel"
        assert evt.receiver == "governor"
        assert evt.intent == "status_update"
        assert evt.payload == {"node_id": "n1", "mass": 42}

    def test_trace_id_auto_generated(self):
        bus = _make_bus()
        captured: list = []
        bus.subscribe("tgt", captured.append)
        bus.publish({"sender": "s", "receiver": "tgt", "intent": "x", "payload": {}})
        assert captured[0].trace_id  # non-empty

    def test_explicit_trace_id_preserved(self):
        bus = _make_bus()
        captured: list = []
        bus.subscribe("tgt", captured.append)
        bus.publish(
            {
                "trace_id": "my-trace-123",
                "sender": "s",
                "receiver": "tgt",
                "intent": "x",
                "payload": {},
            }
        )
        assert captured[0].trace_id == "my-trace-123"

    def test_no_subscriber_goes_to_dlq(self):
        bus = _make_bus()
        bus.publish({"sender": "s", "receiver": "nobody", "intent": "x", "payload": {}})
        assert len(bus.dlq) == 1

    def test_callback_exception_goes_to_dlq(self):
        bus = _make_bus()

        def bad_callback(event):
            raise RuntimeError("boom")

        bus.subscribe("rx", bad_callback)
        bus.publish({"sender": "s", "receiver": "rx", "intent": "x", "payload": {}})
        assert len(bus.dlq) == 1


# ===========================================================================
# 4. publish — broadcast (receiver == "all")
# ===========================================================================


class TestBroadcast:
    def test_broadcast_reaches_all_subscribers(self):
        bus = _make_bus()
        seen_a: list = []
        seen_b: list = []
        bus.subscribe("agent_a", seen_a.append)
        bus.subscribe("agent_b", seen_b.append)
        bus.publish({"sender": "sys", "receiver": "all", "intent": "system_reload", "payload": {}})
        assert len(seen_a) == 1
        assert len(seen_b) == 1

    def test_broadcast_no_subscribers_no_dlq(self):
        """Broadcasting to empty registry should not add to DLQ."""
        bus = _make_bus()
        bus.publish({"sender": "sys", "receiver": "all", "intent": "system_reload", "payload": {}})
        assert len(bus.dlq) == 0


# ===========================================================================
# 5. emit — alias for publish
# ===========================================================================


class TestEmit:
    def test_emit_delivers_like_publish(self):
        bus = _make_bus()
        received: list = []
        bus.subscribe("rx", received.append)
        bus.emit({"sender": "s", "receiver": "rx", "intent": "status_update", "payload": {}})
        assert len(received) == 1


# ===========================================================================
# 6. Intent → canonical MessageType resolution
# ===========================================================================


class TestIntentResolution:
    def test_known_intent_resolves(self):
        from event_bus.bus.bridge import _resolve_message_type
        from event_bus.core.constants import MessageType

        assert _resolve_message_type("task_completed") == MessageType.TASK_COMPLETED.value
        assert _resolve_message_type("rfc_submitted") == MessageType.RFC_SUBMITTED.value
        assert _resolve_message_type("session_end") == MessageType.SESSION_END.value

    def test_unknown_intent_falls_back_to_status_update(self):
        from event_bus.bus.bridge import _resolve_message_type
        from event_bus.core.constants import MessageType

        assert _resolve_message_type("something_completely_unknown") == MessageType.STATUS_UPDATE.value

    def test_none_intent_falls_back(self):
        from event_bus.bus.bridge import _resolve_message_type
        from event_bus.core.constants import MessageType

        assert _resolve_message_type(None) == MessageType.STATUS_UPDATE.value

    def test_case_insensitive(self):
        from event_bus.bus.bridge import _resolve_message_type
        from event_bus.core.constants import MessageType

        assert _resolve_message_type("UI_MASS_ADJUSTMENT") == MessageType.STATUS_UPDATE.value

    def test_hyphenated_intent(self):
        from event_bus.bus.bridge import _resolve_message_type
        from event_bus.core.constants import MessageType

        assert _resolve_message_type("task-assigned") == MessageType.TASK_ASSIGNED.value


# ===========================================================================
# 7. Phase3 router registration
# ===========================================================================


class TestPhase3RouterIntegration:
    def test_subscribe_registers_in_phase3_router(self):
        bus = _make_bus()
        bus.subscribe("telemetry_service", lambda e: None)
        subs = bus.list_phase3_subscriptions()
        subscriber_ids = {s.subscriber_id for s in subs}
        assert "telemetry_service" in subscriber_ids

    def test_publish_triggers_phase3_routing_without_error(self):
        """Phase3 routing should complete silently even when no phase3 sub matches."""
        bus = _make_bus()
        # No legacy subscriber — this exercises the phase3 path in isolation
        bus.publish(
            {"sender": "test", "receiver": "nonexistent", "intent": "status_update", "payload": {}}
        )
        # Verify DLQ captured the undeliverable legacy event
        assert len(bus.dlq) == 1


# ===========================================================================
# 8. Telemetry API migration smoke-test
# ===========================================================================


class TestTelemetryAPIMigration:
    """Verify that telemetry_api.py can import and use EventBusBridge."""

    def test_telemetry_api_imports_bridge(self):
        """telemetry_api.py must import EventBusBridge (not legacy EventBus)."""

        # Ensure the hive path is available for telemetry_api imports
        hive_path = str(_INFRA / "hive")
        if hive_path not in sys.path:
            sys.path.insert(0, hive_path)

        try:
            import telemetry_api  # noqa: F401

            # Check the bus attribute is an EventBusBridge instance
            from event_bus.bus.bridge import EventBusBridge

            assert isinstance(telemetry_api.bus, EventBusBridge), (
                "telemetry_api.bus must be an EventBusBridge, not legacy EventBus"
            )
        except ImportError as exc:
            pytest.skip(f"telemetry_api dependencies not available in test env: {exc}")
