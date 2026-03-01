from __future__ import annotations

import threading
import time
from collections.abc import Sequence
from dataclasses import dataclass
from types import SimpleNamespace
from typing import cast

import pytest
from event_bus.bus.ack_manager import AckManager
from event_bus.bus.models import DeliveryReceipt, MessageEnvelope
from event_bus.core.constants import GateLevel, MessageType
from event_bus.kpi.trend import TrendDirection
from event_bus.runtime import orchestrator as orchestrator_module


@dataclass
class _FakeEventLogManager:
    events: list[dict[str, object]]

    def append_event(
        self,
        *,
        event_type: str,
        payload: dict[str, object],
        intent_id: str,
        causality_id: str,
    ) -> str:
        self.events.append(
            {
                "event_type": event_type,
                "payload": dict(payload),
                "intent_id": intent_id,
                "causality_id": causality_id,
            }
        )
        return "EVT-20260221-999"


class _FakeRouter:
    def __init__(self, route_fn=None) -> None:
        self._route_fn = route_fn
        self.seen_envelopes: list[object] = []

    def route(self, envelope: MessageEnvelope) -> list[DeliveryReceipt]:
        self.seen_envelopes.append(envelope)
        if self._route_fn is None:
            return []
        return self._route_fn(envelope)

    def list_subscriptions(self) -> tuple[object, ...]:
        return ()


def _make_runtime_state(
    *,
    router: _FakeRouter,
    event_log: _FakeEventLogManager,
    gate_instances: Sequence[object] | None = None,
    kpi_manager: object | None = None,
) -> object:
    registry = SimpleNamespace(list_instances=lambda: list(gate_instances or []))
    gate_engine = SimpleNamespace(_registry=registry)
    resolved_kpi_manager = kpi_manager or SimpleNamespace(active_alerts=lambda: {})
    return SimpleNamespace(
        bus_router=router,
        gate_engine=gate_engine,
        kpi_manager=resolved_kpi_manager,
        event_log_manager=event_log,
    )


def _as_dict(value: object) -> dict[str, object]:
    return cast(dict[str, object], value)


def test_submit_intent_routes_message_and_returns_delivery_receipts() -> None:
    event_log = _FakeEventLogManager(events=[])

    def _route(envelope: MessageEnvelope) -> list[DeliveryReceipt]:
        return [DeliveryReceipt.from_envelope(envelope=envelope, subscriber_id="squad-alpha")]

    router = _FakeRouter(route_fn=_route)
    runtime_state = _make_runtime_state(router=router, event_log=event_log)
    orchestrator = orchestrator_module.Phase3Orchestrator(
        bootstrap_fn=lambda: runtime_state,
        ack_manager=AckManager(),
    )

    result = _as_dict(
        orchestrator.submit_intent(
            intent_id="INT-20260221-101",
            message_type=MessageType.TASK_ASSIGNED.value,
            target="squad-alpha",
            payload={"task_id": "TASK-20260221-101", "priority": "normal"},
        )
    )

    assert result["ok"] is True, result
    assert isinstance(result["event_id"], str)
    delivery_receipts = cast(list[dict[str, object]], result["delivery_receipts"])
    assert len(delivery_receipts) == 1
    assert delivery_receipts[0]["subscriber_id"] == "squad-alpha"
    ack = cast(dict[str, object], result["ack"])
    assert ack["required"] is False
    stages = [cast(dict[str, object], item["payload"])["stage"] for item in event_log.events]
    assert "publish_route" in stages


def test_submit_intent_waits_for_ack_when_critical() -> None:
    event_log = _FakeEventLogManager(events=[])
    ack_manager = AckManager()

    def _route(envelope: MessageEnvelope) -> list[DeliveryReceipt]:
        receipt = DeliveryReceipt.from_envelope(envelope=envelope, subscriber_id="board")

        def _ack_later() -> None:
            time.sleep(0.08)
            ack_manager.acknowledge(receipt.event_id, "board")

        thread = threading.Thread(target=_ack_later, daemon=True)
        thread.start()
        return [receipt]

    router = _FakeRouter(route_fn=_route)
    runtime_state = _make_runtime_state(router=router, event_log=event_log)
    orchestrator = orchestrator_module.Phase3Orchestrator(
        bootstrap_fn=lambda: runtime_state,
        ack_manager=ack_manager,
    )

    result = _as_dict(
        orchestrator.submit_intent(
            intent_id="INT-20260221-102",
            message_type=MessageType.RFC_REVIEW_REQUEST.value,
            target="board",
            payload={"priority": "critical", "ack_wait_seconds": 0.5},
        )
    )

    assert result["ok"] is True, result
    ack = cast(dict[str, object], result["ack"])
    assert ack["required"] is True
    assert ack["waited"] is True
    assert ack["completed"] is True
    assert ack["timed_out"] is False
    assert ack["pending_subscribers"] == []


def test_submit_intent_returns_structured_error_on_router_failure() -> None:
    event_log = _FakeEventLogManager(events=[])

    def _route(_: MessageEnvelope) -> list[DeliveryReceipt]:
        raise RuntimeError("router_down")

    router = _FakeRouter(route_fn=_route)
    runtime_state = _make_runtime_state(router=router, event_log=event_log)
    orchestrator = orchestrator_module.Phase3Orchestrator(
        bootstrap_fn=lambda: runtime_state,
        ack_manager=AckManager(),
    )

    result = _as_dict(
        orchestrator.submit_intent(
            intent_id="INT-20260221-103",
            message_type=MessageType.TASK_ASSIGNED.value,
            target="squad-alpha",
            payload={"priority": "normal"},
        )
    )

    assert result["ok"] is False
    error = cast(dict[str, object], result["error"])
    assert error["stage"] == "publish_route"
    assert error["type"] == "RuntimeError"
    assert result["delivery_receipts"] == []


def test_submit_intent_returns_structured_error_on_invalid_input() -> None:
    event_log = _FakeEventLogManager(events=[])
    router = _FakeRouter(route_fn=lambda _: [])
    runtime_state = _make_runtime_state(router=router, event_log=event_log)
    orchestrator = orchestrator_module.Phase3Orchestrator(
        bootstrap_fn=lambda: runtime_state,
        ack_manager=AckManager(),
    )

    result = _as_dict(
        orchestrator.submit_intent(
            intent_id="INT-BAD",
            message_type=MessageType.TASK_ASSIGNED.value,
            target="squad-alpha",
            payload={"priority": "normal"},
        )
    )

    assert result["ok"] is False
    error = cast(dict[str, object], result["error"])
    assert error["stage"] == "validate_inputs"
    assert "Invalid intent_id" in cast(str, error["message"])


def test_inspect_system_health_summarizes_gate_kpi_and_bus(monkeypatch: pytest.MonkeyPatch) -> None:
    event_log = _FakeEventLogManager(events=[])
    router = _FakeRouter(route_fn=lambda _: [])

    gate_instances = [
        SimpleNamespace(
            definition=SimpleNamespace(level=GateLevel.G0),
            state_machine=SimpleNamespace(current_state="passed"),
        ),
        SimpleNamespace(
            definition=SimpleNamespace(level=GateLevel.G1),
            state_machine=SimpleNamespace(current_state="failed"),
        ),
        SimpleNamespace(
            definition=SimpleNamespace(level=GateLevel.G1),
            state_machine=SimpleNamespace(current_state="passed"),
        ),
    ]

    kpi_manager = SimpleNamespace(active_alerts=lambda: {"throughput": object()})
    runtime_state = _make_runtime_state(
        router=router,
        event_log=event_log,
        gate_instances=gate_instances,
        kpi_manager=kpi_manager,
    )

    class _Collector:
        def get_snapshots(self) -> tuple[object, ...]:
            return (
                SimpleNamespace(baseline_id="KPI-BASELINE-000001"),
                SimpleNamespace(baseline_id="KPI-BASELINE-000002"),
            )

    class _TrendAnalyzer:
        def analyze_trend(self, current: object, previous: object) -> tuple[object, ...]:
            _ = (current, previous)
            return (
                SimpleNamespace(kpi_name="throughput", direction=TrendDirection.DEGRADING),
                SimpleNamespace(kpi_name="latency", direction=TrendDirection.STABLE),
            )

        def get_stability_score(self, trends: tuple[object, ...]) -> float:
            _ = trends
            return 0.73

    class _Telemetry:
        def get_summary(self) -> dict[str, object]:
            return {"total_published": 12, "ack_rate": 0.8}

    monkeypatch.setattr(orchestrator_module, "get_kpi_collector", lambda: _Collector())
    monkeypatch.setattr(orchestrator_module, "get_trend_analyzer", lambda: _TrendAnalyzer())
    monkeypatch.setattr(orchestrator_module, "get_bus_telemetry", lambda: _Telemetry())

    orchestrator = orchestrator_module.Phase3Orchestrator(
        bootstrap_fn=lambda: runtime_state,
        ack_manager=AckManager(),
    )

    result = _as_dict(orchestrator.inspect_system_health())

    assert result["ok"] is True, result
    gate = cast(dict[str, object], result["gate"])
    kpi = cast(dict[str, object], result["kpi"])
    trend = cast(dict[str, object], kpi["trend"])
    bus = cast(dict[str, object], result["bus"])
    assert gate["total_instances"] == 3
    assert gate["levels"] == {"G0": 1, "G1": 2}
    assert kpi["snapshot_count"] == 2
    assert trend["available"] is True
    assert trend["degrading_kpis"] == ["throughput"]
    assert bus["total_published"] == 12


def test_get_orchestrator_returns_singleton(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(orchestrator_module, "_orchestrator", None)

    class _FakeOrchestrator:
        pass

    monkeypatch.setattr(orchestrator_module, "Phase3Orchestrator", _FakeOrchestrator)

    first = orchestrator_module.get_orchestrator()
    second = orchestrator_module.get_orchestrator()

    assert first is second
