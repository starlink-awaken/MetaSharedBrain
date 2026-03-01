from __future__ import annotations

import itertools
import threading
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from types import MappingProxyType
from typing import cast

__all__ = (
    "SquadPersistenceEvent",
    "SquadReplayProjection",
    "SquadPersistenceStore",
    "get_squad_persistence_store",
)


_EVENT_COUNTER = itertools.count(1)
_EVENT_COUNTER_LOCK = threading.Lock()


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


def _normalize_member_ids(member_ids: tuple[str, ...], field_name: str) -> tuple[str, ...]:
    ordered: list[str] = []
    seen: set[str] = set()
    for member_id in member_ids:
        normalized = _require_non_empty(member_id, field_name)
        if normalized in seen:
            continue
        seen.add(normalized)
        ordered.append(normalized)
    return tuple(ordered)


def _next_event_id() -> str:
    with _EVENT_COUNTER_LOCK:
        sequence = next(_EVENT_COUNTER)
    date_token = datetime.now(timezone.utc).strftime("%Y%m%d")
    return f"SQEV-{date_token}-{sequence:06d}"


@dataclass(frozen=True, slots=True)
class SquadPersistenceEvent:
    event_id: str
    squad_id: str
    event_type: str
    occurred_at: float
    changed_by: str
    reason: str
    lineage: tuple[str, ...]
    state_before: str | None
    state_after: str | None
    added_members: tuple[str, ...]
    removed_members: tuple[str, ...]
    metadata: Mapping[str, object]

    def __post_init__(self) -> None:
        object.__setattr__(self, "event_id", _require_non_empty(self.event_id, "event_id"))
        object.__setattr__(self, "squad_id", _require_non_empty(self.squad_id, "squad_id"))
        object.__setattr__(self, "event_type", _require_non_empty(self.event_type, "event_type"))
        object.__setattr__(self, "changed_by", _require_non_empty(self.changed_by, "changed_by"))
        object.__setattr__(self, "reason", _require_non_empty(self.reason, "reason"))
        object.__setattr__(self, "occurred_at", float(self.occurred_at))
        if self.occurred_at <= 0:
            raise ValueError("occurred_at must be a positive timestamp.")

        if self.state_before is not None:
            _require_non_empty(self.state_before, "state_before")
        if self.state_after is not None:
            _require_non_empty(self.state_after, "state_after")

        object.__setattr__(
            self,
            "added_members",
            _normalize_member_ids(self.added_members, "added_members[]"),
        )
        object.__setattr__(
            self,
            "removed_members",
            _normalize_member_ids(self.removed_members, "removed_members[]"),
        )

        if self.event_type == "lifecycle":
            if self.state_before is None or self.state_after is None:
                raise ValueError("lifecycle events require state_before and state_after.")
        elif self.event_type == "composition":
            if self.state_before is not None or self.state_after is not None:
                raise ValueError("composition events must not set lifecycle states.")
        else:
            raise ValueError("event_type must be one of {'lifecycle', 'composition'}.")

        if not isinstance(self.metadata, Mapping):
            raise ValueError("metadata must be a mapping.")
        if not isinstance(self.metadata, MappingProxyType):
            object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class SquadReplayProjection:
    squad_id: str
    state: str
    member_ids: tuple[str, ...]
    replayed_event_ids: tuple[str, ...]
    lineage: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "squad_id", _require_non_empty(self.squad_id, "squad_id"))
        object.__setattr__(self, "state", _require_non_empty(self.state, "state"))
        object.__setattr__(
            self,
            "member_ids",
            _normalize_member_ids(self.member_ids, "member_ids[]"),
        )


class SquadPersistenceStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._events_by_squad: dict[str, tuple[SquadPersistenceEvent, ...]] = {}
        self._events_by_id: dict[str, SquadPersistenceEvent] = {}

    def persist_lifecycle_change(
        self,
        squad_id: str,
        state_before: str,
        state_after: str,
        changed_by: str,
        reason: str,
        *,
        parent_event_id: str | None = None,
        metadata: Mapping[str, object] | None = None,
    ) -> SquadPersistenceEvent:
        _require_non_empty(state_before, "state_before")
        _require_non_empty(state_after, "state_after")
        return self._persist_event(
            squad_id=squad_id,
            event_type="lifecycle",
            changed_by=changed_by,
            reason=reason,
            state_before=state_before,
            state_after=state_after,
            added_members=(),
            removed_members=(),
            parent_event_id=parent_event_id,
            metadata=metadata,
        )

    def persist_composition_change(
        self,
        squad_id: str,
        added_members: tuple[str, ...],
        removed_members: tuple[str, ...],
        changed_by: str,
        reason: str,
        *,
        parent_event_id: str | None = None,
        metadata: Mapping[str, object] | None = None,
    ) -> SquadPersistenceEvent:
        return self._persist_event(
            squad_id=squad_id,
            event_type="composition",
            changed_by=changed_by,
            reason=reason,
            state_before=None,
            state_after=None,
            added_members=added_members,
            removed_members=removed_members,
            parent_event_id=parent_event_id,
            metadata=metadata,
        )

    def get_events(self, squad_id: str) -> tuple[SquadPersistenceEvent, ...]:
        resolved_squad_id = _require_non_empty(squad_id, "squad_id")
        with self._lock:
            return self._events_by_squad.get(resolved_squad_id, ())

    def get_event(self, event_id: str) -> SquadPersistenceEvent | None:
        resolved_event_id = _require_non_empty(event_id, "event_id")
        with self._lock:
            return self._events_by_id.get(resolved_event_id)

    def replay(self, squad_id: str, *, up_to_event_id: str | None = None) -> SquadReplayProjection:
        resolved_squad_id = _require_non_empty(squad_id, "squad_id")
        with self._lock:
            events = self._events_by_squad.get(resolved_squad_id, ())

        if not events:
            raise KeyError(f"No persisted events for squad_id '{resolved_squad_id}'.")

        replay_slice = self._slice_events_for_replay(events, up_to_event_id)
        self._assert_lineage_integrity(replay_slice)

        state: str | None = None
        members: list[str] = []

        for event in replay_slice:
            if event.event_type == "lifecycle":
                state = cast(str, event.state_after)
                continue

            if state is None:
                raise ValueError(
                    "Invalid event stream: composition event before lifecycle state was established."
                )

            self._apply_composition(members, event)

        if state is None:
            raise ValueError("Invalid event stream: replay ended without a lifecycle state.")

        lineage = replay_slice[-1].lineage + (replay_slice[-1].event_id,)
        return SquadReplayProjection(
            squad_id=resolved_squad_id,
            state=state,
            member_ids=tuple(members),
            replayed_event_ids=tuple(event.event_id for event in replay_slice),
            lineage=lineage,
        )

    def _persist_event(
        self,
        *,
        squad_id: str,
        event_type: str,
        changed_by: str,
        reason: str,
        state_before: str | None,
        state_after: str | None,
        added_members: tuple[str, ...],
        removed_members: tuple[str, ...],
        parent_event_id: str | None,
        metadata: Mapping[str, object] | None,
    ) -> SquadPersistenceEvent:
        resolved_squad_id = _require_non_empty(squad_id, "squad_id")
        resolved_changed_by = _require_non_empty(changed_by, "changed_by")
        resolved_reason = _require_non_empty(reason, "reason")

        with self._lock:
            existing = self._events_by_squad.get(resolved_squad_id, ())
            parent = self._resolve_parent_event(
                squad_id=resolved_squad_id,
                existing=existing,
                parent_event_id=parent_event_id,
            )
            lineage = self._build_lineage(parent)

            event = SquadPersistenceEvent(
                event_id=_next_event_id(),
                squad_id=resolved_squad_id,
                event_type=event_type,
                occurred_at=datetime.now(timezone.utc).timestamp(),
                changed_by=resolved_changed_by,
                reason=resolved_reason,
                lineage=lineage,
                state_before=state_before,
                state_after=state_after,
                added_members=added_members,
                removed_members=removed_members,
                metadata=MappingProxyType(dict(metadata or {})),
            )

            self._events_by_squad[resolved_squad_id] = existing + (event,)
            self._events_by_id[event.event_id] = event
            return event

    def _resolve_parent_event(
        self,
        *,
        squad_id: str,
        existing: tuple[SquadPersistenceEvent, ...],
        parent_event_id: str | None,
    ) -> SquadPersistenceEvent | None:
        if parent_event_id is None:
            return existing[-1] if existing else None

        parent = self._events_by_id.get(_require_non_empty(parent_event_id, "parent_event_id"))
        if parent is None:
            raise KeyError(f"Unknown parent_event_id '{parent_event_id}'.")
        if parent.squad_id != squad_id:
            raise ValueError("parent_event_id must belong to the same squad_id.")
        return parent

    def _build_lineage(self, parent: SquadPersistenceEvent | None) -> tuple[str, ...]:
        if parent is None:
            return ()
        return parent.lineage + (parent.event_id,)

    def _slice_events_for_replay(
        self,
        events: tuple[SquadPersistenceEvent, ...],
        up_to_event_id: str | None,
    ) -> tuple[SquadPersistenceEvent, ...]:
        if up_to_event_id is None:
            return events

        resolved_up_to = _require_non_empty(up_to_event_id, "up_to_event_id")
        sliced: list[SquadPersistenceEvent] = []
        for event in events:
            sliced.append(event)
            if event.event_id == resolved_up_to:
                return tuple(sliced)

        raise KeyError(f"up_to_event_id '{resolved_up_to}' not found in squad event stream.")

    def _assert_lineage_integrity(self, events: tuple[SquadPersistenceEvent, ...]) -> None:
        for index, event in enumerate(events):
            if index == 0:
                if event.lineage:
                    raise ValueError("Invalid event lineage: first event must have empty lineage.")
                continue

            previous_event_id = events[index - 1].event_id
            if not event.lineage or event.lineage[-1] != previous_event_id:
                raise ValueError(
                    "Invalid event lineage: each event must reference the immediate previous event."
                )

    def _apply_composition(self, members: list[str], event: SquadPersistenceEvent) -> None:
        for removed_member in event.removed_members:
            if removed_member in members:
                members.remove(removed_member)
        for added_member in event.added_members:
            if added_member not in members:
                members.append(added_member)


_persistence_store: SquadPersistenceStore | None = None
_persistence_lock = threading.Lock()


def get_squad_persistence_store() -> SquadPersistenceStore:
    global _persistence_store
    if _persistence_store is not None:
        return _persistence_store

    with _persistence_lock:
        if _persistence_store is None:
            _persistence_store = SquadPersistenceStore()
    return cast(SquadPersistenceStore, _persistence_store)
