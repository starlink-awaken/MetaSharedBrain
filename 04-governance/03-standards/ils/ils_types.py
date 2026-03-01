"""
Unified Immune & Law System (ILS) — Types, Enums & Exceptions

Enums:
  DecisionEnum, RiskLevel, EventType, ClassificationLevel

DataClasses:
  ActionIntent, AuthorizationResult, RiskAssessment, ValidationResult,
  GovernanceDecision, Event, AuditEntry, EncryptedPayload

Exceptions:
  ILSError, AuthorizationError, EncryptionError, ValidationError,
  GovernanceViolation

Authority: 04-governance/03-standards/usgs-specification.md
Layer: L2 (Governance)
Split-from: ils_core.py lines 1-230
"""

import time
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

# ============================================================================
# ENUMS & TYPES
# ============================================================================


class DecisionEnum(str, Enum):
    """Authorization decision outcomes."""

    PERMIT = "permit"
    DENY = "deny"
    DEGRADED = "degraded"


class RiskLevel(str, Enum):
    """Risk assessment levels."""

    SAFE = "safe"
    RISKY = "risky"
    CRITICAL = "critical"


class EventType(str, Enum):
    """Event logging types."""

    AUTHORIZATION = "authorization"
    ENCRYPTION = "encryption"
    VALIDATION = "validation"
    AUDIT = "audit"
    SYSTEM = "system"
    GOVERNANCE = "governance"
    RISK_ASSESSMENT = "risk_assessment"
    LAYER_VIOLATION = "layer_violation"
    S3_ROLLBACK = "s3_rollback"


class ClassificationLevel(str, Enum):
    """Data classification levels for encryption."""

    PUBLIC = "public"
    INTERNAL = "internal"
    SECRET = "secret"
    TOP_SECRET = "top_secret"


# ============================================================================
# DATA CLASSES
# ============================================================================


try:
    from governance.standards.unified_models import (  # type: ignore[assignment]
        ActionIntent,
        EventType,
    )
except ImportError:

    @dataclass
    class ActionIntent:  # type: ignore[no-redef]
        """Represents an action to be authorized."""

        id: str
        actor: str
        target_path: str
        operation: str  # create, read, update, delete, execute
        target_layer: int
        actor_layer: int
        reversible: bool
        priority: int  # 0 = INT0 (highest), 1 = INT1, 2 = INT2+ (lowest)

        context: dict[str, Any] = field(default_factory=dict)


@dataclass
class AuthorizationResult:
    """Result of authorization check."""

    decision: DecisionEnum
    reason: str
    rule_id: str
    metadata: dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class RiskAssessment:
    """Result of risk assessment."""

    risk_level: RiskLevel
    score: float  # 0.0 to 1.0
    factors: list[str]  # Contributing factors
    remediation: str | None = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ValidationResult:
    """Result of data validation."""

    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    sanitized_data: dict[str, Any] | None = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class GovernanceDecision:
    """Result of governance policy application."""

    permitted: bool
    policies_applied: list[str]
    constraints_violated: list[str]
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Event:
    """Unified event for logging and audit."""

    id: str
    type: EventType
    timestamp: float
    actor: str
    action: str
    target: str
    result: str  # success, failure, degraded, blocked
    payload: dict[str, Any] = field(default_factory=dict)
    classification: ClassificationLevel = ClassificationLevel.INTERNAL


@dataclass
class AuditEntry:
    """Audit trail entry for compliance."""

    event_id: str
    timestamp: float
    actor: str
    action: str
    result: str
    reason: str | None = None


@dataclass
class EncryptedPayload:
    """Encrypted data with metadata."""

    ciphertext: str
    cipher_algorithm: str
    key_id: str
    classification: ClassificationLevel
    iv: str
    created_at: float = field(default_factory=time.time)


# ============================================================================
# EXCEPTIONS
# ============================================================================


class ILSError(Exception):
    """Base exception for ILS errors."""

    pass


class AuthorizationError(ILSError):
    """Raised when authorization fails."""

    pass


class EncryptionError(ILSError):
    """Raised when encryption fails."""

    pass


class ValidationError(ILSError):
    """Raised when validation fails."""

    pass


class GovernanceViolation(ILSError):
    """Raised when governance rules are violated."""

    pass
