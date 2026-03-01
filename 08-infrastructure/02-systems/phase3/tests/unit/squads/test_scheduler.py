from __future__ import annotations

import time
from dataclasses import FrozenInstanceError
from unittest.mock import patch

import pytest
from event_bus.core.constants import GateLevel
from event_bus.squads.models import (
    CapabilityRequirement,
    GateRequirement,
    SquadDefinition,
    SquadMandate,
    SquadMember,
    SquadRegistry,
)
from event_bus.squads.scheduler import (
    ScheduleDecision,
    ScheduleRequest,
    SquadScheduler,
    get_squad_scheduler,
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
        objective="Implement squad scheduler",
        success_criteria=("tests pass",),
        constraints=("no breaking change",),
        max_duration_hours=8,
    )


def _seed_active_squad(
    registry: SquadRegistry,
    squad_id: str,
    agent_ids: tuple[str, ...],
) -> None:
    suffix = squad_id.rsplit("-", 1)[-1]
    created = registry.create_instance(
        definition=_make_definition(),
        mandate=_make_mandate(intent_id=f"INT-20260220-{suffix}"),
        squad_id=squad_id,
    )
    members = tuple(
        SquadMember(
            agent_id=agent_id,
            role="worker",
            capabilities=frozenset({"CAP-20260220-001"}),
            joined_at=time.time(),
        )
        for agent_id in agent_ids
    )
    registry.update_instance(
        squad_id,
        state_machine=created.state_machine.transition("active"),
        members=members,
    )


def test_schedule_request_creation_and_frozen() -> None:
    request = ScheduleRequest(
        agent_id="worker-001",
        target_squad_id="SQD-20260220-001",
        requested_by="lead-001",
    )
    assert request.allow_preemption is False
    with pytest.raises(FrozenInstanceError):
        request.agent_id = "worker-002"  # type: ignore[misc]


def test_schedule_decision_creation_and_frozen() -> None:
    decision = ScheduleDecision(
        accepted=True,
        reason="ok",
        agent_id="worker-001",
        target_squad_id="SQD-20260220-001",
        active_squad_count=1,
        preempted_squad_id=None,
        decided_at=time.time(),
    )
    assert decision.accepted is True
    with pytest.raises(FrozenInstanceError):
        decision.reason = "changed"  # type: ignore[misc]


def test_evaluate_accepts_when_agent_has_capacity() -> None:
    registry = SquadRegistry()
    _seed_active_squad(registry, "SQD-20260220-001", ("worker-001",))
    scheduler = SquadScheduler(registry=registry)

    decision = scheduler.evaluate(
        ScheduleRequest(
            agent_id="worker-001",
            target_squad_id="SQD-20260220-002",
            requested_by="lead-001",
        )
    )

    assert decision.accepted is True
    assert decision.active_squad_count == 1
    assert decision.preempted_squad_id is None


def test_evaluate_denies_when_agent_reaches_limit_without_preemption() -> None:
    registry = SquadRegistry()
    _seed_active_squad(registry, "SQD-20260220-001", ("worker-001",))
    _seed_active_squad(registry, "SQD-20260220-002", ("worker-001",))
    scheduler = SquadScheduler(registry=registry)

    decision = scheduler.evaluate(
        ScheduleRequest(
            agent_id="worker-001",
            target_squad_id="SQD-20260220-003",
            requested_by="lead-002",
        )
    )

    assert decision.accepted is False
    assert "max 2 concurrent active squads" in decision.reason


def test_evaluate_denies_preemption_without_board_approval() -> None:
    registry = SquadRegistry()
    _seed_active_squad(registry, "SQD-20260220-001", ("worker-001",))
    _seed_active_squad(registry, "SQD-20260220-002", ("worker-001",))
    scheduler = SquadScheduler(registry=registry)

    decision = scheduler.evaluate(
        ScheduleRequest(
            agent_id="worker-001",
            target_squad_id="SQD-20260220-003",
            requested_by="lead-003",
            allow_preemption=True,
            board_approved=False,
        )
    )

    assert decision.accepted is False
    assert "requires board approval" in decision.reason


def test_evaluate_accepts_preemption_with_board_approval() -> None:
    registry = SquadRegistry()
    _seed_active_squad(registry, "SQD-20260220-001", ("worker-001",))
    _seed_active_squad(registry, "SQD-20260220-002", ("worker-001",))
    scheduler = SquadScheduler(registry=registry)

    decision = scheduler.evaluate(
        ScheduleRequest(
            agent_id="worker-001",
            target_squad_id="SQD-20260220-003",
            requested_by="board-001",
            allow_preemption=True,
            board_approved=True,
        )
    )

    assert decision.accepted is True
    assert decision.preempted_squad_id == "SQD-20260220-001"


def test_evaluate_target_already_active_is_idempotent_success() -> None:
    registry = SquadRegistry()
    _seed_active_squad(registry, "SQD-20260220-001", ("worker-001",))
    _seed_active_squad(registry, "SQD-20260220-002", ("worker-001",))
    scheduler = SquadScheduler(registry=registry)

    decision = scheduler.evaluate(
        ScheduleRequest(
            agent_id="worker-001",
            target_squad_id="SQD-20260220-002",
            requested_by="lead-004",
        )
    )

    assert decision.accepted is True
    assert decision.preempted_squad_id is None


def test_singleton_get_squad_scheduler_returns_same_instance() -> None:
    with patch("phase3.squads.scheduler._scheduler", None):
        first = get_squad_scheduler()
        second = get_squad_scheduler()
    assert first is second
