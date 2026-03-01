from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Final

from event_bus.core.constants import (
    ESCALATION_MATRIX,
    RACI_ROLES,
    WAIVER_POLICY,
    EscalationStep,
    RaciRoleDefinition,
    WaiverPolicy,
)
from event_bus.core.id_validator import IdValidator, InvalidIdError


@dataclass(frozen=True)
class AuthorizationResult:
    authorized: bool
    role: str
    action: str
    reason: str


@dataclass(frozen=True)
class EscalationResult:
    escalated_to: str
    step: EscalationStep
    reason: str


@dataclass(frozen=True)
class WaiverRequest:
    requester: str
    gate_id: str
    justification: str
    evidence_ids: tuple[str, ...]


@dataclass(frozen=True)
class WaiverResult:
    approved: bool
    errors: tuple[str, ...]


_ROLE_PERMISSIONS: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {
        "prime": ("override_any", "approve_constitutional", "waive"),
        "governor": ("enforce_laws", "validate_constitutional"),
        "board": ("approve_rfc", "approve_waiver", "vote_escalation", "waive"),
        "architect": ("design_system", "approve_technical"),
        "squad_lead": ("coordinate_squad", "assign_task", "report_status"),
        "worker": ("execute_task", "submit_evidence", "request_help"),
    }
)

_ROLE_RACI_TYPES: Final[Mapping[str, str]] = MappingProxyType(
    {
        "prime": "I",
        "governor": "C",
        "board": "A",
        "architect": "A",
        "squad_lead": "R",
        "worker": "R",
    }
)

_KNOWN_ACTIONS: Final[frozenset[str]] = frozenset(
    action for permissions in _ROLE_PERMISSIONS.values() for action in permissions
)


class RaciEnforcer:
    def __init__(self) -> None:
        self._roles: Mapping[str, RaciRoleDefinition] = RACI_ROLES
        self._escalation_matrix: tuple[EscalationStep, ...] = ESCALATION_MATRIX
        self._waiver_policy: WaiverPolicy = WAIVER_POLICY
        self._validate_runtime_consistency()

    def authorize(self, role: str, action: str) -> AuthorizationResult:
        try:
            if role not in self._roles:
                return AuthorizationResult(False, role, action, "unknown role")
            if action not in _KNOWN_ACTIONS:
                return AuthorizationResult(False, role, action, "unknown action")

            permissions = self.get_permissions(role)
            if action in permissions:
                return AuthorizationResult(True, role, action, "authorized")
            return AuthorizationResult(False, role, action, "action not permitted for role")
        except Exception as exc:
            return AuthorizationResult(False, role, action, f"authorization failed closed: {exc}")

    def get_raci_type(self, role: str) -> str:
        role_key = self._require_known_role(role)
        return _ROLE_RACI_TYPES[role_key]

    def get_layer(self, role: str) -> str:
        role_key = self._require_known_role(role)
        return self._roles[role_key].layer

    def escalate(self, current_role: str, reason: str) -> EscalationResult:
        try:
            role_key = self._require_known_role(current_role)
            raci_type = self.get_raci_type(role_key)

            if raci_type == "R":
                return EscalationResult(
                    escalated_to="architect",
                    step=self._escalation_matrix[1],
                    reason=reason,
                )
            if raci_type == "A":
                return EscalationResult(
                    escalated_to="board",
                    step=self._escalation_matrix[2],
                    reason=reason,
                )
            return EscalationResult(
                escalated_to="board" if role_key == "prime" else role_key,
                step=self._escalation_matrix[0],
                reason="no escalation path",
            )
        except Exception as exc:
            return EscalationResult(
                escalated_to=current_role,
                step=self._escalation_matrix[0],
                reason=f"escalation failed closed: {exc}",
            )

    def evaluate_waiver(self, waiver: WaiverRequest) -> WaiverResult:
        errors: list[str] = []
        try:
            if (
                self._waiver_policy.requires_override_justification
                and not waiver.justification.strip()
            ):
                errors.append("Missing override justification.")

            if self._waiver_policy.audit_trail_required and len(waiver.evidence_ids) == 0:
                errors.append("Missing waiver audit trail evidence_ids.")

            if self._waiver_policy.requires_board_approval and not waiver.justification.strip():
                errors.append("Missing board approval justification signal.")

            try:
                IdValidator.validate_strict(waiver.gate_id, "gate_id")
            except InvalidIdError as exc:
                errors.append(str(exc))

            if errors:
                return WaiverResult(approved=False, errors=tuple(errors))
            return WaiverResult(approved=True, errors=())
        except Exception as exc:
            return WaiverResult(approved=False, errors=(f"waiver evaluation failed closed: {exc}",))

    def get_permissions(self, role: str) -> tuple[str, ...]:
        role_key = self._require_known_role(role)
        return _ROLE_PERMISSIONS[role_key]

    def _require_known_role(self, role: str) -> str:
        if not isinstance(role, str) or role.strip() == "" or role not in self._roles:
            valid_roles = ", ".join(sorted(self._roles))
            raise ValueError(f"Unknown role '{role}'. Expected one of: {valid_roles}.")
        return role

    def _validate_runtime_consistency(self) -> None:
        role_keys = frozenset(self._roles)
        if role_keys != frozenset(_ROLE_PERMISSIONS):
            raise ValueError("RACI role/permission mapping mismatch with constants.RACI_ROLES.")
        if role_keys != frozenset(_ROLE_RACI_TYPES):
            raise ValueError("RACI role/type mapping mismatch with constants.RACI_ROLES.")
        if "prime" not in role_keys:
            raise ValueError("RACI role set must include 'prime'.")


__all__ = [
    "AuthorizationResult",
    "EscalationResult",
    "RaciEnforcer",
    "WaiverRequest",
    "WaiverResult",
]
