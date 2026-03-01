from __future__ import annotations

import json
import pathlib
import sqlite3
import threading
import time
from collections.abc import Generator
from typing import cast

import pytest
from event_bus.bus.ack_manager import _ack_manager
from event_bus.bus.models import BROADCAST_TARGET, DeliveryReceipt, MessageEnvelope
from event_bus.bus.router import _router
from event_bus.bus.state_machine import _registry
from event_bus.bus.telemetry import get_bus_telemetry
from event_bus.core.constants import MessageType
from event_bus.runtime import bootstrap as bootstrap_module
from event_bus.runtime import orchestrator as orchestrator_module
from event_bus.runtime.bootstrap import bootstrap_event_bus
from event_bus.runtime.orchestrator import get_orchestrator
from memory import event_log as event_log_module
from memory.event_log import EventLogManager


@pytest.fixture(autouse=True)
def _isolate_runtime(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> Generator[EventLogManager, None, None]:
    monkeypatch.setattr(event_log_module, "Path", pathlib.Path, raising=False)
    manager = EventLogManager(
        db_path=str(tmp_path / "event_log.db"),
        audit_dir=str(tmp_path / "audit"),
        batch_size=1,
        batch_timeout=0.05,
    )

    monkeypatch.setattr(bootstrap_module, "_create_event_log_manager", lambda: manager)
    monkeypatch.setattr(bootstrap_module, "_runtime_state", None)
    monkeypatch.setattr(orchestrator_module, "_orchestrator", None)

    with _router._lock:
        _router._subscriptions_by_subscriber.clear()
    with _ack_manager._lock:
        _ack_manager._trackers.clear()
    with _registry._lock:
        _registry._lifecycles.clear()
    get_bus_telemetry().reset()

    yield manager

    manager.stop()
    with _router._lock:
        _router._subscriptions_by_subscriber.clear()
    with _ack_manager._lock:
        _ack_manager._trackers.clear()
    with _registry._lock:
        _registry._lifecycles.clear()
    get_bus_telemetry().reset()


def _fetch_orchestrator_events(manager: EventLogManager, intent_id: str) -> list[dict[str, object]]:
    with sqlite3.connect(manager.db_path) as conn:
        rows = conn.execute(
            (
                "SELECT id, type, payload, intent_id, causality_id "
                "FROM events "
                "WHERE type = ? AND intent_id = ? "
                "ORDER BY timestamp ASC"
            ),
            ("PHASE3_ORCHESTRATOR", intent_id),
        ).fetchall()

    events: list[dict[str, object]] = []
    for row in rows:
        events.append(
            {
                "id": row[0],
                "type": row[1],
                "payload": json.loads(row[2]),
                "intent_id": row[3],
                "causality_id": row[4],
            }
        )
    return events


def _parse_receipt(data: dict[str, object]) -> DeliveryReceipt:
    return DeliveryReceipt(
        event_id=cast(str, data["event_id"]),
        subscriber_id=cast(str, data["subscriber_id"]),
        delivered_at=cast(str, data["delivered_at"]),
        ack_required=cast(bool, data["ack_required"]),
        acked=cast(bool, data["acked"]),
    )


def test_submit_intent_critical_command_ack_flow(_isolate_runtime: EventLogManager) -> None:
    _ = _isolate_runtime
    state = bootstrap_event_bus()
    orchestrator = get_orchestrator()

    seen_envelopes: list[MessageEnvelope] = []
    ack_threads: list[threading.Thread] = []

    def _capture_and_ack(envelope: MessageEnvelope) -> bool:
        seen_envelopes.append(envelope)

        def _ack_later() -> None:
            time.sleep(0.12)
            _ack_manager.acknowledge(envelope.event_id, "board")

        thread = threading.Thread(target=_ack_later, daemon=True)
        thread.start()
        ack_threads.append(thread)
        return True

    state.bus_router.subscribe("board", "rfc.*", "A", filter_fn=_capture_and_ack)

    intent_id = "INT-20260221-301"
    started = time.monotonic()
    result = cast(
        dict[str, object],
        orchestrator.submit_intent(
            intent_id=intent_id,
            message_type=MessageType.RFC_REVIEW_REQUEST.value,
            target="board",
            payload={"priority": "critical", "ack_wait_seconds": 0.8},
        ),
    )
    elapsed = time.monotonic() - started

    for thread in ack_threads:
        thread.join(timeout=0.5)

    assert result["ok"] is True, result
    assert elapsed >= 0.1
    assert len(seen_envelopes) == 1
    assert seen_envelopes[0].intent_id == intent_id

    receipts = cast(list[dict[str, object]], result["delivery_receipts"])
    assert len(receipts) == 1
    receipt = _parse_receipt(receipts[0])
    assert receipt.subscriber_id == "board"
    assert receipt.ack_required is True

    ack = cast(dict[str, object], result["ack"])
    assert ack["required"] is True
    assert ack["waited"] is True
    assert ack["completed"] is True
    assert ack["timed_out"] is False
    assert ack["pending_subscribers"] == []
    assert ack["acked_subscribers"] == ["board"]

    events = _fetch_orchestrator_events(_isolate_runtime, intent_id)
    stage_status = {
        (
            cast(dict[str, object], item["payload"])["stage"],
            cast(dict[str, object], item["payload"])["status"],
        )
        for item in events
    }
    assert ("ack_wait", "start") in stage_status
    assert ("ack_wait", "ok") in stage_status
    assert ("submit_complete", "ok") in stage_status


def test_submit_intent_broadcast_to_multiple_subscribers_without_block(
    _isolate_runtime: EventLogManager,
) -> None:
    _ = _isolate_runtime
    state = bootstrap_event_bus()
    orchestrator = get_orchestrator()

    seen_by_subscriber: dict[str, list[MessageEnvelope]] = {"squad-alpha": [], "squad-beta": []}

    def _capture_alpha(envelope: MessageEnvelope) -> bool:
        seen_by_subscriber["squad-alpha"].append(envelope)
        return True

    def _capture_beta(envelope: MessageEnvelope) -> bool:
        seen_by_subscriber["squad-beta"].append(envelope)
        return True

    state.bus_router.subscribe("squad-alpha", "task.*", "R", filter_fn=_capture_alpha)
    state.bus_router.subscribe("squad-beta", "task.*", "I", filter_fn=_capture_beta)

    intent_id = "INT-20260221-302"
    result = cast(
        dict[str, object],
        orchestrator.submit_intent(
            intent_id=intent_id,
            message_type=MessageType.TASK_COMPLETED.value,
            target=BROADCAST_TARGET,
            payload={"priority": "normal", "task_id": "TASK-20260221-302"},
        ),
    )

    assert result["ok"] is True, result
    assert len(seen_by_subscriber["squad-alpha"]) == 1
    assert len(seen_by_subscriber["squad-beta"]) == 1

    receipts = cast(list[dict[str, object]], result["delivery_receipts"])
    assert len(receipts) == 2
    delivery_receipts = [_parse_receipt(item) for item in receipts]
    assert {item.subscriber_id for item in delivery_receipts} == {"squad-alpha", "squad-beta"}
    assert all(item.ack_required is False for item in delivery_receipts)

    ack = cast(dict[str, object], result["ack"])
    assert ack["required"] is False
    assert ack["waited"] is False
    assert ack["completed"] is True
    assert ack["timed_out"] is False

    events = _fetch_orchestrator_events(_isolate_runtime, intent_id)
    stages = [cast(dict[str, object], item["payload"])["stage"] for item in events]
    assert "ack_wait" not in stages


def test_submit_intent_event_log_lineage_links_intent_and_causality(
    _isolate_runtime: EventLogManager,
) -> None:
    _ = _isolate_runtime
    state = bootstrap_event_bus()
    orchestrator = get_orchestrator()

    state.bus_router.subscribe("squad-lineage", "task.*", "R", filter_fn=lambda _: True)

    intent_id = "INT-20260221-303"
    result = cast(
        dict[str, object],
        orchestrator.submit_intent(
            intent_id=intent_id,
            message_type=MessageType.TASK_ASSIGNED.value,
            target="squad-lineage",
            payload={"priority": "normal", "task_id": "TASK-20260221-303"},
        ),
    )

    assert result["ok"] is True, result
    event_id = cast(str, result["event_id"])

    events = _fetch_orchestrator_events(_isolate_runtime, intent_id)
    assert events
    assert {item["intent_id"] for item in events} == {intent_id}

    milestone_with_event_id = [
        item
        for item in events
        if cast(dict[str, object], item["payload"]).get("event_id") == event_id
    ]
    assert milestone_with_event_id
    assert {item["causality_id"] for item in milestone_with_event_id} == {event_id}

    milestone_without_event_id = [
        item for item in events if cast(dict[str, object], item["payload"]).get("event_id") is None
    ]
    assert milestone_without_event_id
    assert all(
        cast(str, item["causality_id"]).startswith("orchestrator:")
        for item in milestone_without_event_id
    )


def test_submit_intent_critical_command_timeout_unblocks_with_pending_ack(
    _isolate_runtime: EventLogManager,
) -> None:
    _ = _isolate_runtime
    state = bootstrap_event_bus()
    orchestrator = get_orchestrator()

    def _capture_without_ack(envelope: MessageEnvelope) -> bool:
        time.sleep(0.02)
        return envelope.message_type == MessageType.RFC_REVIEW_REQUEST.value

    state.bus_router.subscribe("board-timeout", "rfc.*", "A", filter_fn=_capture_without_ack)

    intent_id = "INT-20260221-304"
    started = time.monotonic()
    result = cast(
        dict[str, object],
        orchestrator.submit_intent(
            intent_id=intent_id,
            message_type=MessageType.RFC_REVIEW_REQUEST.value,
            target="board-timeout",
            payload={"priority": "critical", "ack_wait_seconds": 0.2},
        ),
    )
    elapsed = time.monotonic() - started

    assert result["ok"] is True, result
    assert elapsed >= 0.2

    receipts = cast(list[dict[str, object]], result["delivery_receipts"])
    assert len(receipts) == 1
    timeout_receipt = _parse_receipt(receipts[0])
    assert timeout_receipt.subscriber_id == "board-timeout"
    assert timeout_receipt.ack_required is True

    ack = cast(dict[str, object], result["ack"])
    assert ack["required"] is True
    assert ack["waited"] is True
    assert ack["completed"] is False
    assert ack["timed_out"] is True
    assert ack["pending_subscribers"] == ["board-timeout"]

    events = _fetch_orchestrator_events(_isolate_runtime, intent_id)
    stage_status = {
        (
            cast(dict[str, object], item["payload"])["stage"],
            cast(dict[str, object], item["payload"])["status"],
        )
        for item in events
    }
    assert ("ack_wait", "timeout") in stage_status
