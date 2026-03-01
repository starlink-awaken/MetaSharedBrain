"""Squad lifecycle state manager.

Lifecycle: forming -> active -> paused -> dissolved.
Composition changes require audit metadata.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from event_bus.squads.models import SquadInstance, SquadMember, SquadRegistry, get_squad_registry

__all__ = (
    "CompositionChange",
    "LifecycleManager",
    "get_lifecycle_manager",
)


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


def _normalize_member_ids(member_ids: tuple[str, ...]) -> tuple[str, ...]:
    normalized: list[str] = []
    for member_id in member_ids:
        if not isinstance(member_id, str) or member_id.strip() == "":
            raise ValueError("member_ids must contain non-empty strings only.")
        normalized.append(member_id)
    return tuple(normalized)


@dataclass(frozen=True, slots=True)
class CompositionChange:
    squad_id: str
    added_members: tuple[str, ...]
    removed_members: tuple[str, ...]
    reason: str
    changed_at: float
    changed_by: str

    def __post_init__(self) -> None:
        _require_non_empty(self.squad_id, "squad_id")
        _require_non_empty(self.reason, "reason")
        _require_non_empty(self.changed_by, "changed_by")
        object.__setattr__(self, "added_members", _normalize_member_ids(self.added_members))
        object.__setattr__(self, "removed_members", _normalize_member_ids(self.removed_members))
        object.__setattr__(self, "changed_at", float(self.changed_at))
        if self.changed_at <= 0:
            raise ValueError("changed_at must be a positive timestamp.")


class LifecycleManager:
    def __init__(self, registry: SquadRegistry | None = None) -> None:
        self._registry = registry or get_squad_registry()
        self._lock = threading.Lock()
        self._change_history: dict[str, tuple[CompositionChange, ...]] = {}

    def activate(self, squad_id: str, activated_by: str) -> SquadInstance:
        _require_non_empty(activated_by, "activated_by")
        return self._transition_state(
            squad_id=squad_id,
            from_state="forming",
            to_state="active",
            changed_by=activated_by,
        )

    def pause(self, squad_id: str, reason: str, paused_by: str) -> SquadInstance:
        _require_non_empty(reason, "reason")
        _require_non_empty(paused_by, "paused_by")
        updated = self._transition_state(
            squad_id=squad_id,
            from_state="active",
            to_state="paused",
            changed_by=paused_by,
        )
        metadata = self._metadata_with(
            updated.metadata,
            pause_reason=reason,
            paused_by=paused_by,
            paused_at=time.time(),
        )
        return self._registry.update_instance(updated.squad_id, metadata=metadata)

    def resume(self, squad_id: str, resumed_by: str) -> SquadInstance:
        _require_non_empty(resumed_by, "resumed_by")
        updated = self._transition_state(
            squad_id=squad_id,
            from_state="paused",
            to_state="active",
            changed_by=resumed_by,
        )
        metadata = self._metadata_with(
            updated.metadata,
            resumed_by=resumed_by,
            resumed_at=time.time(),
        )
        return self._registry.update_instance(updated.squad_id, metadata=metadata)

    def dissolve(self, squad_id: str, reason: str, dissolved_by: str) -> SquadInstance:
        _require_non_empty(reason, "reason")
        _require_non_empty(dissolved_by, "dissolved_by")

        with self._lock:
            current = self._get_instance_or_raise(squad_id)
            state = current.state_machine.current_state
            if state not in {"forming", "active", "paused"}:
                raise ValueError(
                    "Invalid transition request for dissolve: "
                    f"squad '{squad_id}' is in state '{state}'."
                )

            transitioned = self._transition_state_locked(
                squad_id=squad_id,
                from_state=state,
                to_state="dissolved",
                changed_by=dissolved_by,
            )
            metadata = self._metadata_with(
                transitioned.metadata,
                dissolved_reason=reason,
                dissolved_by=dissolved_by,
                dissolved_at=time.time(),
            )
            return self._registry.update_instance(
                squad_id,
                metadata=metadata,
                dissolved_at=time.time(),
            )

    def add_members(
        self,
        squad_id: str,
        member_ids: tuple[str, ...],
        reason: str,
        added_by: str,
    ) -> tuple[SquadInstance, CompositionChange]:
        normalized_member_ids = _normalize_member_ids(member_ids)
        _require_non_empty(reason, "reason")
        _require_non_empty(added_by, "added_by")

        with self._lock:
            current = self._get_instance_or_raise(squad_id)
            self._ensure_active(current)
            existing = {member.agent_id for member in current.members}
            to_add = tuple(
                member_id for member_id in normalized_member_ids if member_id not in existing
            )

            new_members = tuple(
                SquadMember(
                    agent_id=member_id,
                    role="worker",
                    capabilities=frozenset(),
                    joined_at=time.time(),
                )
                for member_id in to_add
            )
            updated = self._registry.update_instance(
                squad_id,
                members=current.members + new_members,
            )

            change = CompositionChange(
                squad_id=squad_id,
                added_members=to_add,
                removed_members=(),
                reason=reason,
                changed_at=time.time(),
                changed_by=added_by,
            )
            self._record_change(change)
            metadata = self._metadata_with(
                updated.metadata,
                last_composition_change_at=change.changed_at,
                last_composition_change_by=added_by,
                last_composition_change_reason=reason,
            )
            updated = self._registry.update_instance(squad_id, metadata=metadata)
            return updated, change

    def remove_members(
        self,
        squad_id: str,
        member_ids: tuple[str, ...],
        reason: str,
        removed_by: str,
    ) -> tuple[SquadInstance, CompositionChange]:
        normalized_member_ids = _normalize_member_ids(member_ids)
        _require_non_empty(reason, "reason")
        _require_non_empty(removed_by, "removed_by")

        with self._lock:
            current = self._get_instance_or_raise(squad_id)
            self._ensure_active(current)
            requested = set(normalized_member_ids)
            remaining_members = tuple(
                member for member in current.members if member.agent_id not in requested
            )
            removed = tuple(
                member.agent_id for member in current.members if member.agent_id in requested
            )
            updated = self._registry.update_instance(squad_id, members=remaining_members)

            change = CompositionChange(
                squad_id=squad_id,
                added_members=(),
                removed_members=removed,
                reason=reason,
                changed_at=time.time(),
                changed_by=removed_by,
            )
            self._record_change(change)
            metadata = self._metadata_with(
                updated.metadata,
                last_composition_change_at=change.changed_at,
                last_composition_change_by=removed_by,
                last_composition_change_reason=reason,
            )
            updated = self._registry.update_instance(squad_id, metadata=metadata)
            return updated, change

    def _transition_state(
        self,
        squad_id: str,
        from_state: str,
        to_state: str,
        changed_by: str,
    ) -> SquadInstance:
        _require_non_empty(squad_id, "squad_id")
        _require_non_empty(from_state, "from_state")
        _require_non_empty(to_state, "to_state")
        _require_non_empty(changed_by, "changed_by")

        with self._lock:
            return self._transition_state_locked(
                squad_id=squad_id,
                from_state=from_state,
                to_state=to_state,
                changed_by=changed_by,
            )

    def _transition_state_locked(
        self,
        squad_id: str,
        from_state: str,
        to_state: str,
        changed_by: str,
    ) -> SquadInstance:
        current = self._get_instance_or_raise(squad_id)
        actual_state = current.state_machine.current_state
        if actual_state != from_state:
            raise ValueError(
                f"Invalid transition request: expected '{from_state}', got '{actual_state}'."
            )

        next_machine = current.state_machine.transition(to_state)
        changed_at = time.time()
        metadata = self._metadata_with(
            current.metadata,
            last_state_changed_at=changed_at,
            last_state_changed_by=changed_by,
            last_state_transition=f"{from_state}->{to_state}",
        )
        dissolved_at = changed_at if to_state == "dissolved" else current.dissolved_at
        return self._registry.update_instance(
            squad_id,
            state_machine=next_machine,
            metadata=metadata,
            dissolved_at=dissolved_at,
        )

    def get_change_history(self, squad_id: str) -> tuple[CompositionChange, ...]:
        _require_non_empty(squad_id, "squad_id")
        with self._lock:
            return self._change_history.get(squad_id, ())

    def _get_instance_or_raise(self, squad_id: str) -> SquadInstance:
        _require_non_empty(squad_id, "squad_id")
        instance = self._registry.get_instance(squad_id)
        if instance is None:
            raise KeyError(f"Unknown squad_id '{squad_id}'.")
        return instance

    def _record_change(self, change: CompositionChange) -> None:
        existing = self._change_history.get(change.squad_id, ())
        self._change_history[change.squad_id] = existing + (change,)

    def _ensure_active(self, instance: SquadInstance) -> None:
        state = instance.state_machine.current_state
        if state != "active":
            raise ValueError(f"Composition changes require active squad state, got '{state}'.")

    def _metadata_with(
        self, metadata: Mapping[str, object], **updates: object
    ) -> Mapping[str, object]:
        merged = dict(metadata)
        merged.update(updates)
        return MappingProxyType(merged)


_lifecycle_manager: LifecycleManager | None = None
_lifecycle_lock = threading.Lock()


def get_lifecycle_manager() -> LifecycleManager:
    global _lifecycle_manager
    if _lifecycle_manager is not None:
        return _lifecycle_manager

    with _lifecycle_lock:
        if _lifecycle_manager is None:
            _lifecycle_manager = LifecycleManager()
    return _lifecycle_manager
