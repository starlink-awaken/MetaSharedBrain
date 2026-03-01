"""Dynamic Squad data models.

Squads are temporary, goal-oriented teams formed from available agents.
Lifecycle: forming -> active -> paused -> dissolved.
"""

from __future__ import annotations

import itertools
import re
import threading
import time
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from types import MappingProxyType
from typing import Final, cast

from event_bus.core.constants import RACI_ROLES, GateLevel
from event_bus.core.id_validator import IdValidator
from event_bus.core.state_machines import SQUAD_TRANSITIONS, StateMachine

__all__ = (
    "CapabilityRequirement",
    "GateRequirement",
    "SquadMandate",
    "SquadMember",
    "SquadDefinition",
    "SquadInstance",
    "SquadRegistry",
    "create_squad_id",
    "create_squad_machine",
    "get_squad_registry",
)


_CAPABILITY_ID_FALLBACK_PATTERN: Final[re.Pattern[str]] = re.compile(r"^CAP-[0-9]{8}-[0-9]{3,}$")
_SQUAD_ID_FALLBACK_PATTERN: Final[re.Pattern[str]] = re.compile(r"^SQD-[0-9]{8}-[0-9]{3,}$")
_VALID_REQUIRED_BEFORE: Final[frozenset[str]] = frozenset(("active", "dissolved"))

_SQUAD_ID_COUNTER = itertools.count(1)
_SQUAD_ID_LOCK = threading.Lock()


def _is_non_empty(value: str) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _validate_capability_id(capability_id: str) -> None:
    if IdValidator.validate(capability_id, "capability_id"):
        return
    if _CAPABILITY_ID_FALLBACK_PATTERN.fullmatch(capability_id) is not None:
        return
    raise ValueError(f"Invalid capability_id '{capability_id}'.")


def _validate_squad_id(squad_id: str) -> None:
    if IdValidator.validate(squad_id, "squad_id"):
        return
    if _SQUAD_ID_FALLBACK_PATTERN.fullmatch(squad_id) is not None:
        return
    raise ValueError(f"Invalid squad_id '{squad_id}'.")


@dataclass(frozen=True, slots=True)
class CapabilityRequirement:
    """A capability required for squad formation."""

    capability_id: str
    name: str
    required: bool
    min_proficiency: float

    def __post_init__(self) -> None:
        _validate_capability_id(self.capability_id)
        if not _is_non_empty(self.name):
            raise ValueError("name must be a non-empty string.")
        if not 0.0 <= float(self.min_proficiency) <= 1.0:
            raise ValueError("min_proficiency must be in [0.0, 1.0].")
        object.__setattr__(self, "min_proficiency", float(self.min_proficiency))


@dataclass(frozen=True, slots=True)
class GateRequirement:
    """A gate that must be passed before or during squad operation."""

    gate_level: GateLevel
    required_before: str
    blocking: bool

    def __post_init__(self) -> None:
        if self.required_before not in _VALID_REQUIRED_BEFORE:
            raise ValueError("required_before must be one of {'active', 'dissolved'}.")


@dataclass(frozen=True, slots=True)
class SquadMandate:
    """The mission and constraints of a squad."""

    intent_id: str
    objective: str
    success_criteria: tuple[str, ...]
    constraints: tuple[str, ...]
    max_duration_hours: int

    def __post_init__(self) -> None:
        if not IdValidator.validate(self.intent_id, "intent_id"):
            raise ValueError(f"Invalid intent_id '{self.intent_id}'.")
        if not _is_non_empty(self.objective):
            raise ValueError("objective must be a non-empty string.")
        if int(self.max_duration_hours) <= 0:
            raise ValueError("max_duration_hours must be > 0.")

        if any(not _is_non_empty(item) for item in self.success_criteria):
            raise ValueError("success_criteria must contain non-empty strings only.")
        if any(not _is_non_empty(item) for item in self.constraints):
            raise ValueError("constraints must contain non-empty strings only.")

        object.__setattr__(self, "max_duration_hours", int(self.max_duration_hours))
        object.__setattr__(self, "success_criteria", tuple(self.success_criteria))
        object.__setattr__(self, "constraints", tuple(self.constraints))


@dataclass(frozen=True, slots=True)
class SquadMember:
    """A member of a squad."""

    agent_id: str
    role: str
    capabilities: frozenset[str]
    joined_at: float

    def __post_init__(self) -> None:
        if not _is_non_empty(self.agent_id):
            raise ValueError("agent_id must be a non-empty string.")
        if not _is_non_empty(self.role):
            raise ValueError("role must be a non-empty string.")
        if self.role not in RACI_ROLES:
            raise ValueError(f"Unknown role '{self.role}'.")
        if float(self.joined_at) <= 0:
            raise ValueError("joined_at must be a positive timestamp.")

        normalized_capabilities = frozenset(self.capabilities)
        if any(not _is_non_empty(capability_id) for capability_id in normalized_capabilities):
            raise ValueError("capabilities must contain non-empty capability ids only.")

        for capability_id in normalized_capabilities:
            _validate_capability_id(capability_id)

        object.__setattr__(self, "capabilities", normalized_capabilities)
        object.__setattr__(self, "joined_at", float(self.joined_at))


@dataclass(frozen=True, slots=True)
class SquadDefinition:
    """Template for creating squads of a specific type."""

    squad_type: str
    min_size: int
    max_size: int
    capability_requirements: tuple[CapabilityRequirement, ...]
    gate_requirements: tuple[GateRequirement, ...]
    max_concurrent: int

    def __post_init__(self) -> None:
        if not _is_non_empty(self.squad_type):
            raise ValueError("squad_type must be a non-empty string.")
        if int(self.min_size) < 1:
            raise ValueError("min_size must be >= 1.")
        if int(self.max_size) < int(self.min_size):
            raise ValueError("max_size must be >= min_size.")
        if int(self.max_concurrent) < 1:
            raise ValueError("max_concurrent must be >= 1.")

        object.__setattr__(self, "min_size", int(self.min_size))
        object.__setattr__(self, "max_size", int(self.max_size))
        object.__setattr__(self, "max_concurrent", int(self.max_concurrent))
        object.__setattr__(self, "capability_requirements", tuple(self.capability_requirements))
        object.__setattr__(self, "gate_requirements", tuple(self.gate_requirements))


@dataclass(frozen=True, slots=True)
class SquadInstance:
    """A live squad instance."""

    squad_id: str
    definition: SquadDefinition
    mandate: SquadMandate
    members: tuple[SquadMember, ...]
    state_machine: StateMachine[str]
    formed_at: float
    dissolved_at: float | None
    metadata: Mapping[str, object]

    def __post_init__(self) -> None:
        _validate_squad_id(self.squad_id)
        if float(self.formed_at) <= 0:
            raise ValueError("formed_at must be a positive timestamp.")
        if self.dissolved_at is not None and float(self.dissolved_at) <= 0:
            raise ValueError("dissolved_at must be a positive timestamp when provided.")
        if not isinstance(self.metadata, Mapping):
            raise ValueError("metadata must be a mapping.")

        if not isinstance(self.metadata, MappingProxyType):
            object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))

        object.__setattr__(self, "members", tuple(self.members))
        object.__setattr__(self, "formed_at", float(self.formed_at))
        if self.dissolved_at is not None:
            object.__setattr__(self, "dissolved_at", float(self.dissolved_at))


def create_squad_id() -> str:
    """Generate a unique squad ID: SQD-{YYYYMMDD}-{seq:03d}."""
    with _SQUAD_ID_LOCK:
        sequence = next(_SQUAD_ID_COUNTER)
    date_token = datetime.now(timezone.utc).strftime("%Y%m%d")
    squad_id = f"SQD-{date_token}-{sequence:03d}"
    _validate_squad_id(squad_id)
    return squad_id


def create_squad_machine() -> StateMachine[str]:
    """Create a squad lifecycle state machine.

    Event to state mapping:
    - activate -> forming to active
    - pause -> active to paused
    - resume -> paused to active
    - dissolve -> forming/active/paused to dissolved
    """
    return StateMachine(current_state="forming", _transition_map=SQUAD_TRANSITIONS)


class SquadRegistry:
    """Thread-safe registry for squad instances."""

    def __init__(self) -> None:
        self._instances: dict[str, SquadInstance] = {}
        self._lock = threading.Lock()

    def create_instance(
        self,
        definition: SquadDefinition,
        mandate: SquadMandate,
        squad_id: str | None = None,
        metadata: dict[str, object] | None = None,
    ) -> SquadInstance:
        """Create and register a new squad instance in 'forming' state."""
        resolved_squad_id = squad_id or create_squad_id()
        _validate_squad_id(resolved_squad_id)

        instance = SquadInstance(
            squad_id=resolved_squad_id,
            definition=definition,
            mandate=mandate,
            members=(),
            state_machine=create_squad_machine(),
            formed_at=time.time(),
            dissolved_at=None,
            metadata=MappingProxyType(dict(metadata or {})),
        )

        with self._lock:
            if resolved_squad_id in self._instances:
                raise ValueError(f"squad_id '{resolved_squad_id}' already exists.")
            self._instances[resolved_squad_id] = instance

        return instance

    def get_instance(self, squad_id: str) -> SquadInstance | None:
        """Get squad instance by ID."""
        with self._lock:
            return self._instances.get(squad_id)

    def update_instance(self, squad_id: str, **updates: object) -> SquadInstance:
        """Immutable update via dataclasses.replace()."""
        with self._lock:
            current = self._instances.get(squad_id)
            if current is None:
                raise KeyError(f"Unknown squad_id '{squad_id}'.")

            if "metadata" in updates and updates["metadata"] is not None:
                updates["metadata"] = MappingProxyType(
                    dict(cast(Mapping[str, object], updates["metadata"]))
                )

            updated = replace(current, **updates)
            self._instances[squad_id] = updated
            return updated

    def list_instances(
        self,
        state: str | None = None,
        intent_id: str | None = None,
    ) -> list[SquadInstance]:
        """List instances, optionally filtered by state or intent_id."""
        with self._lock:
            instances = list(self._instances.values())

        if state is not None:
            instances = [item for item in instances if item.state_machine.current_state == state]
        if intent_id is not None:
            instances = [item for item in instances if item.mandate.intent_id == intent_id]
        return instances

    def remove_instance(self, squad_id: str) -> bool:
        """Remove instance from registry. Returns True if removed."""
        with self._lock:
            return self._instances.pop(squad_id, None) is not None


_registry: SquadRegistry | None = None
_registry_lock = threading.Lock()


def get_squad_registry() -> SquadRegistry:
    """Thread-safe singleton access."""
    global _registry

    if _registry is not None:
        return _registry

    with _registry_lock:
        if _registry is None:
            _registry = SquadRegistry()
    return _registry
