from __future__ import annotations

import re
import threading
import time
from dataclasses import FrozenInstanceError
from types import MappingProxyType
from unittest.mock import patch

import pytest
from event_bus.core.constants import GateLevel
from event_bus.squads.models import (
    CapabilityRequirement,
    GateRequirement,
    SquadDefinition,
    SquadInstance,
    SquadMandate,
    SquadMember,
    SquadRegistry,
    create_squad_id,
    create_squad_machine,
    get_squad_registry,
)


def _make_capability_req(
    capability_id: str = "CAP-20260220-001",
    name: str = "python_coding",
    required: bool = True,
    min_proficiency: float = 0.7,
) -> CapabilityRequirement:
    return CapabilityRequirement(
        capability_id=capability_id,
        name=name,
        required=required,
        min_proficiency=min_proficiency,
    )


def _make_gate_req(
    gate_level: GateLevel = GateLevel.G0,
    required_before: str = "active",
    blocking: bool = True,
) -> GateRequirement:
    return GateRequirement(
        gate_level=gate_level,
        required_before=required_before,
        blocking=blocking,
    )


def _make_mandate(
    intent_id: str = "INT-20260220-001",
    objective: str = "Implement feature X",
    max_duration_hours: int = 8,
) -> SquadMandate:
    return SquadMandate(
        intent_id=intent_id,
        objective=objective,
        success_criteria=("tests pass", "review approved"),
        constraints=("no new deps",),
        max_duration_hours=max_duration_hours,
    )


def _make_member(
    agent_id: str = "worker-001",
    role: str = "worker",
    capabilities: frozenset[str] = frozenset({"CAP-20260220-001"}),
) -> SquadMember:
    return SquadMember(
        agent_id=agent_id,
        role=role,
        capabilities=capabilities,
        joined_at=time.time(),
    )


def _make_definition(
    squad_type: str = "implementation",
    min_size: int = 2,
    max_size: int = 5,
) -> SquadDefinition:
    return SquadDefinition(
        squad_type=squad_type,
        min_size=min_size,
        max_size=max_size,
        capability_requirements=(_make_capability_req(),),
        gate_requirements=(_make_gate_req(),),
        max_concurrent=3,
    )


def _make_instance(squad_id: str = "SQD-20260220-001") -> SquadInstance:
    return SquadInstance(
        squad_id=squad_id,
        definition=_make_definition(),
        mandate=_make_mandate(),
        members=(_make_member(),),
        state_machine=create_squad_machine(),
        formed_at=1.0,
        dissolved_at=None,
        metadata={"source": "test"},
    )


def test_capability_requirement_creation_and_frozen() -> None:
    req = _make_capability_req()
    assert req.capability_id == "CAP-20260220-001"
    assert req.min_proficiency == 0.7
    with pytest.raises(FrozenInstanceError):
        req.name = "changed"  # type: ignore[misc]


def test_capability_requirement_with_invalid_capability_id() -> None:
    with pytest.raises(ValueError, match="capability_id"):
        _make_capability_req(capability_id="BAD")


def test_capability_requirement_with_invalid_min_proficiency() -> None:
    with pytest.raises(ValueError, match="min_proficiency"):
        _make_capability_req(min_proficiency=1.1)


def test_gate_requirement_creation_and_frozen() -> None:
    req = _make_gate_req()
    assert req.gate_level is GateLevel.G0
    assert req.required_before == "active"
    with pytest.raises(FrozenInstanceError):
        req.required_before = "dissolved"  # type: ignore[misc]


def test_gate_requirement_with_invalid_required_before() -> None:
    with pytest.raises(ValueError, match="required_before"):
        _make_gate_req(required_before="paused")


def test_squad_mandate_creation_and_frozen() -> None:
    mandate = _make_mandate()
    assert mandate.intent_id == "INT-20260220-001"
    assert mandate.max_duration_hours == 8
    with pytest.raises(FrozenInstanceError):
        mandate.objective = "changed"  # type: ignore[misc]


def test_squad_mandate_with_invalid_intent_id() -> None:
    with pytest.raises(ValueError, match="intent_id"):
        _make_mandate(intent_id="BAD")


def test_squad_mandate_with_non_positive_duration() -> None:
    with pytest.raises(ValueError, match="max_duration_hours"):
        _make_mandate(max_duration_hours=0)


def test_squad_member_creation_and_frozen() -> None:
    member = _make_member()
    assert member.agent_id == "worker-001"
    assert member.role == "worker"
    with pytest.raises(FrozenInstanceError):
        member.role = "architect"  # type: ignore[misc]


def test_squad_definition_creation_and_frozen() -> None:
    definition = _make_definition()
    assert definition.squad_type == "implementation"
    assert definition.min_size == 2
    assert definition.max_size == 5
    with pytest.raises(FrozenInstanceError):
        definition.max_size = 9  # type: ignore[misc]


def test_squad_definition_with_min_size_greater_than_max_size() -> None:
    with pytest.raises(ValueError, match="max_size"):
        _make_definition(min_size=6, max_size=5)


def test_squad_instance_creation_and_frozen() -> None:
    instance = _make_instance()
    assert instance.squad_id == "SQD-20260220-001"
    assert instance.state_machine.current_state == "forming"
    with pytest.raises(FrozenInstanceError):
        instance.formed_at = 2.0  # type: ignore[misc]


def test_squad_instance_metadata_is_mapping_proxy() -> None:
    instance = _make_instance()
    assert isinstance(instance.metadata, MappingProxyType)
    with pytest.raises(TypeError):
        instance.metadata["new"] = "value"  # type: ignore[index]


def test_create_squad_id_format_starts_with_sqd_and_matches_pattern() -> None:
    squad_id = create_squad_id()
    assert squad_id.startswith("SQD-")
    assert re.fullmatch(r"^SQD-[0-9]{8}-[0-9]{3,}$", squad_id)


def test_create_squad_id_monotonically_increasing() -> None:
    first = create_squad_id()
    second = create_squad_id()
    assert int(second.rsplit("-", maxsplit=1)[1]) == int(first.rsplit("-", maxsplit=1)[1]) + 1


def test_create_squad_machine_initial_state_is_forming() -> None:
    machine = create_squad_machine()
    assert machine.current_state == "forming"


def test_create_squad_machine_transitions_forming_active_paused_active_dissolved() -> None:
    machine = create_squad_machine()
    machine = machine.transition("active")
    machine = machine.transition("paused")
    machine = machine.transition("active")
    machine = machine.transition("dissolved")
    assert machine.current_state == "dissolved"
    assert machine.is_terminal() is True


def test_create_squad_machine_allows_forming_to_dissolved() -> None:
    machine = create_squad_machine()
    dissolved = machine.transition("dissolved")
    assert dissolved.current_state == "dissolved"


def test_squad_registry_create_instance_creates_in_forming_state() -> None:
    registry = SquadRegistry()
    instance = registry.create_instance(definition=_make_definition(), mandate=_make_mandate())
    assert instance.state_machine.current_state == "forming"


def test_squad_registry_get_instance_returns_correct_instance() -> None:
    registry = SquadRegistry()
    created = registry.create_instance(definition=_make_definition(), mandate=_make_mandate())
    fetched = registry.get_instance(created.squad_id)
    assert fetched is created


def test_squad_registry_update_instance_immutable_update() -> None:
    registry = SquadRegistry()
    created = registry.create_instance(definition=_make_definition(), mandate=_make_mandate())
    member = _make_member(agent_id="worker-002")
    updated = registry.update_instance(
        created.squad_id,
        members=(member,),
        metadata={"priority": "high"},
    )
    assert updated is not created
    assert len(updated.members) == 1
    assert updated.members[0].agent_id == "worker-002"
    assert isinstance(updated.metadata, MappingProxyType)


def test_squad_registry_list_instances_filtered_by_state() -> None:
    registry = SquadRegistry()
    first = registry.create_instance(definition=_make_definition(), mandate=_make_mandate())
    second = registry.create_instance(definition=_make_definition(), mandate=_make_mandate())
    registry.update_instance(first.squad_id, state_machine=first.state_machine.transition("active"))
    active = registry.list_instances(state="active")
    assert len(active) == 1
    assert active[0].squad_id != second.squad_id


def test_squad_registry_list_instances_filtered_by_intent_id() -> None:
    registry = SquadRegistry()
    registry.create_instance(
        definition=_make_definition(),
        mandate=_make_mandate(intent_id="INT-20260220-101"),
    )
    registry.create_instance(
        definition=_make_definition(),
        mandate=_make_mandate(intent_id="INT-20260220-102"),
    )
    filtered = registry.list_instances(intent_id="INT-20260220-102")
    assert len(filtered) == 1
    assert filtered[0].mandate.intent_id == "INT-20260220-102"


def test_squad_registry_remove_instance_returns_true_false() -> None:
    registry = SquadRegistry()
    created = registry.create_instance(definition=_make_definition(), mandate=_make_mandate())
    assert registry.remove_instance(created.squad_id) is True
    assert registry.remove_instance(created.squad_id) is False


def test_get_squad_registry_returns_same_singleton_instance() -> None:
    with patch("phase3.squads.models._registry", None):
        first = get_squad_registry()
        second = get_squad_registry()
    assert first is second


def test_squad_registry_thread_safety_concurrent_create_instance_calls() -> None:
    registry = SquadRegistry()
    squad_ids: list[str] = []
    ids_lock = threading.Lock()

    def _create(index: int) -> None:
        instance = registry.create_instance(
            definition=_make_definition(),
            mandate=_make_mandate(intent_id=f"INT-20260220-{index + 100:03d}"),
        )
        with ids_lock:
            squad_ids.append(instance.squad_id)

    threads = [threading.Thread(target=_create, args=(index,)) for index in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(squad_ids) == 20
    assert len(set(squad_ids)) == 20
    assert len(registry.list_instances()) == 20


def test_squad_registry_update_instance_rejects_unknown_squad_id() -> None:
    registry = SquadRegistry()
    with pytest.raises(KeyError, match="Unknown squad_id"):
        registry.update_instance("SQD-20260220-999", metadata={"x": 1})
