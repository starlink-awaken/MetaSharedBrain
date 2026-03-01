from __future__ import annotations

import threading
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import cast

from event_bus.bus.models import create_envelope
from event_bus.bus.router import MessageRouter, _router
from event_bus.core.constants import MessageType
from event_bus.core.id_validator import IdValidator
from event_bus.core.raci_enforcer import AuthorizationResult, RaciEnforcer
from event_bus.core.state_machines import StateMachine
from event_bus.gate.models import GateRegistry, get_gate_registry

__all__ = (
    "WaiverRequest",
    "WaiverRecord",
    "GateWaiverManager",
    "get_gate_waiver_manager",
)


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


@dataclass(frozen=True, slots=True)
class WaiverRequest:
    gate_id: str
    requested_by: str
    board_vote: str
    override_justification: str
    audit_event_id: str

    def __post_init__(self) -> None:
        if not IdValidator.validate(self.gate_id, "gate_id"):
            raise ValueError(f"Invalid gate_id '{self.gate_id}'.")
        object.__setattr__(
            self, "requested_by", _require_non_empty(self.requested_by, "requested_by")
        )
        object.__setattr__(self, "board_vote", _require_non_empty(self.board_vote, "board_vote"))
        object.__setattr__(
            self,
            "override_justification",
            _require_non_empty(self.override_justification, "override_justification"),
        )
        if not IdValidator.validate(self.audit_event_id, "event_id"):
            raise ValueError(f"Invalid audit_event_id '{self.audit_event_id}'.")


@dataclass(frozen=True, slots=True)
class WaiverRecord:
    gate_id: str
    intent_id: str
    waived_by: str
    board_vote: str
    override_justification: str
    audit_event_id: str
    previous_state: str
    new_state: str
    waived_at: float

    def __post_init__(self) -> None:
        if not IdValidator.validate(self.gate_id, "gate_id"):
            raise ValueError(f"Invalid gate_id '{self.gate_id}'.")
        if not IdValidator.validate(self.intent_id, "intent_id"):
            raise ValueError(f"Invalid intent_id '{self.intent_id}'.")
        object.__setattr__(self, "waived_by", _require_non_empty(self.waived_by, "waived_by"))
        object.__setattr__(self, "board_vote", _require_non_empty(self.board_vote, "board_vote"))
        object.__setattr__(
            self,
            "override_justification",
            _require_non_empty(self.override_justification, "override_justification"),
        )
        if not IdValidator.validate(self.audit_event_id, "event_id"):
            raise ValueError(f"Invalid audit_event_id '{self.audit_event_id}'.")
        object.__setattr__(
            self,
            "previous_state",
            _require_non_empty(self.previous_state, "previous_state"),
        )
        object.__setattr__(self, "new_state", _require_non_empty(self.new_state, "new_state"))
        timestamp = float(self.waived_at)
        if timestamp <= 0:
            raise ValueError("waived_at must be a positive timestamp.")
        object.__setattr__(self, "waived_at", timestamp)


class GateWaiverManager:
    def __init__(
        self,
        registry: GateRegistry | None = None,
        enforcer: RaciEnforcer | None = None,
        router: MessageRouter | None = None,
        *,
        time_provider: Callable[[], float] | None = None,
    ) -> None:
        self._registry = registry or get_gate_registry()
        self._enforcer = enforcer or RaciEnforcer()
        self._router = router or _router
        self._time_provider = cast(Callable[[], float], time_provider or time.time)
        self._lock = threading.Lock()

    def waive_gate(self, request: WaiverRequest) -> WaiverRecord:
        with self._lock:
            instance = self._registry.get_instance(request.gate_id)
            if instance is None:
                raise KeyError(f"Unknown gate_id '{request.gate_id}'.")

            current_state = instance.state_machine.current_state
            if current_state != "failed":
                raise ValueError(
                    "Gate waiver requires failed state, "
                    f"got '{current_state}' for gate '{request.gate_id}'."
                )

            auth_result = self._authorize_waive(
                requested_by=request.requested_by, gate_id=request.gate_id
            )
            if not auth_result.authorized:
                raise PermissionError(
                    "Gate waiver authorization failed: "
                    f"role='{request.requested_by}', reason='{auth_result.reason}'."
                )

            waived_machine = self._transition_failed_to_waived(instance.state_machine)
            waived_at = float(self._time_provider())
            updated_metadata = self._build_metadata(
                metadata=instance.metadata,
                request=request,
                waived_at=waived_at,
            )
            updated = self._registry.update_instance(
                request.gate_id,
                state_machine=waived_machine,
                metadata=updated_metadata,
            )

        record = WaiverRecord(
            gate_id=request.gate_id,
            intent_id=updated.intent_id,
            waived_by=request.requested_by,
            board_vote=request.board_vote,
            override_justification=request.override_justification,
            audit_event_id=request.audit_event_id,
            previous_state="failed",
            new_state=updated.state_machine.current_state,
            waived_at=waived_at,
        )
        self._publish_gate_waived(record=record)
        return record

    def _authorize_waive(self, *, requested_by: str, gate_id: str) -> AuthorizationResult:
        try:
            return self._enforcer.authorize(
                role=requested_by,
                action="waive",
                resource=gate_id,  # type: ignore[call-arg]
            )
        except TypeError:
            return self._enforcer.authorize(role=requested_by, action="waive")

    def _transition_failed_to_waived(self, machine: StateMachine[str]) -> StateMachine[str]:
        if machine.current_state != "failed":
            raise ValueError(
                "Gate waiver requires failed state before transition, "
                f"got '{machine.current_state}'."
            )

        if machine.can_transition("waived"):
            return machine.transition("waived")

        rewound = machine.transition("pending")
        evaluating = rewound.transition("evaluating")
        return evaluating.transition("waived")

    def _build_metadata(
        self,
        *,
        metadata: Mapping[str, object],
        request: WaiverRequest,
        waived_at: float,
    ) -> Mapping[str, object]:
        merged = dict(metadata)
        merged["waiver"] = MappingProxyType(
            {
                "gate_id": request.gate_id,
                "board_vote": request.board_vote,
                "override_justification": request.override_justification,
                "audit_event_id": request.audit_event_id,
                "waived_by": request.requested_by,
                "waived_at": waived_at,
                "previous_state": "failed",
                "new_state": "waived",
            }
        )
        return MappingProxyType(merged)

    def _publish_gate_waived(self, *, record: WaiverRecord) -> None:
        try:
            envelope = create_envelope(
                message_type=MessageType.STATUS_UPDATE.value,
                source="gate_waiver",
                target="*",
                intent_id=record.intent_id,
                payload={
                    "channel": "gate.waiver",
                    "event": "GATE_WAIVED",
                    "gate_id": record.gate_id,
                    "intent_id": record.intent_id,
                    "waived_by": record.waived_by,
                    "board_vote": record.board_vote,
                    "override_justification": record.override_justification,
                    "audit_event_id": record.audit_event_id,
                    "previous_state": record.previous_state,
                    "new_state": record.new_state,
                    "waived_at": record.waived_at,
                },
            )
            self._router.route(envelope)
        except Exception:
            return


_waiver_manager: GateWaiverManager | None = None
_waiver_manager_lock = threading.Lock()


def get_gate_waiver_manager() -> GateWaiverManager:
    global _waiver_manager
    if _waiver_manager is not None:
        return _waiver_manager

    with _waiver_manager_lock:
        if _waiver_manager is None:
            _waiver_manager = GateWaiverManager()
    return cast(GateWaiverManager, _waiver_manager)
