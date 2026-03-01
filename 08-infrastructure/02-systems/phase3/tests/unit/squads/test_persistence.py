from __future__ import annotations

from dataclasses import FrozenInstanceError
from unittest.mock import patch

import event_bus.squads.persistence as persistence_module
import pytest
from event_bus.squads.persistence import (
    SquadPersistenceEvent,
    SquadPersistenceStore,
    SquadReplayProjection,
    get_squad_persistence_store,
)


def test_lifecycle_event_creation_and_frozen() -> None:
    event = SquadPersistenceEvent(
        event_id="SQEV-20260220-000001",
        squad_id="SQD-20260220-001",
        event_type="lifecycle",
        occurred_at=1.0,
        changed_by="lead-001",
        reason="activate",
        lineage=(),
        state_before="forming",
        state_after="active",
        added_members=(),
        removed_members=(),
        metadata={},
    )
    assert event.state_after == "active"
    with pytest.raises(FrozenInstanceError):
        event.reason = "changed"  # type: ignore[misc]


def test_replay_projection_creation_and_frozen() -> None:
    projection = SquadReplayProjection(
        squad_id="SQD-20260220-001",
        state="active",
        member_ids=("worker-001",),
        replayed_event_ids=("SQEV-20260220-000001",),
        lineage=("SQEV-20260220-000001",),
    )
    assert projection.member_ids == ("worker-001",)
    with pytest.raises(FrozenInstanceError):
        projection.state = "paused"  # type: ignore[misc]


def test_persist_lifecycle_and_composition_records_lineage_and_replays() -> None:
    store = SquadPersistenceStore()

    event1 = store.persist_lifecycle_change(
        squad_id="SQD-20260220-001",
        state_before="forming",
        state_after="active",
        changed_by="lead-001",
        reason="activation",
    )
    event2 = store.persist_composition_change(
        squad_id="SQD-20260220-001",
        added_members=("worker-001", "worker-002"),
        removed_members=(),
        changed_by="lead-001",
        reason="staffing",
    )
    event3 = store.persist_lifecycle_change(
        squad_id="SQD-20260220-001",
        state_before="active",
        state_after="paused",
        changed_by="lead-002",
        reason="blocked",
    )

    assert event1.lineage == ()
    assert event2.lineage == (event1.event_id,)
    assert event3.lineage == (event1.event_id, event2.event_id)

    projection = store.replay("SQD-20260220-001")
    assert projection.state == "paused"
    assert projection.member_ids == ("worker-001", "worker-002")
    assert projection.replayed_event_ids == (event1.event_id, event2.event_id, event3.event_id)
    assert projection.lineage == projection.replayed_event_ids


def test_persist_validates_parent_event_squad_consistency() -> None:
    store = SquadPersistenceStore()
    parent = store.persist_lifecycle_change(
        squad_id="SQD-20260220-001",
        state_before="forming",
        state_after="active",
        changed_by="lead-001",
        reason="activate",
    )

    with pytest.raises(ValueError, match="same squad_id"):
        store.persist_composition_change(
            squad_id="SQD-20260220-002",
            added_members=("worker-001",),
            removed_members=(),
            changed_by="lead-001",
            reason="invalid-parent",
            parent_event_id=parent.event_id,
        )


def test_replay_supports_up_to_event_id() -> None:
    store = SquadPersistenceStore()

    first = store.persist_lifecycle_change(
        squad_id="SQD-20260220-001",
        state_before="forming",
        state_after="active",
        changed_by="lead-001",
        reason="activation",
    )
    second = store.persist_composition_change(
        squad_id="SQD-20260220-001",
        added_members=("worker-001",),
        removed_members=(),
        changed_by="lead-001",
        reason="seed",
    )
    store.persist_lifecycle_change(
        squad_id="SQD-20260220-001",
        state_before="active",
        state_after="dissolved",
        changed_by="lead-002",
        reason="done",
    )

    projection = store.replay("SQD-20260220-001", up_to_event_id=second.event_id)
    assert projection.state == "active"
    assert projection.member_ids == ("worker-001",)
    assert projection.replayed_event_ids == (first.event_id, second.event_id)


def test_replay_rejects_branch_lineage_stream() -> None:
    store = SquadPersistenceStore()

    first = store.persist_lifecycle_change(
        squad_id="SQD-20260220-001",
        state_before="forming",
        state_after="active",
        changed_by="lead-001",
        reason="activation",
    )
    store.persist_composition_change(
        squad_id="SQD-20260220-001",
        added_members=("worker-001",),
        removed_members=(),
        changed_by="lead-001",
        reason="seed",
    )
    store.persist_lifecycle_change(
        squad_id="SQD-20260220-001",
        state_before="active",
        state_after="paused",
        changed_by="lead-002",
        reason="branch",
        parent_event_id=first.event_id,
    )

    with pytest.raises(ValueError, match="Invalid event lineage"):
        store.replay("SQD-20260220-001")


def test_replay_unknown_squad_raises_key_error() -> None:
    with pytest.raises(KeyError, match="No persisted events"):
        SquadPersistenceStore().replay("SQD-20260220-404")


def test_singleton_get_squad_persistence_store_returns_same_instance() -> None:
    with patch.object(persistence_module, "_persistence_store", None):
        first = get_squad_persistence_store()
        second = get_squad_persistence_store()
    assert first is second
