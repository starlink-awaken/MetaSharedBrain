from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EventType(Enum):
    AUTHORIZATION = "auth"
    SECURITY = "security"
    GOVERNANCE = "gov"
    SYSTEM = "system"
    COGNITION = "cog"
    MEMORY = "mem"


@dataclass
class ActionIntent:
    """Unified Data Model for system actions."""

    actor: str
    operation: str
    target_path: str
    target_layer: int
    actor_layer: int
    reversible: bool = True
    priority: int = 5
    context: dict[str, Any] = field(default_factory=dict)


@dataclass
class AuthResult:
    """Unified result model for authorization checks."""

    decision: str  # "permit", "deny"
    reason: str
    rule_id: str
    risk_score: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)
