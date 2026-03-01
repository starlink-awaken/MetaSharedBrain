from __future__ import annotations

from dataclasses import FrozenInstanceError
from types import MappingProxyType
from typing import Any, cast
from unittest.mock import patch

import pytest
from event_bus.bus.router import MessageRouter
from event_bus.core.constants import GateLevel
from event_bus.core.raci_enforcer import AuthorizationResult, RaciEnforcer
from event_bus.gate.models import GateRegistry
from event_bus.gate.waiver import (
    GateWaiverManager,
    WaiverRecord,
    WaiverRequest,
    get_gate_waiver_manager,
)


class FakeEnforcer:
    def __init__(
        self,
        *,
        authorized: bool = True,
        reason: str = "authorized",
        reject_resource_arg_once: bool = False,
    ) -> None:
        self._authorized = authorized
        self._reason = reason
        self._reject_resource_arg_once = reject_resource_arg_once
        self.calls: list[dict[str, object]] = []

    def authorize(self, **kwargs: object) -> AuthorizationResult:
        self.calls.append(dict(kwargs))
        if self._reject_resource_arg_once and "resource" in kwargs:
            self._reject_resource_arg_once = False
            raise TypeError("resource not supported")
        role = str(kwargs.get("role", ""))
        action = str(kwargs.get("action", ""))
        return AuthorizationResult(
            authorized=self._authorized,
            role=role,
            action=action,
            reason=self._reason,
        )


class FakeRouter:
    def __init__(self, *, fail: bool = False) -> None:
        self.fail = fail
        self.envelopes: list[Any] = []

    def route(self, envelope: Any) -> list[Any]:
        if self.fail:
            raise RuntimeError("route failed")
        self.envelopes.append(envelope)
        return []


def _request() -> WaiverRequest:
    return WaiverRequest(
        gate_id="G2-runtime-001",
        requested_by="board",
        board_vote="BOARD-20260220-PASS",
        override_justification="Operational continuity under approved exception.",
        audit_event_id="EVT-20260220-099",
    )


def _seed_failed_gate(registry: GateRegistry, gate_id: str = "G2-runtime-001") -> None:
    instance = registry.create_instance(
        level=GateLevel.G2,
        intent_id="INT-20260220-901",
        gate_id=gate_id,
        metadata={"existing": "value"},
    )
    evaluating = instance.state_machine.transition("evaluating")
    failed = evaluating.transition("failed")
    registry.update_instance(gate_id, state_machine=failed)


def _manager(
    *,
    registry: GateRegistry,
    enforcer: FakeEnforcer | None = None,
    router: FakeRouter | None = None,
    time_provider: Any = None,
) -> GateWaiverManager:
    return GateWaiverManager(
        registry=registry,
        enforcer=cast(RaciEnforcer, enforcer or FakeEnforcer()),
        router=cast(MessageRouter, router or FakeRouter()),
        time_provider=time_provider,
    )


def test_waiver_request_valid_and_frozen() -> None:
    request = _request()
    assert request.gate_id == "G2-runtime-001"
    with pytest.raises(FrozenInstanceError):
        request.board_vote = "changed"  # type: ignore[misc]


def test_waiver_request_rejects_invalid_gate_id() -> None:
    with pytest.raises(ValueError, match="gate_id"):
        WaiverRequest(
            gate_id="BAD",
            requested_by="board",
            board_vote="BOARD-OK",
            override_justification="justified",
            audit_event_id="EVT-20260220-001",
        )


@pytest.mark.parametrize("field_name", ["requested_by", "board_vote", "override_justification"])
def test_waiver_request_rejects_empty_required_strings(field_name: str) -> None:
    payload = {
        "gate_id": "G2-runtime-001",
        "requested_by": "board",
        "board_vote": "BOARD-OK",
        "override_justification": "justified",
        "audit_event_id": "EVT-20260220-001",
    }
    payload[field_name] = ""
    with pytest.raises(ValueError, match=field_name):
        WaiverRequest(**payload)


def test_waiver_request_rejects_invalid_audit_event_id() -> None:
    with pytest.raises(ValueError, match="audit_event_id"):
        WaiverRequest(
            gate_id="G2-runtime-001",
            requested_by="board",
            board_vote="BOARD-OK",
            override_justification="justified",
            audit_event_id="BAD",
        )


def test_waiver_record_rejects_invalid_intent_id() -> None:
    with pytest.raises(ValueError, match="intent_id"):
        WaiverRecord(
            gate_id="G2-runtime-001",
            intent_id="BAD",
            waived_by="board",
            board_vote="BOARD-OK",
            override_justification="justified",
            audit_event_id="EVT-20260220-001",
            previous_state="failed",
            new_state="waived",
            waived_at=1.0,
        )


def test_waive_gate_raises_for_unknown_gate_id() -> None:
    manager = _manager(registry=GateRegistry())
    with pytest.raises(KeyError, match="Unknown gate_id"):
        manager.waive_gate(_request())


def test_waive_gate_requires_failed_state() -> None:
    registry = GateRegistry()
    registry.create_instance(
        level=GateLevel.G2,
        intent_id="INT-20260220-901",
        gate_id="G2-runtime-001",
    )
    manager = _manager(registry=registry)
    with pytest.raises(ValueError, match="requires failed state"):
        manager.waive_gate(_request())


def test_waive_gate_requires_authorization() -> None:
    registry = GateRegistry()
    _seed_failed_gate(registry)
    manager = _manager(
        registry=registry,
        enforcer=FakeEnforcer(authorized=False, reason="action not permitted for role"),
        router=FakeRouter(),
    )

    with pytest.raises(PermissionError, match="authorization failed"):
        manager.waive_gate(_request())

    current = registry.get_instance("G2-runtime-001")
    assert current is not None
    assert current.state_machine.current_state == "failed"


def test_waive_gate_authorize_fallback_when_resource_not_supported() -> None:
    registry = GateRegistry()
    _seed_failed_gate(registry)
    enforcer = FakeEnforcer(reject_resource_arg_once=True)
    manager = _manager(registry=registry, enforcer=enforcer)

    manager.waive_gate(_request())

    assert len(enforcer.calls) == 2
    assert enforcer.calls[0]["action"] == "waive"
    assert "resource" in enforcer.calls[0]
    assert enforcer.calls[1]["action"] == "waive"
    assert "resource" not in enforcer.calls[1]


def test_waive_gate_success_transitions_to_waived_and_records_metadata() -> None:
    registry = GateRegistry()
    _seed_failed_gate(registry)
    manager = _manager(
        registry=registry,
        enforcer=FakeEnforcer(),
        router=FakeRouter(),
        time_provider=lambda: 1700000000.0,
    )

    record = manager.waive_gate(_request())

    assert record.new_state == "waived"
    assert record.previous_state == "failed"
    assert record.waived_by == "board"
    assert record.waived_at == 1700000000.0
    instance = registry.get_instance("G2-runtime-001")
    assert instance is not None
    assert instance.state_machine.current_state == "waived"
    assert instance.metadata["existing"] == "value"
    waiver_metadata = instance.metadata["waiver"]
    assert isinstance(waiver_metadata, MappingProxyType)
    assert waiver_metadata["board_vote"] == "BOARD-20260220-PASS"
    assert waiver_metadata["audit_event_id"] == "EVT-20260220-099"


def test_waive_gate_publishes_gate_waived_event_to_gate_channel() -> None:
    registry = GateRegistry()
    _seed_failed_gate(registry)
    router = FakeRouter()
    manager = _manager(registry=registry, router=router)

    manager.waive_gate(_request())

    assert len(router.envelopes) == 1
    envelope = router.envelopes[0]
    assert envelope.message_type == "STATUS_UPDATE"
    assert envelope.payload["channel"] == "gate.waiver"
    assert envelope.payload["event"] == "GATE_WAIVED"
    assert envelope.payload["gate_id"] == "G2-runtime-001"


def test_waive_gate_ignores_publish_failures() -> None:
    registry = GateRegistry()
    _seed_failed_gate(registry)
    manager = _manager(registry=registry, router=FakeRouter(fail=True))

    record = manager.waive_gate(_request())

    assert record.new_state == "waived"
    instance = registry.get_instance("G2-runtime-001")
    assert instance is not None
    assert instance.state_machine.current_state == "waived"


def test_get_gate_waiver_manager_returns_singleton() -> None:
    with patch("phase3.gate.waiver._waiver_manager", None):
        first = get_gate_waiver_manager()
        second = get_gate_waiver_manager()
    assert first is second
