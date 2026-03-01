"""
Unified Immune & Law System (ILS) — Package Init

Re-exports everything that was public in ils_core.py so that any existing
``from .ils import <Name>`` or ``from .ils import get_ils`` call continues to
work unchanged.
"""

from ._shield_mixin import ShieldMixin
from ._witness_mixin import WitnessMixin
from .ils_defaults import (
    DefaultAuthorizer,
    DefaultEventLogger,
    DefaultHealthChecker,
    get_ils,
)
from .ils_engine import ImmuneLawSystem
from .ils_plugins import AuthorizerPlugin, EventLoggerPlugin, HealthCheckerPlugin
from .ils_types import (
    ActionIntent,
    AuditEntry,
    AuthorizationError,
    AuthorizationResult,
    ClassificationLevel,
    DecisionEnum,
    EncryptedPayload,
    EncryptionError,
    Event,
    EventType,
    GovernanceDecision,
    GovernanceViolation,
    ILSError,
    RiskAssessment,
    RiskLevel,
    ValidationError,
    ValidationResult,
)

__all__ = [
    # Enums
    "DecisionEnum",
    "RiskLevel",
    "EventType",
    "ClassificationLevel",
    # Data classes
    "ActionIntent",
    "AuthorizationResult",
    "RiskAssessment",
    "ValidationResult",
    "GovernanceDecision",
    "Event",
    "AuditEntry",
    "EncryptedPayload",
    # Exceptions
    "ILSError",
    "AuthorizationError",
    "EncryptionError",
    "ValidationError",
    "GovernanceViolation",
    # Plugin ABCs
    "AuthorizerPlugin",
    "HealthCheckerPlugin",
    "EventLoggerPlugin",
    # Engine + Mixins
    "ImmuneLawSystem",
    "ShieldMixin",
    "WitnessMixin",
    # Default implementations
    "DefaultAuthorizer",
    "DefaultHealthChecker",
    "DefaultEventLogger",
    # Singleton factory
    "get_ils",
]
