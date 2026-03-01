from __future__ import annotations

import itertools
import logging
import threading
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from types import MappingProxyType
from typing import cast

from event_bus.core.constants import GATE_DEFINITIONS, GateLevel
from event_bus.core.constants import GateDefinition as CoreGateDefinition
from event_bus.core.id_validator import IdValidator
from event_bus.core.state_machines import StateMachine, create_gate_machine

logger = logging.getLogger(__name__)

_GATE_ID_COUNTER = itertools.count(1)
_GATE_ID_LOCK = threading.Lock()

_AUTO_APPROVE_BY_LEVEL: Mapping[GateLevel, bool] = MappingProxyType(
    {
        GateLevel.G0: True,
        GateLevel.G1: False,
        GateLevel.G2: False,
        GateLevel.G3: False,
    }
)

_DESCRIPTION_BY_LEVEL: Mapping[GateLevel, str] = MappingProxyType(
    {
        GateLevel.G0: "Validate constitutional alignment before contract checks.",
        GateLevel.G1: "Validate contract schema and cross-reference integrity.",
        GateLevel.G2: "Validate runtime readiness using checks and pass-score quality.",
        GateLevel.G3: "Validate cross-layer readiness with strict checks and pass-score quality.",
    }
)

_PASS_SCORE_BY_LEVEL: Mapping[GateLevel, float] = MappingProxyType(
    {
        GateLevel.G2: 0.95,
        GateLevel.G3: 0.95,
    }
)


@dataclass(frozen=True)
class GateDefinition:
    """Immutable gate schema for one gate level."""

    level: GateLevel
    name: str
    threshold: float
    timeout_seconds: int
    required_evidence_types: frozenset[str]
    auto_approve: bool
    description: str
    pass_score: float | None = None

    def __post_init__(self) -> None:
        if self.name.strip() == "":
            raise ValueError("name must be a non-empty string.")
        if not 0.0 <= float(self.threshold) <= 1.0:
            raise ValueError("threshold must be in [0.0, 1.0].")
        if self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be a positive integer.")
        if not self.required_evidence_types:
            raise ValueError("required_evidence_types must not be empty.")
        if any(item.strip() == "" for item in self.required_evidence_types):
            raise ValueError("required_evidence_types must contain non-empty strings only.")
        if self.description.strip() == "":
            raise ValueError("description must be a non-empty string.")
        if self.pass_score is not None and not 0.0 <= float(self.pass_score) <= 1.0:
            raise ValueError("pass_score must be in [0.0, 1.0] when provided.")
        object.__setattr__(self, "threshold", float(self.threshold))
        if self.pass_score is not None:
            object.__setattr__(self, "pass_score", float(self.pass_score))


@dataclass(frozen=True)
class GateInstance:
    """Immutable runtime snapshot for a gate execution."""

    gate_id: str
    definition: GateDefinition
    intent_id: str
    state_machine: StateMachine[str]
    evidence_refs: tuple[str, ...]
    score: float | None
    evaluator: str | None
    created_at: float
    evaluated_at: float | None
    metadata: Mapping[str, object]

    def __post_init__(self) -> None:
        if not IdValidator.validate(self.gate_id, "gate_id"):
            raise ValueError(f"Invalid gate_id '{self.gate_id}'.")
        if not IdValidator.validate(self.intent_id, "intent_id"):
            raise ValueError(f"Invalid intent_id '{self.intent_id}'.")
        if not isinstance(self.state_machine, StateMachine):
            raise ValueError("state_machine must be a StateMachine.")
        if any(ref.strip() == "" for ref in self.evidence_refs):
            raise ValueError("evidence_refs must contain non-empty string ids.")
        if self.score is not None and not 0.0 <= float(self.score) <= 1.0:
            raise ValueError("score must be in [0.0, 1.0] when provided.")
        if self.evaluator is not None and self.evaluator.strip() == "":
            raise ValueError("evaluator must be a non-empty string when provided.")
        if float(self.created_at) <= 0:
            raise ValueError("created_at must be a positive timestamp.")
        if not isinstance(self.metadata, Mapping):
            raise ValueError("metadata must be a mapping.")

        if not isinstance(self.metadata, MappingProxyType):
            object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
        if self.score is not None:
            object.__setattr__(self, "score", float(self.score))
        object.__setattr__(self, "created_at", float(self.created_at))
        if self.evaluated_at is not None:
            object.__setattr__(self, "evaluated_at", float(self.evaluated_at))


@dataclass(frozen=True)
class GateResult:
    """Immutable evaluation outcome for a gate instance."""

    gate_id: str
    level: GateLevel
    passed: bool
    score: float
    threshold: float
    evidence_count: int
    evaluator: str
    evaluated_at: float
    reason: str
    threshold_metadata: Mapping[str, float] | None = None

    def __post_init__(self) -> None:
        if not IdValidator.validate(self.gate_id, "gate_id"):
            raise ValueError(f"Invalid gate_id '{self.gate_id}'.")
        if not 0.0 <= float(self.score) <= 1.0:
            raise ValueError("score must be in [0.0, 1.0].")
        if not 0.0 <= float(self.threshold) <= 1.0:
            raise ValueError("threshold must be in [0.0, 1.0].")
        if self.evidence_count < 0:
            raise ValueError("evidence_count must be >= 0.")
        if self.evaluator.strip() == "":
            raise ValueError("evaluator must be a non-empty string.")
        if float(self.evaluated_at) <= 0:
            raise ValueError("evaluated_at must be a positive timestamp.")
        if self.reason.strip() == "":
            raise ValueError("reason must be a non-empty string.")
        if self.threshold_metadata is not None:
            if not isinstance(self.threshold_metadata, Mapping):
                raise ValueError("threshold_metadata must be a mapping when provided.")
            normalized_threshold_metadata: dict[str, float] = {}
            for key, value in self.threshold_metadata.items():
                if not isinstance(key, str) or key.strip() == "":
                    raise ValueError("threshold_metadata keys must be non-empty strings.")
                numeric_value = float(value)
                if not 0.0 <= numeric_value <= 1.0:
                    raise ValueError("threshold_metadata values must be in [0.0, 1.0].")
                normalized_threshold_metadata[key] = numeric_value
            object.__setattr__(
                self,
                "threshold_metadata",
                MappingProxyType(normalized_threshold_metadata),
            )
        object.__setattr__(self, "score", float(self.score))
        object.__setattr__(self, "threshold", float(self.threshold))
        object.__setattr__(self, "evaluated_at", float(self.evaluated_at))


class GateRegistry:
    """Thread-safe registry for gate definitions and instances."""

    def __init__(self) -> None:
        self._definitions: dict[GateLevel, GateDefinition] = load_gate_definitions()
        self._instances: dict[str, GateInstance] = {}
        self._lock = threading.Lock()

    def get_definition(self, level: GateLevel) -> GateDefinition:
        return self._definitions[level]

    def create_instance(
        self,
        level: GateLevel,
        intent_id: str,
        gate_id: str | None = None,
        metadata: dict[str, object] | None = None,
    ) -> GateInstance:
        definition = self.get_definition(level)
        resolved_gate_id = gate_id or create_gate_id(level)
        if not IdValidator.validate(resolved_gate_id, "gate_id"):
            raise ValueError(f"Invalid gate_id '{resolved_gate_id}'.")
        if not IdValidator.validate(intent_id, "intent_id"):
            raise ValueError(f"Invalid intent_id '{intent_id}'.")

        instance = GateInstance(
            gate_id=resolved_gate_id,
            definition=definition,
            intent_id=intent_id,
            state_machine=create_gate_machine(),
            evidence_refs=(),
            score=None,
            evaluator=None,
            created_at=datetime.now(timezone.utc).timestamp(),
            evaluated_at=None,
            metadata=MappingProxyType(dict(metadata or {})),
        )

        with self._lock:
            if resolved_gate_id in self._instances:
                raise ValueError(f"gate_id '{resolved_gate_id}' already exists.")
            self._instances[resolved_gate_id] = instance
        return instance

    def get_instance(self, gate_id: str) -> GateInstance | None:
        with self._lock:
            return self._instances.get(gate_id)

    def update_instance(self, gate_id: str, **updates: object) -> GateInstance:
        with self._lock:
            current = self._instances.get(gate_id)
            if current is None:
                raise KeyError(f"Unknown gate_id '{gate_id}'.")

            if "metadata" in updates and updates["metadata"] is not None:
                updates["metadata"] = MappingProxyType(
                    dict(cast(Mapping[str, object], updates["metadata"]))
                )

            updated = replace(current, **updates)
            self._instances[gate_id] = updated
            return updated

    def list_instances(
        self, level: GateLevel | None = None, state: str | None = None
    ) -> list[GateInstance]:
        with self._lock:
            instances = list(self._instances.values())

        if level is not None:
            instances = [instance for instance in instances if instance.definition.level == level]
        if state is not None:
            instances = [
                instance for instance in instances if instance.state_machine.current_state == state
            ]
        return instances

    def remove_instance(self, gate_id: str) -> bool:
        with self._lock:
            return self._instances.pop(gate_id, None) is not None


def create_gate_id(level: GateLevel) -> str:
    """Create a unique canonical gate_id for a level."""
    with _GATE_ID_LOCK:
        seq = next(_GATE_ID_COUNTER)
    date_token = datetime.now(timezone.utc).strftime("%Y%m%d")
    gate_id = f"{level.value}-{date_token}-{seq:03d}"
    if not IdValidator.validate(gate_id, "gate_id"):
        raise ValueError(f"Generated invalid gate_id '{gate_id}'.")
    return gate_id


def load_gate_definitions() -> dict[GateLevel, GateDefinition]:
    """Load GateDefinition values for G0-G3 from canonical constants."""
    allowed_levels = (GateLevel.G0, GateLevel.G1, GateLevel.G2, GateLevel.G3)
    definitions: dict[GateLevel, GateDefinition] = {}

    for level in allowed_levels:
        source_definition = GATE_DEFINITIONS.get(level)
        if source_definition is None:
            raise ValueError(f"Missing canonical gate definition for {level.value}.")
        if not source_definition.checks:
            raise ValueError(f"Gate {level.value} has no checks.")

        threshold = _resolve_definition_threshold(source_definition)
        required_evidence = frozenset(item.name for item in source_definition.evidence_required)
        auto_approve = _AUTO_APPROVE_BY_LEVEL[level]
        description = _DESCRIPTION_BY_LEVEL[level]
        pass_score = _PASS_SCORE_BY_LEVEL.get(level)

        definitions[level] = GateDefinition(
            level=level,
            name=source_definition.name,
            threshold=threshold,
            timeout_seconds=source_definition.timeout_seconds,
            required_evidence_types=required_evidence,
            auto_approve=auto_approve,
            description=description,
            pass_score=pass_score,
        )

    return definitions


def _resolve_definition_threshold(source_definition: CoreGateDefinition) -> float:
    checks = source_definition.checks
    equality_thresholds = [float(check.threshold) for check in checks if check.operator == "=="]
    if equality_thresholds:
        return max(equality_thresholds)
    return min(float(check.threshold) for check in checks)


_registry: GateRegistry | None = None
_registry_lock = threading.Lock()


def get_gate_registry() -> GateRegistry:
    """Return process-wide GateRegistry singleton."""
    global _registry

    if _registry is not None:
        return _registry

    with _registry_lock:
        if _registry is None:
            _registry = GateRegistry()
    return _registry


__all__ = [
    "GateDefinition",
    "GateInstance",
    "GateRegistry",
    "GateResult",
    "create_gate_id",
    "get_gate_registry",
    "load_gate_definitions",
]
