"""Squad CLI commands.

Commands: form/pause/resume/dissolve/status.
RACI enforced, auditable output.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from event_bus.core.constants import GateLevel
from event_bus.core.id_validator import IdValidator
from event_bus.squads.lifecycle import LifecycleManager, get_lifecycle_manager
from event_bus.squads.models import (
    CapabilityRequirement,
    GateRequirement,
    SquadDefinition,
    SquadInstance,
    SquadMandate,
    SquadRegistry,
    get_squad_registry,
)

__all__ = (
    "CLIResult",
    "CLI_ERROR_CODES",
    "squad_form",
    "squad_pause",
    "squad_resume",
    "squad_dissolve",
    "squad_status",
)


CLI_ERROR_CODES: dict[int, str] = {
    4101: "unauthorized_role",
    4102: "invalid_input",
    4103: "invalid_intent_id",
    4104: "unknown_squad_id",
    4105: "invalid_state_transition",
    4199: "unexpected_error",
}

_FORM_ALLOWED_ROLES = frozenset(("squad_lead", "board"))
_PAUSE_ALLOWED_ROLES = frozenset(("squad_lead", "board"))
_RESUME_ALLOWED_ROLES = frozenset(("squad_lead", "board"))
_DISSOLVE_ALLOWED_ROLES = frozenset(("board",))

_COMMAND_LOCK = threading.Lock()


@dataclass(frozen=True, slots=True)
class CLIResult:
    success: bool
    message: str
    data: dict[str, Any]
    error_code: int | None


def _now_ts() -> float:
    return time.time()


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value.strip()


def _require_mapping(value: dict[str, Any] | None) -> dict[str, Any]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("metadata must be a dict when provided.")
    return dict(value)


def _error(action: str, code: int, message: str, **extra: Any) -> CLIResult:
    payload: dict[str, Any] = {
        "action": action,
        "status": "error",
        "error_name": CLI_ERROR_CODES.get(code, "unknown_error"),
        "timestamp": _now_iso(),
    }
    payload.update(extra)
    return CLIResult(success=False, message=message, data=payload, error_code=code)


def _ok(action: str, message: str, **extra: Any) -> CLIResult:
    payload: dict[str, Any] = {
        "action": action,
        "status": "ok",
        "timestamp": _now_iso(),
    }
    payload.update(extra)
    return CLIResult(success=True, message=message, data=payload, error_code=None)


def _is_key_error_unknown_squad(exc: Exception) -> bool:
    return isinstance(exc, KeyError) and "Unknown squad_id" in str(exc)


def _is_state_transition_error(exc: Exception) -> bool:
    return isinstance(exc, ValueError) and "Invalid transition request" in str(exc)


def _ensure_role(actor_role: str, allowed_roles: frozenset[str], action: str) -> str | None:
    normalized_role = _require_non_empty(actor_role, "actor_role")
    if normalized_role in allowed_roles:
        return None
    return (
        f"RACI violation: role '{normalized_role}' cannot run '{action}'. "
        f"Allowed roles: {sorted(allowed_roles)}."
    )


def _resolve_gate_level(raw_level: Any) -> GateLevel:
    if isinstance(raw_level, GateLevel):
        return raw_level
    if not isinstance(raw_level, str) or raw_level.strip() == "":
        raise ValueError("gate_requirements[].gate_level must be a non-empty string.")
    normalized = raw_level.strip().upper()
    if normalized in GateLevel.__members__:
        return GateLevel[normalized]
    for member in GateLevel:
        if member.value == normalized:
            return member
    raise ValueError(f"Unknown gate_level '{raw_level}'.")


def _build_definition(squad_type: str, metadata: Mapping[str, Any]) -> SquadDefinition:
    capability_items = metadata.get("capability_requirements", ())
    gate_items = metadata.get("gate_requirements", ())

    capabilities = tuple(
        CapabilityRequirement(
            capability_id=_require_non_empty(str(item["capability_id"]), "capability_id"),
            name=_require_non_empty(str(item.get("name", item["capability_id"])), "name"),
            required=bool(item.get("required", True)),
            min_proficiency=float(item.get("min_proficiency", 0.6)),
        )
        for item in capability_items
    )

    gates = tuple(
        GateRequirement(
            gate_level=_resolve_gate_level(item.get("gate_level", "G0")),
            required_before=str(item.get("required_before", "active")),
            blocking=bool(item.get("blocking", True)),
        )
        for item in gate_items
    )

    return SquadDefinition(
        squad_type=squad_type,
        min_size=int(metadata.get("min_size", 1)),
        max_size=int(metadata.get("max_size", 5)),
        capability_requirements=capabilities,
        gate_requirements=gates,
        max_concurrent=int(metadata.get("max_concurrent", 3)),
    )


def _normalize_text_tuple(raw_value: Any, fallback: tuple[str, ...]) -> tuple[str, ...]:
    if raw_value is None:
        return fallback
    if not isinstance(raw_value, (list, tuple)):
        raise ValueError("Tuple-like fields must be list/tuple of non-empty strings.")
    normalized = tuple(_require_non_empty(str(item), "tuple_item") for item in raw_value)
    if not normalized:
        raise ValueError("Tuple-like fields cannot be empty when provided.")
    return normalized


def _build_mandate(intent_id: str, squad_type: str, metadata: Mapping[str, Any]) -> SquadMandate:
    objective = str(
        metadata.get(
            "objective",
            f"Advance intent {intent_id} through {squad_type} squad delivery.",
        )
    )
    return SquadMandate(
        intent_id=intent_id,
        objective=_require_non_empty(objective, "objective"),
        success_criteria=_normalize_text_tuple(
            metadata.get("success_criteria"),
            ("milestone_reached", "audit_trail_preserved"),
        ),
        constraints=_normalize_text_tuple(
            metadata.get("constraints"),
            ("raci_enforced", "constitutional_alignment"),
        ),
        max_duration_hours=int(metadata.get("max_duration_hours", 24)),
    )


def _serialize_squad(instance: SquadInstance) -> dict[str, Any]:
    return {
        "squad_id": instance.squad_id,
        "intent_id": instance.mandate.intent_id,
        "squad_type": instance.definition.squad_type,
        "state": instance.state_machine.current_state,
        "formed_at": instance.formed_at,
        "dissolved_at": instance.dissolved_at,
        "members": [
            {
                "agent_id": member.agent_id,
                "role": member.role,
                "joined_at": member.joined_at,
                "capabilities": sorted(member.capabilities),
            }
            for member in instance.members
        ],
        "metadata": dict(instance.metadata),
    }


def _singleton_handles() -> tuple[SquadRegistry, LifecycleManager]:
    return get_squad_registry(), get_lifecycle_manager()


def squad_form(
    intent_id: str,
    squad_type: str,
    requested_by: str,
    metadata: dict | None = None,
) -> CLIResult:
    """Form a new squad. RACI: squad_lead or board only."""
    try:
        intent = _require_non_empty(intent_id, "intent_id")
        s_type = _require_non_empty(squad_type, "squad_type")
        actor = _require_non_empty(requested_by, "requested_by")
        if not IdValidator.validate(intent, "intent_id"):
            return _error("form", 4103, f"Invalid intent_id '{intent}'.", intent_id=intent)

        raci_error = _ensure_role(actor, _FORM_ALLOWED_ROLES, "form")
        if raci_error is not None:
            return _error("form", 4101, raci_error, requested_by=actor)

        provided_metadata = _require_mapping(metadata)
        definition = _build_definition(s_type, provided_metadata)
        mandate = _build_mandate(intent, s_type, provided_metadata)

        with _COMMAND_LOCK:
            registry, lifecycle = _singleton_handles()
            audit_meta = {
                **provided_metadata,
                "audit_last_action": "form",
                "audit_actor": actor,
                "audit_at": _now_ts(),
            }
            created = registry.create_instance(
                definition=definition,
                mandate=mandate,
                metadata=audit_meta,
            )
            active = lifecycle.activate(created.squad_id, activated_by=actor)

        return _ok(
            "form",
            f"Squad '{active.squad_id}' formed and activated.",
            squad=_serialize_squad(active),
            audit={"requested_by": actor, "raci_allowed": sorted(_FORM_ALLOWED_ROLES)},
        )
    except ValueError as exc:
        return _error("form", 4102, str(exc))
    except Exception as exc:
        return _error("form", 4199, f"Unexpected form error: {exc}")


def squad_pause(
    squad_id: str,
    reason: str,
    paused_by: str,
) -> CLIResult:
    """Pause an active squad. RACI: squad_lead or board only."""
    try:
        resolved_id = _require_non_empty(squad_id, "squad_id")
        resolved_reason = _require_non_empty(reason, "reason")
        actor = _require_non_empty(paused_by, "paused_by")
        raci_error = _ensure_role(actor, _PAUSE_ALLOWED_ROLES, "pause")
        if raci_error is not None:
            return _error("pause", 4101, raci_error, squad_id=resolved_id)

        with _COMMAND_LOCK:
            _, lifecycle = _singleton_handles()
            updated = lifecycle.pause(resolved_id, reason=resolved_reason, paused_by=actor)

        return _ok(
            "pause",
            f"Squad '{resolved_id}' paused.",
            squad=_serialize_squad(updated),
            audit={"paused_by": actor, "reason": resolved_reason},
        )
    except ValueError as exc:
        if _is_state_transition_error(exc):
            return _error("pause", 4105, str(exc), squad_id=squad_id)
        return _error("pause", 4102, str(exc), squad_id=squad_id)
    except KeyError as exc:
        if _is_key_error_unknown_squad(exc):
            return _error("pause", 4104, str(exc), squad_id=squad_id)
        return _error("pause", 4199, str(exc), squad_id=squad_id)
    except Exception as exc:
        return _error("pause", 4199, f"Unexpected pause error: {exc}", squad_id=squad_id)


def squad_resume(
    squad_id: str,
    resumed_by: str,
) -> CLIResult:
    """Resume a paused squad. RACI: squad_lead or board only."""
    try:
        resolved_id = _require_non_empty(squad_id, "squad_id")
        actor = _require_non_empty(resumed_by, "resumed_by")
        raci_error = _ensure_role(actor, _RESUME_ALLOWED_ROLES, "resume")
        if raci_error is not None:
            return _error("resume", 4101, raci_error, squad_id=resolved_id)

        with _COMMAND_LOCK:
            _, lifecycle = _singleton_handles()
            updated = lifecycle.resume(resolved_id, resumed_by=actor)

        return _ok(
            "resume",
            f"Squad '{resolved_id}' resumed to active.",
            squad=_serialize_squad(updated),
            audit={"resumed_by": actor},
        )
    except ValueError as exc:
        if _is_state_transition_error(exc):
            return _error("resume", 4105, str(exc), squad_id=squad_id)
        return _error("resume", 4102, str(exc), squad_id=squad_id)
    except KeyError as exc:
        if _is_key_error_unknown_squad(exc):
            return _error("resume", 4104, str(exc), squad_id=squad_id)
        return _error("resume", 4199, str(exc), squad_id=squad_id)
    except Exception as exc:
        return _error("resume", 4199, f"Unexpected resume error: {exc}", squad_id=squad_id)


def squad_dissolve(
    squad_id: str,
    reason: str,
    dissolved_by: str,
) -> CLIResult:
    """Dissolve a squad. RACI: board only."""
    try:
        resolved_id = _require_non_empty(squad_id, "squad_id")
        resolved_reason = _require_non_empty(reason, "reason")
        actor = _require_non_empty(dissolved_by, "dissolved_by")
        raci_error = _ensure_role(actor, _DISSOLVE_ALLOWED_ROLES, "dissolve")
        if raci_error is not None:
            return _error("dissolve", 4101, raci_error, squad_id=resolved_id)

        with _COMMAND_LOCK:
            _, lifecycle = _singleton_handles()
            dissolved = lifecycle.dissolve(
                resolved_id,
                reason=resolved_reason,
                dissolved_by=actor,
            )

        return _ok(
            "dissolve",
            f"Squad '{resolved_id}' dissolved.",
            squad=_serialize_squad(dissolved),
            audit={"dissolved_by": actor, "reason": resolved_reason},
        )
    except ValueError as exc:
        if _is_state_transition_error(exc):
            return _error("dissolve", 4105, str(exc), squad_id=squad_id)
        return _error("dissolve", 4102, str(exc), squad_id=squad_id)
    except KeyError as exc:
        if _is_key_error_unknown_squad(exc):
            return _error("dissolve", 4104, str(exc), squad_id=squad_id)
        return _error("dissolve", 4199, str(exc), squad_id=squad_id)
    except Exception as exc:
        return _error("dissolve", 4199, f"Unexpected dissolve error: {exc}", squad_id=squad_id)


def squad_status(
    squad_id: str | None = None,
    state: str | None = None,
) -> CLIResult:
    """Get squad status. No RACI restriction."""
    try:
        resolved_state = None
        if state is not None:
            resolved_state = _require_non_empty(state, "state")

        with _COMMAND_LOCK:
            registry, _ = _singleton_handles()
            if squad_id is not None:
                resolved_id = _require_non_empty(squad_id, "squad_id")
                instance = registry.get_instance(resolved_id)
                if instance is None:
                    return _error("status", 4104, f"Unknown squad_id '{resolved_id}'.")
                return _ok(
                    "status", f"Found squad '{resolved_id}'.", squad=_serialize_squad(instance)
                )

            items = registry.list_instances(state=resolved_state)

        serialized = [_serialize_squad(instance) for instance in items]
        return _ok(
            "status",
            "Squad status listed.",
            total=len(serialized),
            state_filter=resolved_state,
            squads=serialized,
        )
    except ValueError as exc:
        return _error("status", 4102, str(exc), squad_id=squad_id, state=state)
    except Exception as exc:
        return _error("status", 4199, f"Unexpected status error: {exc}", squad_id=squad_id)
