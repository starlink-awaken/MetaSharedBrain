"""
AGE Data Models
Core data structures for policies, executions, and capabilities.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any


class GovernorAction(str, Enum):
    """Actions that the PolicyGovernor may issue for a policy."""

    ALLOW = "ALLOW"
    REJECT = "REJECT"
    SOFT_MODE = "SOFT_MODE"


@dataclass
class GovernorDecision:
    """Immutable record of a single PolicyGovernor evaluation."""

    policy_id: str
    action: GovernorAction
    reason: str
    timestamp: datetime
    metadata: dict[str, Any] = field(default_factory=dict)


class Layer(str, Enum):
    """Governance layers"""
    L0 = "L0"  # Heaven Layer - Immutable rules
    L2 = "L2"  # Governance Layer - Governance rules
    L4 = "L4"  # Infrastructure Layer - Optimization suggestions


class TriggerType(str, Enum):
    """Types of policy triggers"""
    PULSE = "pulse"
    EVENT = "event"
    MANUAL = "manual"


class Priority(str, Enum):
    """Execution priority levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ConflictResolution(str, Enum):
    """Conflict resolution strategies"""
    SKIP = "skip"        # Skip conflicting policy
    QUEUE = "queue"      # Queue for later execution
    MERGE = "merge"      # Merge with conflicting policy
    OVERRIDE = "override"  # Override conflicting policy


@dataclass
class Trigger:
    """Policy trigger configuration"""
    type: TriggerType
    # Pulse-specific
    interval: int | None = None
    levels: list[int] | None = None
    # Event-specific
    pattern: str | None = None
    # Manual-specific
    command: str | None = None

    def matches(self, other: 'Trigger') -> bool:
        """Check if this trigger matches another"""
        if self.type != other.type:
            return False

        if self.type == TriggerType.PULSE:
            return self.interval == other.interval
        elif self.type == TriggerType.EVENT:
            return self._event_pattern_matches(self.pattern or '', other.pattern or '')
        elif self.type == TriggerType.MANUAL:
            return self.command == other.command

        return False

    @staticmethod
    def _event_pattern_matches(pattern: str, event: str) -> bool:
        """Match event string against a pattern that may contain '*' wildcards"""
        if '*' in pattern:
            parts = pattern.split('*')
            if len(parts) == 2:
                return event.startswith(parts[0]) and event.endswith(parts[1])
        return pattern == event


@dataclass
class ResourceLimits:
    """Resource usage limits"""
    cpu_percent: int = 5
    memory_mb: int = 100
    concurrent: int = 1


@dataclass
class Constraints:
    """Policy execution constraints"""
    max_duration: timedelta = timedelta(seconds=300)
    priority: Priority = Priority.MEDIUM
    conflict_resolution: ConflictResolution = ConflictResolution.SKIP
    resource_limits: ResourceLimits = field(default_factory=ResourceLimits)


@dataclass
class Actions:
    """Policy actions configuration"""
    on_violation: list[dict[str, Any]] = field(default_factory=list)
    on_success: list[dict[str, Any]] = field(default_factory=list)
    on_failure: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class Feedback:
    """Policy feedback configuration"""
    learn_from: list[str] = field(default_factory=list)
    adapt: list[str] = field(default_factory=list)
    metrics: list[str] = field(default_factory=list)


@dataclass
class Exemptions:
    """Policy exemption configuration"""
    allowed: bool = False
    requires_approval: bool = True
    max_duration: timedelta = timedelta(days=7)


@dataclass
class Policy:
    """Policy definition"""
    name: str
    description: str
    layer: Layer
    capability: str
    triggers: list[Trigger]
    constraints: Constraints
    actions: Actions = field(default_factory=Actions)
    feedback: Feedback = field(default_factory=Feedback)
    exemptions: Exemptions | None = None

    @classmethod
    def from_dict(cls, data: dict) -> 'Policy':
        """Create Policy from dictionary"""
        return cls(
            name=data['name'],
            description=data['description'],
            layer=Layer(data['layer']),
            capability=data['capability'],
            triggers=[
                Trigger(
                    type=TriggerType(t['type']),
                    interval=t.get('interval'),
                    levels=t.get('levels'),
                    pattern=t.get('pattern'),
                    command=t.get('command'),
                )
                for t in data['triggers']
            ],
            constraints=Constraints(
                max_duration=timedelta(seconds=data['constraints'].get('max_duration', 300)),
                priority=Priority(data['constraints'].get('priority', 'medium')),
                conflict_resolution=ConflictResolution(
                    data['constraints'].get('conflict_resolution', 'skip')
                ),
                resource_limits=ResourceLimits(**data['constraints'].get('resource_limits', {}))
            ),
            actions=Actions(**data.get('actions', {})),
            feedback=Feedback(**data.get('feedback', {})),
            exemptions=Exemptions(**data['exemptions']) if 'exemptions' in data else None
        )


@dataclass
class ExecutionContext:
    """Context for capability execution"""
    policy: Policy
    trigger: Trigger
    timestamp: datetime
    parameters: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionResult:
    """Result of capability execution"""
    success: bool
    data: dict[str, Any] = field(default_factory=dict)
    metrics: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


@dataclass
class Execution:
    """Execution instance"""
    id: str
    policy: Policy
    trigger: Trigger
    priority: Priority
    scheduled_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None
    result: ExecutionResult | None = None


class HealthStatus(str, Enum):
    """Capability health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class CapabilityMetadata:
    """Capability metadata"""
    name: str
    version: str
    description: str
    dependencies: list[str] = field(default_factory=list)
    author: str = ""
