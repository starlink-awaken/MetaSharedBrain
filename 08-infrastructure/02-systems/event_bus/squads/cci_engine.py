"""CCI (Capability-Compatibility Index) scoring engine.

CCI measures how well an agent's capabilities match squad requirements.
Score range: 0.0-1.0. Threshold >= 0.6 required for assignment.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import cast

from event_bus.bus.models import create_envelope
from event_bus.bus.router import MessageRouter, _router
from event_bus.core.constants import MessageType
from event_bus.squads.models import CapabilityRequirement, SquadDefinition

__all__ = (
    "AgentCapabilities",
    "CCIScore",
    "CCIResult",
    "CCIEngine",
    "get_cci_engine",
)


def _normalize_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


def _normalize_unit_float(value: float, field_name: str) -> float:
    numeric = float(value)
    if not 0.0 <= numeric <= 1.0:
        raise ValueError(f"{field_name} must be in [0.0, 1.0].")
    return numeric


@dataclass(frozen=True, slots=True)
class AgentCapabilities:
    """An agent's capability profile."""

    agent_id: str
    capabilities: frozenset[str]
    proficiency: Mapping[str, float]
    last_updated: float

    def __post_init__(self) -> None:
        normalized_agent_id = _normalize_non_empty(self.agent_id, "agent_id")
        normalized_capabilities = frozenset(self.capabilities)
        normalized_proficiency: dict[str, float] = {}

        for capability_id in normalized_capabilities:
            _normalize_non_empty(capability_id, "capability_id")

        for capability_id, value in self.proficiency.items():
            _normalize_non_empty(capability_id, "proficiency capability_id")
            if capability_id not in normalized_capabilities:
                raise ValueError(
                    "All proficiency keys must exist in capabilities. "
                    f"Unknown key '{capability_id}'."
                )
            normalized_proficiency[capability_id] = _normalize_unit_float(
                value, f"proficiency[{capability_id}]"
            )

        object.__setattr__(self, "agent_id", normalized_agent_id)
        object.__setattr__(self, "capabilities", normalized_capabilities)
        object.__setattr__(self, "proficiency", MappingProxyType(normalized_proficiency))
        object.__setattr__(self, "last_updated", float(self.last_updated))


@dataclass(frozen=True, slots=True)
class CCIScore:
    """CCI score for a single capability match."""

    capability_id: str
    required: bool
    required_proficiency: float
    actual_proficiency: float
    score: float
    gap: float

    def __post_init__(self) -> None:
        _normalize_non_empty(self.capability_id, "capability_id")
        object.__setattr__(
            self,
            "required_proficiency",
            _normalize_unit_float(self.required_proficiency, "required_proficiency"),
        )
        object.__setattr__(
            self,
            "actual_proficiency",
            _normalize_unit_float(self.actual_proficiency, "actual_proficiency"),
        )
        object.__setattr__(self, "score", _normalize_unit_float(self.score, "score"))
        object.__setattr__(self, "gap", float(self.gap))


@dataclass(frozen=True, slots=True)
class CCIResult:
    """Complete CCI evaluation result for an agent against a squad definition."""

    agent_id: str
    squad_type: str
    overall_score: float
    passed_threshold: bool
    capability_scores: tuple[CCIScore, ...]
    missing_required: frozenset[str]
    evaluated_at: float
    summary: str

    def __post_init__(self) -> None:
        _normalize_non_empty(self.agent_id, "agent_id")
        _normalize_non_empty(self.squad_type, "squad_type")
        _normalize_non_empty(self.summary, "summary")

        object.__setattr__(
            self, "overall_score", _normalize_unit_float(self.overall_score, "overall_score")
        )
        object.__setattr__(self, "capability_scores", tuple(self.capability_scores))
        object.__setattr__(self, "missing_required", frozenset(self.missing_required))
        object.__setattr__(self, "evaluated_at", float(self.evaluated_at))


class CCIEngine:
    """Computes CCI scores for agent-squad compatibility.

    Thread-safe. Publishes CCI change notifications to bus.
    """

    CCI_THRESHOLD = 0.6
    _REQUIRED_WEIGHT = 2.0
    _OPTIONAL_WEIGHT = 1.0

    def __init__(self, router: MessageRouter | None = None) -> None:
        self._router = router or _router
        self._lock = threading.Lock()
        self._cache: dict[str, CCIResult] = {}

    def evaluate_agent(self, agent_id: str, definition: SquadDefinition) -> CCIResult:
        """Fetch worker capabilities from registry and evaluate against definition."""
        from squads.worker_registry import WorkerRegistry
        registry = WorkerRegistry()
        all_workers = registry.discover_workers()

        worker_data = all_workers.get(agent_id)
        if not worker_data:
            raise ValueError(f"Agent {agent_id} not found in registry.")

        # Map skill names to CAP IDs for evaluation
        from squads.orchestrator import SKILL_MAP
        proficiency = {}
        for skill_name, score in worker_data.get("capabilities", {}).items():
            cap_id = SKILL_MAP.get(skill_name)
            if cap_id:
                proficiency[cap_id] = score

        agent_profile = AgentCapabilities(
            agent_id=agent_id,
            capabilities=frozenset(proficiency.keys()),
            proficiency=proficiency,
            last_updated=time.time()
        )

        return self.evaluate(agent_profile, definition)

    def evaluate(self, agent: AgentCapabilities, definition: SquadDefinition) -> CCIResult:

        """Compute CCI score for agent against squad definition."""
        capability_scores: list[CCIScore] = []
        missing_required: set[str] = set()
        weighted_total = 0.0
        total_weight = 0.0

        for requirement in definition.capability_requirements:
            score = self._compute_capability_score(requirement, agent)
            capability_scores.append(score)

            weight = self._REQUIRED_WEIGHT if requirement.required else self._OPTIONAL_WEIGHT
            weighted_total += score.score * weight
            total_weight += weight

            if requirement.required and score.actual_proficiency == 0.0:
                missing_required.add(requirement.capability_id)

        overall_score = 1.0 if total_weight == 0.0 else weighted_total / total_weight
        overall_score = min(1.0, max(0.0, overall_score))
        passed_threshold = overall_score >= self.CCI_THRESHOLD
        evaluated_at = time.time()

        # Build summary before creating CCIResult to satisfy non-empty validation
        _temp = type("_TempResult", (), {
            "overall_score": overall_score,
            "passed_threshold": passed_threshold,
            "missing_required": frozenset(missing_required),
        })()
        summary_text = self._build_summary(_temp)

        # Create CCIResult in one step with all fields populated
        result = CCIResult(
            agent_id=agent.agent_id,
            squad_type=definition.squad_type,
            overall_score=overall_score,
            passed_threshold=passed_threshold,
            capability_scores=tuple(capability_scores),
            missing_required=frozenset(missing_required),
            evaluated_at=evaluated_at,
            summary=summary_text,
        )

        with self._lock:
            self._cache[agent.agent_id] = result

        self._publish_change(result)
        return result

    def get_cached_result(self, agent_id: str) -> CCIResult | None:
        """Get last cached result for an agent."""
        resolved_agent_id = _normalize_non_empty(agent_id, "agent_id")
        with self._lock:
            return self._cache.get(resolved_agent_id)

    def clear_cache(self, agent_id: str | None = None) -> None:
        """Clear cache for specific agent or all agents."""
        with self._lock:
            if agent_id is None:
                self._cache.clear()
                return
            resolved_agent_id = _normalize_non_empty(agent_id, "agent_id")
            self._cache.pop(resolved_agent_id, None)

    def _compute_capability_score(
        self,
        capability_req: CapabilityRequirement,
        agent: AgentCapabilities,
    ) -> CCIScore:
        """Compute score for a single capability."""
        actual = agent.proficiency.get(capability_req.capability_id, 0.0)
        required = float(capability_req.min_proficiency)

        if capability_req.capability_id not in agent.capabilities:
            actual = 0.0

        if required <= 0.0:
            computed_score = 1.0 if actual > 0.0 else 0.0
        else:
            computed_score = min(1.0, actual / required) if actual > 0.0 else 0.0

        return CCIScore(
            capability_id=capability_req.capability_id,
            required=capability_req.required,
            required_proficiency=required,
            actual_proficiency=actual,
            score=computed_score,
            gap=required - actual,
        )

    def _build_summary(self, result: CCIResult) -> str:
        status = "PASS" if result.passed_threshold else "FAIL"
        missing_info = (
            f", missing: {len(result.missing_required)}" if result.missing_required else ""
        )
        return (
            f"CCI {status}: {result.overall_score:.3f} "
            f"(threshold {self.CCI_THRESHOLD:.1f}){missing_info}"
        )

    def _publish_change(self, result: CCIResult) -> None:
        """Publish CCI change event to bus."""
        try:
            envelope = create_envelope(
                message_type=MessageType.STATUS_UPDATE.value,
                source="cci_engine",
                target="*",
                payload={
                    "channel": "squad.cci",
                    "event": "CCI_CHANGE",
                    "agent_id": result.agent_id,
                    "squad_type": result.squad_type,
                    "overall_score": result.overall_score,
                    "passed_threshold": result.passed_threshold,
                    "missing_required": tuple(sorted(result.missing_required)),
                    "evaluated_at": result.evaluated_at,
                    "summary": result.summary,
                },
            )
            self._router.route(envelope)
        except Exception:
            return


_engine: CCIEngine | None = None
_engine_lock = threading.Lock()


def get_cci_engine() -> CCIEngine:
    """Thread-safe singleton access."""
    global _engine

    if _engine is not None:
        return _engine

    with _engine_lock:
        if _engine is None:
            _engine = CCIEngine()
    return cast(CCIEngine, _engine)
