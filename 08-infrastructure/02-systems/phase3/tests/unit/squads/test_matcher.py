from __future__ import annotations

import threading
import time
from dataclasses import FrozenInstanceError
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from event_bus.core.constants import GateLevel
from event_bus.squads.matcher import (
    AgentLoad,
    CandidateRanking,
    MatchResult,
    SquadMatcher,
    get_squad_matcher,
)
from event_bus.squads.models import CapabilityRequirement, GateRequirement, SquadDefinition


class FakeCCIEngine:
    def __init__(self, scores: dict[str, float]) -> None:
        self._scores = scores

    def evaluate_agent(self, agent_id: str, definition: SquadDefinition) -> object:
        score = self._scores.get(agent_id, 0.0)
        return SimpleNamespace(
            overall_score=score, summary=f"CCI {definition.squad_type} {score:.3f}"
        )


class FakeRegistry:
    def __init__(self, instances: list[object] | None = None) -> None:
        self._instances = instances or []

    def list_instances(self) -> list[object]:
        return list(self._instances)


def _make_instance(agent_ids: tuple[str, ...], metadata: dict[str, object]) -> object:
    members = tuple(SimpleNamespace(agent_id=agent_id) for agent_id in agent_ids)
    return SimpleNamespace(members=members, metadata=metadata)


def _make_definition(
    min_size: int = 2,
    gate_requirements: tuple[GateRequirement, ...] | None = None,
) -> SquadDefinition:
    requirements = gate_requirements or (
        GateRequirement(gate_level=GateLevel.G0, required_before="active", blocking=True),
    )
    return SquadDefinition(
        squad_type="implementation",
        min_size=min_size,
        max_size=5,
        capability_requirements=(
            CapabilityRequirement(
                capability_id="CAP-20260220-001",
                name="python",
                required=True,
                min_proficiency=0.7,
            ),
        ),
        gate_requirements=requirements,
        max_concurrent=3,
    )


def _make_load(agent_id: str, active_squad_count: int = 0) -> AgentLoad:
    return AgentLoad(
        agent_id=agent_id,
        active_squad_count=active_squad_count,
        pending_task_count=0,
        last_updated=time.time(),
    )


def test_agent_load_creation_and_frozen() -> None:
    load = _make_load("worker-001", active_squad_count=1)
    assert load.active_squad_count == 1
    with pytest.raises(FrozenInstanceError):
        load.agent_id = "worker-002"  # type: ignore[misc]


def test_agent_load_with_negative_count_raises() -> None:
    with pytest.raises(ValueError, match="active_squad_count"):
        _make_load("worker-001", active_squad_count=-1)


def test_candidate_ranking_creation_and_frozen() -> None:
    ranking = CandidateRanking(
        agent_id="worker-001",
        cci_score=0.9,
        load_score=1.0,
        gate_fitness=1.0,
        overall_score=0.95,
        meets_requirements=True,
        reason="ok",
    )
    assert ranking.meets_requirements is True
    with pytest.raises(FrozenInstanceError):
        ranking.cci_score = 0.1  # type: ignore[misc]


def test_candidate_ranking_with_invalid_score_raises() -> None:
    with pytest.raises(ValueError, match="cci_score"):
        CandidateRanking(
            agent_id="worker-001",
            cci_score=1.1,
            load_score=1.0,
            gate_fitness=1.0,
            overall_score=1.0,
            meets_requirements=True,
            reason="bad",
        )


def test_match_result_creation_and_frozen() -> None:
    result = MatchResult(
        squad_definition=_make_definition(min_size=1),
        candidates=(),
        selected_agents=("worker-001",),
        success=True,
        failure_reason=None,
        matched_at=time.time(),
        summary="Match SUCCESS",
    )
    assert result.success is True
    with pytest.raises(FrozenInstanceError):
        result.summary = "changed"  # type: ignore[misc]


def test_find_candidates_with_perfect_candidates_success_true() -> None:
    definition = _make_definition(min_size=2)
    registry = FakeRegistry(
        instances=[
            _make_instance(
                ("worker-001", "worker-002", "worker-003"),
                {
                    "gate_passed_levels_by_agent": {
                        "worker-001": ["G0"],
                        "worker-002": ["G0"],
                        "worker-003": ["G0"],
                    }
                },
            )
        ]
    )
    matcher_instance = SquadMatcher(
        cci_engine=FakeCCIEngine({"worker-001": 0.95, "worker-002": 0.9, "worker-003": 0.8}),
        registry=registry,
    )

    result = matcher_instance.find_candidates(
        definition,
        [_make_load("worker-001"), _make_load("worker-002"), _make_load("worker-003")],
    )
    assert result.success is True
    assert result.selected_agents == ("worker-001", "worker-002")


def test_find_candidates_with_partial_candidates_meet_min_success_true() -> None:
    definition = _make_definition(min_size=1)
    registry = FakeRegistry(
        instances=[
            _make_instance(
                ("worker-001", "worker-002"),
                {"gate_passed_levels_by_agent": {"worker-001": ["G0"], "worker-002": []}},
            )
        ]
    )
    matcher_instance = SquadMatcher(
        cci_engine=FakeCCIEngine({"worker-001": 0.85, "worker-002": 0.4}),
        registry=registry,
    )

    result = matcher_instance.find_candidates(
        definition,
        [_make_load("worker-001"), _make_load("worker-002")],
    )
    assert result.success is True
    assert result.selected_agents == ("worker-001",)


def test_find_candidates_with_insufficient_candidates_success_false() -> None:
    definition = _make_definition(min_size=2)
    registry = FakeRegistry(
        instances=[
            _make_instance(("worker-001",), {"gate_passed_levels_by_agent": {"worker-001": ["G0"]}})
        ]
    )
    matcher_instance = SquadMatcher(
        cci_engine=FakeCCIEngine({"worker-001": 0.9}),
        registry=registry,
    )

    result = matcher_instance.find_candidates(definition, [_make_load("worker-001")])
    assert result.success is False
    assert result.failure_reason is not None


def test_find_candidates_with_no_cci_match_success_false() -> None:
    definition = _make_definition(min_size=1)
    registry = FakeRegistry(
        instances=[
            _make_instance(("worker-001",), {"gate_passed_levels_by_agent": {"worker-001": ["G0"]}})
        ]
    )
    matcher_instance = SquadMatcher(
        cci_engine=FakeCCIEngine({"worker-001": 0.2}), registry=registry
    )

    result = matcher_instance.find_candidates(definition, [_make_load("worker-001")])
    assert result.success is False
    assert "CCI" in result.candidates[0].reason


def test_find_candidates_with_no_load_capacity_success_false() -> None:
    definition = _make_definition(min_size=1)
    registry = FakeRegistry(
        instances=[
            _make_instance(("worker-001",), {"gate_passed_levels_by_agent": {"worker-001": ["G0"]}})
        ]
    )
    matcher_instance = SquadMatcher(
        cci_engine=FakeCCIEngine({"worker-001": 1.0}), registry=registry
    )

    result = matcher_instance.find_candidates(
        definition, [_make_load("worker-001", active_squad_count=3)]
    )
    assert result.success is False
    assert "No load capacity" in result.candidates[0].reason


def test_compute_load_score_zero_load_is_one() -> None:
    matcher_instance = SquadMatcher(cci_engine=FakeCCIEngine({}), registry=FakeRegistry())
    assert (
        matcher_instance._compute_load_score(_make_load("worker-001", active_squad_count=0)) == 1.0
    )


def test_compute_load_score_max_load_is_zero() -> None:
    matcher_instance = SquadMatcher(cci_engine=FakeCCIEngine({}), registry=FakeRegistry())
    assert (
        matcher_instance._compute_load_score(_make_load("worker-001", active_squad_count=2)) == 0.0
    )


def test_compute_gate_fitness_all_gates_passed_is_one() -> None:
    definition = _make_definition(
        min_size=1,
        gate_requirements=(
            GateRequirement(gate_level=GateLevel.G0, required_before="active", blocking=True),
            GateRequirement(gate_level=GateLevel.G1, required_before="active", blocking=True),
        ),
    )
    registry = FakeRegistry(
        instances=[
            _make_instance(
                ("worker-001",),
                {"gate_passed_levels_by_agent": {"worker-001": ["G0", "G1"]}},
            )
        ]
    )
    matcher_instance = SquadMatcher(cci_engine=FakeCCIEngine({}), registry=registry)
    assert matcher_instance._compute_gate_fitness("worker-001", definition) == 1.0


def test_compute_gate_fitness_no_gates_is_zero() -> None:
    definition = _make_definition(min_size=1, gate_requirements=())
    matcher_instance = SquadMatcher(cci_engine=FakeCCIEngine({}), registry=FakeRegistry())
    assert matcher_instance._compute_gate_fitness("worker-001", definition) == 0.0


def test_select_members_selects_top_by_score() -> None:
    matcher_instance = SquadMatcher(cci_engine=FakeCCIEngine({}), registry=FakeRegistry())
    rankings = [
        CandidateRanking("a", 0.8, 1.0, 1.0, 0.9, True, "ok"),
        CandidateRanking("b", 0.7, 1.0, 1.0, 0.85, True, "ok"),
        CandidateRanking("c", 0.6, 1.0, 1.0, 0.8, True, "ok"),
    ]
    assert matcher_instance._select_members(rankings, min_size=2) == ("a", "b")


def test_select_members_respects_min_size() -> None:
    matcher_instance = SquadMatcher(cci_engine=FakeCCIEngine({}), registry=FakeRegistry())
    rankings = [CandidateRanking("a", 0.8, 1.0, 1.0, 0.9, True, "ok")]
    assert matcher_instance._select_members(rankings, min_size=2) == ()


def test_summary_is_human_readable() -> None:
    matcher_instance = SquadMatcher(cci_engine=FakeCCIEngine({}), registry=FakeRegistry())
    summary = matcher_instance._build_summary(
        False, total_candidates=3, selected=1, reason="insufficient"
    )
    assert "Match" in summary
    assert "Reason" in summary


def test_singleton_get_squad_matcher_returns_same_instance() -> None:
    with patch("phase3.squads.matcher._matcher", None):
        first = get_squad_matcher()
        second = get_squad_matcher()
    assert first is second


def test_thread_safety_concurrent_find_candidates_calls() -> None:
    definition = _make_definition(min_size=1)
    registry = FakeRegistry(
        instances=[
            _make_instance(
                tuple(f"worker-{index:03d}" for index in range(30)),
                {
                    "gate_passed_levels_by_agent": {
                        f"worker-{index:03d}": ["G0"] for index in range(30)
                    }
                },
            )
        ]
    )
    scores = {f"worker-{index:03d}": 0.8 for index in range(30)}
    matcher_instance = SquadMatcher(cci_engine=FakeCCIEngine(scores), registry=registry)

    errors: list[Exception] = []

    def _worker(index: int) -> None:
        try:
            result = matcher_instance.find_candidates(
                definition, [_make_load(f"worker-{index:03d}")]
            )
            assert result.success is True
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=_worker, args=(index,)) for index in range(30)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert errors == []


def test_find_candidates_empty_available_agents_success_false() -> None:
    matcher_instance = SquadMatcher(cci_engine=FakeCCIEngine({}), registry=FakeRegistry())
    result = matcher_instance.find_candidates(_make_definition(min_size=1), [])
    assert result.success is False
    assert result.failure_reason is not None


def test_gate_fitness_partial_pass_returns_fraction() -> None:
    definition = _make_definition(
        min_size=1,
        gate_requirements=(
            GateRequirement(gate_level=GateLevel.G0, required_before="active", blocking=True),
            GateRequirement(gate_level=GateLevel.G1, required_before="active", blocking=True),
        ),
    )
    registry = FakeRegistry(
        instances=[
            _make_instance(
                ("worker-001",),
                {"gate_results_by_agent": {"worker-001": {"G0": True, "G1": False}}},
            )
        ]
    )
    matcher_instance = SquadMatcher(cci_engine=FakeCCIEngine({}), registry=registry)
    assert matcher_instance._compute_gate_fitness("worker-001", definition) == pytest.approx(0.5)


def test_find_candidates_sorts_by_overall_score_descending() -> None:
    definition = _make_definition(min_size=1)
    registry = FakeRegistry(
        instances=[
            _make_instance(
                ("worker-a", "worker-b", "worker-c"),
                {
                    "gate_passed_levels_by_agent": {
                        "worker-a": ["G0"],
                        "worker-b": ["G0"],
                        "worker-c": ["G0"],
                    }
                },
            )
        ]
    )
    matcher_instance = SquadMatcher(
        cci_engine=FakeCCIEngine({"worker-a": 0.95, "worker-b": 0.7, "worker-c": 0.6}),
        registry=registry,
    )
    result = matcher_instance.find_candidates(
        definition,
        [_make_load("worker-a"), _make_load("worker-b"), _make_load("worker-c")],
    )
    assert tuple(item.agent_id for item in result.candidates) == (
        "worker-a",
        "worker-b",
        "worker-c",
    )


def test_find_candidates_uses_cached_cci_path_without_evaluate_agent() -> None:
    class CachedOnlyCCI:
        def get_cached_result(self, agent_id: str) -> object:
            return SimpleNamespace(overall_score=0.9, summary=f"cached {agent_id}")

    definition = _make_definition(min_size=1)
    registry = FakeRegistry(
        instances=[
            _make_instance(("worker-001",), {"gate_passed_levels_by_agent": {"worker-001": ["G0"]}})
        ]
    )
    matcher_instance = SquadMatcher(cci_engine=CachedOnlyCCI(), registry=registry)
    result = matcher_instance.find_candidates(definition, [_make_load("worker-001")])
    assert result.success is True
