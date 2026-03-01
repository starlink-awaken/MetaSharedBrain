from __future__ import annotations

import threading
import time
from dataclasses import FrozenInstanceError
from types import MappingProxyType
from unittest.mock import MagicMock, patch

import pytest
from event_bus.squads.cci_engine import (
    AgentCapabilities,
    CCIEngine,
    CCIResult,
    CCIScore,
    get_cci_engine,
)
from event_bus.squads.models import CapabilityRequirement, SquadDefinition


def _make_agent_capabilities(
    agent_id: str = "worker-001",
    capabilities: frozenset[str] | None = None,
    proficiency: dict[str, float] | None = None,
) -> AgentCapabilities:
    resolved_capabilities = capabilities or frozenset({"CAP-20260220-001", "CAP-20260220-002"})
    resolved_proficiency = proficiency or {"CAP-20260220-001": 0.9, "CAP-20260220-002": 0.8}
    return AgentCapabilities(
        agent_id=agent_id,
        capabilities=resolved_capabilities,
        proficiency=resolved_proficiency,
        last_updated=time.time(),
    )


def _make_req(
    capability_id: str,
    required: bool,
    min_proficiency: float,
    name: str = "capability",
) -> CapabilityRequirement:
    return CapabilityRequirement(
        capability_id=capability_id,
        name=name,
        required=required,
        min_proficiency=min_proficiency,
    )


def _make_squad_definition(
    squad_type: str = "implementation",
    capability_requirements: tuple[CapabilityRequirement, ...] | None = None,
) -> SquadDefinition:
    requirements = capability_requirements or (
        _make_req("CAP-20260220-001", True, 0.8, "python"),
        _make_req("CAP-20260220-002", False, 0.7, "testing"),
    )
    return SquadDefinition(
        squad_type=squad_type,
        min_size=1,
        max_size=5,
        capability_requirements=requirements,
        gate_requirements=(),
        max_concurrent=3,
    )


def test_agent_capabilities_creation_and_frozen() -> None:
    agent = _make_agent_capabilities()
    assert agent.agent_id == "worker-001"
    assert isinstance(agent.proficiency, MappingProxyType)
    with pytest.raises(FrozenInstanceError):
        agent.agent_id = "worker-002"  # type: ignore[misc]


def test_agent_capabilities_with_invalid_proficiency_gt_one_raises() -> None:
    with pytest.raises(ValueError, match="proficiency"):
        _make_agent_capabilities(proficiency={"CAP-20260220-001": 1.1})


def test_agent_capabilities_with_proficiency_key_not_in_capabilities_raises() -> None:
    with pytest.raises(ValueError, match="proficiency"):
        _make_agent_capabilities(
            capabilities=frozenset({"CAP-20260220-001"}),
            proficiency={"CAP-20260220-002": 0.8},
        )


def test_cci_score_creation_and_frozen() -> None:
    score = CCIScore(
        capability_id="CAP-20260220-001",
        required=True,
        required_proficiency=0.8,
        actual_proficiency=0.9,
        score=1.0,
        gap=-0.1,
    )
    assert score.score == 1.0
    with pytest.raises(FrozenInstanceError):
        score.score = 0.5  # type: ignore[misc]


def test_cci_result_creation_and_frozen() -> None:
    result = CCIResult(
        agent_id="worker-001",
        squad_type="implementation",
        overall_score=0.8,
        passed_threshold=True,
        capability_scores=(),
        missing_required=frozenset(),
        evaluated_at=time.time(),
        summary="CCI PASS: 0.800 (threshold 0.6)",
    )
    assert result.passed_threshold is True
    with pytest.raises(FrozenInstanceError):
        result.summary = "x"  # type: ignore[misc]


def test_evaluate_with_perfect_match_returns_full_score_and_pass() -> None:
    engine = CCIEngine(router=MagicMock())
    agent = _make_agent_capabilities(proficiency={"CAP-20260220-001": 0.9, "CAP-20260220-002": 0.9})
    definition = _make_squad_definition()
    result = engine.evaluate(agent, definition)
    assert result.overall_score == pytest.approx(1.0)
    assert result.passed_threshold is True


def test_evaluate_with_partial_match_above_threshold_passes() -> None:
    engine = CCIEngine(router=MagicMock())
    agent = _make_agent_capabilities(proficiency={"CAP-20260220-001": 0.6, "CAP-20260220-002": 0.7})
    definition = _make_squad_definition()
    result = engine.evaluate(agent, definition)
    assert result.overall_score > 0.6
    assert result.passed_threshold is True


def test_evaluate_with_partial_match_below_threshold_fails() -> None:
    engine = CCIEngine(router=MagicMock())
    agent = _make_agent_capabilities(proficiency={"CAP-20260220-001": 0.3, "CAP-20260220-002": 0.7})
    definition = _make_squad_definition()
    result = engine.evaluate(agent, definition)
    assert result.overall_score < 0.6
    assert result.passed_threshold is False


def test_evaluate_with_missing_required_capability_marks_missing_and_reduces_score() -> None:
    engine = CCIEngine(router=MagicMock())
    agent = _make_agent_capabilities(
        capabilities=frozenset({"CAP-20260220-002"}),
        proficiency={"CAP-20260220-002": 0.9},
    )
    definition = _make_squad_definition()
    result = engine.evaluate(agent, definition)
    assert "CAP-20260220-001" in result.missing_required
    assert result.overall_score < 0.6


def test_evaluate_with_missing_optional_capability_can_still_pass() -> None:
    engine = CCIEngine(router=MagicMock())
    agent = _make_agent_capabilities(
        capabilities=frozenset({"CAP-20260220-001"}),
        proficiency={"CAP-20260220-001": 1.0},
    )
    definition = _make_squad_definition()
    result = engine.evaluate(agent, definition)
    assert result.missing_required == frozenset()
    assert result.overall_score >= 0.6
    assert result.passed_threshold is True


def test_evaluate_with_no_matching_capabilities_returns_zero_score() -> None:
    engine = CCIEngine(router=MagicMock())
    agent = _make_agent_capabilities(
        capabilities=frozenset({"CAP-20260220-099"}),
        proficiency={"CAP-20260220-099": 0.8},
    )
    definition = _make_squad_definition()
    result = engine.evaluate(agent, definition)
    assert result.overall_score == 0.0


def test_compute_capability_score_actual_ge_required_gives_one() -> None:
    engine = CCIEngine(router=MagicMock())
    req = _make_req("CAP-20260220-001", True, 0.8)
    agent = _make_agent_capabilities(proficiency={"CAP-20260220-001": 0.9, "CAP-20260220-002": 0.7})
    score = engine._compute_capability_score(req, agent)
    assert score.score == 1.0


def test_compute_capability_score_actual_lt_required_scales_ratio() -> None:
    engine = CCIEngine(router=MagicMock())
    req = _make_req("CAP-20260220-001", True, 0.8)
    agent = _make_agent_capabilities(proficiency={"CAP-20260220-001": 0.4, "CAP-20260220-002": 0.7})
    score = engine._compute_capability_score(req, agent)
    assert score.score == pytest.approx(0.5)


def test_compute_capability_score_missing_capability_returns_zero() -> None:
    engine = CCIEngine(router=MagicMock())
    req = _make_req("CAP-20260220-001", True, 0.8)
    agent = _make_agent_capabilities(
        capabilities=frozenset({"CAP-20260220-002"}),
        proficiency={"CAP-20260220-002": 0.9},
    )
    score = engine._compute_capability_score(req, agent)
    assert score.score == 0.0
    assert score.actual_proficiency == 0.0


def test_get_cached_result_returns_cached_result() -> None:
    engine = CCIEngine(router=MagicMock())
    agent = _make_agent_capabilities()
    result = engine.evaluate(agent, _make_squad_definition())
    cached = engine.get_cached_result(agent.agent_id)
    assert cached is result


def test_get_cached_result_for_unknown_agent_returns_none() -> None:
    engine = CCIEngine(router=MagicMock())
    assert engine.get_cached_result("worker-unknown") is None


def test_clear_cache_removes_specific_agent() -> None:
    engine = CCIEngine(router=MagicMock())
    first = _make_agent_capabilities(agent_id="worker-001")
    second = _make_agent_capabilities(agent_id="worker-002")
    definition = _make_squad_definition()
    engine.evaluate(first, definition)
    engine.evaluate(second, definition)
    engine.clear_cache("worker-001")
    assert engine.get_cached_result("worker-001") is None
    assert engine.get_cached_result("worker-002") is not None


def test_clear_cache_none_removes_all() -> None:
    engine = CCIEngine(router=MagicMock())
    definition = _make_squad_definition()
    engine.evaluate(_make_agent_capabilities(agent_id="worker-001"), definition)
    engine.evaluate(_make_agent_capabilities(agent_id="worker-002"), definition)
    engine.clear_cache()
    assert engine.get_cached_result("worker-001") is None
    assert engine.get_cached_result("worker-002") is None


def test_singleton_get_cci_engine_returns_same_instance() -> None:
    with patch("phase3.squads.cci_engine._engine", None):
        first = get_cci_engine()
        second = get_cci_engine()
    assert first is second


def test_thread_safety_concurrent_evaluate_calls() -> None:
    engine = CCIEngine(router=MagicMock())
    definition = _make_squad_definition()
    errors: list[Exception] = []

    def _worker(index: int) -> None:
        try:
            agent = _make_agent_capabilities(
                agent_id=f"worker-{index:03d}",
                proficiency={"CAP-20260220-001": 0.7, "CAP-20260220-002": 0.7},
            )
            engine.evaluate(agent, definition)
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=_worker, args=(index,)) for index in range(25)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert errors == []
    for index in range(25):
        assert engine.get_cached_result(f"worker-{index:03d}") is not None


def test_event_published_on_evaluate_calls_router_route_once() -> None:
    router = MagicMock()
    engine = CCIEngine(router=router)
    agent = _make_agent_capabilities()
    result = engine.evaluate(agent, _make_squad_definition())
    assert result.agent_id == "worker-001"
    assert router.route.call_count == 1
    envelope = router.route.call_args[0][0]
    assert envelope.payload["channel"] == "squad.cci"
    assert envelope.payload["event"] == "CCI_CHANGE"


def test_summary_is_human_readable() -> None:
    engine = CCIEngine(router=MagicMock())
    agent = _make_agent_capabilities(
        capabilities=frozenset({"CAP-20260220-002"}),
        proficiency={"CAP-20260220-002": 0.7},
    )
    result = engine.evaluate(agent, _make_squad_definition())
    assert "CCI" in result.summary
    assert "threshold" in result.summary
    assert "missing" in result.summary


def test_evaluate_with_no_requirements_defaults_to_full_score() -> None:
    engine = CCIEngine(router=MagicMock())
    definition = _make_squad_definition(capability_requirements=())
    result = engine.evaluate(_make_agent_capabilities(), definition)
    assert result.overall_score == 1.0
    assert result.passed_threshold is True


def test_publish_change_fail_safe_when_router_raises() -> None:
    router = MagicMock()
    router.route.side_effect = RuntimeError("boom")
    engine = CCIEngine(router=router)
    result = engine.evaluate(_make_agent_capabilities(), _make_squad_definition())
    assert result.summary.startswith("CCI")
