from __future__ import annotations

import time
from dataclasses import FrozenInstanceError
from unittest.mock import MagicMock, patch

import pytest
from event_bus.core.constants import GateLevel
from event_bus.squads.coordination import (
    HandoffRecord,
    HandoffRequest,
    SquadCoordinationManager,
    get_squad_coordination_manager,
)
from event_bus.squads.models import (
    CapabilityRequirement,
    GateRequirement,
    SquadDefinition,
    SquadMandate,
    SquadMember,
    SquadRegistry,
)


def _make_definition(max_size: int = 3) -> SquadDefinition:
    return SquadDefinition(
        squad_type="implementation",
        min_size=1,
        max_size=max_size,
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
        objective="Coordinate cross-squad handoff",
        success_criteria=("handoff completed",),
        constraints=("intent continuity",),
        max_duration_hours=8,
    )


def _make_member(agent_id: str) -> SquadMember:
    return SquadMember(
        agent_id=agent_id,
        role="worker",
        capabilities=frozenset({"CAP-20260220-001"}),
        joined_at=time.time(),
    )


def _seed_active_squad(
    registry: SquadRegistry,
    *,
    squad_id: str,
    intent_id: str,
    agent_ids: tuple[str, ...],
    max_size: int = 3,
) -> None:
    created = registry.create_instance(
        definition=_make_definition(max_size=max_size),
        mandate=_make_mandate(intent_id=intent_id),
        squad_id=squad_id,
    )
    members = tuple(_make_member(agent_id) for agent_id in agent_ids)
    registry.update_instance(
        squad_id,
        state_machine=created.state_machine.transition("active"),
        members=members,
    )


def _request(
    intent_id: str = "INT-20260220-001",
    source_squad_id: str = "SQD-20260220-001",
    target_squad_id: str = "SQD-20260220-002",
    agent_id: str = "worker-001",
) -> HandoffRequest:
    return HandoffRequest(
        intent_id=intent_id,
        source_squad_id=source_squad_id,
        target_squad_id=target_squad_id,
        agent_id=agent_id,
        requested_by="lead-001",
        reason="priority shift",
    )


def test_handoff_request_creation_and_frozen() -> None:
    request = _request()
    assert request.intent_id == "INT-20260220-001"
    with pytest.raises(FrozenInstanceError):
        request.agent_id = "worker-002"  # type: ignore[misc]


def test_handoff_record_creation_and_frozen() -> None:
    record = HandoffRecord(
        intent_id="INT-20260220-001",
        source_squad_id="SQD-20260220-001",
        target_squad_id="SQD-20260220-002",
        agent_id="worker-001",
        handed_off_by="lead-001",
        reason="priority shift",
        handed_off_at=time.time(),
        continuity_preserved=True,
    )
    assert record.continuity_preserved is True
    with pytest.raises(FrozenInstanceError):
        record.reason = "changed"  # type: ignore[misc]


def test_handoff_moves_member_and_publishes_squad_channel_event() -> None:
    registry = SquadRegistry()
    router = MagicMock()
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-001",
        intent_id="INT-20260220-001",
        agent_ids=("worker-001", "worker-002"),
    )
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-002",
        intent_id="INT-20260220-001",
        agent_ids=("worker-003",),
    )

    manager = SquadCoordinationManager(registry=registry, router=router)
    record = manager.handoff(_request())

    source = registry.get_instance("SQD-20260220-001")
    target = registry.get_instance("SQD-20260220-002")
    assert source is not None
    assert target is not None
    assert tuple(member.agent_id for member in source.members) == ("worker-002",)
    assert tuple(member.agent_id for member in target.members) == ("worker-003", "worker-001")
    assert record.continuity_preserved is True

    assert router.route.call_count == 1
    envelope = router.route.call_args[0][0]
    assert envelope.intent_id == "INT-20260220-001"
    assert envelope.payload["channel"].startswith("squad.")
    assert envelope.payload["event"] == "SQUAD_HANDOFF"


def test_handoff_enforces_intent_continuity() -> None:
    registry = SquadRegistry()
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-001",
        intent_id="INT-20260220-001",
        agent_ids=("worker-001",),
    )
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-002",
        intent_id="INT-20260220-002",
        agent_ids=("worker-003",),
    )
    manager = SquadCoordinationManager(registry=registry, router=MagicMock())

    with pytest.raises(ValueError, match="Intent continuity violation"):
        manager.handoff(_request(intent_id="INT-20260220-001"))


def test_handoff_rejects_when_agent_not_in_source() -> None:
    registry = SquadRegistry()
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-001",
        intent_id="INT-20260220-001",
        agent_ids=("worker-009",),
    )
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-002",
        intent_id="INT-20260220-001",
        agent_ids=("worker-003",),
    )
    manager = SquadCoordinationManager(registry=registry, router=MagicMock())

    with pytest.raises(ValueError, match="is not in source squad"):
        manager.handoff(_request(agent_id="worker-001"))


def test_handoff_rejects_when_target_is_full() -> None:
    registry = SquadRegistry()
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-001",
        intent_id="INT-20260220-001",
        agent_ids=("worker-001",),
        max_size=3,
    )
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-002",
        intent_id="INT-20260220-001",
        agent_ids=("worker-010",),
        max_size=1,
    )
    manager = SquadCoordinationManager(registry=registry, router=MagicMock())

    with pytest.raises(ValueError, match="max_size"):
        manager.handoff(_request())


def test_handoff_rejects_when_target_not_active() -> None:
    registry = SquadRegistry()
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-001",
        intent_id="INT-20260220-001",
        agent_ids=("worker-001",),
    )
    registry.create_instance(
        definition=_make_definition(),
        mandate=_make_mandate(intent_id="INT-20260220-001"),
        squad_id="SQD-20260220-002",
    )
    manager = SquadCoordinationManager(registry=registry, router=MagicMock())

    with pytest.raises(ValueError, match="requires active target squad state"):
        manager.handoff(_request())


def test_handoff_publish_is_fail_safe_when_router_raises() -> None:
    registry = SquadRegistry()
    router = MagicMock()
    router.route.side_effect = RuntimeError("boom")
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-001",
        intent_id="INT-20260220-001",
        agent_ids=("worker-001",),
    )
    _seed_active_squad(
        registry,
        squad_id="SQD-20260220-002",
        intent_id="INT-20260220-001",
        agent_ids=("worker-003",),
    )
    manager = SquadCoordinationManager(registry=registry, router=router)

    record = manager.handoff(_request())
    assert record.agent_id == "worker-001"


def test_singleton_get_squad_coordination_manager_returns_same_instance() -> None:
    with patch("phase3.squads.coordination._coordination_manager", None):
        first = get_squad_coordination_manager()
        second = get_squad_coordination_manager()
    assert first is second
