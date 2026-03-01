from __future__ import annotations

import threading
import time
from dataclasses import FrozenInstanceError
from types import MappingProxyType
from unittest.mock import patch

import pytest
from event_bus.core.constants import GateLevel
from event_bus.squads.lifecycle import CompositionChange, LifecycleManager, get_lifecycle_manager
from event_bus.squads.models import (
    CapabilityRequirement,
    GateRequirement,
    SquadDefinition,
    SquadMandate,
    SquadRegistry,
)


def _make_definition() -> SquadDefinition:
    return SquadDefinition(
        squad_type="implementation",
        min_size=1,
        max_size=5,
        capability_requirements=(
            CapabilityRequirement(
                capability_id="CAP-20260220-001",
                name="python",
                required=True,
                min_proficiency=0.7,
            ),
        ),
        gate_requirements=(
            GateRequirement(gate_level=GateLevel.G0, required_before="active", blocking=True),
        ),
        max_concurrent=3,
    )


def _make_mandate(intent_id: str = "INT-20260220-001") -> SquadMandate:
    return SquadMandate(
        intent_id=intent_id,
        objective="Implement lifecycle manager",
        success_criteria=("tests pass",),
        constraints=("no breaking change",),
        max_duration_hours=8,
    )


def _make_registry_with_forming_squad(
    squad_id: str = "SQD-20260220-001",
) -> tuple[SquadRegistry, str]:
    registry = SquadRegistry()
    created = registry.create_instance(
        definition=_make_definition(),
        mandate=_make_mandate(),
        squad_id=squad_id,
    )
    return registry, created.squad_id


def _activate(manager: LifecycleManager, squad_id: str) -> None:
    manager.activate(squad_id, activated_by="lead-001")


def test_composition_change_creation_and_frozen() -> None:
    change = CompositionChange(
        squad_id="SQD-20260220-001",
        added_members=("worker-001",),
        removed_members=(),
        reason="initial staffing",
        changed_at=time.time(),
        changed_by="lead-001",
    )
    assert change.squad_id == "SQD-20260220-001"
    assert change.added_members == ("worker-001",)
    with pytest.raises(FrozenInstanceError):
        change.reason = "changed"  # type: ignore[misc]


def test_activate_forming_to_active_succeeds() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    updated = manager.activate(squad_id, activated_by="lead-001")
    assert updated.state_machine.current_state == "active"
    assert updated.metadata["last_state_changed_by"] == "lead-001"


def test_activate_from_wrong_state_raises() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    with pytest.raises(ValueError, match="Invalid transition request"):
        manager.activate(squad_id, activated_by="lead-001")


def test_pause_active_to_paused_succeeds() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    paused = manager.pause(squad_id, reason="awaiting dependency", paused_by="lead-002")
    assert paused.state_machine.current_state == "paused"
    assert paused.metadata["pause_reason"] == "awaiting dependency"


def test_pause_from_wrong_state_raises() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    with pytest.raises(ValueError, match="Invalid transition request"):
        manager.pause(squad_id, reason="not active", paused_by="lead-003")


def test_resume_paused_to_active_succeeds() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    manager.pause(squad_id, reason="blocked", paused_by="lead-002")
    resumed = manager.resume(squad_id, resumed_by="lead-004")
    assert resumed.state_machine.current_state == "active"
    assert resumed.metadata["resumed_by"] == "lead-004"


def test_resume_from_wrong_state_raises() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    with pytest.raises(ValueError, match="Invalid transition request"):
        manager.resume(squad_id, resumed_by="lead-004")


def test_dissolve_active_to_dissolved_succeeds() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    dissolved = manager.dissolve(squad_id, reason="objective met", dissolved_by="lead-005")
    assert dissolved.state_machine.current_state == "dissolved"
    assert dissolved.dissolved_at is not None


def test_dissolve_paused_to_dissolved_succeeds() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    manager.pause(squad_id, reason="maintenance", paused_by="lead-006")
    dissolved = manager.dissolve(squad_id, reason="cancelled", dissolved_by="lead-007")
    assert dissolved.state_machine.current_state == "dissolved"
    assert dissolved.metadata["dissolved_reason"] == "cancelled"


def test_dissolve_forming_to_dissolved_succeeds() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    dissolved = manager.dissolve(squad_id, reason="cannot staff", dissolved_by="lead-008")
    assert dissolved.state_machine.current_state == "dissolved"


def test_dissolve_from_terminal_state_raises() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    manager.dissolve(squad_id, reason="stop", dissolved_by="lead-009")
    with pytest.raises(ValueError, match="Invalid transition request"):
        manager.dissolve(squad_id, reason="again", dissolved_by="lead-009")


def test_add_members_records_change() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    updated, change = manager.add_members(
        squad_id,
        member_ids=("worker-001", "worker-002"),
        reason="scale up",
        added_by="lead-010",
    )
    assert tuple(member.agent_id for member in updated.members) == ("worker-001", "worker-002")
    assert change.added_members == ("worker-001", "worker-002")
    assert change.reason == "scale up"


def test_remove_members_records_change() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    manager.add_members(
        squad_id,
        member_ids=("worker-001", "worker-002", "worker-003"),
        reason="initial",
        added_by="lead-011",
    )
    updated, change = manager.remove_members(
        squad_id,
        member_ids=("worker-002",),
        reason="handoff",
        removed_by="lead-011",
    )
    assert tuple(member.agent_id for member in updated.members) == ("worker-001", "worker-003")
    assert change.removed_members == ("worker-002",)


def test_get_change_history_returns_changes_in_order() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    manager.add_members(squad_id, member_ids=("worker-001",), reason="r1", added_by="lead-012")
    manager.remove_members(
        squad_id,
        member_ids=("worker-001",),
        reason="r2",
        removed_by="lead-012",
    )
    history = manager.get_change_history(squad_id)
    assert len(history) == 2
    assert history[0].reason == "r1"
    assert history[1].reason == "r2"


def test_add_members_validates_squad_is_active() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    with pytest.raises(ValueError, match="require active squad state"):
        manager.add_members(
            squad_id,
            member_ids=("worker-001",),
            reason="should fail",
            added_by="lead-013",
        )


def test_remove_members_validates_squad_is_active() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    with pytest.raises(ValueError, match="require active squad state"):
        manager.remove_members(
            squad_id,
            member_ids=("worker-001",),
            reason="should fail",
            removed_by="lead-014",
        )


def test_singleton_get_lifecycle_manager_returns_same_instance() -> None:
    with patch("phase3.squads.lifecycle._lifecycle_manager", None):
        first = get_lifecycle_manager()
        second = get_lifecycle_manager()
    assert first is second


def test_thread_safety_concurrent_add_members_is_consistent() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)

    errors: list[Exception] = []

    def _worker(index: int) -> None:
        try:
            manager.add_members(
                squad_id,
                member_ids=(f"worker-{index:03d}",),
                reason="concurrent add",
                added_by="lead-015",
            )
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=_worker, args=(index,)) for index in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert errors == []
    final = registry.get_instance(squad_id)
    assert final is not None
    assert len(final.members) == 20
    assert len(manager.get_change_history(squad_id)) == 20


def test_empty_member_change_is_allowed_for_add() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    updated, change = manager.add_members(
        squad_id,
        member_ids=(),
        reason="no-op sync",
        added_by="lead-016",
    )
    assert updated.members == ()
    assert change.added_members == ()
    assert len(manager.get_change_history(squad_id)) == 1


def test_empty_member_change_is_allowed_for_remove() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    manager.add_members(
        squad_id,
        member_ids=("worker-001",),
        reason="seed",
        added_by="lead-017",
    )
    updated, change = manager.remove_members(
        squad_id,
        member_ids=(),
        reason="no-op remove",
        removed_by="lead-017",
    )
    assert tuple(member.agent_id for member in updated.members) == ("worker-001",)
    assert change.removed_members == ()


def test_multiple_composition_changes_tracked() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    manager.add_members(squad_id, member_ids=("worker-001",), reason="a", added_by="lead-018")
    manager.add_members(squad_id, member_ids=("worker-002",), reason="b", added_by="lead-018")
    manager.remove_members(
        squad_id,
        member_ids=("worker-001",),
        reason="c",
        removed_by="lead-018",
    )
    history = manager.get_change_history(squad_id)
    assert len(history) == 3
    assert history[-1].removed_members == ("worker-001",)


def test_transition_unknown_squad_raises_key_error() -> None:
    manager = LifecycleManager(registry=SquadRegistry())
    with pytest.raises(KeyError, match="Unknown squad_id"):
        manager.activate("SQD-20260220-999", activated_by="lead-019")


def test_add_members_skips_existing_members() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    manager.add_members(
        squad_id,
        member_ids=("worker-001",),
        reason="seed",
        added_by="lead-020",
    )
    updated, change = manager.add_members(
        squad_id,
        member_ids=("worker-001", "worker-001", "worker-002"),
        reason="dedupe",
        added_by="lead-020",
    )
    assert tuple(member.agent_id for member in updated.members) == ("worker-001", "worker-002")
    assert change.added_members == ("worker-002",)


def test_remove_members_non_existing_member_results_empty_removed_list() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    manager.add_members(squad_id, member_ids=("worker-001",), reason="seed", added_by="lead-021")
    updated, change = manager.remove_members(
        squad_id,
        member_ids=("worker-404",),
        reason="no-op",
        removed_by="lead-021",
    )
    assert tuple(member.agent_id for member in updated.members) == ("worker-001",)
    assert change.removed_members == ()


def test_metadata_is_mapping_proxy_after_updates() -> None:
    registry, squad_id = _make_registry_with_forming_squad()
    manager = LifecycleManager(registry=registry)
    _activate(manager, squad_id)
    updated = manager.pause(squad_id, reason="wait", paused_by="lead-022")
    assert isinstance(updated.metadata, MappingProxyType)
    with pytest.raises(TypeError):
        updated.metadata["x"] = 1  # type: ignore[index]


def test_change_history_unknown_squad_returns_empty_tuple() -> None:
    manager = LifecycleManager(registry=SquadRegistry())
    assert manager.get_change_history("SQD-20260220-123") == ()
