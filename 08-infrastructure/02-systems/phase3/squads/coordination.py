from __future__ import annotations

import threading
import time
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import cast

from event_bus.bus.models import create_envelope
from event_bus.bus.router import MessageRouter, _router
from event_bus.core.constants import MessageType
from event_bus.core.id_validator import IdValidator
from event_bus.squads.models import SquadInstance, SquadRegistry, get_squad_registry

__all__ = (
    "HandoffRequest",
    "HandoffRecord",
    "SquadCoordinationManager",
    "get_squad_coordination_manager",
)


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


def _require_positive_timestamp(value: float, field_name: str) -> float:
    numeric = float(value)
    if numeric <= 0:
        raise ValueError(f"{field_name} must be a positive timestamp.")
    return numeric


@dataclass(frozen=True, slots=True)
class HandoffRequest:
    intent_id: str
    source_squad_id: str
    target_squad_id: str
    agent_id: str
    requested_by: str
    reason: str

    def __post_init__(self) -> None:
        if not IdValidator.validate(self.intent_id, "intent_id"):
            raise ValueError(f"Invalid intent_id '{self.intent_id}'.")
        object.__setattr__(
            self, "source_squad_id", _require_non_empty(self.source_squad_id, "source_squad_id")
        )
        object.__setattr__(
            self, "target_squad_id", _require_non_empty(self.target_squad_id, "target_squad_id")
        )
        object.__setattr__(self, "agent_id", _require_non_empty(self.agent_id, "agent_id"))
        object.__setattr__(
            self, "requested_by", _require_non_empty(self.requested_by, "requested_by")
        )
        object.__setattr__(self, "reason", _require_non_empty(self.reason, "reason"))
        if self.source_squad_id == self.target_squad_id:
            raise ValueError("source_squad_id and target_squad_id must be different.")


@dataclass(frozen=True, slots=True)
class HandoffRecord:
    intent_id: str
    source_squad_id: str
    target_squad_id: str
    agent_id: str
    handed_off_by: str
    reason: str
    handed_off_at: float
    continuity_preserved: bool

    def __post_init__(self) -> None:
        if not IdValidator.validate(self.intent_id, "intent_id"):
            raise ValueError(f"Invalid intent_id '{self.intent_id}'.")
        object.__setattr__(
            self, "source_squad_id", _require_non_empty(self.source_squad_id, "source_squad_id")
        )
        object.__setattr__(
            self, "target_squad_id", _require_non_empty(self.target_squad_id, "target_squad_id")
        )
        object.__setattr__(self, "agent_id", _require_non_empty(self.agent_id, "agent_id"))
        object.__setattr__(
            self, "handed_off_by", _require_non_empty(self.handed_off_by, "handed_off_by")
        )
        object.__setattr__(self, "reason", _require_non_empty(self.reason, "reason"))
        object.__setattr__(
            self,
            "handed_off_at",
            _require_positive_timestamp(self.handed_off_at, "handed_off_at"),
        )


class SquadCoordinationManager:
    def __init__(
        self,
        registry: SquadRegistry | None = None,
        router: MessageRouter | None = None,
    ) -> None:
        self._registry = registry or get_squad_registry()
        self._router = router or _router
        self._lock = threading.Lock()

    def handoff(self, request: HandoffRequest) -> HandoffRecord:
        with self._lock:
            source = self._get_instance_or_raise(request.source_squad_id)
            target = self._get_instance_or_raise(request.target_squad_id)
            self._ensure_active(source, role="source")
            self._ensure_active(target, role="target")
            self._ensure_intent_continuity(request, source, target)

            source_member_map = {member.agent_id: member for member in source.members}
            if request.agent_id not in source_member_map:
                raise ValueError(
                    f"Agent '{request.agent_id}' is not in source squad '{source.squad_id}'."
                )

            target_member_ids = {member.agent_id for member in target.members}
            if request.agent_id in target_member_ids:
                raise ValueError(
                    f"Agent '{request.agent_id}' is already in target squad '{target.squad_id}'."
                )

            if len(target.members) >= target.definition.max_size:
                raise ValueError(
                    f"Target squad '{target.squad_id}' is at max_size={target.definition.max_size}."
                )

            moved_member = source_member_map[request.agent_id]
            next_source_members = tuple(
                member for member in source.members if member.agent_id != request.agent_id
            )
            next_target_members = target.members + (moved_member,)

            source_metadata = self._metadata_with(
                source.metadata,
                last_handoff_out_agent=request.agent_id,
                last_handoff_out_target=target.squad_id,
                last_handoff_at=time.time(),
                last_handoff_by=request.requested_by,
                last_handoff_reason=request.reason,
            )
            target_metadata = self._metadata_with(
                target.metadata,
                last_handoff_in_agent=request.agent_id,
                last_handoff_in_source=source.squad_id,
                last_handoff_at=time.time(),
                last_handoff_by=request.requested_by,
                last_handoff_reason=request.reason,
            )

            self._registry.update_instance(
                source.squad_id,
                members=next_source_members,
                metadata=source_metadata,
            )
            self._registry.update_instance(
                target.squad_id,
                members=next_target_members,
                metadata=target_metadata,
            )

        record = HandoffRecord(
            intent_id=request.intent_id,
            source_squad_id=request.source_squad_id,
            target_squad_id=request.target_squad_id,
            agent_id=request.agent_id,
            handed_off_by=request.requested_by,
            reason=request.reason,
            handed_off_at=time.time(),
            continuity_preserved=True,
        )
        self._publish_handoff(record)
        return record

    def _ensure_intent_continuity(
        self,
        request: HandoffRequest,
        source: SquadInstance,
        target: SquadInstance,
    ) -> None:
        source_intent = source.mandate.intent_id
        target_intent = target.mandate.intent_id
        if request.intent_id != source_intent:
            raise ValueError(
                "Intent continuity violation: request.intent_id does not match source squad intent."
            )
        if request.intent_id != target_intent:
            raise ValueError(
                "Intent continuity violation: request.intent_id does not match target squad intent."
            )

    def _ensure_active(self, instance: SquadInstance, *, role: str) -> None:
        if instance.state_machine.current_state != "active":
            raise ValueError(
                f"Cross-squad handoff requires active {role} squad state, "
                f"got '{instance.state_machine.current_state}'."
            )

    def _get_instance_or_raise(self, squad_id: str) -> SquadInstance:
        resolved = _require_non_empty(squad_id, "squad_id")
        instance = self._registry.get_instance(resolved)
        if instance is None:
            raise KeyError(f"Unknown squad_id '{resolved}'.")
        return instance

    def _publish_handoff(self, record: HandoffRecord) -> None:
        try:
            envelope = create_envelope(
                message_type=MessageType.STATUS_UPDATE.value,
                source="squad_coordination",
                target="*",
                intent_id=record.intent_id,
                payload={
                    "channel": "squad.coordination",
                    "event": "SQUAD_HANDOFF",
                    "intent_id": record.intent_id,
                    "source_squad_id": record.source_squad_id,
                    "target_squad_id": record.target_squad_id,
                    "agent_id": record.agent_id,
                    "handed_off_by": record.handed_off_by,
                    "reason": record.reason,
                    "handed_off_at": record.handed_off_at,
                    "continuity_preserved": record.continuity_preserved,
                },
            )
            self._router.route(envelope)
        except Exception:
            return

    def _metadata_with(
        self, metadata: Mapping[str, object], **updates: object
    ) -> Mapping[str, object]:
        merged = dict(metadata)
        merged.update(updates)
        return MappingProxyType(merged)


_coordination_manager: SquadCoordinationManager | None = None
_coordination_lock = threading.Lock()


def get_squad_coordination_manager() -> SquadCoordinationManager:
    global _coordination_manager
    if _coordination_manager is not None:
        return _coordination_manager

    with _coordination_lock:
        if _coordination_manager is None:
            _coordination_manager = SquadCoordinationManager()
    return cast(SquadCoordinationManager, _coordination_manager)
