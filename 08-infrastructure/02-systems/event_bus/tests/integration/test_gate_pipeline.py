from __future__ import annotations

import pathlib
from collections.abc import Generator
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from typing import Any, cast

import pytest
from event_bus.bus.ack_manager import _ack_manager
from event_bus.bus.models import MessageEnvelope, create_envelope
from event_bus.bus.router import _router
from event_bus.bus.state_machine import _registry as _lifecycle_registry
from event_bus.bus.telemetry import get_bus_telemetry
from event_bus.core.constants import GateLevel, MessageType
from event_bus.core.raci_enforcer import RaciEnforcer
from event_bus.gate import engine as gate_engine_module
from event_bus.gate import evidence_collector as evidence_collector_module
from event_bus.gate import models as gate_models_module
from event_bus.gate import quality_guard as quality_guard_module
from event_bus.gate import waiver as waiver_module
from event_bus.gate.engine import EvaluationRequest
from event_bus.gate.waiver import WaiverRequest, get_gate_waiver_manager
from event_bus.runtime import bootstrap as bootstrap_module
from event_bus.runtime import orchestrator as orchestrator_module
from event_bus.runtime.bootstrap import bootstrap_event_bus
from event_bus.runtime.orchestrator import get_orchestrator
from memory import event_log as event_log_module
from memory.event_log import EventLogManager


def _g0_evidence(*, stale: bool = False) -> tuple[dict[str, object], ...]:
    now = datetime.now(tz=timezone.utc)
    collected_at = now - timedelta(hours=2) if stale else now
    return (
        {
            "evidence_type": "constitutional_alignment",
            "source": "auto",
            "owner": "system",
            "ttl_seconds": 3600,
            "quality_threshold": 0.80,
            "collection_method": "automated",
            "refresh_policy": "on_demand",
            "collected_at": collected_at.isoformat(),
            "value": 0.95,
        },
    )


def _g1_evidence() -> tuple[dict[str, object], ...]:
    now = datetime.now(tz=timezone.utc).isoformat()
    return (
        {
            "evidence_type": "schema_validation",
            "source": "auto",
            "owner": "system",
            "ttl_seconds": 1800,
            "quality_threshold": 1.00,
            "collection_method": "automated",
            "refresh_policy": "on_demand",
            "collected_at": now,
            "value": 1.00,
        },
        {
            "evidence_type": "cross_ref_check",
            "source": "auto",
            "owner": "system",
            "ttl_seconds": 1800,
            "quality_threshold": 1.00,
            "collection_method": "automated",
            "refresh_policy": "on_demand",
            "collected_at": now,
            "value": 1.00,
        },
    )


@pytest.fixture(autouse=True)
def _isolate_runtime(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> Generator[None, None, None]:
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
    monkeypatch.setattr(gate_models_module, "_registry", None)
    monkeypatch.setattr(gate_engine_module, "_engine", None)
    monkeypatch.setattr(evidence_collector_module, "_collector", None)
    monkeypatch.setattr(quality_guard_module, "_guard", None)
    monkeypatch.setattr(waiver_module, "_waiver_manager", None)

    with _router._lock:
        _router._subscriptions_by_subscriber.clear()
    with _ack_manager._lock:
        _ack_manager._trackers.clear()
    with _lifecycle_registry._lock:
        _lifecycle_registry._lifecycles.clear()
    get_bus_telemetry().reset()

    yield

    manager.stop()
    with _router._lock:
        _router._subscriptions_by_subscriber.clear()
    with _ack_manager._lock:
        _ack_manager._trackers.clear()
    with _lifecycle_registry._lock:
        _lifecycle_registry._lifecycles.clear()
    get_bus_telemetry().reset()


def _install_gate_pipeline(state: object) -> list[MessageEnvelope]:
    status_events: list[MessageEnvelope] = []
    runtime_state = cast(Any, state)
    gate_engine = runtime_state.gate_engine
    gate_registry = gate_engine._registry
    waiver_manager = get_gate_waiver_manager()
    raci = RaciEnforcer()

    def _status_monitor(envelope: MessageEnvelope) -> bool:
        status_events.append(envelope)
        return True

    def _publish_status(intent_id: str, payload: dict[str, object]) -> None:
        runtime_state.bus_router.route(
            create_envelope(
                message_type=MessageType.STATUS_UPDATE.value,
                source="gate_pipeline",
                target="*",
                intent_id=intent_id,
                payload=payload,
            )
        )

    def _pipeline_handler(envelope: MessageEnvelope) -> bool:
        payload = cast(dict[str, object], envelope.payload)
        operation = cast(str, payload.get("operation", ""))

        if operation == "evaluate":
            level = GateLevel[cast(str, payload["gate_level"]).upper()]
            evaluator = cast(str, payload.get("evaluator", "worker"))
            raw_evidence = cast(tuple[dict[str, object], ...], payload.get("raw_evidence", ()))

            if level is GateLevel.G1:
                prior_g0_pass = [
                    item
                    for item in gate_registry.list_instances(level=GateLevel.G0, state="passed")
                    if item.intent_id == envelope.intent_id
                ]
                if not prior_g0_pass:
                    _publish_status(
                        envelope.intent_id,
                        {
                            "channel": "gate.pipeline",
                            "event": "GATE_EVALUATED",
                            "gate_level": level.value,
                            "status": "failed",
                            "reason": "Sequential gate order violated: G1 requires prior G0 pass.",
                        },
                    )
                    return True

            result = gate_engine.evaluate(
                EvaluationRequest(
                    intent_id=envelope.intent_id,
                    gate_level=level,
                    evaluator=evaluator,
                    raw_evidence=raw_evidence,
                    metadata={"source": "integration.gate_pipeline"},
                )
            )
            _publish_status(
                envelope.intent_id,
                {
                    "channel": "gate.pipeline",
                    "event": "GATE_EVALUATED",
                    "gate_id": result.gate_id,
                    "gate_level": result.level.value,
                    "status": "passed" if result.passed else "failed",
                    "score": result.score,
                    "threshold": result.threshold,
                    "reason": result.reason,
                },
            )
            return True

        if operation == "waive":
            requested_by = cast(str, payload["requested_by"])
            auth = raci.authorize(role=requested_by, action="approve_waiver")
            if not auth.authorized:
                _publish_status(
                    envelope.intent_id,
                    {
                        "channel": "gate.pipeline",
                        "event": "GATE_WAIVER_REJECTED",
                        "gate_id": cast(str, payload["gate_id"]),
                        "requested_by": requested_by,
                        "reason": auth.reason,
                    },
                )
                return True

            waiver_manager.waive_gate(
                WaiverRequest(
                    gate_id=cast(str, payload["gate_id"]),
                    requested_by=requested_by,
                    board_vote=cast(str, payload["board_vote"]),
                    override_justification=cast(str, payload["override_justification"]),
                    audit_event_id=cast(str, payload["audit_event_id"]),
                )
            )
            return True

        return False

    runtime_state.bus_router.subscribe("status-monitor", "status.*", "I", filter_fn=_status_monitor)
    runtime_state.bus_router.subscribe("gate-pipeline", "rfc.*", "R", filter_fn=_pipeline_handler)
    return status_events


def _submit_gate_command(
    orchestrator: Any, *, intent_id: str, payload: dict[str, object]
) -> dict[str, object]:
    command_payload = dict(payload)
    command_payload.setdefault("priority", "normal")
    return cast(
        dict[str, object],
        orchestrator.submit_intent(
            intent_id=intent_id,
            message_type=MessageType.RFC_REVIEW_REQUEST.value,
            target="gate-pipeline",
            payload=command_payload,
        ),
    )


def _find_status_event(
    events: list[MessageEnvelope],
    *,
    intent_id: str,
    event_name: str,
) -> dict[str, object]:
    for envelope in reversed(events):
        payload = cast(dict[str, object], envelope.payload)
        if envelope.intent_id == intent_id and payload.get("event") == event_name:
            return payload
    raise AssertionError(f"Missing status event '{event_name}' for intent '{intent_id}'.")


def test_gate_pipeline_happy_path_collect_evaluate_pass(monkeypatch: pytest.MonkeyPatch) -> None:
    state = bootstrap_event_bus()
    orchestrator = get_orchestrator()
    status_events = _install_gate_pipeline(state)

    runtime_state = cast(Any, state)
    gate_engine = runtime_state.gate_engine
    original_check_bundle = gate_engine._guard.check_bundle

    def _patched_check_bundle(bundle: Any):
        report = original_check_bundle(bundle)
        if bundle.intent_id == "INT-20260221-401":
            return replace(report, summary="quality source monkeypatched for integration")
        return report

    monkeypatch.setattr(gate_engine._guard, "check_bundle", _patched_check_bundle)

    submit_result = _submit_gate_command(
        orchestrator,
        intent_id="INT-20260221-401",
        payload={
            "operation": "evaluate",
            "gate_level": "G0",
            "evaluator": "worker",
            "raw_evidence": _g0_evidence(stale=False),
        },
    )

    assert submit_result["ok"] is True, submit_result

    gate_status = _find_status_event(
        status_events,
        intent_id="INT-20260221-401",
        event_name="GATE_EVALUATED",
    )
    assert gate_status["channel"] == "gate.pipeline"
    assert gate_status["status"] == "passed"
    assert gate_status["gate_level"] == "G0"

    gate_id = cast(str, gate_status["gate_id"])
    instance = gate_engine._registry.get_instance(gate_id)
    assert instance is not None
    assert instance.state_machine.current_state == "passed"


def test_gate_pipeline_fail_closed_on_missing_or_stale_evidence() -> None:
    state = bootstrap_event_bus()
    orchestrator = get_orchestrator()
    status_events = _install_gate_pipeline(state)
    gate_engine = cast(Any, state).gate_engine

    submit_result = _submit_gate_command(
        orchestrator,
        intent_id="INT-20260221-402",
        payload={
            "operation": "evaluate",
            "gate_level": "G0",
            "evaluator": "worker",
            "raw_evidence": _g0_evidence(stale=True),
        },
    )

    assert submit_result["ok"] is True, submit_result

    gate_status = _find_status_event(
        status_events,
        intent_id="INT-20260221-402",
        event_name="GATE_EVALUATED",
    )
    assert gate_status["status"] == "failed"
    assert "Evidence collection failed" in cast(str, gate_status["reason"])

    gate_id = cast(str, gate_status["gate_id"])
    instance = gate_engine._registry.get_instance(gate_id)
    assert instance is not None
    assert instance.state_machine.current_state == "failed"


def test_gate_pipeline_waiver_flow_enforces_raci_and_emits_waived_status() -> None:
    state = bootstrap_event_bus()
    orchestrator = get_orchestrator()
    status_events = _install_gate_pipeline(state)
    gate_engine = cast(Any, state).gate_engine

    failed_eval = _submit_gate_command(
        orchestrator,
        intent_id="INT-20260221-403",
        payload={
            "operation": "evaluate",
            "gate_level": "G0",
            "evaluator": "worker",
            "raw_evidence": _g0_evidence(stale=True),
        },
    )
    assert failed_eval["ok"] is True, failed_eval

    failed_status = _find_status_event(
        status_events,
        intent_id="INT-20260221-403",
        event_name="GATE_EVALUATED",
    )
    gate_id = cast(str, failed_status["gate_id"])
    assert failed_status["status"] == "failed"

    prime_waive = _submit_gate_command(
        orchestrator,
        intent_id="INT-20260221-403",
        payload={
            "operation": "waive",
            "gate_id": gate_id,
            "requested_by": "prime",
            "board_vote": "BOARD-20260221-REJECT",
            "override_justification": "Prime override without board consensus",
            "audit_event_id": "EVT-20260221-403",
        },
    )
    assert prime_waive["ok"] is True, prime_waive

    rejected = _find_status_event(
        status_events,
        intent_id="INT-20260221-403",
        event_name="GATE_WAIVER_REJECTED",
    )
    assert rejected["requested_by"] == "prime"

    still_failed = gate_engine._registry.get_instance(gate_id)
    assert still_failed is not None
    assert still_failed.state_machine.current_state == "failed"

    board_waive = _submit_gate_command(
        orchestrator,
        intent_id="INT-20260221-403",
        payload={
            "operation": "waive",
            "gate_id": gate_id,
            "requested_by": "board",
            "board_vote": "BOARD-20260221-PASS",
            "override_justification": "Approved operational exception",
            "audit_event_id": "EVT-20260221-404",
        },
    )
    assert board_waive["ok"] is True, board_waive

    waived = _find_status_event(
        status_events,
        intent_id="INT-20260221-403",
        event_name="GATE_WAIVED",
    )
    assert waived["channel"] == "gate.waiver"
    assert waived["gate_id"] == gate_id
    assert waived["new_state"] == "waived"

    updated = gate_engine._registry.get_instance(gate_id)
    assert updated is not None
    assert updated.state_machine.current_state == "waived"


def test_gate_pipeline_enforces_g1_dependency_on_g0_pass() -> None:
    state = bootstrap_event_bus()
    orchestrator = get_orchestrator()
    status_events = _install_gate_pipeline(state)
    gate_engine = cast(Any, state).gate_engine

    blocked = _submit_gate_command(
        orchestrator,
        intent_id="INT-20260221-404",
        payload={
            "operation": "evaluate",
            "gate_level": "G1",
            "evaluator": "worker",
            "raw_evidence": _g1_evidence(),
        },
    )
    assert blocked["ok"] is True, blocked

    blocked_status = _find_status_event(
        status_events,
        intent_id="INT-20260221-404",
        event_name="GATE_EVALUATED",
    )
    assert blocked_status["status"] == "failed"
    assert "requires prior G0 pass" in cast(str, blocked_status["reason"])

    g1_instances = [
        item
        for item in gate_engine._registry.list_instances(level=GateLevel.G1)
        if item.intent_id == "INT-20260221-404"
    ]
    assert g1_instances == []

    g0_pass = _submit_gate_command(
        orchestrator,
        intent_id="INT-20260221-404",
        payload={
            "operation": "evaluate",
            "gate_level": "G0",
            "evaluator": "worker",
            "raw_evidence": _g0_evidence(stale=False),
        },
    )
    assert g0_pass["ok"] is True, g0_pass

    g1_pass = _submit_gate_command(
        orchestrator,
        intent_id="INT-20260221-404",
        payload={
            "operation": "evaluate",
            "gate_level": "G1",
            "evaluator": "worker",
            "raw_evidence": _g1_evidence(),
        },
    )
    assert g1_pass["ok"] is True, g1_pass

    latest = _find_status_event(
        status_events,
        intent_id="INT-20260221-404",
        event_name="GATE_EVALUATED",
    )
    assert latest["gate_level"] == "G1"
    assert latest["status"] == "passed"
