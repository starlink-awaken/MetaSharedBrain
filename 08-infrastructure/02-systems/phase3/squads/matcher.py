"""Squad candidate matcher.

Ranks agents by CCI score + load + gate fitness.
Hard-fail when no candidate meets requirements.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import cast

from event_bus.squads.cci_engine import CCIEngine, CCIResult, get_cci_engine
from event_bus.squads.models import SquadDefinition, SquadRegistry, get_squad_registry

__all__ = (
    "AgentLoad",
    "CandidateRanking",
    "MatchResult",
    "SquadMatcher",
    "get_squad_matcher",
)


def _normalize_agent_id(agent_id: str) -> str:
    if not isinstance(agent_id, str) or agent_id.strip() == "":
        raise ValueError("agent_id must be a non-empty string.")
    return agent_id


def _normalize_unit_float(value: float, field_name: str) -> float:
    numeric = float(value)
    if not 0.0 <= numeric <= 1.0:
        raise ValueError(f"{field_name} must be in [0.0, 1.0].")
    return numeric


@dataclass(frozen=True, slots=True)
class AgentLoad:
    agent_id: str
    active_squad_count: int
    pending_task_count: int
    last_updated: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "agent_id", _normalize_agent_id(self.agent_id))
        if int(self.active_squad_count) < 0:
            raise ValueError("active_squad_count must be >= 0.")
        if int(self.pending_task_count) < 0:
            raise ValueError("pending_task_count must be >= 0.")
        object.__setattr__(self, "active_squad_count", int(self.active_squad_count))
        object.__setattr__(self, "pending_task_count", int(self.pending_task_count))
        object.__setattr__(self, "last_updated", float(self.last_updated))


@dataclass(frozen=True, slots=True)
class CandidateRanking:
    agent_id: str
    cci_score: float
    load_score: float
    gate_fitness: float
    overall_score: float
    meets_requirements: bool
    reason: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "agent_id", _normalize_agent_id(self.agent_id))
        object.__setattr__(self, "cci_score", _normalize_unit_float(self.cci_score, "cci_score"))
        object.__setattr__(self, "load_score", _normalize_unit_float(self.load_score, "load_score"))
        object.__setattr__(
            self, "gate_fitness", _normalize_unit_float(self.gate_fitness, "gate_fitness")
        )
        object.__setattr__(
            self,
            "overall_score",
            _normalize_unit_float(self.overall_score, "overall_score"),
        )
        if not isinstance(self.reason, str) or self.reason.strip() == "":
            raise ValueError("reason must be a non-empty string.")


@dataclass(frozen=True, slots=True)
class MatchResult:
    squad_definition: SquadDefinition
    candidates: tuple[CandidateRanking, ...]
    selected_agents: tuple[str, ...]
    success: bool
    failure_reason: str | None
    matched_at: float
    summary: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "candidates", tuple(self.candidates))
        object.__setattr__(self, "selected_agents", tuple(self.selected_agents))
        object.__setattr__(self, "matched_at", float(self.matched_at))
        if self.failure_reason is not None and self.failure_reason.strip() == "":
            raise ValueError("failure_reason must be non-empty when provided.")
        if not isinstance(self.summary, str) or self.summary.strip() == "":
            raise ValueError("summary must be a non-empty string.")


class SquadMatcher:
    """Matches available agents to squad requirements.

    Thread-safe. Hard-fail when no candidate meets requirements.
    """

    CCI_THRESHOLD = 0.6
    GATE_THRESHOLD = 0.5

    def __init__(
        self,
        cci_engine: CCIEngine | None = None,
        registry: SquadRegistry | None = None,
    ) -> None:
        self._cci = cci_engine or get_cci_engine()
        self._registry = registry or get_squad_registry()
        self._lock = threading.Lock()

    def find_candidates(
        self,
        definition: SquadDefinition,
        available_agents: Sequence[AgentLoad],
    ) -> MatchResult:
        with self._lock:
            now = time.time()
            if not available_agents:
                reason = "No available agents to evaluate."
                return MatchResult(
                    squad_definition=definition,
                    candidates=(),
                    selected_agents=(),
                    success=False,
                    failure_reason=reason,
                    matched_at=now,
                    summary=self._build_summary(
                        success=False,
                        total_candidates=0,
                        selected=0,
                        reason=reason,
                    ),
                )

            rankings: list[CandidateRanking] = []
            for load in available_agents:
                cci_score, cci_reason = self._compute_cci_score(load.agent_id, definition)
                load_score = self._compute_load_score(load)
                gate_fitness = self._compute_gate_fitness(load.agent_id, definition)
                overall_score = (0.5 * cci_score) + (0.25 * load_score) + (0.25 * gate_fitness)
                meets_requirements = (
                    cci_score >= self.CCI_THRESHOLD
                    and load_score > 0.0
                    and gate_fitness >= self.GATE_THRESHOLD
                )

                failure_chunks: list[str] = []
                if cci_score < self.CCI_THRESHOLD:
                    failure_chunks.append(f"CCI {cci_score:.3f} < {self.CCI_THRESHOLD:.1f}")
                if load_score <= 0.0:
                    failure_chunks.append("No load capacity")
                if gate_fitness < self.GATE_THRESHOLD:
                    failure_chunks.append(f"gate {gate_fitness:.3f} < {self.GATE_THRESHOLD:.1f}")

                if meets_requirements:
                    reason = "Eligible for squad selection."
                elif cci_reason:
                    reason = f"{'; '.join(failure_chunks)}; {cci_reason}"
                else:
                    reason = "; ".join(failure_chunks)

                rankings.append(
                    CandidateRanking(
                        agent_id=load.agent_id,
                        cci_score=cci_score,
                        load_score=load_score,
                        gate_fitness=gate_fitness,
                        overall_score=overall_score,
                        meets_requirements=meets_requirements,
                        reason=reason,
                    )
                )

            rankings.sort(
                key=lambda item: (
                    item.overall_score,
                    item.cci_score,
                    item.load_score,
                    item.gate_fitness,
                    item.agent_id,
                ),
                reverse=True,
            )

            selected_agents = self._select_members(rankings, min_size=definition.min_size)
            success = len(selected_agents) >= definition.min_size
            failure_reason: str | None = None
            if not success:
                failure_reason = (
                    "Insufficient qualified candidates: "
                    f"required={definition.min_size}, selected={len(selected_agents)}."
                )

            return MatchResult(
                squad_definition=definition,
                candidates=tuple(rankings),
                selected_agents=selected_agents,
                success=success,
                failure_reason=failure_reason,
                matched_at=now,
                summary=self._build_summary(
                    success=success,
                    total_candidates=len(rankings),
                    selected=len(selected_agents),
                    reason=failure_reason,
                ),
            )

    def _compute_cci_score(self, agent_id: str, definition: SquadDefinition) -> tuple[float, str]:
        evaluate_agent = getattr(self._cci, "evaluate_agent", None)
        if callable(evaluate_agent):
            raw = evaluate_agent(agent_id, definition)
            return self._normalize_cci_result(raw)

        cached_getter = getattr(self._cci, "get_cached_result", None)
        if callable(cached_getter):
            raw_cached = cached_getter(agent_id)
            if raw_cached is None:
                return 0.0, "No CCI evaluation available."
            score, reason = self._normalize_cci_result(raw_cached)
            if isinstance(raw_cached, CCIResult) and raw_cached.squad_type != definition.squad_type:
                return 0.0, "CCI cache exists but squad_type mismatched."
            return score, reason

        return 0.0, "CCI engine does not support agent-level evaluation."

    def _normalize_cci_result(self, raw: object) -> tuple[float, str]:
        if isinstance(raw, CCIResult):
            return _normalize_unit_float(raw.overall_score, "overall_score"), raw.summary
        if isinstance(raw, (float, int)):
            score = _normalize_unit_float(float(raw), "overall_score")
            return score, ""

        overall_score = getattr(raw, "overall_score", None)
        summary = getattr(raw, "summary", "")
        if overall_score is None:
            raise ValueError("CCI evaluation must provide overall_score.")

        return _normalize_unit_float(float(overall_score), "overall_score"), str(summary)

    def _compute_load_score(self, load: AgentLoad) -> float:
        return 1.0 - min(1.0, float(load.active_squad_count) / 2.0)

    def _compute_gate_fitness(
        self,
        agent_id: str,
        definition: SquadDefinition | None = None,
    ) -> float:
        if definition is None or not definition.gate_requirements:
            return 1.0


        required_levels = {item.gate_level.value for item in definition.gate_requirements}
        if not required_levels:
            return 0.0

        passed_levels: set[str] = set()
        instances = self._registry.list_instances()
        for instance in instances:
            member_ids = {member.agent_id for member in instance.members}
            if agent_id not in member_ids:
                continue
            passed_levels.update(self._extract_passed_gate_levels(instance.metadata, agent_id))

        passed_count = len(required_levels.intersection(passed_levels))
        return passed_count / float(len(required_levels))

    def _extract_passed_gate_levels(
        self, metadata: Mapping[str, object], agent_id: str
    ) -> set[str]:
        if not isinstance(metadata, Mapping):
            return set()

        levels: set[str] = set()

        generic = metadata.get("gate_passed_levels")
        levels.update(self._to_level_set(generic))

        by_agent = metadata.get("gate_passed_levels_by_agent")
        if isinstance(by_agent, Mapping):
            levels.update(self._to_level_set(by_agent.get(agent_id)))

        result_map = metadata.get("gate_results_by_agent")
        if isinstance(result_map, Mapping):
            result_payload = result_map.get(agent_id)
            if isinstance(result_payload, Mapping):
                for level_name, passed in result_payload.items():
                    if bool(passed):
                        levels.add(str(level_name))

        return levels

    def _to_level_set(self, raw: object) -> set[str]:
        if raw is None:
            return set()
        if isinstance(raw, str):
            return {raw}
        if isinstance(raw, Sequence):
            return {str(item) for item in raw if str(item).strip() != ""}
        return set()

    def _select_members(
        self,
        rankings: list[CandidateRanking],
        min_size: int,
    ) -> tuple[str, ...]:
        qualified = [item for item in rankings if item.meets_requirements]
        if len(qualified) < min_size:
            return ()
        return tuple(item.agent_id for item in qualified[:min_size])

    def _build_summary(
        self,
        success: bool,
        total_candidates: int,
        selected: int,
        reason: str | None,
    ) -> str:
        status = "SUCCESS" if success else "FAIL"
        summary = (
            f"Match {status}: selected {selected}/{total_candidates} "
            "candidates against squad requirements."
        )
        if reason:
            return f"{summary} Reason: {reason}"
        return summary


_matcher: SquadMatcher | None = None
_matcher_lock = threading.Lock()


def get_squad_matcher() -> SquadMatcher:
    """Thread-safe singleton access."""
    global _matcher

    if _matcher is not None:
        return _matcher

    with _matcher_lock:
        if _matcher is None:
            _matcher = SquadMatcher()
    return cast(SquadMatcher, _matcher)
